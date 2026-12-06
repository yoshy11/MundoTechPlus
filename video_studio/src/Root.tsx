import React from "react";
import { Composition, staticFile } from "remotion";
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
        defaultProps={{ ...defaultProps, audioSrc: staticFile("voz_prueba.wav") }}
      />
    </>
  );
};
