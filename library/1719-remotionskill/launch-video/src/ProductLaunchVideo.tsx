import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {fonts} from "./fonts";

const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

export type ProductLaunchProps = {
  product: string;
  category: string;
  promise: string;
  accent: string;
  components: string[];
  actions: string[];
};

export const productVideos: ProductLaunchProps[] = [
  {
    product: "Linear",
    category: "Issue tracking",
    promise: "Plan, triage, and ship product work at speed.",
    accent: "#5E6AD2",
    components: ["Inbox", "Triage", "Roadmap", "Cycle", "Issue", "Release"],
    actions: ["Create issue", "Assign owner", "Move to cycle", "Ship release"],
  },
  {
    product: "Stripe",
    category: "Payments infrastructure",
    promise: "Turn checkout, billing, fraud, and revenue into one operating surface.",
    accent: "#635BFF",
    components: ["Checkout", "Invoice", "Customer", "Radar", "Billing", "Report"],
    actions: ["Create session", "Verify payment", "Reconcile invoice", "Read revenue"],
  },
  {
    product: "Notion",
    category: "Connected workspace",
    promise: "Docs, projects, knowledge, and AI in one editable system.",
    accent: "#111111",
    components: ["Page", "Database", "Task", "Calendar", "Wiki", "AI answer"],
    actions: ["Capture note", "Link project", "Summarize page", "Publish update"],
  },
  {
    product: "Supabase",
    category: "Postgres platform",
    promise: "Build with auth, storage, realtime, edge functions, and Postgres.",
    accent: "#3ECF8E",
    components: ["Table", "Auth", "Storage", "Realtime", "Edge", "Logs"],
    actions: ["Create table", "Add policy", "Stream update", "Deploy function"],
  },
  {
    product: "Vercel",
    category: "Frontend cloud",
    promise: "Preview, deploy, observe, and scale modern web apps.",
    accent: "#000000",
    components: ["Preview", "Deploy", "Domain", "Function", "Analytics", "Logs"],
    actions: ["Push commit", "Open preview", "Promote deploy", "Inspect traffic"],
  },
  {
    product: "Figma",
    category: "Design platform",
    promise: "Design, prototype, comment, and hand off product interfaces.",
    accent: "#A259FF",
    components: ["Frame", "Component", "Variant", "Prototype", "Comment", "Dev mode"],
    actions: ["Edit component", "Swap variant", "Share prototype", "Inspect code"],
  },
];

const defaultProps = productVideos[0];

const pop = (frame: number, delay = 0) => {
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping: 20, stiffness: 160, mass: 0.65}});
};

export const ProductLaunchVideo: React.FC<Partial<ProductLaunchProps>> = (props) => {
  const data = {...defaultProps, ...props};
  const frame = useCurrentFrame();
  const active = Math.floor(frame / 15);
  const progress = interpolate(frame, [0, 348], [0, 100], clamp);
  const section = Math.floor(frame / 90);

  return (
    <AbsoluteFill style={{background: "#fafafa", color: "#09090b", fontFamily: fonts.sans}}>
      <Audio src={staticFile("music.mp3")} volume={0.44} />
      <Grid accent={data.accent} />
      <AbsoluteFill style={{padding: 66, justifyContent: "center"}}>
        <div style={{display: "grid", gridTemplateColumns: "420px 1fr", gap: 18, alignItems: "stretch"}}>
          <Card>
            <Badge accent={data.accent}>{data.category}</Badge>
            <h1 style={{margin: "22px 0 0", fontSize: 58, lineHeight: 1, letterSpacing: -1}}>
              {data.product}
            </h1>
            <p style={{marginTop: 16, color: "#71717a", fontSize: 22, lineHeight: 1.36}}>{data.promise}</p>
            <div style={{height: 10, marginTop: 28, borderRadius: 999, background: "#f4f4f5", overflow: "hidden"}}>
              <div style={{height: "100%", width: `${progress}%`, borderRadius: 999, background: data.accent}} />
            </div>
          </Card>

          <Card style={{padding: 16}}>
            <div style={{height: 62, borderRadius: 8, border: "1px solid #e4e4e7", background: "#f4f4f5", display: "flex", alignItems: "center", gap: 14, padding: "0 16px"}}>
              <span style={{fontFamily: fonts.mono, color: "#71717a"}}>⌘</span>
              <span style={{fontSize: 20, flex: 1}}>Generate {data.product} launch film</span>
              <Pill accent={data.accent}>Run</Pill>
            </div>
            <div style={{display: "grid", gridTemplateColumns: "360px 1fr", gap: 12, marginTop: 12}}>
              <ComponentRail items={data.components} active={active % data.components.length} accent={data.accent} />
              {section % 2 === 0 ? <ActionPanel data={data} active={active} /> : <ProofPanel data={data} active={active} />}
            </div>
          </Card>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Grid: React.FC<{accent: string}> = ({accent}) => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [0, 360], [0, -64]);
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", inset: 0, backgroundImage: "linear-gradient(rgba(24,24,27,.055) 1px, transparent 1px), linear-gradient(90deg, rgba(24,24,27,.055) 1px, transparent 1px)", backgroundSize: "46px 46px", transform: `translate(${x}px, ${x * 0.4}px)`}} />
      <div style={{position: "absolute", inset: 0, background: `radial-gradient(circle at 72% 8%, ${accent}22, transparent 34%), linear-gradient(180deg, rgba(250,250,250,.94), rgba(250,250,250,.985))`}} />
    </AbsoluteFill>
  );
};

const Card: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <div style={{border: "1px solid #e4e4e7", borderRadius: 10, background: "#fff", padding: 22, boxShadow: "0 14px 42px rgba(24,24,27,.08)", ...style}}>{children}</div>
);

const Badge: React.FC<{children: React.ReactNode; accent: string}> = ({children, accent}) => (
  <span style={{display: "inline-flex", height: 30, alignItems: "center", padding: "0 12px", borderRadius: 999, background: `${accent}14`, border: `1px solid ${accent}33`, color: accent, fontSize: 16, fontWeight: 650}}>{children}</span>
);

const Pill: React.FC<{children: React.ReactNode; accent: string}> = ({children, accent}) => (
  <span style={{display: "inline-flex", height: 38, alignItems: "center", padding: "0 14px", borderRadius: 8, background: accent, color: "#fff", fontSize: 16, fontWeight: 650}}>{children}</span>
);

const ComponentRail: React.FC<{items: string[]; active: number; accent: string}> = ({items, active, accent}) => (
  <div style={{display: "grid", gap: 10}}>
    {items.map((item, i) => (
      <div key={item} style={{height: 52, borderRadius: 8, border: `1px solid ${i === active ? accent : "#e4e4e7"}`, background: i === active ? accent : "#f4f4f5", color: i === active ? "#fff" : "#09090b", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 14px", fontSize: 18, fontWeight: 650, transform: `scale(${i === active ? 1.015 : 1})`}}>
        <span>{item}</span>
        <span style={{fontFamily: fonts.mono, opacity: 0.65}}>{String(i + 1).padStart(2, "0")}</span>
      </div>
    ))}
  </div>
);

const ActionPanel: React.FC<{data: ProductLaunchProps; active: number}> = ({data, active}) => {
  const p = pop(active * 15, 0);
  return (
    <Card style={{boxShadow: "none"}}>
      <p style={{fontFamily: fonts.mono, color: "#71717a", fontSize: 15}}>workflow state</p>
      <h2 style={{marginTop: 8, fontSize: 40, lineHeight: 1}}>Product motion, not slides.</h2>
      <div style={{display: "grid", gridTemplateColumns: "repeat(2,1fr)", gap: 10, marginTop: 24}}>
        {data.actions.map((action, i) => (
          <div key={action} style={{border: "1px solid #e4e4e7", borderRadius: 8, padding: 14, background: i === active % data.actions.length ? data.accent : "#fff", color: i === active % data.actions.length ? "#fff" : "#09090b", transform: `translateY(${i === active % data.actions.length ? -4 * p : 0}px)`}}>
            <p style={{fontFamily: fonts.mono, fontSize: 13, opacity: 0.7}}>0{i + 1}</p>
            <p style={{marginTop: 14, fontSize: 19, fontWeight: 650}}>{action}</p>
          </div>
        ))}
      </div>
    </Card>
  );
};

const ProofPanel: React.FC<{data: ProductLaunchProps; active: number}> = ({data, active}) => (
  <Card style={{boxShadow: "none"}}>
    <div style={{display: "flex", alignItems: "center", justifyContent: "space-between"}}>
      <div>
        <p style={{fontFamily: fonts.mono, color: "#71717a", fontSize: 15}}>render checklist</p>
        <h2 style={{marginTop: 8, fontSize: 38}}>Music + animation</h2>
      </div>
      <Badge accent={data.accent}>passing</Badge>
    </div>
    {["audio stream present", "animated subject visible", "15-frame state changes", `${data.product} UI language`].map((row, i) => (
      <div key={row} style={{display: "flex", justifyContent: "space-between", padding: "17px 0", borderTop: "1px solid #e4e4e7", marginTop: i === 0 ? 22 : 0, fontSize: 19, opacity: active >= i ? 1 : 0.45}}>
        <span>{row}</span>
        <strong style={{color: data.accent}}>{active >= i ? "done" : "queued"}</strong>
      </div>
    ))}
  </Card>
);
