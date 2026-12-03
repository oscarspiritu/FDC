import React from "react";
import { Composition } from "remotion";
import { SapVideo, total } from "./sap";
import { LESSONS } from "./lessons/index";

// Sustituye al Root del kit para este curso (render_leccion.sh copia cursos/<curso>/src encima de kit/src).
export const RemotionRoot: React.FC = () => (
  <>
    {LESSONS.map((l) => (
      <Composition key={l.id} id={l.id} component={() => <SapVideo l={l} />} durationInFrames={Math.round(total(l) * 30)} fps={30} width={1920} height={1080} />
    ))}
  </>
);
