/**
 * Composición SAP México: grabación de pantalla sin audio + narración por tramos.
 * Entrada y cierre estándar SAR, subtítulos quemados, marca de agua antipiratería.
 * Estado: SIN PROBAR (se prueba con el piloto M03-L06).
 */
import React from "react";
import { AbsoluteFill, Freeze, Img, OffthreadVideo, Sequence, staticFile } from "remotion";
import { C, sans, s } from "./theme";
import { Captions, Cap, Cierre, LogoReveal, Soundtrack, VO } from "./course";
import { Headline, InkBackdrop, MaskLine, Reveal, Rule } from "./ui";

export type SapSeg = { start: number; dur: number; texto: string; file: string; ancla: number; play: number; slot: number };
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

export const SapVideo: React.FC<{ l: SapLesson }> = ({ l }) => {
  const vo: VO[] = l.segs.map((g) => ({ file: g.file, start: ENTRADA + g.start, dur: durDe(g) }));
  const T = total(l);
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Sequence from={0} durationInFrames={s(ENTRADA)}><Entrada l={l} /></Sequence>
      <Sequence from={s(ENTRADA)} durationInFrames={s(l.videoSeg)}>
        {l.segs.map((g) => (
          <Sequence key={g.file} from={s(g.start)} durationInFrames={s(g.slot)}>
            <Sequence from={0} durationInFrames={s(g.play)}>
              <OffthreadVideo src={staticFile(`${l.id}/grabacion.mp4`)} startFrom={s(g.ancla)} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
            </Sequence>
            {g.slot > g.play ? (
              <Sequence from={s(g.play)} durationInFrames={s(g.slot - g.play)}>
                <Freeze frame={0}>
                  <OffthreadVideo src={staticFile(`${l.id}/grabacion.mp4`)} startFrom={Math.max(0, s(g.ancla + g.play) - 1)} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
                </Freeze>
              </Sequence>
            ) : null}
          </Sequence>
        ))}
        <Marca />
      </Sequence>
      <Sequence from={s(ENTRADA + l.videoSeg)} durationInFrames={s(CIERRE)}><Cierre /></Sequence>
      <Captions caps={capsDe(l)} />
      <Soundtrack vo={vo} total={T} />
    </AbsoluteFill>
  );
};
