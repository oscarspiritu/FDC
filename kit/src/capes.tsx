/**
 * Marca CAPES para lecciones de grabación de pantalla (curso «Excel para ingenieros»).
 * Identidad aprobada por Os el 2026-10-19 (brands/capes/brand.json): turquesa #0AA6C0, naranja #F67A15,
 * Poppins, entrada ≈4 s, cierre ≈5 s, ficha Windows | Mac por atajo, marca de agua anti-piratería.
 *
 * Se usa con meta.brand === "capes" (ver Root.tsx). Las escenas son de tipo "screen":
 *   { type:"screen", clip:"M01-L05/t01.mp4", rate?:number, rotulo?:{text,tone,at?}, ficha?:{win,mac,accion,at?} }
 * Los cues `at` los resuelve resolveLesson de kit.tsx (frase de la voz o segundos).
 * Tiempos y audio: mismo Timeline que el resto del kit.
 */
import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";
import * as Icons from "lucide-react";
import { s } from "./theme";
import { Reveal, usePop, useIn, WipeIn } from "./ui";
import { Cap, LessonMeta, Scene, Soundtrack } from "./course";
import { Timeline } from "./kit";

const poppins = loadPoppins("normal", { weights: ["400", "500", "600", "700"], subsets: ["latin"] }).fontFamily;
const mont = loadMont("normal", { weights: ["900"], subsets: ["latin"] }).fontFamily;

export const K = {
  teal: "#0AA6C0", tealLight: "#25C3DA", tealDark: "#06787B", orange: "#F67A15", orangeLight: "#FB8C2C",
  paper: "#F7FAFC", ink: "#15171C", grid: "#E1E5EA", white: "#FFFFFF", ok: "#217346", bad: "#D93B4B",
};

export type CapesMeta = LessonMeta & { curso?: string; modulo: string; clave?: string; modNum?: number; tema?: string };

/** Logo de texto: CA turquesa + PES naranja (sobre oscuro: CA blanco). */
const Wordmark: React.FC<{ size: number; onDark?: boolean }> = ({ size, onDark }) => (
  <span style={{ fontFamily: mont, fontWeight: 900, fontSize: size, letterSpacing: "0.01em", lineHeight: 1 }}>
    <span style={{ color: onDark ? K.white : K.teal }}>CA</span>
    <span style={{ color: onDark ? K.orangeLight : K.orange }}>PES</span>
  </span>
);

const Blocks: React.FC<{ p: number }> = ({ p }) => (
  <>
    <div style={{ position: "absolute", left: -40, top: -40, width: 560, height: 190, background: K.teal, borderRadius: 24, transform: `translateX(${(1 - p) * -700}px) rotate(-3deg)` }} />
    <div style={{ position: "absolute", right: -40, top: -40, width: 420, height: 150, background: K.orange, borderRadius: 24, transform: `translateX(${(1 - p) * 600}px) rotate(3deg)` }} />
    <div style={{ position: "absolute", right: 0, top: 120, width: 26, height: 700, background: K.orange, transform: `translateY(${(1 - p) * 900}px)` }} />
  </>
);

/** Texto con «píldora turquesa» en la palabra clave. */
const Pill: React.FC<{ children: React.ReactNode; size: number }> = ({ children, size }) => (
  <span style={{ background: K.teal, color: K.white, borderRadius: size * 0.22, padding: `0 ${size * 0.22}px`, fontWeight: 700 }}>{children}</span>
);

export const CapesEntrada: React.FC<{ meta: CapesMeta }> = ({ meta }) => {
  const p = useIn(0, 0.8);
  return (
    <AbsoluteFill style={{ background: K.paper, fontFamily: poppins }}>
      <Blocks p={p} />
      <AbsoluteFill style={{ left: 120, top: 320, width: 640, justifyContent: "flex-start" }}>
        <Reveal at={0.4} y={30}><Wordmark size={150} /></Reveal>
        <Reveal at={1.1} y={10}>
          <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 24, color: K.tealDark, fontWeight: 600, fontSize: 25, letterSpacing: "0.22em" }}>
            <Icons.GraduationCap size={34} color={K.orange} /> CAPACITACIÓN ESTUDIANTIL
          </div>
        </Reveal>
      </AbsoluteFill>
      <AbsoluteFill style={{ left: 840, top: 330, width: 1000, justifyContent: "flex-start" }}>
        <Reveal at={1.3} y={20}>
          <div style={{ display: "flex", alignItems: "center", gap: 14, fontWeight: 600, fontSize: 26, letterSpacing: "0.16em", color: K.tealDark, textTransform: "uppercase" }}>
            <Icons.Sheet size={34} color={K.ok} /> {meta.curso || "Excel para ingenieros"} · {meta.modulo}
          </div>
        </Reveal>
        <Reveal at={1.7} y={26} style={{ marginTop: 26 }}>
          <div style={{ fontWeight: 700, fontSize: 70, lineHeight: 1.15, color: K.ink }}>
            {meta.titulo} {meta.clave ? <Pill size={70}>{meta.clave}</Pill> : null}
          </div>
        </Reveal>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CapesCierre: React.FC<{ meta: CapesMeta }> = ({ meta }) => {
  const p = useIn(0, 0.8);
  return (
    <AbsoluteFill style={{ background: K.paper, fontFamily: poppins }}>
      <Blocks p={p} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", paddingTop: 80 }}>
        <Reveal at={0.4}><Wordmark size={170} /></Reveal>
        <Reveal at={1.2} style={{ marginTop: 40, fontSize: 44, fontWeight: 700, color: K.ink, textAlign: "center" }}>
          Continúa con la siguiente lección
        </Reveal>
        <Reveal at={2.0} style={{ marginTop: 26, display: "flex", alignItems: "center", gap: 14, fontSize: 30, fontWeight: 500, color: K.tealDark }}>
          <Icons.CircleCheck size={40} color={K.ok} /> Descarga el archivo de práctica de esta lección ({meta.id})
        </Reveal>
        <Reveal at={2.8} style={{ marginTop: 36, background: K.ink, color: K.white, borderRadius: 18, padding: "16px 44px", fontSize: 32, fontWeight: 600 }}>
          capestudiantil.com.mx
        </Reveal>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Ficha de atajo: Windows (turquesa) arriba, Mac (tinta) abajo, franja naranja con la acción. */
const Ficha: React.FC<{ f: { win: string; mac: string; accion: string; at?: number } }> = ({ f }) => {
  const p = usePop(f.at ?? 0.5);
  const row = (bg: string, label: string, text: string) => (
    <div style={{ background: bg, color: K.white, padding: "22px 26px" }}>
      <div style={{ fontSize: 19, fontWeight: 600, letterSpacing: "0.3em", opacity: 0.85 }}>{label}</div>
      <div style={{ fontSize: 34, fontWeight: 700, marginTop: 8, lineHeight: 1.2 }}>{text}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", right: 56, top: 230, width: 380, borderRadius: 22, overflow: "hidden", boxShadow: "0 18px 50px rgba(6,120,123,0.25)", opacity: Math.min(1, p * 1.5), transform: `translateX(${(1 - Math.min(1, p)) * 120}px)`, fontFamily: poppins }}>
      {row(K.teal, "WINDOWS", f.win)}
      {row(K.ink, "MAC", f.mac)}
      <div style={{ background: K.orange, color: K.white, padding: "16px 26px", fontSize: 24, fontWeight: 600 }}>{f.accion}</div>
    </div>
  );
};

const Rotulo: React.FC<{ r: { text: string; tone: "no" | "si"; at?: number } }> = ({ r }) => {
  const p = usePop(r.at ?? 0.5);
  const bg = r.tone === "no" ? K.bad : K.ok;
  const I = r.tone === "no" ? Icons.X : Icons.Check;
  return (
    <div style={{ position: "absolute", right: 56, top: 90, display: "flex", alignItems: "center", gap: 12, background: bg, color: K.white, borderRadius: 999, padding: "10px 28px 10px 18px", fontFamily: poppins, fontWeight: 700, fontSize: 34, opacity: Math.min(1, p * 1.5), transform: `scale(${0.8 + 0.2 * Math.min(1, p)})` }}>
      <I size={36} /> {r.text}
    </div>
  );
};

const WIN_W = 1380;
const WIN_H = Math.round((WIN_W * 1040) / 1920);

export const ScreenScene: React.FC<{ sc: any; meta: CapesMeta }> = ({ sc, meta }) => {
  const rate = sc.rate ?? 1;
  const tag = `CAPES | ${meta.id.replace("-", " · ")}${meta.tema ? " · " + meta.tema : ""}`;
  return (
    <AbsoluteFill style={{ background: K.paper }}>
      <AbsoluteFill style={{ backgroundImage: `linear-gradient(${K.grid} 1px, transparent 1px), linear-gradient(90deg, ${K.grid} 1px, transparent 1px)`, backgroundSize: "90px 90px", opacity: 0.45 }} />
      <div style={{ position: "absolute", left: 0, top: 0, background: K.teal, color: K.white, fontFamily: poppins, fontWeight: 600, fontSize: 24, letterSpacing: "0.12em", padding: "16px 36px 16px 56px", borderRadius: "0 0 24px 0" }}>{tag}</div>
      <div style={{ position: "absolute", left: 56, top: 130, width: WIN_W, height: WIN_H, borderRadius: 18, overflow: "hidden", boxShadow: "0 30px 80px rgba(21,23,28,0.28)", background: K.white }}>
        <OffthreadVideo src={staticFile(`clips/${sc.clip}`)} muted playbackRate={rate} style={{ width: WIN_W, height: WIN_H, objectFit: "cover" }} />
      </div>
      {sc.rotulo ? <Rotulo r={sc.rotulo} /> : null}
      {sc.ficha ? <Ficha f={sc.ficha} /> : null}
    </AbsoluteFill>
  );
};

export const CapesCaptions: React.FC<{ caps: Cap[] }> = ({ caps }) => {
  const t = useCurrentFrame() / 30;
  const c = caps.find((x) => t >= x.s && t < x.e);
  if (!c) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 46, pointerEvents: "none" }}>
      <div style={{ fontFamily: poppins, fontWeight: 600, fontSize: 38, lineHeight: 1.25, color: K.white, textAlign: "center", padding: "12px 30px 14px", borderRadius: 16, background: "rgba(21,23,28,0.86)", maxWidth: 1600 }}>{c.text}</div>
    </AbsoluteFill>
  );
};

/** Marca de agua anti-piratería: logo en la esquina (0.5) + patrón tenue repartido (0.06). */
const Watermark: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ opacity: 0.06, overflow: "hidden" }}>
      {Array.from({ length: 5 }).map((_, r) =>
        Array.from({ length: 4 }).map((__, c) => (
          <div key={`${r}${c}`} style={{ position: "absolute", left: c * 520 + (r % 2) * 240 - 80, top: r * 230 + 40, transform: "rotate(-18deg)" }}>
            <Wordmark size={64} />
          </div>
        )),
      )}
    </AbsoluteFill>
    <div style={{ position: "absolute", right: 40, bottom: 40, opacity: 0.5 }}><Wordmark size={34} /></div>
  </AbsoluteFill>
);

export const CapesLessonVideo: React.FC<{ spec: { meta: CapesMeta; scenes: any[] }; tl: Timeline; caps: Cap[] }> = ({ spec, tl, caps }) => {
  const froms: ("left" | "right" | "bottom")[] = ["right", "bottom", "right", "left"];
  return (
    <AbsoluteFill style={{ background: K.paper }}>
      <Scene at={tl.intro} wipe={false}><CapesEntrada meta={spec.meta} /></Scene>
      {spec.scenes.map((sc, i) => (
        <Sequence key={i} from={s(tl.scenes[i][0])} durationInFrames={s(tl.scenes[i][1] - tl.scenes[i][0])}>
          <WipeIn dur={0.5} from={froms[i % froms.length]}><ScreenScene sc={sc} meta={spec.meta} /></WipeIn>
        </Sequence>
      ))}
      <Scene at={tl.outro} wipe={false}><CapesCierre meta={spec.meta} /></Scene>
      <Watermark />
      <CapesCaptions caps={caps} />
      <Soundtrack vo={tl.vo} total={tl.total} />
    </AbsoluteFill>
  );
};
