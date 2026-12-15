# SpriteKit — the complete reference

Build 2D games and interactive animated scenes for **iOS 26 / Swift 6.3** with
SpriteKit. Covers the scene graph, nodes, actions, physics, touch, camera,
particles, and SwiftUI integration — then the advanced patterns that produce game
feel (delta-time loop, screen shake, hitstop, object pooling) plus tile maps,
atlases, transitions, lighting, shaders, joints, fields, and performance.

---

## Scene setup & coordinate system

SpriteKit renders an `SKScene` (the root node) through an `SKView` or SwiftUI
`SpriteView`, animating the node tree each frame.

- **Origin (0,0) is bottom-left**, Y points **up** (note: this is the opposite of
  UIKit/SwiftUI — see "Coordinate confusion" in the auditor).
- `SKScene.anchorPoint` defaults to **(0.5, 0.5)** — the center — even though many
  docs show (0,0) examples. Set it explicitly to avoid surprises.
- `zPosition` controls draw order (higher = front); equal-z siblings draw in add
  order unless `ignoresSiblingOrder = true`.

```swift
import SpriteKit

final class GameScene: SKScene {
    override func didMove(to view: SKView) {
        backgroundColor = .darkGray
        scaleMode = .resizeFill                       // adapt to view size; .aspectFill for fixed design
        physicsWorld.contactDelegate = self           // set HERE — not in update() or after a delay
        physicsBody = SKPhysicsBody(edgeLoopFrom: frame)
        setupNodes()
    }
    override func update(_ currentTime: TimeInterval) {
        // called once per frame, BEFORE actions are evaluated
    }
}
```

Present from UIKit:

```swift
guard let skView = view as? SKView else { return }
skView.ignoresSiblingOrder = true                     // enables batching; honor zPosition
let scene = GameScene(size: skView.bounds.size)
scene.scaleMode = .resizeFill
skView.presentScene(scene)                            // MUST be on the main thread
```

**Scale modes:** `.resizeFill` (adapt to size changes — rotation, multitasking),
`.aspectFill` (fixed-design, may crop), `.aspectFit` (letterbox), `.fill`
(stretch, may distort).

**Frame cycle** (override only what you need):
1. `update(_:)` — game logic
2. evaluate actions
3. `didEvaluateActions()`
4. simulate physics
5. `didSimulatePhysics()` — camera follow, post-physics constraints
6. apply constraints → `didApplyConstraints()`
7. `didFinishUpdate()` — last chance before render

---

## Nodes & sprites

| Class | Purpose |
|---|---|
| `SKNode` | Invisible container / layout group |
| `SKSpriteNode` | Textured image or solid color (primary visual) |
| `SKLabelNode` | Text |
| `SKShapeNode` | Vector paths — **one draw call each, avoid in hot paths** |
| `SKEmitterNode` | Particle effects |
| `SKCameraNode` | Viewport control |
| `SKTileMapNode` | Grid tiles |
| `SKAudioNode` | Positional audio |
| `SKCropNode` / `SKEffectNode` | Masking / Core Image filter |
| `SK3DNode` | Embedded SceneKit content |

```swift
let player = SKSpriteNode(imageNamed: "hero")
player.position = CGPoint(x: frame.midX, y: frame.midY)
player.zPosition = 0
player.name = "player"                                // find later without an ivar
addChild(player)
```

Search the tree by name: `childNode(withName:)`,
`enumerateChildNodes(withName:using:)`. Patterns: `//` searches the whole tree,
`*` matches any chars, `..` is the parent.

---

## Actions & animation (the juice primitive)

`SKAction`s are immutable, reusable changes applied over time. Run with
`node.run(_:)`.

```swift
let moveUp  = SKAction.moveBy(x: 0, y: 100, duration: 0.5)
let grow    = SKAction.scale(to: 1.5, duration: 0.3)
let spin    = SKAction.rotate(byAngle: .pi * 2, duration: 1.0)
let fadeOut = SKAction.fadeOut(withDuration: 0.3)
let remove  = SKAction.removeFromParent()

// Sequence (in order) / group (simultaneous) / repeat
let dropAndRemove = SKAction.sequence([moveUp, fadeOut, remove])
let popIn = SKAction.group([grow, .fadeIn(withDuration: 0.3)])
let pulse = SKAction.repeatForever(.sequence([
    .scale(to: 1.2, duration: 0.5), .scale(to: 1.0, duration: 0.5)
]))

// Timing curve for feel
let ease = SKAction.moveTo(x: 300, duration: 1.0); ease.timingMode = .easeInEaseOut

// Keyed actions are cancellable — ALWAYS key infinite actions
player.run(pulse, withKey: "pulse")
player.removeAction(forKey: "pulse")
```

**Texture (frame) animation** — use a texture atlas (one draw call):

```swift
let atlas  = SKTextureAtlas(named: "Hero")
let frames = atlas.textureNames.sorted().map { atlas.textureNamed($0) }
let walk   = SKAction.animate(with: frames, timePerFrame: 0.08, resize: false, restore: true)
player.run(.repeatForever(walk))
```

---

## Physics

```swift
// Dynamic body
player.physicsBody = SKPhysicsBody(circleOfRadius: player.size.width / 2)
player.physicsBody?.restitution = 0.3                 // bounciness 0…1

// Static scenery
ground.physicsBody = SKPhysicsBody(rectangleOf: ground.size)
ground.physicsBody?.isDynamic = false

// Irregular shape from texture (expensive — prefer circle/rect when possible)
enemy.physicsBody = SKPhysicsBody(texture: enemy.texture!, size: enemy.size)
```

### Bitmasks — named constants, always

`UInt32`, max **32 categories** (bits 0–31; overflow crashes). `categoryBitMask`
= "what am I"; `collisionBitMask` = "what do I physically bounce off";
`contactTestBitMask` = "what fires `didBegin`/`didEnd`".

```swift
struct PhysicsCategory {
    static let none:   UInt32 = 0
    static let player: UInt32 = 0b0001
    static let enemy:  UInt32 = 0b0010
    static let ground: UInt32 = 0b0100
}
player.physicsBody?.categoryBitMask    = PhysicsCategory.player
player.physicsBody?.contactTestBitMask = PhysicsCategory.enemy   // omit → didBegin never fires
player.physicsBody?.collisionBitMask   = PhysicsCategory.ground
```

### Contacts — queue, don't mutate mid-simulation

```swift
extension GameScene: SKPhysicsContactDelegate {
    func didBegin(_ contact: SKPhysicsContact) {
        // bodyA/bodyB order is NOT guaranteed — combine masks
        let mask = contact.bodyA.categoryBitMask | contact.bodyB.categoryBitMask
        if mask == PhysicsCategory.player | PhysicsCategory.enemy {
            queuePlayerHit()                           // set a flag / append an event
        }
    }
}
```

**Critical:** contact callbacks run *during* physics simulation. Mutating the
node graph / physics world directly from `didBegin` is unsafe — set a flag or
enqueue an event and apply the change in the next `update(_:)`.

### Forces & impulses (snappy feel)

```swift
player.physicsBody?.applyImpulse(CGVector(dx: 0, dy: 200))    // instant — jumps, launches
player.physicsBody?.applyForce(CGVector(dx: 0, dy: 50))       // continuous
player.physicsBody?.applyAngularImpulse(0.5)                  // spin
physicsWorld.gravity = CGVector(dx: 0, dy: -9.8)
```

Use `usesPreciseCollisionDetection = true` **only** on fast, small bodies that
tunnel through thin walls (set it on the *moving* body, not the static wall).

---

## Touch handling

`SKScene` is a `UIResponder`. Override on the scene; hit-test with `nodes(at:)`.

```swift
override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
    guard let touch = touches.first else { return }
    let location = touch.location(in: self)            // in: self — NOT in: view (Y-flip!)
    if nodes(at: location).contains(where: { $0.name == "playButton" }) { startGame() }
}
```

For per-node touch handling, subclass the node and set
`isUserInteractionEnabled = true` in its init (SKScene defaults to true; custom
nodes default to false — forgetting this makes the touch override silent dead code).

---

## Camera (and screen shake)

```swift
let cam = SKCameraNode()
addChild(cam); camera = cam
cam.position = CGPoint(x: frame.midX, y: frame.midY)

// Follow the player (in didSimulatePhysics so it tracks post-physics position)
override func didSimulatePhysics() { cam.position = player.position }

// Zoom: setScale(0.5) zooms IN 2×, setScale(2.0) zooms OUT 2×
cam.setScale(0.8)
```

**HUD that doesn't scroll** — add UI as children of the *camera*, not the scene
root (children of the scene scroll with the world and drift offscreen):

```swift
let score = SKLabelNode(text: "0")
score.position = CGPoint(x: 0, y: frame.height / 2 - 40)
cam.addChild(score)
```

**Screen shake** (the heavy-impact juice) — a brief randomized camera offset that
decays. Fire on big hits:

```swift
extension SKCameraNode {
    func shake(duration: TimeInterval = 0.3, amplitude: CGFloat = 12) {
        let origin = position
        let steps = max(1, Int(duration / (1.0 / 60.0)))
        var actions: [SKAction] = []
        for i in 0..<steps {
            let decay = 1 - (CGFloat(i) / CGFloat(steps))      // fade the shake out
            let dx = CGFloat.random(in: -amplitude...amplitude) * decay
            let dy = CGFloat.random(in: -amplitude...amplitude) * decay
            actions.append(.move(to: CGPoint(x: origin.x + dx, y: origin.y + dy), duration: 1.0 / 60.0))
        }
        actions.append(.move(to: origin, duration: 1.0 / 60.0))  // settle back exactly
        run(.sequence(actions), withKey: "shake")
    }
}
// camera.shake() on a big collision — pair with a .heavy haptic + a low thud
```

---

## Hitstop (hit pause / freeze frame)

Freeze the action for 1–3 frames on a significant hit so it lands harder — a
staple of punchy action games. Briefly drop the world's `speed`, then restore it.

```swift
extension SKScene {
    /// Freeze gameplay for a few frames on a heavy hit, then resume.
    func hitstop(frames: Int = 3) {
        guard speed > 0 else { return }                // don't stack
        let prior = speed
        speed = 0                                      // pauses actions + physics on the scene
        let wait = SKAction.wait(forDuration: TimeInterval(frames) / 60.0)
        // Run on the VIEW's clock via a detached node so the freeze itself isn't frozen:
        let resumer = SKNode(); addChild(resumer)
        resumer.run(.sequence([wait, .run { [weak self] in self?.speed = prior },
                               .removeFromParent()]))
        // Simpler alternative when you don't need physics frozen: scale isPaused on a subtree.
    }
}
```

> Hitstop + screen shake + a white flash on the struck sprite + a heavy haptic,
> all on the same frame, is the canonical "this hit landed" combo.

---

## Particle effects (`SKEmitterNode`)

Design emitters in Xcode's SpriteKit Particle editor (`.sks`) or in code.

```swift
guard let fire = SKEmitterNode(fileNamed: "Fire") else { return }
fire.position = CGPoint(x: frame.midX, y: 100)
addChild(fire)

// One-shot burst (explosion) that removes itself
func explode(at p: CGPoint) {
    guard let e = SKEmitterNode(fileNamed: "Explosion") else { return }
    e.position = p
    e.numParticlesToEmit = 100                          // finite
    addChild(e)
    e.run(.sequence([.wait(forDuration: TimeInterval(e.particleLifetime)), .removeFromParent()]))
}
```

Set `e.targetNode = self` so particles stay in world space when the emitter moves
(a trail). Use `advanceSimulationTime(_:)` to pre-warm an emitter that should
already be mid-effect when added.

---

## SwiftUI integration (`SpriteView`)

```swift
import SwiftUI
import SpriteKit

struct GameView: View {
    // STORE in @State — recreating the scene on every body eval loses all state
    @State private var scene = GameScene(size: CGSize(width: 390, height: 844))
    var body: some View {
        SpriteView(scene: scene,
                   options: [.shouldCullNonVisibleNodes],
                   debugOptions: [.showsFPS, .showsNodeCount, .showsDrawCount])
            .ignoresSafeArea()
    }
}
```

Share state with an `@Observable` object; assign it to the scene once:

```swift
@Observable final class GameState { var score = 0; var isPaused = false }

struct GameContainer: View {
    @State private var state = GameState()
    @State private var scene = GameScene()
    var body: some View {
        SpriteView(scene: scene, isPaused: state.isPaused)
            .onAppear { scene.gameState = state }
    }
}
```

---

## Common mistakes

| Mistake | Fix |
|---|---|
| `SpriteView(scene: GameScene())` in `body` | Store the scene in `@State` |
| Adding a node that already has a parent | Remove first, or make a new instance (crashes otherwise) |
| Forgetting `contactTestBitMask` | Bodies collide but `didBegin` never fires |
| Mutating physics from `didBegin` | Queue a flag/event; apply in `update(_:)` |
| `SKShapeNode` in hot paths | Use `SKSpriteNode` (batched); pre-render shapes with `view.texture(from:)` |
| Nodes left after leaving screen | Append `.removeFromParent()` to the move sequence, or pool |
| `contactDelegate` set late | Set in `didMove(to:)` |
| Node graph ops off the main thread | All `addChild`/`removeFromParent`/`presentScene`: main thread only |
| Strong `self` in `.repeatForever` | `[weak self]` + `run(_, withKey:)` so the action is cancellable |

---

## Advanced patterns

### Game loop — delta time (frame-rate-independent movement)

```swift
private var lastUpdateTime: TimeInterval = 0
override func update(_ currentTime: TimeInterval) {
    let dt = lastUpdateTime == 0 ? 0 : currentTime - lastUpdateTime
    lastUpdateTime = currentTime
    // CLAMP to avoid the spiral-of-death after backgrounding/breakpoints:
    let clamped = min(dt, 1.0 / 30.0)                  // never step more than ~33ms
    update(deltaTime: clamped)
}
```

Without the clamp, the first frame after resume gets a multi-second delta and
physics teleports bodies through walls.

### Object pooling (kill allocation hitches on hot spawns)

```swift
final class NodePool<T: SKNode> {
    private var available: [T] = []
    func acquire() -> T { available.popLast() ?? T() }
    func release(_ node: T) { node.removeAllActions(); node.removeFromParent(); available.append(node) }
}
// Reuse bullets/particles/enemies instead of alloc/free every frame.
```

### Spawn timer (use SKAction, not Timer)

```swift
func startSpawning() {
    let spawn = SKAction.run { [weak self] in self?.spawnEnemy() }
    let delay = SKAction.wait(forDuration: 2.0, withRange: 1.0)   // 1.5–2.5s jitter
    run(.repeatForever(.sequence([spawn, delay])), withKey: "spawning")
}
func stopSpawning() { removeAction(forKey: "spawning") }
```

### Texture atlases & preloading

Add a `Name.atlas` folder to the asset catalog; SpriteKit packs it into one sheet.
Preload before presenting to avoid first-frame hitches:

```swift
_ = try await SKTextureAtlas.preloadTextureAtlasesNamed(["Characters", "Environment"])
// pixel art crispness:
let tex = SKTexture(imageNamed: "pixel"); tex.filteringMode = .nearest
```

### Scene transitions

```swift
let next = GameOverScene(size: size); next.scaleMode = scaleMode
view?.presentScene(next, transition: .fade(withDuration: 1.0))
// also: .push(with:), .reveal(with:), .doorway, .flipHorizontal, .crossFade …
// transition.pausesOutgoingScene = true   // optional
```

Before transitioning, **clean up the outgoing scene**: invalidate timers, call
`removeAllActions()` on persistent nodes, drop strong refs — otherwise running
infinite actions keep the old scene alive (memory growth + invisible work).

### Tile maps

`SKTileMapNode` renders a grid (square/hex/isometric). Tiles aren't nodes — overlay
invisible `SKNode`s for per-tile physics, keyed off `tileDefinition.userData`.
(Full programmatic tile-set construction, adjacency auto-tiling, and
coordinate↔position conversion are standard `SKTileSet`/`SKTileGroup` APIs.)

### Lighting & normal maps

```swift
let light = SKLightNode()
light.categoryBitMask = 0b0001; light.falloff = 1.5
light.ambientColor = UIColor(white: 0.3, alpha: 1); light.lightColor = .white
addChild(light)
wall.lightingBitMask = 0b0001; wall.shadowCastBitMask = 0b0001
sprite.normalTexture = SKTexture(imageNamed: "stone_normal")   // per-pixel depth
```

### Custom shaders (`SKShader`)

GLSL fragment shaders for flash, dissolve, tint, CRT, etc. Built-in symbols:
`u_texture` (sampler2D), `u_time` (float), `v_tex_coord` (vec2), `v_color_mix`
(vec4). Pass values via `SKUniform` (shared) or `SKAttribute` (per-node).

```swift
let shader = SKShader(source: """
    void main() {
        vec4 c = texture2D(u_texture, v_tex_coord);
        float g = dot(c.rgb, vec3(0.299, 0.587, 0.114));
        gl_FragColor = vec4(vec3(g), c.a) * v_color_mix;   // grayscale
    }
""")
sprite.shader = shader
```

### Joints, fields, crop/effect nodes

- **Joints** connect two physics bodies: `SKPhysicsJointPin` (rotate around an
  anchor), `…Spring` (elastic), `…Fixed` (rigid), `…Sliding` (axis-constrained),
  `…Limit` (max distance). Add via `physicsWorld.add(joint)`.
- **Fields** (`SKFieldNode`) apply region forces — `radialGravityField` (black
  hole), `vortexField` (swirl), `turbulenceField` (jitter), `linearGravityField`
  (wind), `electricField`. Bodies opt in via `fieldBitMask`.
- **`SKCropNode`** masks children with a mask node; **`SKEffectNode`** applies a
  Core Image filter to its subtree (set `shouldRasterize = true` to cache).

### Audio

```swift
// Background music (non-positional)
let music = SKAudioNode(fileNamed: "bg.mp3"); music.autoplayLooped = true
music.isPositional = false; addChild(music)

// Positional SFX tied to a node
let engine = SKAudioNode(fileNamed: "engine.wav")
engine.isPositional = true; engine.autoplayLooped = true; ship.addChild(engine)
listener = cam                                    // who "hears" positional audio

// Fire-and-forget one-shot (no volume/positional control)
run(.playSoundFileNamed("explosion.caf", waitForCompletion: false))
```

### Performance

- **Node-count targets:** < 500 for 60fps on older devices, < 1500 on modern hardware.
- **Draw calls:** atlas your sprites, `ignoresSiblingOrder = true`, avoid
  `SKShapeNode`/`SKEffectNode` in hot paths.
- **Cull & pool:** remove offscreen nodes (`intersects(scene.frame)` / camera
  `containedNodeSet()`), reuse via a pool.
- **Physics:** simple shapes over `texture:size:`, `isDynamic = false` on scenery,
  precise CCD only on fast small bodies.
- **Profile:** `view.showsFPS / showsNodeCount / showsDrawCount / showsPhysics`
  (gate `#if DEBUG`), then Instruments → SpriteKit + Core Animation templates.

---

## Review checklist

- [ ] Scene setup in `didMove(to:)`, not `init`
- [ ] `scaleMode` appropriate; `ignoresSiblingOrder = true`; `zPosition` consistent
- [ ] `physicsWorld.contactDelegate` set in `didMove(to:)`
- [ ] Named `PhysicsCategory` constants; `contactTestBitMask` set where needed
- [ ] Contact callbacks queue changes (no mid-simulation graph mutation)
- [ ] Static bodies `isDynamic = false`; precise CCD only on fast small bodies
- [ ] Offscreen/finished nodes removed (TTL action or pool); add/remove balanced
- [ ] `[weak self]` in action closures; infinite actions keyed (cancellable)
- [ ] `update(_:)` delta-time + clamped against post-background spikes
- [ ] Texture atlases for animated sprites; `SKShapeNode` out of hot paths
- [ ] Scene stored in `@State` when hosted in `SpriteView`
- [ ] Outgoing scene cleaned up on transition (timers, actions, refs)
- [ ] Debug overlays gated `#if DEBUG`
- [ ] Ran the SpriteKit auditor (spritekit-auditor.md)
