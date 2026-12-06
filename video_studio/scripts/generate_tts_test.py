import base64
import json
import os
import urllib.request
import urllib.error
from pathlib import Path

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("ERROR: falta GEMINI_API_KEY")

url = "https://generativelanguage.googleapis.com/v1beta/interactions"

payload = {
    "model": "gemini-3.8-flash-tts",
    "input": [{
        "type": "user_input",
        "content": [{
            "type": "text",
            "text": (
                "Hola, bienvenido a Mundo Tech Plus. "
                "Hoy descubrirás las novedades más importantes "
                "del mundo de la tecnología y la inteligencia artificial.",
            ),
            "annotations": [{
                "type": "speech_metadata",
                "style": (
                    "Narración en español latinoamericano, voz masculina, "
                    "tono profesional de presentador tecnológico, "
                    "claro, natural y seguro."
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
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    audio = None
    for step in result.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "audio" and item.get("data"):
                    audio = item["data"]

    if not audio:
        raise SystemExit(
            "ERROR: Gemini no devolvió audio. Respuesta: "
            + json.dumps(result, ensure_ascii=False)[:1500]
        )

    audio_bytes = base64.b64decode(audio)

    if not audio_bytes.startswith(b"RIFF"):
        raise SystemExit("ERROR: el audio recibido no tiene cabecera WAV.")

    output = (
        Path(__file__).resolve().parents[1]
        / "public"
        / "voz_prueba.wav"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(audio_bytes)

    print("AUDIO GENERADO CORRECTAMENTE")
    print(f"Archivo: {output}")
    print(f"Tamaño: {len(audio_bytes)} bytes")

except urllib.error.HTTPError as error:
    detail = error.read().decode("utf-8", errors="replace")
    raise SystemExit(f"ERROR HTTP {error.code}: {detail[:1500]}")
except Exception as error:
    raise SystemExit(f"ERROR GENERANDO AUDIO: {error}")
