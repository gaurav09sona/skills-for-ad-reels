# Celebrations — confetti, badges & milestone rewards

A production milestone/achievement celebration system: `CAEmitterLayer` confetti
(iOS + macOS), a spring-animated celebration overlay, badge views with
locked/unlocked + progress ring, an `@Observable` milestone tracker that fires
each celebration exactly once (persisted), and a one-line
`.celebrateOnMilestone` modifier. Targets **iOS 17+ / macOS 14+**, Swift 6, and is
**Reduce-Motion aware** throughout.

Drop these files into a `Celebration/` group. The haptic side uses the
`HapticManager` from [haptics.md](haptics.md).

---

## Architecture

```
value crosses threshold
        │
   MilestoneTracker.checkThreshold()  ── persists unlock, returns once
        │  (nil if already unlocked or below threshold)
        ▼
   CelebrationOverlay  ── confetti + spring badge + message + .sensoryFeedback(.success)
        ├── ConfettiView (CAEmitterLayer, Reduce-Motion aware, auto-stop)
        └── MilestoneBadgeView (locked/unlocked + progress ring + symbol bounce)
```

Reduce-Motion path: no confetti, a simple fade-in reveal — the badge and message
still appear, so no *information* is lost.

---

## Milestone.swift — model

```swift
import Foundation

/// An immutable achievement. Unlock state is tracked separately by MilestoneTracker.
struct Milestone: Identifiable, Codable, Sendable, Hashable {
    let id: String
    let title: String
    let milestoneDescription: String
    let threshold: Double
    let iconName: String                 // SF Symbol
    var category: String?                // optional grouping ("workouts", "streaks"…)
}

struct MilestoneUnlockState: Codable, Sendable {
    let milestoneID: String
    var isUnlocked: Bool
    var unlockedDate: Date?
    var currentProgress: Double
    func progressFraction(threshold: Double) -> Double {
        guard threshold > 0 else { return 1.0 }
        return min(currentProgress / threshold, 1.0)
    }
}

/// A milestone paired with its current state for display.
struct MilestoneWithState: Identifiable, Sendable, Hashable {
    let milestone: Milestone
    let state: MilestoneUnlockState
    var id: String { milestone.id }
    var isUnlocked: Bool { state.isUnlocked }
    var unlockedDate: Date? { state.unlockedDate }
    var progressFraction: Double { state.progressFraction(threshold: milestone.threshold) }

    static func == (l: Self, r: Self) -> Bool { l.id == r.id }
    func hash(into h: inout Hasher) { h.combine(id) }
}
```

---

## MilestoneTracker.swift — @Observable tracker + persistence

Fires a celebration **only on the first crossing**, then persists so it never
repeats.

```swift
import Foundation
import SwiftUI

@Observable
final class MilestoneTracker {
    private(set) var milestones: [String: Milestone] = [:]
    private(set) var states: [String: MilestoneUnlockState] = [:]
    private let store: any MilestoneStore

    init(store: any MilestoneStore = UserDefaultsMilestoneStore()) {
        self.store = store
        loadStates()
    }

    // Registration
    func register(_ m: Milestone) {
        milestones[m.id] = m
        if states[m.id] == nil {
            states[m.id] = MilestoneUnlockState(milestoneID: m.id, isUnlocked: false,
                                                unlockedDate: nil, currentProgress: 0)
        }
    }
    func register(_ ms: [Milestone]) { ms.forEach(register) }

    /// Update progress; return the milestone IFF this call caused the unlock.
    @discardableResult
    func checkThreshold(value: Double, for id: String) -> MilestoneWithState? {
        guard let m = milestones[id], var s = states[id], !s.isUnlocked else { return nil }
        s.currentProgress = value
        if value >= m.threshold {
            s.isUnlocked = true; s.unlockedDate = Date()
            states[id] = s; saveStates()
            return MilestoneWithState(milestone: m, state: s)
        }
        states[id] = s; saveStates()
        return nil
    }

    func checkThreshold(value: Double, category: String) -> MilestoneWithState? {
        for (id, m) in milestones where m.category == category {
            if let hit = checkThreshold(value: value, for: id) { return hit }
        }
        return nil
    }

    // Queries
    var allMilestones: [MilestoneWithState] {
        milestones.values.sorted { $0.threshold < $1.threshold }.map { m in
            let s = states[m.id] ?? MilestoneUnlockState(milestoneID: m.id, isUnlocked: false,
                                                         unlockedDate: nil, currentProgress: 0)
            return MilestoneWithState(milestone: m, state: s)
        }
    }
    var unlockedMilestones: [MilestoneWithState] {
        allMilestones.filter(\.isUnlocked)
            .sorted { ($0.unlockedDate ?? .distantPast) > ($1.unlockedDate ?? .distantPast) }
    }
    var progressSummary: (unlocked: Int, total: Int) {
        (states.values.filter(\.isUnlocked).count, milestones.count)
    }

    func resetAll() {
        states = states.mapValues {
            MilestoneUnlockState(milestoneID: $0.milestoneID, isUnlocked: false,
                                 unlockedDate: nil, currentProgress: 0)
        }
        saveStates()
    }

    private func loadStates() {
        if let loaded = try? store.load() { loaded.forEach { states[$0.milestoneID] = $0 } }
    }
    private func saveStates() { try? store.save(Array(states.values)) }
}

// Persistence
protocol MilestoneStore: Sendable {
    func load() throws -> [MilestoneUnlockState]
    func save(_ states: [MilestoneUnlockState]) throws
}

final class UserDefaultsMilestoneStore: MilestoneStore {
    private let key: String; private let defaults: UserDefaults
    init(key: String = "milestone_unlock_states", defaults: UserDefaults = .standard) {
        self.key = key; self.defaults = defaults
    }
    func load() throws -> [MilestoneUnlockState] {
        guard let d = defaults.data(forKey: key) else { return [] }
        return try JSONDecoder().decode([MilestoneUnlockState].self, from: d)
    }
    func save(_ states: [MilestoneUnlockState]) throws {
        defaults.set(try JSONEncoder().encode(states), forKey: key)
    }
}

final class InMemoryMilestoneStore: MilestoneStore {     // tests/previews
    private var stored: [MilestoneUnlockState] = []
    func load() throws -> [MilestoneUnlockState] { stored }
    func save(_ states: [MilestoneUnlockState]) throws { stored = states }
}
```

> For **SwiftData/CoreData** apps, store unlock state alongside your data model
> instead of UserDefaults; sync via CloudKit for multi-device. Persistence edge
> case: if the app is killed between unlocking and persisting, the user may see
> the celebration again — persist immediately on unlock (as above).

---

## ConfettiView.swift — CAEmitterLayer confetti (iOS + macOS)

Reduce-Motion aware; capped birth rate; auto-stops after the burst.

```swift
import SwiftUI

#if canImport(UIKit)
import UIKit

struct ConfettiConfiguration: Sendable {
    var colors: [Color] = [.red, .blue, .green, .yellow, .orange, .purple, .pink]
    var duration: TimeInterval = 3.0
    var birthRate: Float = 60                          // capped — 200+ drops frames on old chips
    var reduceMotionOverride: Bool?                    // for tests
    var shouldAnimate: Bool {
        if let o = reduceMotionOverride { return !o }
        return !UIAccessibility.isReduceMotionEnabled
    }
}

struct ConfettiView: UIViewRepresentable {
    @Binding var isEmitting: Bool
    var configuration = ConfettiConfiguration()

    func makeUIView(context: Context) -> ConfettiUIView { ConfettiUIView(configuration: configuration) }
    func updateUIView(_ v: ConfettiUIView, context: Context) {
        if isEmitting {
            v.startEmitting()
            DispatchQueue.main.asyncAfter(deadline: .now() + configuration.duration) {
                v.stopEmitting(); isEmitting = false
            }
        } else { v.stopEmitting() }
    }
}

final class ConfettiUIView: UIView {
    private let emitter = CAEmitterLayer()
    private let config: ConfettiConfiguration
    init(configuration: ConfettiConfiguration) {
        self.config = configuration
        super.init(frame: .zero)
        isUserInteractionEnabled = false
        setup()
    }
    @available(*, unavailable) required init?(coder: NSCoder) { fatalError() }

    override func layoutSubviews() {
        super.layoutSubviews()
        emitter.frame = bounds
        emitter.emitterPosition = CGPoint(x: bounds.midX, y: -20)   // above the top edge
        emitter.emitterSize = CGSize(width: bounds.width, height: 1)
    }
    private func setup() {
        emitter.emitterShape = .line
        emitter.renderMode = .additive
        emitter.birthRate = 0
        let shapes = ["circle", "square", "triangle"]               // 3–5 shapes only
        emitter.emitterCells = config.colors.map { UIColor($0) }.flatMap { c in
            shapes.prefix(2).map { cell(color: c, shape: $0) }
        }
        layer.addSublayer(emitter)
    }
    private func cell(color: UIColor, shape: String) -> CAEmitterCell {
        let cell = CAEmitterCell()
        let size = CGSize(width: 10, height: 10)
        cell.contents = UIGraphicsImageRenderer(size: size).image { ctx in
            color.setFill()
            switch shape {
            case "circle": ctx.cgContext.fillEllipse(in: CGRect(origin: .zero, size: size))
            case "triangle":
                let p = UIBezierPath()
                p.move(to: CGPoint(x: size.width/2, y: 0))
                p.addLine(to: CGPoint(x: size.width, y: size.height))
                p.addLine(to: CGPoint(x: 0, y: size.height)); p.close(); p.fill()
            default: ctx.fill(CGRect(origin: .zero, size: size))
            }
        }.cgImage
        cell.birthRate = config.birthRate / Float(config.colors.count * 2)
        cell.lifetime = 4.0; cell.lifetimeRange = 1.0
        cell.velocity = 250; cell.velocityRange = 80
        cell.emissionLongitude = .pi                                // downward
        cell.emissionRange = .pi / 4
        cell.spin = 3.0; cell.spinRange = 6.0
        cell.scale = 0.6; cell.scaleRange = 0.3; cell.scaleSpeed = -0.05
        cell.yAcceleration = 200                                    // gravity
        cell.alphaSpeed = -0.3
        return cell
    }
    func startEmitting() { guard config.shouldAnimate else { return }; emitter.birthRate = 1 }
    func stopEmitting() { emitter.birthRate = 0 }
}

#elseif canImport(AppKit)
import AppKit

struct ConfettiConfiguration: Sendable {
    var colors: [Color] = [.red, .blue, .green, .yellow, .orange, .purple, .pink]
    var duration: TimeInterval = 3.0
    var birthRate: Float = 60
    var reduceMotionOverride: Bool?
    var shouldAnimate: Bool {
        if let o = reduceMotionOverride { return !o }
        return !NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
    }
}

struct ConfettiView: NSViewRepresentable {
    @Binding var isEmitting: Bool
    var configuration = ConfettiConfiguration()
    func makeNSView(context: Context) -> NSView {
        let v = NSView(); v.wantsLayer = true
        let e = CAEmitterLayer(); e.emitterShape = .line; e.renderMode = .additive; e.birthRate = 0
        v.layer?.addSublayer(e)
        return v
    }
    func updateNSView(_ v: NSView, context: Context) {
        guard let e = v.layer?.sublayers?.first as? CAEmitterLayer else { return }
        e.frame = v.bounds
        e.emitterPosition = CGPoint(x: v.bounds.midX, y: v.bounds.maxY + 20)
        e.emitterSize = CGSize(width: v.bounds.width, height: 1)
        if isEmitting && configuration.shouldAnimate {
            e.birthRate = 1
            DispatchQueue.main.asyncAfter(deadline: .now() + configuration.duration) {
                e.birthRate = 0; isEmitting = false
            }
        } else { e.birthRate = 0 }
    }
}
#endif
```

---

## CelebrationOverlay.swift — the coordinated payoff

Confetti + spring badge reveal + message + success haptic; auto-dismisses; falls
back to a fade under Reduce Motion.

```swift
import SwiftUI

struct CelebrationOverlay: View {
    let milestone: MilestoneWithState
    let onDismiss: () -> Void
    var duration: TimeInterval = 4.0

    @State private var showConfetti = false
    @State private var showBadge = false
    @State private var badgeScale: CGFloat = 0.3
    @State private var textOpacity: Double = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        ZStack {
            Color.black.opacity(0.4).ignoresSafeArea().onTapGesture { dismiss() }

            ConfettiView(isEmitting: $showConfetti)
                .ignoresSafeArea().allowsHitTesting(false)

            VStack(spacing: 24) {
                MilestoneBadgeView(milestone: milestone, size: .large)
                    .scaleEffect(badgeScale)
                VStack(spacing: 8) {
                    Text("Achievement Unlocked!").font(.headline).foregroundStyle(.white)
                    Text(milestone.milestone.title).font(.title2.bold()).foregroundStyle(.white)
                    Text(milestone.milestone.milestoneDescription)
                        .font(.subheadline).foregroundStyle(.white.opacity(0.8))
                        .multilineTextAlignment(.center).padding(.horizontal, 40)
                }
                .opacity(textOpacity)
            }
        }
        .onAppear { trigger() }
        #if os(iOS)
        .sensoryFeedback(.success, trigger: showBadge)     // fires the success haptic
        #endif
    }

    private func trigger() {
        showBadge = true
        if reduceMotion {
            withAnimation(.easeIn(duration: 0.3)) { badgeScale = 1.0; textOpacity = 1.0 }
        } else {
            showConfetti = true
            withAnimation(.spring(response: 0.6, dampingFraction: 0.6)) { badgeScale = 1.0 }
            withAnimation(.easeIn(duration: 0.4).delay(0.3)) { textOpacity = 1.0 }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + duration) { dismiss() }
    }
    private func dismiss() {
        withAnimation(.easeOut(duration: 0.3)) { badgeScale = 0.8; textOpacity = 0 }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { onDismiss() }
    }
}
```

---

## MilestoneBadgeView.swift — locked/unlocked badge with progress ring

```swift
import SwiftUI

struct MilestoneBadgeView: View {
    let milestone: MilestoneWithState
    var size: BadgeSize = .medium

    enum BadgeSize {
        case small, medium, large
        var dimension: CGFloat { switch self { case .small: 48; case .medium: 72; case .large: 120 } }
        var iconFont: Font { switch self { case .small: .body; case .medium: .title2; case .large: .largeTitle } }
        var ringLineWidth: CGFloat { switch self { case .small: 2; case .medium: 3; case .large: 5 } }
    }

    var body: some View {
        ZStack {
            Circle().fill(backgroundFill).frame(width: size.dimension, height: size.dimension)

            if !milestone.isUnlocked {
                Circle().stroke(Color.secondary.opacity(0.2), lineWidth: size.ringLineWidth)
                    .frame(width: size.dimension, height: size.dimension)
                Circle().trim(from: 0, to: milestone.progressFraction)
                    .stroke(Color.accentColor, style: StrokeStyle(lineWidth: size.ringLineWidth, lineCap: .round))
                    .frame(width: size.dimension, height: size.dimension)
                    .rotationEffect(.degrees(-90))
            }

            Image(systemName: milestone.milestone.iconName)
                .font(size.iconFont)
                .foregroundStyle(milestone.isUnlocked ? Color.accentColor : .secondary)
                .symbolEffect(.bounce, value: milestone.isUnlocked)

            if !milestone.isUnlocked {
                Circle().fill(.ultraThinMaterial).frame(width: size.dimension, height: size.dimension)
                Image(systemName: "lock.fill").font(.caption).foregroundStyle(.secondary)
            }
        }
        .shadow(color: milestone.isUnlocked ? .accentColor.opacity(0.4) : .clear, radius: 8)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(accessibilityLabel)
    }

    private var backgroundFill: some ShapeStyle {
        milestone.isUnlocked ? AnyShapeStyle(Color.accentColor.opacity(0.15))
                             : AnyShapeStyle(Color.secondary.opacity(0.08))
    }
    private var accessibilityLabel: String {
        milestone.isUnlocked ? "\(milestone.milestone.title), unlocked"
            : "\(milestone.milestone.title), locked, \(Int(milestone.progressFraction * 100)) percent progress"
    }
}
```

---

## MilestoneCollectionView.swift — the badge grid

```swift
import SwiftUI

struct MilestoneCollectionView: View {
    let milestones: [MilestoneWithState]
    var columns: Int = 3
    @State private var selected: MilestoneWithState?

    private var grid: [GridItem] { Array(repeating: GridItem(.flexible(), spacing: 16), count: columns) }

    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            HStack {
                Image(systemName: "trophy.fill").foregroundStyle(.yellow)
                Text("\(milestones.filter(\.isUnlocked).count) of \(milestones.count) Unlocked").font(.headline)
                Spacer()
            }
            LazyVGrid(columns: grid, spacing: 20) {
                ForEach(milestones) { item in
                    Button { selected = item } label: {
                        VStack(spacing: 8) {
                            MilestoneBadgeView(milestone: item, size: .medium)
                            Text(item.milestone.title).font(.caption)
                                .foregroundStyle(item.isUnlocked ? .primary : .secondary)
                                .lineLimit(2).multilineTextAlignment(.center)
                        }
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding()
        .sheet(item: $selected) { MilestoneDetailSheet(milestone: $0) }
    }
}

private struct MilestoneDetailSheet: View {
    let milestone: MilestoneWithState
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        NavigationStack {
            VStack(spacing: 24) {
                MilestoneBadgeView(milestone: milestone, size: .large)
                Text(milestone.milestone.title).font(.title2.bold())
                Text(milestone.milestone.milestoneDescription)
                    .font(.body).foregroundStyle(.secondary).multilineTextAlignment(.center).padding(.horizontal)
                if milestone.isUnlocked, let date = milestone.unlockedDate {
                    Label("Unlocked \(date.formatted(date: .abbreviated, time: .omitted))",
                          systemImage: "checkmark.seal.fill").font(.subheadline).foregroundStyle(.green)
                } else {
                    ProgressView(value: milestone.progressFraction) {
                        Text("\(Int(milestone.progressFraction * 100))% complete").font(.subheadline).foregroundStyle(.secondary)
                    }.padding(.horizontal, 40)
                }
                Spacer()
            }
            .padding(.top, 32)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } } }
        }
    }
}
```

---

## Environment integration — the one-line modifier

```swift
import SwiftUI

private struct MilestoneTrackerKey: EnvironmentKey {
    static let defaultValue = MilestoneTracker()
}
extension EnvironmentValues {
    var milestoneTracker: MilestoneTracker {
        get { self[MilestoneTrackerKey.self] }
        set { self[MilestoneTrackerKey.self] = newValue }
    }
}

struct CelebrationModifier: ViewModifier {
    let value: Double
    let milestoneID: String
    @Environment(\.milestoneTracker) private var tracker
    @State private var celebrating: MilestoneWithState?

    func body(content: Content) -> some View {
        content
            .onChange(of: value) { _, newValue in
                if let unlocked = tracker.checkThreshold(value: newValue, for: milestoneID) {
                    celebrating = unlocked
                }
            }
            .overlay {
                if let m = celebrating {
                    CelebrationOverlay(milestone: m) { celebrating = nil }
                }
            }
    }
}

extension View {
    /// Trigger a celebration overlay when `value` crosses the milestone threshold.
    func celebrateOnMilestone(value: Double, milestoneID: String) -> some View {
        modifier(CelebrationModifier(value: value, milestoneID: milestoneID))
    }
}
```

### Usage

```swift
// 1. Register milestones once (e.g. app launch). Inject the tracker via environment.
@main struct MyApp: App {
    @State private var tracker: MilestoneTracker = {
        let t = MilestoneTracker()
        t.register([
            Milestone(id: "workouts-10", title: "First 10", milestoneDescription: "Complete 10 workouts",
                      threshold: 10, iconName: "flame.fill", category: "workouts"),
            Milestone(id: "workouts-50", title: "Half Century", milestoneDescription: "Complete 50 workouts",
                      threshold: 50, iconName: "trophy.fill", category: "workouts"),
        ])
        return t
    }()
    var body: some Scene { WindowGroup { ContentView().environment(\.milestoneTracker, tracker) } }
}

// 2. Celebrate automatically when a value crosses a threshold:
WorkoutSummaryView()
    .celebrateOnMilestone(value: Double(totalWorkouts), milestoneID: "workouts-50")

// 3. Or fire imperatively after an action:
Button("Save Workout") {
    save()
    if let m = tracker.checkThreshold(value: Double(totalWorkouts + 1), category: "workouts") {
        celebratingMilestone = m
    }
}

// 4. Show the collection grid:
ScrollView { MilestoneCollectionView(milestones: tracker.allMilestones, columns: 3) }
    .navigationTitle("Achievements")
```

---

## Tests

```swift
import Testing

@Test func unlocksAtThreshold() {
    let t = MilestoneTracker(store: InMemoryMilestoneStore())
    t.register(Milestone(id: "a", title: "A", milestoneDescription: "", threshold: 10, iconName: "flame.fill"))
    let r = t.checkThreshold(value: 10, for: "a")
    #expect(r != nil); #expect(r?.isUnlocked == true); #expect(r?.unlockedDate != nil)
}

@Test func doesNotUnlockBelowThreshold() {
    let t = MilestoneTracker(store: InMemoryMilestoneStore())
    t.register(Milestone(id: "a", title: "A", milestoneDescription: "", threshold: 10, iconName: "flame.fill"))
    #expect(t.checkThreshold(value: 9, for: "a") == nil)
}

@Test func celebratesOnlyOnce() {
    let t = MilestoneTracker(store: InMemoryMilestoneStore())
    t.register(Milestone(id: "a", title: "A", milestoneDescription: "", threshold: 10, iconName: "flame.fill"))
    #expect(t.checkThreshold(value: 10, for: "a") != nil)     // first crossing fires
    #expect(t.checkThreshold(value: 11, for: "a") == nil)     // subsequent calls no-op
}

@Test func confettiRespectsReduceMotion() {
    #expect(ConfettiConfiguration(reduceMotionOverride: true).shouldAnimate == false)
}
```

---

## Gotchas

- **Confetti performance** — `birthRate` ≤ 80, 3–5 shapes; 200+ particles drop
  frames on A11-and-older. Stop emission after the burst; never leave it running.
- **Reduce Motion** — always check it; provide an equally rewarding non-animated
  reveal. Also skip celebration *sounds* under Reduce Motion (some enable it for
  sensory reasons). The per-call branching + `reduceMotionOverride` test seam here
  is fine for one overlay; to enforce Reduce Motion across a whole codebase by
  construction, route every `withAnimation` through the single `Motion.animate`
  helper in [feel-judgment.md](feel-judgment.md).
- **Haptics** — gate the success haptic on `CHHapticEngine.capabilities…
  supportsHaptics`; it's a no-op on iPad/Mac. Use the `HapticManager` from
  [haptics.md](haptics.md). On macOS gate the whole haptic path with
  `#if os(iOS)`.
- **Sound** — `AudioServicesPlaySystemSound` honors the silent switch
  automatically; keep custom celebration sounds < 30s, CAF/WAV.
- **Celebrate once** — persist unlock state; never fire on every threshold check.
- **Related systems** — streak trackers pair naturally with milestones; a
  shareable achievement card renders the unlocked badge via `ImageRenderer` (@2x)
  + `ShareLink` for social.
