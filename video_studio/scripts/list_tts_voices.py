import json
import os
import urllib.parse
import urllib.request

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("ERROR: falta GEMINI_API_KEY")

params = urllib.parse.urlencode([
    ("type", "prebuilt"),
    ("page_size", "1000"),
])

url = "https://generativelanguage.googleapis.com/v1beta/voices?" + params
request = urllib.request.Request(url, headers={"x-goog-api-key": api_key})

try:
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode("utf-8"))

    voices = data.get("voices", [])
    print(f"TOTAL DE VOCES: {len(voices)}")

    for voice in voices:
        print(json.dumps({
            "id": voice.get("id"),
            "display_name": voice.get("display_name"),
            "language_code": voice.get("language_code"),
            "language_codes": voice.get("language_codes"),
            "gender": voice.get("gender"),
            "pitch": voice.get("pitch"),
            "accent": voice.get("accent"),
            "description": voice.get("description"),
        }, ensure_ascii=False))

except Exception as error:
    raise SystemExit(f"Error consultando voces: {error}")
