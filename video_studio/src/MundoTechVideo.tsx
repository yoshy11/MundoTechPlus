import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  spring,
  staticFile,
} from "remotion";

export type VideoProps = {
  brand: string;
  category: string;
  title: string;
  summary: string;
  points: string[];
  audioSrc: string;
};

export const defaultProps: VideoProps = {
  brand: "MUNDO TECH PLUS",
  category: "NOTICIAS TECNOLÓGICAS",
  title: "EL FUTURO DE LA TECNOLOGÍA YA ESTÁ AQUÍ",
  summary:
    "Descubre las novedades que están transformando el mundo digital y conoce por qué son importantes.",
  points: [
    "Innovación y nuevas tecnologías",
    "Inteligencia artificial",
    "El futuro de los dispositivos",
  ],
  audioSrc: "",
};

export const MundoTechVideo: React.FC<VideoProps> = ({
  brand,
  category,
  title,
  summary,
  points,
  audioSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const intro = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 90 },
  });

  const titleOpacity = interpolate(frame, [8, 30], [0, 1], {
    extrapolateRight: "clamp",
  });

  const summaryOpacity = interpolate(frame, [35, 55], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 50% 35%, #172554 0%, #090d1b 48%, #030611 100%)",
        color: "white",
        fontFamily: "Arial, sans-serif",
        padding: 76,
        overflow: "hidden",
      }}
    >
      {audioSrc ? <Audio src={staticFile(audioSrc)} /> : null}

      <AbsoluteFill
        style={{
          background:
            "linear-gradient(135deg, transparent 40%, rgba(37,99,235,0.10), transparent 75%)",
          opacity: 0.8,
        }}
      />

      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: 12,
          height: "100%",
          background: "linear-gradient(#38bdf8, #7c3aed)",
        }}
      />

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: "2px solid #334155",
          paddingBottom: 28,
          opacity: intro,
        }}
      >
        <div style={{ fontSize: 30, fontWeight: 900, letterSpacing: 2 }}>
          <span style={{ color: "#38bdf8" }}>◆</span> {brand}
        </div>
        <div
          style={{
            background: "#1d4ed8",
            padding: "12px 20px",
            borderRadius: 30,
            fontSize: 18,
            fontWeight: 800,
          }}
        >
          NEWS
        </div>
      </div>

      <div
        style={{
          marginTop: 100,
          transform: `translateY(${(1 - intro) * 100}px)`,
        }}
      >
        <div
          style={{
            color: "#38bdf8",
            fontSize: 25,
            fontWeight: 900,
            letterSpacing: 5,
            marginBottom: 35,
          }}
        >
          {category}
        </div>

        <div
          style={{
            fontSize: 78,
            lineHeight: 1.12,
            fontWeight: 900,
            letterSpacing: -2,
            opacity: titleOpacity,
            textShadow: "0 5px 35px rgba(56,189,248,0.25)",
          }}
        >
          {title}
        </div>

        <div
          style={{
            width: 160,
            height: 9,
            marginTop: 45,
            borderRadius: 20,
            background: "linear-gradient(90deg,#38bdf8,#8b5cf6)",
          }}
        />
      </div>

      <div
        style={{
          marginTop: 85,
          fontSize: 35,
          lineHeight: 1.5,
          color: "#dbeafe",
          opacity: summaryOpacity,
        }}
      >
        {summary}
      </div>

      <div style={{ marginTop: 65 }}>
        {points.slice(0, 3).map((point, index) => {
          const visible = interpolate(
            frame,
            [65 + index * 16, 85 + index * 16],
            [0, 1],
            { extrapolateRight: "clamp" },
          );

          return (
            <div
              key={index}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 22,
                marginBottom: 25,
                padding: 25,
                borderRadius: 20,
                background: "rgba(30,58,100,0.55)",
                border: "1px solid rgba(96,165,250,0.35)",
                fontSize: 27,
                opacity: visible,
                transform: `translateX(${(1 - visible) * 45}px)`,
              }}
            >
              <span style={{ color: "#38bdf8", fontWeight: 900 }}>
                0{index + 1}
              </span>
              {point}
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: "absolute",
          bottom: 75,
          left: 76,
          right: 76,
          borderTop: "2px solid #334155",
          paddingTop: 25,
          display: "flex",
          justifyContent: "space-between",
          color: "#94a3b8",
          fontSize: 22,
        }}
      >
        <span>TECNOLOGÍA · IA · INNOVACIÓN</span>
        <span style={{ color: "#38bdf8" }}>#MundoTechPlus</span>
      </div>
    </AbsoluteFill>
  );
};
