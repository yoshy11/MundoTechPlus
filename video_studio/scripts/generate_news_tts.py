import base64
import json
import os
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEWS_FILE = ROOT / "projects" / "noticia.json"
OUTPUT_FILE = ROOT / "public" / "voz_noticia.wav"

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("ERROR: falta GEMINI_API_KEY")

if not NEWS_FILE.exists():
    raise SystemExit(f"ERROR: no existe el archivo {NEWS_FILE}")

try:
    news = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
except Exception as error:
    raise SystemExit(f"ERROR leyendo el JSON: {error}")

narration = news.get("narration", "").strip()
if not narration:
    raise SystemExit("ERROR: el campo narration está vacío.")

payload = {
    "model": "gemini-3.8-flash-tts",
    "input": [{
        "type": "user_input",
        "content": [{
            "type": "text",
            "text": narration,
            "annotations": [{
                "type": "speech_metadata",
                "style": (
                    "Narración en español latinoamericano, voz masculina, "
                    "tono profesional de presentador tecnológico, "
                    "claro, natural, dinámico y seguro."
                )
            }]
        }]
    }],
    "response_format": {"type": "audio"},
    "generation_config": {
        "speech_config": [{"voice": "Charon"}]
    }
}

request = urllib.request.Request(
    "https://generativelanguage.googleapis.com/v1beta/interactions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=240) as response:
        result = json.loads(response.read().decode("utf-8"))

    audio = None
    for step in result.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "audio" and item.get("data"):
                    audio = item["data"]

    if not audio:
        raise SystemExit("ERROR: Gemini no devolvió audio.")

    audio_bytes = base64.b64decode(audio)

    if not audio_bytes.startswith(b"RIFF"):
        raise SystemExit("ERROR: el audio recibido no tiene formato WAV.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_bytes(audio_bytes)

    print("VOZ DE NOTICIA GENERADA CORRECTAMENTE")
    print(f"Archivo: {OUTPUT_FILE}")
    print(f"Tamaño: {len(audio_bytes)} bytes")

except urllib.error.HTTPError as error:
    detail = error.read().decode("utf-8", errors="replace")
    raise SystemExit(f"ERROR HTTP {error.code}: {detail[:1500]}")
except Exception as error:
    raise SystemExit(f"ERROR GENERANDO AUDIO: {error}")
