import asyncio, logging
from aiohttp import web
import config as C, http_client

log = logging.getLogger("keepalive")

async def web_server():
    app = web.Application()
    app.router.add_get("/", lambda r: web.Response(text="alive"))
    app.router.add_get("/health", lambda r: web.Response(text="ok"))
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", C.PORT).start()
    log.info("web :%d", C.PORT)

async def loop():
    while True:
        if C.RENDER_URL:
            try:
                async with http_client._sess().get(C.RENDER_URL + "/health", timeout=15) as r:
                    log.info("keepalive %d", r.status)
            except Exception as e:
                log.warning("keepalive: %s", e)
        await asyncio.sleep(C.KEEPALIVE)