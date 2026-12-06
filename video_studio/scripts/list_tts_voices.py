import json
import os
import urllib.parse
import urllib.request

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("ERROR: falta GEMINI_API_KEY")

params = urllib.parse.urlencode([
    ("gender", "male"),
    ("pitch", "low"),
    ("context", "News"),
    ("type", "prebuilt"),
    ("page_size", "1000"),
])

url = "https://generativelanguage.googleapis.com/v1beta/voices?" + params
request = urllib.request.Request(
    url,
    headers={"x-goog-api-key": api_key}
)

try:
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode("utf-8"))

    voices = [
        voice for voice in data.get("voices", [])
        if str(voice.get("language_code", "")).lower().startswith("es")
    ]

    if not voices:
        print("No se encontraron voces españolas con esos filtros.")
    else:
        for voice in voices:
            print(
                f"ID: {voice.get('id')} | "
                f"Nombre: {voice.get('display_name')} | "
                f"Idioma: {voice.get('language_code')} | "
                f"Acento: {voice.get('accent')} | "
                f"Género: {voice.get('gender')} | "
                f"Tono: {voice.get('pitch')} | "
                f"Descripción: {voice.get('description')}"
            )

except Exception as error:
    raise SystemExit(f"Error consultando voces: {error}")
