import asyncio, logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
import config as C, storage, http_client, keepalive, proxy
from harvest import ensure, supervisor, revalidate
import handlers_user, handlers_admin

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("main")

async def swap_tg_proxy(bot):
    p = proxy.stable()
    if not p: return
    try:
        old = bot.session
        bot.session = AiohttpSession(proxy=p)
        await old.close()
        log.info("telegram proxy: %s", p)
    except Exception as e:
        log.warning("tg proxy: %s", e)

async def main():
    if not C.BOT_TOKEN: raise SystemExit("BOT_TOKEN missing")
    await proxy.ensure()
    session = AiohttpSession(proxy=proxy.stable())
    bot = Bot(C.BOT_TOKEN, session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(handlers_user.router)
    dp.include_router(handlers_admin.router)
    log.info("up as @%s", (await bot.get_me()).username)
    await keepalive.web_server()
    asyncio.create_task(keepalive.loop())
    asyncio.create_task(proxy.health_loop())
    asyncio.create_task(proxy.rotate_loop(lambda: swap_tg_proxy(bot)))
    asyncio.create_task(supervisor())
    asyncio.create_task(revalidate())
    await ensure(storage.MIN_KEYS)
    try:
        await dp.start_polling(bot, drop_pending_updates=True)
    finally:
        await http_client.close()

if __name__ == "__main__":
    asyncio.run(main())