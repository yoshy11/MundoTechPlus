import json
import math
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEWS_FILE = ROOT / "projects" / "noticia.json"
AUDIO_FILE = ROOT / "public" / "voz_noticia.wav"
PROPS_FILE = ROOT / "projects" / "render_props.json"

FPS = 30

if not NEWS_FILE.exists():
    raise SystemExit("ERROR: falta projects/noticia.json")

if not AUDIO_FILE.exists():
    raise SystemExit("ERROR: falta public/voz_noticia.wav")

news = json.loads(NEWS_FILE.read_text(encoding="utf-8"))

required = ["brand", "category", "title", "summary", "points", "narration"]
for field in required:
    if field not in news:
        raise SystemExit(f"ERROR: falta el campo {field}")

max_seconds = int(news.get("max_duration_seconds", 60))
if max_seconds <= 0:
    raise SystemExit("ERROR: la duración máxima debe ser mayor que cero.")

with wave.open(str(AUDIO_FILE), "rb") as audio:
    duration = audio.getnframes() / audio.getframerate()

if duration > max_seconds:
    raise SystemExit(
        f"ERROR: la narración dura {duration:.1f} segundos. "
        f"El límite configurado es {max_seconds} segundos. "
        "Aumenta max_duration_seconds si necesitas un vídeo más largo."
    )

frames = math.ceil(duration * FPS)

props = {
    "brand": news["brand"],
    "category": news["category"],
    "title": news["title"],
    "summary": news["summary"],
    "points": news["points"],
    "audioSrc": "voz_noticia.wav"
}

PROPS_FILE.write_text(
    json.dumps(props, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(frames)
