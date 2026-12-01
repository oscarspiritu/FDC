/**
 * Composición SAP México: grabación de pantalla sin audio + narración por tramos.
 * Entrada y cierre estándar SAR, subtítulos quemados, marca de agua antipiratería.
 * Estado: SIN PROBAR (se prueba con el piloto M03-L06).
 */
import React from "react";
import { AbsoluteFill, Freeze, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { C, sans, s } from "./theme";
import { Captions, Cap, Cierre, LogoReveal, Soundtrack, VO } from "./course";
import { Headline, InkBackdrop, MaskLine, Reveal, Rule } from "./ui";

export type Piece = { at: number; dur: number; src: number; rate: number };
export type Hl = { at: number; dur: number; rect: [number, number, number, number]; zoom: boolean };
export type SapSeg = { start: number; dur: number; texto: string; file: string; slot: number; pieces: Piece[]; hl: Hl[] };
export type SapLesson = {
  id: string; curso: string; modulo: string; titulo: string;
  videoSeg: number; // duración de la grabación en segundos
  segs: SapSeg[];
  caps: Cap[]; // relativos al inicio de la grabación
};

export const ENTRADA = 3.6;
export const CIERRE = 4.5;
export const total = (l: SapLesson) => ENTRADA + l.videoSeg + CIERRE;

// Duración estimada (150 ppm) mientras no haya audio real medido.
const durDe = (g: SapSeg) => g.dur;

// Subtítulos provisionales: trozos de ~9 palabras repartidos en la duración del tramo.
// Se reemplazan por los tiempos de Whisper cuando haya voz real.
export const capsDe = (l: SapLesson): Cap[] => l.caps.map((c) => ({ ...c, s: c.s + ENTRADA, e: c.e + ENTRADA }));

const Entrada: React.FC<{ l: SapLesson }> = ({ l }) => (
  <AbsoluteFill>
    <InkBackdrop glowX={50} glowY={40} />
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
      <LogoReveal width={250} at={0.1} />
      <Rule at={1.1} width={120} color={C.cyan} style={{ height: 2, margin: "40px 0 34px" }} />
      <Reveal at={1.25} y={10}>
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 22, letterSpacing: "0.34em", color: C.cyan, textAlign: "center" }}>
          {l.curso.toUpperCase()} · {l.modulo.toUpperCase()}
        </div>
      </Reveal>
      <div style={{ height: 26 }} />
      <MaskLine at={1.5}><Headline size={72} style={{ textAlign: "center" }}>{l.titulo}</Headline></MaskLine>
    </AbsoluteFill>
  </AbsoluteFill>
);

// Antipiratería: logo en esquina (0.5) + patrón tenue repartido (0.06).
const Marca: React.FC = () => (
  <>
    <AbsoluteFill style={{ opacity: 0.06, backgroundImage: `url(${staticFile("logo/sar_light.png")})`, backgroundSize: "320px", backgroundRepeat: "space", transform: "rotate(-18deg) scale(1.4)", pointerEvents: "none" }} />
    <Img src={staticFile("logo/sar_light.png")} style={{ position: "absolute", right: 40, top: 28, width: 120, opacity: 0.5 }} />
  </>
);

const W = 1920, H = 1080, FR = 0.4;
const vid = (l: SapLesson, from: number, rate: number) => (
  <OffthreadVideo src={staticFile(`${l.id}/grabacion.mp4`)} startFrom={Math.max(0, Math.round(from * 30))} playbackRate={rate} muted style={{ width: W, height: H }} />
);

// Tramo: video por trozos sincronizados con la frase + recuadro amarillo y zoom en el elemento citado.
const Seg: React.FC<{ l: SapLesson; g: SapSeg }> = ({ l, g }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  let sc = 1, tx = 0, ty = 0;
  let box: { r: [number, number, number, number]; o: number } | null = null;
  for (const h of g.hl) {
    const inn = interpolate(t, [h.at, h.at + FR], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const out = interpolate(t, [h.at + h.dur - FR, h.at + h.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const p = Math.min(inn, out);
    if (p <= 0) continue;
    box = { r: h.rect, o: p };
    if (h.zoom) {
      const k = h.rect[2] < 350 ? 1.7 : h.rect[2] < 700 ? 1.35 : 1;
      if (k > 1) {
        const cx = h.rect[0] + h.rect[2] / 2, cy = h.rect[1] + h.rect[3] / 2;
        const ktx = Math.min(0, Math.max(W * (1 - k), W / 2 - cx * k));
        const kty = Math.min(0, Math.max(H * (1 - k), H / 2 - cy * k));
        sc = 1 + (k - 1) * p; tx = ktx * p; ty = kty * p;
      }
    }
  }
  const pulse = 0.75 + 0.25 * Math.sin(t * 7);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${sc})` }}>
        {g.pieces.map((pc, i) => (
          <Sequence key={i} from={s(pc.at)} durationInFrames={Math.max(1, s(pc.dur))}>
            {pc.rate < 0.05 ? <Freeze frame={0}>{vid(l, pc.src, 1)}</Freeze> : vid(l, pc.src, pc.rate)}
          </Sequence>
        ))}
        {box ? (
          <div style={{ position: "absolute", left: box.r[0] - 8, top: box.r[1] - 6, width: box.r[2] + 16, height: box.r[3] + 12, border: "5px solid #FFD400", borderRadius: 8, background: "rgba(255,212,0,0.14)", boxShadow: "0 0 24px rgba(255,212,0,0.7)", opacity: box.o * pulse }} />
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

export const SapVideo: React.FC<{ l: SapLesson }> = ({ l }) => {
  const vo: VO[] = l.segs.map((g) => ({ file: g.file, start: ENTRADA + g.start, dur: durDe(g) }));
  const T = total(l);
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Sequence from={0} durationInFrames={s(ENTRADA)}><Entrada l={l} /></Sequence>
      <Sequence from={s(ENTRADA)} durationInFrames={s(l.videoSeg)}>
        {l.segs.map((g) => (
          <Sequence key={g.file} from={s(g.start)} durationInFrames={s(g.slot)}><Seg l={l} g={g} /></Sequence>
        ))}
        <Marca />
      </Sequence>
      <Sequence from={s(ENTRADA + l.videoSeg)} durationInFrames={s(CIERRE)}><Cierre /></Sequence>
      <Captions caps={capsDe(l)} />
      <Soundtrack vo={vo} total={T} />
    </AbsoluteFill>
  );
};
