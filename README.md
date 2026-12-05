# Mundo Tech Plus — Bot de noticias

Bot de Telegram para un canal tecnológico. Usa GitHub Actions como ejecución en la nube, RSS para descubrir noticias, Gemini para redactar y Telegram Bot API para publicar.

## Funciona así

- GitHub Actions ejecuta el programa cada 5 minutos para revisar comandos administrativos.
- La búsqueda/publicación automática se realiza cada 15 minutos (UTC).
- Publica como máximo 2 noticias por ciclo.
- No incluye enlaces externos en las publicaciones.
- Cada publicación lleva `#MundoTechPlus` y hashtags temáticos.
- Intenta obtener la imagen Open Graph o miniatura de la página de origen.
- Guarda URLs procesadas en `data/state.json` para evitar duplicados.
- Solo el ID de Telegram configurado puede administrar, desde un chat privado.
- La contraseña se configura como secreto de GitHub y nunca se guarda en el repositorio.

## Requisitos

1. Cuenta de GitHub.
2. Bot creado con [@BotFather](https://t.me/BotFather).
3. Canal de Telegram donde el bot sea administrador y tenga permiso para publicar.
4. Clave de Gemini creada en [Google AI Studio](https://aistudio.google.com/app/apikey).

## Secretos de GitHub

En el repositorio abre **Settings → Secrets and variables → Actions → New repository secret** y crea:

| Nombre | Valor |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token entregado por BotFather |
| `TELEGRAM_CHANNEL_ID` | `@nombre_del_canal` o ID numérico `-100...` |
| `ADMIN_TELEGRAM_ID` | Tu ID numérico de Telegram |
| `ADMIN_PASSWORD` | Una contraseña nueva y exclusiva para este bot |
| `GEMINI_API_KEY` | Clave de Google AI Studio |

No escribas claves en `main.py`, README, capturas ni mensajes públicos. Si un token se expone, revócalo en BotFather/Google AI Studio.

## Activar

1. Sube todos los archivos a un repositorio GitHub llamado `MundoTechPlusBot`.
2. En GitHub, abre **Settings → Actions → General → Workflow permissions**.
3. Selecciona **Read and write permissions** y guarda.
4. Abre **Actions** y habilita workflows si GitHub lo solicita.
5. En **Actions → Mundo Tech Plus Bot**, pulsa **Run workflow** para la primera ejecución.
6. Revisa el resultado en Actions.

## Comandos administrativos

Abre el chat privado del bot desde la cuenta autorizada y envía `/start`. Escribe la contraseña como mensaje privado para abrir una sesión de 6 horas.

- `/status`
- `/buscar Android 16`
- `/publicar`
- `/pausar`
- `/reanudar`
- `/categorias`
- `/ayuda`
- `/cerrar`

Las ejecuciones programadas de GitHub pueden retrasarse. Los comandos se revisan en cada ejecución (normalmente cada 5 minutos), no en tiempo real.

## Ajustes y límites importantes

- GitHub Actions es un ejecutor programado, no un servidor 24/7. La programación puede retrasarse y GitHub puede omitir ejecuciones bajo carga.
- Los feeds RSS no cubren toda Internet; son una selección amplia de fuentes tecnológicas.
- La cuota gratuita de Gemini tiene límites variables por modelo, cuenta y región. Si se alcanza el límite, el ciclo fallará y se reintentará en otra ejecución.
- Las publicaciones se redactan a partir del titular y resumen del feed. La IA debe abstenerse si faltan datos; revisa periódicamente la calidad.
- Algunas webs bloquean la descarga de imágenes o no proporcionan una imagen reutilizable; en ese caso se publica solo el texto.
- Este proyecto no garantiza una noticia nueva en cada ciclo. Si no hay novedades suficientes, no publica.
- Los feeds y el contenido de terceros deben respetar sus condiciones de uso y derechos de imagen.

## Zona horaria

El cron de GitHub usa UTC. La ejecución de noticias se comprueba en los minutos 00, 15, 30 y 45 UTC.
