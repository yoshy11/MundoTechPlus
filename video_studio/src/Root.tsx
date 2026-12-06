import React from "react";
import { Composition } from "remotion";
import {
  MundoTechVideo,
  defaultProps,
} from "./MundoTechVideo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MundoTechPlus"
        component={MundoTechVideo}
        durationInFrames={1350}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          ...defaultProps,
          audioSrc: "voz_prueba.wav",
        }}
      />

      <Composition
        id="MundoTechNews"
        component={MundoTechVideo}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          ...defaultProps,
          audioSrc: "voz_noticia.wav",
        }}
      />
    </>
  );
};
