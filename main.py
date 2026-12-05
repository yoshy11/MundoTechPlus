import os, json, time, hashlib, hmac, html, re
from datetime import datetime, timezone
from urllib.parse import quote
import requests
import feedparser
from bs4 import BeautifulSoup
from google import genai

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["TELEGRAM_CHANNEL_ID"]
ADMIN_ID = int(os.environ["ADMIN_TELEGRAM_ID"])
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
BRAND = "Mundo Tech Plus"
BRAND_TAG = "#MundoTechPlus"
STATE_FILE = "data/state.json"

FEEDS = [
    "https://www.theverge.com/rss/index.xml",
    "https://techcrunch.com/feed/",
    "https://www.androidauthority.com/feed/",
    "https://www.bleepingcomputer.com/feed/",
    "https://www.phoronix.com/rss.php",
    "https://www.omgubuntu.co.uk/feed",
    "https://blogs.windows.com/feed/",
    "https://www.engadget.com/rss.xml",
    "https://www.wired.com/feed/rss",
    "https://news.google.com/rss/search?q=Android+OR+iPhone+OR+Windows+OR+Linux+OR+apps+OR+AI+technology&hl=es-419&gl=US&ceid=US:es-419",
    "https://news.google.com/rss/search?q=technology+launch+new+software+smartphone+PC+GPU&hl=en-US&gl=US&ceid=US:en",
]

DEFAULT_STATE = {
    "offset": 0, "published": [], "paused": False,
    "sessions": {}, "failures": {}, "last_run": None
}

def load_state():
    os.makedirs("data", exist_ok=True)
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = DEFAULT_STATE.copy()
    for k, v in DEFAULT_STATE.items():
        state.setdefault(k, v.copy() if isinstance(v, (dict, list)) else v)
    return state

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def tg(method, payload=None, files=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    r = requests.post(url, data=payload or {}, files=files, timeout=45)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("description", "Telegram API error"))
    return data["result"]

def send_text(chat_id, text):
    return tg("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": "true"})

def send_photo(chat_id, photo_url, caption):
    try:
        r = requests.get(photo_url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        if len(r.content) > 9_000_000:
            raise ValueError("Imagen demasiado grande")
        files = {"photo": ("reference.jpg", r.content)}
        return tg("sendPhoto", {"chat_id": chat_id, "caption": caption[:1024], "parse_mode": "HTML"}, files=files)
    except Exception:
        return send_text(chat_id, caption)

def password_ok(candidate):
    return hmac.compare_digest(candidate.encode(), ADMIN_PASSWORD.encode())

def authorized(state, user_id):
    expiry = state["sessions"].get(str(user_id), 0)
    return int(user_id) == ADMIN_ID and expiry > time.time()

def get_updates(offset):
    return tg("getUpdates", {"offset": offset, "timeout": 0, "allowed_updates": json.dumps(["message"])})

def extract_image(url, entry):
    for key in ("media_content", "media_thumbnail"):
        items = entry.get(key) or []
        if items and items[0].get("url"):
            return items[0]["url"]
    try:
        r = requests.get(url, timeout=18, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text[:500000], "html.parser")
        for attr, val in [("property", "og:image"), ("name", "twitter:image")]:
            tag = soup.find("meta", attrs={attr: val})
            if tag and tag.get("content", "").startswith("http"):
                return tag["content"]
    except Exception:
        pass
    return None

def collect_news(query=None, limit=25):
    found, seen = [], set()
    for feed_url in FEEDS:
        try:
            url = feed_url
            if query:
                url = "https://news.google.com/rss/search?q=" + quote(query) + "&hl=es-419&gl=US&ceid=US:es-419"
            parsed = feedparser.parse(url)
            for e in parsed.entries[:12]:
                link = e.get("link", "")
                title = (e.get("title") or "").strip()
                summary = BeautifulSoup(e.get("summary", ""), "html.parser").get_text(" ", strip=True)
                if not link or not title or link in seen:
                    continue
                seen.add(link)
                found.append({"title": title, "summary": summary[:2500], "url": link, "entry": e})
            if query:
                break
        except Exception as ex:
            print("Feed error:", str(ex)[:180])
    return found[:limit]

def make_post(item):
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
Eres el editor tecnológico de {BRAND}, un canal en español.
Redacta una publicación informativa, atractiva y natural usando SOLAMENTE los datos verificables de la fuente.
Si el titular o resumen no aporta suficiente información, devuelve exactamente: NO_PUBLICAR.
No inventes fechas, especificaciones, precios, disponibilidad, declaraciones ni conclusiones.
No incluyas enlaces, URL, nombres de sitios como llamada a visitar ni sección de fuentes.
No afirmes que algo está confirmado si la fuente lo presenta como rumor.
Formato:
🚀 <b>TÍTULO BREVE EN MAYÚSCULAS</b>

Uno o dos párrafos claros explicando qué ocurrió y por qué importa.

💡 <b>¿Por qué es interesante?</b>
Una frase útil y concreta.

Al final incluye {BRAND_TAG} y entre 3 y 5 hashtags pertinentes.
No incluyas la firma del bot. Máximo 850 caracteres. Usa HTML sencillo compatible con Telegram.
Titular: {item['title']}
Resumen disponible: {item['summary']}
URL de referencia (NO la publiques): {item['url']}
"""
    response = client.models.generate_content(model=MODEL, contents=prompt)
    text = (response.text or "").strip()
    if not text or "NO_PUBLICAR" in text[:40]:
        return None
    # Avoid accidental external URLs in generated text
    text = re.sub(r"https?://\S+", "", text)
    if BRAND_TAG.lower() not in text.lower():
        text += "\n\n" + BRAND_TAG
    text += "\n\n< i >🤖 Publicado por Mundo Tech Plus</i>".replace("< i >", "<i>")
    return text[:1024]

def publish_item(item):
    caption = make_post(item)
    if not caption:
        return False
    image = extract_image(item["url"], item["entry"])
    if image:
        send_photo(CHANNEL_ID, image, caption)
    else:
        send_text(CHANNEL_ID, caption)
    return True

def process_admin_updates(state):
    try:
        updates = get_updates(state["offset"] + 1)
    except Exception as ex:
        print("Telegram updates error:", ex)
        return
    for update in updates:
        state["offset"] = max(state["offset"], update["update_id"])
        msg = update.get("message") or {}
        chat = msg.get("chat", {})
        user = msg.get("from", {})
        chat_id = chat.get("id")
        user_id = user.get("id")
        text = (msg.get("text") or "").strip()
        if not chat_id or not user_id or not text:
            continue
        # Administration is available only in the private chat of the owner.
        if chat.get("type") != "private" or int(user_id) != ADMIN_ID:
            continue
        if text.startswith("/start"):
            state["sessions"].pop(str(user_id), None)
            send_text(chat_id, "🔐 <b>Mundo Tech Plus</b>\n\nPara abrir el panel administrativo, envía tu contraseña.")
            continue
        if not authorized(state, user_id):
            failures = state["failures"].get(str(user_id), {"count": 0, "until": 0})
            if failures.get("until", 0) > time.time():
                send_text(chat_id, "⛔ Acceso temporalmente bloqueado. Inténtalo más tarde.")
                continue
            if password_ok(text):
                state["sessions"][str(user_id)] = time.time() + 6 * 60 * 60
                state["failures"].pop(str(user_id), None)
                send_text(chat_id, "✅ <b>Acceso concedido.</b>\n\n/status · /buscar · /publicar · /pausar · /reanudar · /categorias · /cerrar")
            else:
                failures["count"] = failures.get("count", 0) + 1
                if failures["count"] >= 5:
                    failures = {"count": 0, "until": time.time() + 30 * 60}
                state["failures"][str(user_id)] = failures
                send_text(chat_id, "❌ Contraseña incorrecta.")
            continue
        cmd = text.split()[0].split("@")[0].lower()
        if cmd == "/cerrar":
            state["sessions"].pop(str(user_id), None)
            send_text(chat_id, "🔒 Sesión administrativa cerrada.")
        elif cmd == "/status":
            send_text(chat_id, f"📊 <b>Estado de {BRAND}</b>\nAutomatización: {'Pausada' if state['paused'] else 'Activa'}\nNoticias registradas: {len(state['published'])}\nÚltima revisión: {html.escape(str(state.get('last_run') or 'Aún no ejecutada'))}")
        elif cmd == "/pausar":
            state["paused"] = True
            send_text(chat_id, "⏸ Automatización de noticias pausada.")
        elif cmd == "/reanudar":
            state["paused"] = False
            send_text(chat_id, "▶️ Automatización reanudada.")
        elif cmd == "/categorias":
            send_text(chat_id, "📚 <b>Categorías activas</b>\nAndroid · iPhone · Windows · Linux · IA · Aplicaciones · Software · Seguridad · Hardware · Gaming · Lanzamientos")
        elif cmd == "/buscar":
            query = text.partition(" ")[2].strip()
            if not query:
                send_text(chat_id, "Uso: <code>/buscar tema</code>\nEjemplo: <code>/buscar Android 16</code>")
            else:
                items = collect_news(query=query, limit=5)
                if not items:
                    send_text(chat_id, "No encontré resultados para esa búsqueda.")
                else:
                    lines = ["🔎 <b>Resultados encontrados</b>"]
                    for i, item in enumerate(items, 1):
                        lines.append(f"{i}. {html.escape(item['title'][:180])}")
                    send_text(chat_id, "\n".join(lines))
        elif cmd == "/publicar":
            items = collect_news(limit=10)
            already = set(state["published"])
            item = next((x for x in items if x["url"] not in already), None)
            if item and publish_item(item):
                state["published"].append(item["url"])
                state["published"] = state["published"][-500:]
                send_text(chat_id, "✅ Publicación enviada al canal.")
            else:
                send_text(chat_id, "No encontré una noticia nueva apta para publicar.")
        elif cmd == "/ayuda":
            send_text(chat_id, "/status · /buscar tema · /publicar · /pausar · /reanudar · /categorias · /cerrar")
        else:
            send_text(chat_id, "Comando no reconocido. Usa /ayuda.")

def automatic_news(state):
    now = datetime.now(timezone.utc)
    state["last_run"] = now.strftime("%Y-%m-%d %H:%M UTC")
    if state["paused"]:
        print("Automation paused.")
        return
    items = collect_news(limit=30)
    published = set(state["published"])
    fresh = [x for x in items if x["url"] not in published]
    count = 0
    for item in fresh[:2]:  # Máximo dos noticias por ciclo para evitar saturar el canal.
        try:
            if publish_item(item):
                state["published"].append(item["url"])
                published.add(item["url"])
                count += 1
                time.sleep(2)
        except Exception as ex:
            print("Publish error:", str(ex)[:250])
    state["published"] = state["published"][-500:]
    print(f"Cycle complete. Published: {count}")

def main():
    state = load_state()
    process_admin_updates(state)
    # GitHub Actions invokes this every 5 min; news runs every 15 min.
    minute = datetime.now(timezone.utc).minute
    if minute % 15 == 0:
        automatic_news(state)
    save_state(state)

if __name__ == "__main__":
    main()
