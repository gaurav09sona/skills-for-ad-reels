import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {COLORS, SCENES} from "./tokens";
import {fonts} from "./fonts";

const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const sceneFrame = (start: number) => useCurrentFrame() - start;

const shadcnComponents = [
  "Card",
  "Button",
  "Badge",
  "Command",
  "Tabs",
  "Table",
  "Dialog",
  "Toast",
  "Progress",
  "Input",
  "Switch",
  "Sidebar",
  "Select",
  "Avatar",
  "Sheet",
  "Tooltip",
];

const chatgptComponents = [
  "Chat thread",
  "Tool call",
  "Canvas",
  "File card",
  "Code block",
  "Artifact",
  "Status chip",
  "Action row",
  "Prompt input",
  "Preview panel",
  "Diff view",
  "Citation card",
];

const pop = (frame: number, delay = 0, stiffness = 150) => {
  const {fps} = useVideoConfig();
  return spring({
    frame: frame - delay,
    fps,
    config: {damping: 20, stiffness, mass: 0.65},
  });
};

export const LaunchVideo: React.FC = () => (
  <AbsoluteFill style={{background: COLORS.background, color: COLORS.foreground, fontFamily: fonts.sans}}>
    <Audio src={staticFile("music.mp3")} volume={0.42} />
    <GridBackground />
    <Sequence from={SCENES.hook.from} durationInFrames={SCENES.hook.duration}>
      <HookScene />
    </Sequence>
    <Sequence from={SCENES.command.from} durationInFrames={SCENES.command.duration}>
      <RapidComponentScene />
    </Sequence>
    <Sequence from={SCENES.assemble.from} durationInFrames={SCENES.assemble.duration}>
      <ChatGPTScene />
    </Sequence>
    <Sequence from={SCENES.proof.from} durationInFrames={SCENES.proof.duration}>
      <AssemblyScene />
    </Sequence>
    <Sequence from={SCENES.cta.from} durationInFrames={SCENES.cta.duration}>
      <CtaScene />
    </Sequence>
  </AbsoluteFill>
);

const GridBackground = () => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [0, 720], [0, -96]);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `linear-gradient(${COLORS.grid} 1px, transparent 1px), linear-gradient(90deg, ${COLORS.grid} 1px, transparent 1px)`,
          backgroundSize: "48px 48px",
          transform: `translate(${x}px, ${x * 0.35}px)`,
        }}
      />
      <div style={{position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(250,250,250,0.94), rgba(250,250,250,0.985))"}} />
    </AbsoluteFill>
  );
};

const Stage: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{padding: 70, justifyContent: "center"}}>{children}</AbsoluteFill>
);

const Badge: React.FC<{children: React.ReactNode; tone?: "default" | "blue" | "green" | "violet"}> = ({children, tone = "default"}) => {
  const colors = {
    default: [COLORS.muted, COLORS.foreground, COLORS.border],
    blue: ["rgba(37,99,235,0.10)", COLORS.accent, "rgba(37,99,235,0.25)"],
    green: ["rgba(22,163,74,0.10)", COLORS.success, "rgba(22,163,74,0.25)"],
    violet: ["rgba(124,58,237,0.10)", COLORS.violet, "rgba(124,58,237,0.25)"],
  }[tone];
  return (
    <span style={{display: "inline-flex", alignItems: "center", height: 30, padding: "0 12px", borderRadius: 999, background: colors[0], color: colors[1], border: `1px solid ${colors[2]}`, fontSize: 16, fontWeight: 600}}>
      {children}
    </span>
  );
};

const Card: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <div style={{borderRadius: 10, border: `1px solid ${COLORS.border}`, background: COLORS.card, boxShadow: "0 12px 36px rgba(24,24,27,0.07)", ...style}}>{children}</div>
);

const Button: React.FC<{children: React.ReactNode; variant?: "primary" | "secondary"}> = ({children, variant = "primary"}) => (
  <span style={{display: "inline-flex", alignItems: "center", justifyContent: "center", height: 44, padding: "0 16px", borderRadius: 8, background: variant === "primary" ? COLORS.primary : COLORS.muted, color: variant === "primary" ? COLORS.primaryForeground : COLORS.foreground, border: `1px solid ${variant === "primary" ? COLORS.primary : COLORS.border}`, fontSize: 18, fontWeight: 600}}>
    {children}
  </span>
);

const HookScene = () => {
  const frame = sceneFrame(SCENES.hook.from);
  const main = pop(frame, 0);
  const beat = Math.floor(frame / 15);
  return (
    <Stage>
      <div style={{display: "grid", gridTemplateColumns: "1fr 520px", gap: 42, alignItems: "center", opacity: main, transform: `translateY(${interpolate(main, [0, 1], [38, 0])}px)`}}>
        <div>
          <Badge tone="blue">0.5s component beats</Badge>
          <h1 style={{margin: "20px 0 0", maxWidth: 760, fontSize: 64, lineHeight: 1.04, letterSpacing: -1, fontWeight: 720}}>
            Launch videos from ChatGPT-grade components.
          </h1>
          <p style={{marginTop: 18, maxWidth: 680, fontSize: 23, lineHeight: 1.38, color: COLORS.mutedForeground}}>
            shadcn primitives, ChatGPT-style surfaces, Remotion timing. Fast, legible, real UI.
          </p>
        </div>
        <Card style={{padding: 18}}>
          <div style={{display: "flex", justifyContent: "space-between", marginBottom: 14}}>
            <Badge>component stream</Badge>
            <Badge tone="green">{String((beat % 8) + 1).padStart(2, "0")}</Badge>
          </div>
          <ComponentList items={shadcnComponents.slice(0, 8)} active={beat % 8} />
        </Card>
      </div>
    </Stage>
  );
};

const RapidComponentScene = () => {
  const frame = sceneFrame(SCENES.command.from);
  const active = Math.floor(frame / 15) % shadcnComponents.length;
  const progress = interpolate(frame, [0, SCENES.command.duration - 8], [0, 100], clamp);
  return (
    <Stage>
      <Card style={{width: 1360, margin: "0 auto", padding: 18}}>
        <div style={{height: 68, borderRadius: 8, border: `1px solid ${COLORS.border}`, background: COLORS.muted, display: "flex", alignItems: "center", gap: 14, padding: "0 18px"}}>
          <span style={{fontFamily: fonts.mono, color: COLORS.mutedForeground, fontSize: 18}}>⌘</span>
          <span style={{fontSize: 22, flex: 1}}>Generate a launch film from product components</span>
          <Button>Run</Button>
        </div>
        <div style={{display: "grid", gridTemplateColumns: "390px 1fr", gap: 16, marginTop: 16}}>
          <ComponentList items={shadcnComponents.slice(0, 10)} active={active % 10} />
          <Card style={{padding: 20, boxShadow: "none"}}>
            <div style={{display: "flex", justifyContent: "space-between", alignItems: "center"}}>
              <div>
                <p style={{fontFamily: fonts.mono, color: COLORS.mutedForeground, fontSize: 15}}>current component</p>
                <h2 style={{margin: "6px 0 0", fontSize: 46, lineHeight: 1}}>{shadcnComponents[active]}</h2>
              </div>
              <Badge tone="blue">15 frames</Badge>
            </div>
            <div style={{height: 12, marginTop: 28, borderRadius: 999, background: COLORS.muted, overflow: "hidden"}}>
              <div style={{height: "100%", width: `${progress}%`, background: COLORS.primary, borderRadius: 999}} />
            </div>
            <div style={{display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 12, marginTop: 24}}>
              {["state", "motion", "render"].map((label, i) => (
                <div key={label} style={{border: `1px solid ${COLORS.border}`, borderRadius: 8, padding: 14, background: i === active % 3 ? COLORS.primary : COLORS.card, color: i === active % 3 ? COLORS.primaryForeground : COLORS.foreground}}>
                  <p style={{fontFamily: fonts.mono, fontSize: 14, opacity: 0.72}}>0{i + 1}</p>
                  <p style={{marginTop: 12, fontSize: 20, fontWeight: 650}}>{label}</p>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </Card>
    </Stage>
  );
};

const ChatGPTScene = () => {
  const frame = sceneFrame(SCENES.assemble.from);
  const active = Math.floor(frame / 15) % chatgptComponents.length;
  const scale = interpolate(pop(frame, 0), [0, 1], [0.98, 1]);
  return (
    <Stage>
      <div style={{display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, alignItems: "center", transform: `scale(${scale})`}}>
        <Card style={{padding: 22}}>
          <Badge tone="violet">ChatGPT components</Badge>
          <h2 style={{fontSize: 46, lineHeight: 1.06, margin: "24px 0 12px"}}>The best AI UI already has the pattern language.</h2>
          <p style={{fontSize: 22, color: COLORS.mutedForeground, lineHeight: 1.4}}>Threads, files, previews, actions, status, code, tools. The skill turns those surfaces into scenes.</p>
        </Card>
        <div style={{display: "grid", gap: 10}}>
          {chatgptComponents.slice(0, 8).map((item, i) => (
            <div key={item} style={{height: 52, borderRadius: 8, border: `1px solid ${i === active % 8 ? COLORS.primary : COLORS.border}`, background: i === active % 8 ? COLORS.primary : COLORS.card, color: i === active % 8 ? COLORS.primaryForeground : COLORS.foreground, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 14px", fontSize: 18, fontWeight: 600}}>
              <span>{item}</span>
              <span style={{fontFamily: fonts.mono, opacity: 0.65}}>0.5s</span>
            </div>
          ))}
        </div>
      </div>
    </Stage>
  );
};

const AssemblyScene = () => {
  const frame = sceneFrame(SCENES.proof.from);
  const active = Math.floor(frame / 15);
  return (
    <Stage>
      <div style={{display: "grid", gridTemplateColumns: "440px 1fr", gap: 18, alignItems: "stretch"}}>
        <Card style={{padding: 22}}>
          <p style={{fontFamily: fonts.mono, color: COLORS.mutedForeground, fontSize: 15}}>quality loop</p>
          <strong style={{display: "block", marginTop: 14, fontSize: 64, lineHeight: 1}}>fast</strong>
          <p style={{marginTop: 16, color: COLORS.mutedForeground, fontSize: 20}}>Every half-second swaps a real component state, not a generic slide.</p>
        </Card>
        <Card style={{padding: 22}}>
          <div style={{display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16}}>
            <h2 style={{fontSize: 34}}>Render checklist</h2>
            <Badge tone="green">passing</Badge>
          </div>
          {["Readable in motion", "shadcn tokens mapped", "ChatGPT surfaces included", "15-frame beats locked"].map((row, i) => (
            <div key={row} style={{display: "flex", justifyContent: "space-between", padding: "16px 0", borderTop: `1px solid ${COLORS.border}`, fontSize: 20, opacity: active >= i ? 1 : 0.45}}>
              <span>{row}</span>
              <strong style={{color: COLORS.success}}>{active >= i ? "done" : "queued"}</strong>
            </div>
          ))}
        </Card>
      </div>
    </Stage>
  );
};

const CtaScene = () => {
  const frame = sceneFrame(SCENES.cta.from);
  const active = Math.floor(frame / 15);
  const scale = interpolate(pop(frame, 0), [0, 1], [0.96, 1]);
  return (
    <Stage>
      <div style={{textAlign: "center", transform: `scale(${scale})`}}>
        <Badge tone="blue">shadcnvids.ideatr.dev</Badge>
        <h2 style={{margin: "24px auto 0", maxWidth: 920, fontSize: 62, lineHeight: 1.04, letterSpacing: -1}}>Install the skill. Ship component-native videos.</h2>
        <div style={{marginTop: 28, display: "flex", gap: 12, justifyContent: "center"}}>
          <Button>npx skills add</Button>
          <Button variant="secondary">Watch gallery</Button>
        </div>
      </div>
      <Card style={{position: "absolute", right: 90, bottom: 76, width: 360, padding: 18, opacity: pop(frame, 28), transform: `translateY(${interpolate(pop(frame, 28), [0, 1], [64, 0])}px)`}}>
        <p style={{fontSize: 20, fontWeight: 650}}>Preview ready</p>
        <p style={{marginTop: 8, fontSize: 16, color: COLORS.mutedForeground}}>{shadcnComponents[(active + 4) % shadcnComponents.length]} scene rendered.</p>
      </Card>
    </Stage>
  );
};

const ComponentList: React.FC<{items: string[]; active: number}> = ({items, active}) => (
  <div style={{display: "grid", gap: 10}}>
    {items.map((name, i) => (
      <div key={name} style={{height: 48, borderRadius: 8, border: `1px solid ${i === active ? COLORS.primary : COLORS.border}`, background: i === active ? COLORS.primary : COLORS.muted, color: i === active ? COLORS.primaryForeground : COLORS.foreground, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 14px", fontSize: 18, fontWeight: 600}}>
        <span>{name}</span>
        <span style={{fontFamily: fonts.mono, opacity: 0.62}}>{String(i + 1).padStart(2, "0")}</span>
      </div>
    ))}
  </div>
);
