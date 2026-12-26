import asyncio, time
from aiogram import Router
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message, BufferedInputFile
import config as C, keys, storage
from cards import parse_many, expired
from report import report, flat, binfo, split, Feed, utc
from stripe_api import charge

router = Router()
E = C.EMOJI

PROMPT_CHK = (f'{E["card"]} <b>Card bhejo check ke liye</b>\n\n'
              f'Format: <code>number|month|year|cvv</code>\n'
              f'Example: <code>4242424242424242|12|2029|123</code>\n\n'
              f'{E["queue"]} Ek se zyada cards line-by-line bhej sakte ho\n'
              f'{E["file"]} Ya <code>.txt</code> file reply karo')

PROMPT_FUK = (f'{E["killed"]} <b>Card kill karne ke liye card bhejo</b>\n\n'
              f'Apna card 💳 number, month, year, cvv is format me:\n'
              f'<code>number|month|year|cvv</code>\n'
              f'Example: <code>4242424242424242|12|2029|123</code>\n\n'
              f'{E["force"]} Already killed card dobara maarna ho to <code>force</code> lagao:\n'
              f'<code>/fuk force 4242…</code>')

def head(txt):
    return (f'{E["top"]}\n{E["owner"]} <a href="https://t.me/{C.OWNER}">@{C.OWNER}</a>\n'
            f'{E["sep"]}\n{txt}')

@router.message(CommandStart())
async def h_start(m: Message):
    p = storage.touch(m.from_user)
    g = storage.gate(m.from_user.id, m.from_user.username or "")
    if g: return await m.answer(g)
    await m.answer(head(
        f'{E["bot"]} <b>Card Checker v9 — autonomous</b>\n\n'
        f'{E["live"]} /chl — card check\n'
        f'{E["killed"]} /fuk — card kill\n'
        f'{E["queue"]} Bulk: multi-line ya <code>.txt</code> (max {C.MAX_CARDS})\n'
        f'{E["file"]} {C.FILE_ABOVE}+ cards pe result file\n\n'
        f'{E["user"]} /me /stats /keys /ping /id\n'
        f'{E["memory"]} Tumhara killed memory: <b>{len(p.killed)}</b>\n'
        f'{E["key"]} Pool: <b>{len(keys.alive())}</b>/{storage.MIN_KEYS}\n'
        f'{E["proxy"]} IP: {__import__("proxy").show()}'))

@router.message(Command("id"))
async def h_id(m: Message):
    storage.touch(m.from_user)
    await m.answer(f'{E["id"]} <code>{m.from_user.id}</code>\n'
                   f'{E["user"]} @{m.from_user.username or "—"}')

@router.message(Command("me"))
async def h_me(m: Message):
    storage.touch(m.from_user)
    g = storage.gate(m.from_user.id, m.from_user.username or "")
    if g: return await m.answer(g)
    p = storage.prof(m.from_user.id); s = p.stats
    avg = int(s["ms"]/s["n"]) if s["n"] else 0
    await m.answer(head(
        f'{E["user"]} <b>Tumhara data</b>\n{E["memory"]} Killed: {len(p.killed)}\n'
        f'{E["stats"]} Checked: {s["checked"]}\n{E["live"]} Live: {s["live"]}\n'
        f'{E["dead"]} Dead: {s["dead"]}\n{E["already"]} Already: {s["already"]}\n'
        f'{E["killed"]} Killed: {s["killed"]}\n{E["speed"]} Avg: {avg} ms\n'
        f'{E["clock"]} {utc()}'))

@router.message(Command("stats"))
async def h_stats(m: Message):
    storage.touch(m.from_user)
    g = storage.gate(m.from_user.id, m.from_user.username or "")
    if g: return await m.answer(g)
    if not storage.is_admin(m.from_user.id): return await h_me(m)
    await m.answer(head(
        f'{E["stats"]} <b>Global</b>\n{E["user"]} Users: {len(storage.PROFILES)}\n'
        f'{E["block"]} Blocked: {len(storage.BLOCKED) + len(storage.BLOCKED_NAMES)}\n'
        f'{E["key"]} Pool: {len(keys.alive())}/{storage.MIN_KEYS}\n'
        f'{E["proxy"]} {__import__("proxy").show()}\n'
        f'{E["health"]} Uptime: {storage.uptime()}\n{E["mode"]} Mode: {storage.MODE}'))

@router.message(Command("keys"))
async def h_keys(m: Message):
    storage.touch(m.from_user)
    g = storage.gate(m.from_user.id, m.from_user.username or "")
    if g: return await m.answer(g)
    if not storage.is_admin(m.from_user.id):
        return await m.answer(f'{E["key"]} Alive: {len(keys.alive())}/{storage.MIN_KEYS}\n'
                              f'{E["memory"]} Your killed: {len(storage.prof(m.from_user.id).killed)}')
    if not keys.KEYS: return await m.answer(f'{E["key"]} Pool khali. /fill chalao')
    lines = [f'{E["key"]} <b>FULL POOL</b> — {len(keys.KEYS)} total, {len(keys.alive())} alive\n']
    for i, k in enumerate(keys.KEYS, 1):
        st = "🟢" if (k["alive"] and k["fails"] < 3) else "🔴"
        lines.append(f'{st} <code>{i}. {keys.mask(k["key"])}</code> • f{k["fails"]}')
    for part in split("\n".join(lines)):
        await m.answer(part)

@router.message(Command("ping"))
async def h_ping(m: Message):
    storage.touch(m.from_user)
    t = time.perf_counter()
    x = await m.answer(f'{E["ping"]}')
    await x.edit_text(f'{E["ping"]} <b>{int((time.perf_counter()-t)*1000)} ms</b>\n'
                      f'{E["key"]} {len(keys.alive())}\n{E["health"]} {storage.uptime()}\n'
                      f'{E["clock"]} {utc()}')

@router.message(Command("chl", "chk", "fuk", "kill"))
async def h_check(m: Message, cmd: CommandObject):
    p = storage.touch(m.from_user)
    g = storage.gate(m.from_user.id, m.from_user.username or "")
    if g: return await m.answer(g)
    mode = "chk" if cmd.command in ("chl","chk") else "fuk"
    amount = p.chk if mode == "chk" else p.kill

    raw = cmd.args or ""
    force = False
    if raw.lower().startswith("force "):
        force = True; raw = raw[6:].strip()
    if not raw and m.reply_to_message:
        rt = m.reply_to_message
        if rt.document:
            try: raw = (await m.bot.download(rt.document)).read().decode("utf-8","ignore")
            except Exception: raw = ""
        elif rt.text: raw = rt.text

    if not raw.strip():
        return await m.answer(PROMPT_FUK if mode == "fuk" else PROMPT_CHK)

    cards = parse_many(raw, C.MAX_CARDS)
    if not cards:
        return await m.answer(f'{E["no"]} Valid card nahi mila\n\n'
                              + (PROMPT_FUK if mode == "fuk" else PROMPT_CHK))

    if not keys.alive():
        w = await m.answer(f'{E["wait"]} Keys laa raha hun...')
        from harvest import ensure
        await ensure(3)
        try: await w.delete()
        except Exception: pass

    if len(cards) == 1:
        c = cards[0]
        if expired(c):
            r = {"status":"EXPIRED","msg":"Card expired","key":"-","ms":0}
            return await m.answer(report(c, r, amount, await binfo(c)))
        r, info = await asyncio.gather(charge(p, c, mode, amount, force), binfo(c))
        s = p.stats; s["checked"] += 1
        if r["status"] in ("LIVE","KILLED"): s["live"] += 1
        if r["status"] == "DEAD": s["dead"] += 1
        if r["status"] == "KILLED": s["killed"] += 1
        return await m.answer(report(c, r, amount, info), disable_web_page_preview=True)

    total = len(cards)
    res = [None]*total
    done = 0
    use_file = total > C.FILE_ABOVE
    feed = Feed(await m.answer(f'{E["start"]} {total} cards...'), total) \
        if (p.live and total <= C.STREAM_BELOW) else None
    prog = None if feed else await m.answer(f'{E["start"]} {total} cards queue...')

    queue: asyncio.Queue = asyncio.Queue()
    for i, c in enumerate(cards): queue.put_nowait((i, c))

    async def worker():
        nonlocal done
        while True:
            try: i, c = queue.get_nowait()
            except asyncio.QueueEmpty: return
            if expired(c):
                r, info = {"status":"EXPIRED","msg":"expired","key":"-","ms":0}, ""
            else:
                r, info = await charge(p, c, mode, amount, force), await binfo(c)
            res[i] = (r, info); done += 1
            if feed:
                feed.add(r["status"]); await feed.push(report(c, r, amount, info))
            elif prog and (done % 100 == 0 or done == total):
                try: await prog.edit_text(f'{E["speed"]} {done}/{total} done...')
                except Exception: pass

    await asyncio.gather(*(worker() for _ in range(min(C.WORKERS, total))))

    cnt = {}
    for r, _ in res:
        if not r: continue
        cnt[r["status"]] = cnt.get(r["status"],0)+1
    s = p.stats; s["checked"] += total
    s["live"] += cnt.get("LIVE",0)+cnt.get("KILLED",0)
    s["dead"] += cnt.get("DEAD",0)+cnt.get("EXPIRED",0)
    s["killed"] += cnt.get("KILLED",0)
    s["already"] += cnt.get("ALREADY",0)

    summary = (f'{E["stats"]} <b>𝗥 𝗘 𝗦 𝗨 𝗟 𝗧</b> — {total}\n'
               f'{E["live"]} {cnt.get("LIVE",0)+cnt.get("KILLED",0)}  '
               f'{E["dead"]} {cnt.get("DEAD",0)}  {E["already"]} {cnt.get("ALREADY",0)}  '
               f'{E["otp"]} {cnt.get("OTP",0)}  {E["expired"]} {cnt.get("EXPIRED",0)}  '
               f'{E["error"]} {cnt.get("ERROR",0)}\n{E["killed"]} {cnt.get("KILLED",0)}  '
               f'| {E["clock"]} {utc()}')

    if feed:
        await feed.close(); return
    if prog:
        try: await prog.delete()
        except Exception: pass

    if use_file:
        body = "\n".join(flat(c, r) for c, (r, _) in zip(cards, res) if r)
        doc = BufferedInputFile(body.encode(), filename=f"results_{int(time.time())}.txt")
        return await m.answer_document(doc, caption=summary)

    head_txt = head(summary) + f'\n{E["bottom"]}\n\n'
    body = head_txt + "\n\n".join(report(c, r, amount, i)
                                 for c, (r, i) in zip(cards, res) if r)
    for part in split(body):
        await m.answer(part, disable_web_page_preview=True)