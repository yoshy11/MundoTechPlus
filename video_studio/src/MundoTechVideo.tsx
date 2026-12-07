import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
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
  summary: "Descubre las novedades que están transformando el mundo digital.",
  points: [
    "Innovación tecnológica",
    "Inteligencia artificial",
    "El futuro de los dispositivos",
  ],
  audioSrc: "",
};

const Stickman: React.FC<{ frame: number; waving?: boolean; holding?: boolean }> = ({
  frame,
  waving = false,
  holding = false,
}) => {
  const arm = waving
    ? interpolate(frame % 60, [0, 30, 60], [-35, 35, -35])
    : holding
      ? -55
      : 15;

  return (
    <div style={{ position: "relative", width: 230, height: 390 }}>
      <div style={{
        position: "absolute", top: 5, left: 75, width: 78, height: 78,
        border: "7px solid white", borderRadius: "50%",
        background: "#172554", boxShadow: "0 0 25px #38bdf8",
      }}>
        <div style={{ position: "absolute", top: 27, left: 18, width: 9, height: 9, background: "white", borderRadius: "50%" }} />
        <div style={{ position: "absolute", top: 27, right: 18, width: 9, height: 9, background: "white", borderRadius: "50%" }} />
        <div style={{ position: "absolute", bottom: 13, left: 25, width: 23, height: 10, borderBottom: "4px solid #38bdf8", borderRadius: "50%" }} />
      </div>
      <div style={{ position: "absolute", top: 88, left: 108, width: 10, height: 145, background: "white", borderRadius: 10 }} />
      <div style={{
        position: "absolute", top: 105, left: 108, width: 10, height: 105,
        background: "#38bdf8", borderRadius: 10,
        transform: `rotate(${arm}deg)`, transformOrigin: "top center",
      }} />
      <div style={{
        position: "absolute", top: 105, left: 108, width: 10, height: 105,
        background: "#38bdf8", borderRadius: 10,
        transform: `rotate(${holding ? 45 : -35}deg)`, transformOrigin: "top center",
      }} />
      <div style={{
        position: "absolute", top: 220, left: 108, width: 10, height: 120,
        background: "white", borderRadius: 10, transform: "rotate(18deg)",
      }} />
      <div style={{
        position: "absolute", top: 220, left: 108, width: 10, height: 120,
        background: "white", borderRadius: 10, transform: "rotate(-18deg)",
      }} />
    </div>
  );
};

const Phone: React.FC<{ frame: number }> = ({ frame }) => {
  const rotation = interpolate(frame % 180, [0, 90, 180], [-12, 12, -12]);
  const open = interpolate(frame % 150, [0, 50, 100, 150], [0.35, 1, 1, 0.35]);

  return (
    <div style={{
      width: 270, height: 420, display: "flex", alignItems: "center",
      justifyContent: "center", perspective: 900,
      transform: `rotate(${rotation}deg)`,
    }}>
      <div style={{
        width: 122, height: 340, border: "8px solid #94a3b8",
        borderRadius: 28, background: "#0f172a", overflow: "hidden",
        transform: `rotateY(${-18 * open}deg)`,
        boxShadow: "0 0 35px rgba(56,189,248,0.45)",
      }}>
        <div style={{ margin: 12, height: "90%", borderRadius: 17, background: "linear-gradient(160deg,#38bdf8,#312e81 55%,#020617)", position: "relative" }}>
          <div style={{ position: "absolute", top: 45, left: 15, right: 15, height: 80, borderRadius: 12, background: "rgba(255,255,255,0.2)" }} />
          <div style={{ position: "absolute", bottom: 25, left: 12, right: 12, height: 8, borderRadius: 8, background: "#a5f3fc" }} />
        </div>
      </div>
      <div style={{
        width: 122, height: 340, border: "8px solid #94a3b8",
        borderRadius: 28, background: "#0f172a", overflow: "hidden",
        transform: `rotateY(${18 * open}deg)`,
        boxShadow: "0 0 35px rgba(139,92,246,0.35)",
      }}>
        <div style={{ margin: 12, height: "90%", borderRadius: 17, background: "linear-gradient(160deg,#7c3aed,#172554 60%,#020617)" }}>
          <div style={{ margin: "18px auto", width: 42, height: 42, borderRadius: "50%", background: "#c4b5fd" }} />
        </div>
      </div>
    </div>
  );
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
  const { fps, durationInFrames } = useVideoConfig();
  const progress = frame / durationInFrames;

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 80 } });
  const scene = (start: number, end: number) =>
    interpolate(progress, [start, start + 0.04, end - 0.04, end], [0, 1, 1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

  const introOpacity = scene(0, 0.19);
  const productOpacity = scene(0.15, 0.46);
  const cameraOpacity = scene(0.40, 0.70);
  const dataOpacity = scene(0.65, 0.89);
  const outroOpacity = scene(0.85, 1.02);

  const flash = progress > 0.53 && progress < 0.57
    ? interpolate(progress, [0.53, 0.54, 0.57], [0, 1, 0])
    : 0;

  return (
    <AbsoluteFill style={{
      background: "radial-gradient(ellipse at 50% 35%, #172554 0%, #080d1d 55%, #02040b 100%)",
      color: "white", fontFamily: "Arial, sans-serif", overflow: "hidden",
    }}>
      {audioSrc ? <Audio src={staticFile(audioSrc)} /> : null}

      <AbsoluteFill style={{
        background: "radial-gradient(circle at 80% 20%, rgba(56,189,248,0.15), transparent 35%), radial-gradient(circle at 15% 75%, rgba(139,92,246,0.16), transparent 35%)",
      }} />

      {Array.from({ length: 18 }).map((_, i) => (
        <div key={i} style={{
          position: "absolute", left: `${(i * 37) % 100}%`,
          top: `${(i * 61) % 100}%`, width: 5, height: 5,
          borderRadius: "50%", background: "#38bdf8", opacity: 0.35,
          transform: `translateY(${Math.sin(frame / 18 + i) * 22}px)`,
        }} />
      ))}

      <div style={{
        position: "absolute", top: 55, left: 55, right: 55,
        display: "flex", justifyContent: "space-between", alignItems: "center",
        fontSize: 28, fontWeight: 900, letterSpacing: 2,
      }}>
        <span><span style={{ color: "#38bdf8" }}>◆</span> {brand}</span>
        <span style={{ color: "#38bdf8", fontSize: 19 }}>TECH NEWS</span>
      </div>

      <AbsoluteFill style={{ opacity: introOpacity, justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `translateY(${(1 - enter) * 100}px)`, textAlign: "center" }}>
          <div style={{ color: "#38bdf8", fontSize: 28, fontWeight: 900, letterSpacing: 5 }}>
            BIENVENIDOS A
          </div>
          <div style={{ fontSize: 66, fontWeight: 900, marginTop: 20, textShadow: "0 0 30px #2563eb" }}>
            MUNDO TECH PLUS
          </div>
          <div style={{ marginTop: 35, display: "flex", justifyContent: "center" }}>
            <Stickman frame={frame} waving />
          </div>
          <div style={{ fontSize: 30, color: "#cbd5e1" }}>¡La tecnología cobra vida!</div>
        </div>
      </AbsoluteFill>

      <AbsoluteFill style={{ opacity: productOpacity, justifyContent: "center", padding: 65 }}>
        <div style={{ color: "#38bdf8", fontSize: 24, fontWeight: 900, letterSpacing: 4 }}>
          {category}
        </div>
        <div style={{ fontSize: 57, fontWeight: 900, lineHeight: 1.12, marginTop: 25 }}>
          {title}
        </div>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-around", marginTop: 60 }}>
          <Stickman frame={frame} />
          <Phone frame={frame} />
        </div>
        <div style={{ textAlign: "center", fontSize: 28, color: "#bae6fd" }}>
          Tecnología que transforma el futuro
        </div>
      </AbsoluteFill>

      <AbsoluteFill style={{ opacity: cameraOpacity, justifyContent: "center", alignItems: "center" }}>
        <div style={{ fontSize: 48, fontWeight: 900, color: "#38bdf8" }}>
          DESCUBRE SUS FUNCIONES
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 30, marginTop: 65 }}>
          <Stickman frame={frame} holding />
          <div style={{
            width: 230, height: 350, border: "10px solid #cbd5e1",
            borderRadius: 35, background: "linear-gradient(160deg,#0ea5e9,#312e81 55%,#020617)",
            position: "relative", boxShadow: "0 0 45px #38bdf8",
          }}>
            <div style={{ position: "absolute", top: 20, left: 20, width: 18, height: 18, borderRadius: "50%", background: "white" }} />
            <div style={{ position: "absolute", bottom: 25, left: 65, width: 80, height: 80, borderRadius: "50%", border: "7px solid white" }} />
          </div>
        </div>
        <div style={{
          marginTop: 45, padding: 22, borderRadius: 20,
          background: "linear-gradient(135deg,#0ea5e9,#7c3aed)",
          fontSize: 31, fontWeight: 900,
        }}>
          ¡FOTO CAPTURADA!
        </div>
        <div style={{
          position: "absolute", inset: 0, background: "white",
          opacity: flash * 0.8, pointerEvents: "none",
        }} />
      </AbsoluteFill>

      <AbsoluteFill style={{ opacity: dataOpacity, justifyContent: "center", padding: 65 }}>
        <div style={{ fontSize: 48, fontWeight: 900, color: "#38bdf8", marginBottom: 55 }}>
          LO MÁS IMPORTANTE
        </div>
        {points.slice(0, 3).map((point, index) => {
          const appear = interpolate(frame, [
            durationInFrames * (0.66 + index * 0.045),
            durationInFrames * (0.70 + index * 0.045),
          ], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <div key={index} style={{
              display: "flex", alignItems: "center", gap: 22,
              padding: 28, marginBottom: 25, borderRadius: 22,
              background: "rgba(30,58,100,0.75)",
              border: "2px solid rgba(56,189,248,0.5)",
              fontSize: 30, opacity: appear,
              transform: `translateX(${(1 - appear) * 100}px)`,
            }}>
              <span style={{ color: "#38bdf8", fontWeight: 900 }}>0{index + 1}</span>
              {point}
            </div>
          );
        })}
        <div style={{ marginTop: 30, fontSize: 27, color: "#cbd5e1", lineHeight: 1.4 }}>
          {summary}
        </div>
      </AbsoluteFill>

      <AbsoluteFill style={{ opacity: outroOpacity, justifyContent: "center", alignItems: "center", textAlign: "center" }}>
        <div style={{ fontSize: 64, fontWeight: 900, color: "#38bdf8" }}>
          {brand}
        </div>
        <div style={{ marginTop: 35, fontSize: 38, fontWeight: 800 }}>
          ¡Gracias por acompañarnos!
        </div>
        <div style={{ marginTop: 25, fontSize: 30, color: "#cbd5e1" }}>
          Síguenos para descubrir más novedades
        </div>
        <div style={{ marginTop: 55 }}>
          <Stickman frame={frame} waving />
        </div>
      </AbsoluteFill>

      <div style={{
        position: "absolute", bottom: 45, left: 55, right: 55,
        height: 5, background: "rgba(148,163,184,0.25)", borderRadius: 10,
      }}>
        <div style={{
          width: `${progress * 100}%`, height: "100%",
          background: "linear-gradient(90deg,#38bdf8,#8b5cf6)",
          borderRadius: 10,
        }} />
      </div>
    </AbsoluteFill>
  );
};
