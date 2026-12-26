import asyncio
from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
import config as C, keys, storage, proxy
from harvest import harvest, ensure, validate_deep

router = Router()
E = C.EMOJI

def adm(fn):
    async def w(m: Message, *a, **k):
        if not storage.is_admin(m.from_user.id):
            return await m.answer(f'{E["lock"]} Admin only')
        return await fn(m, *a, **k)
    return w

@router.message(Command("fill"))
@adm
async def h_fill(m: Message):
    x = await m.answer(f'{E["harvest"]} Fresh keys harvest (deep quality)...')
    n = await harvest(80, deep=True)
    await x.edit_text(f'{E["ok"]} +{n} quality keys\n{E["key"]} Alive: {len(keys.alive())}/{storage.MIN_KEYS}')

@router.message(Command("reval"))
@adm
async def h_reval(m: Message):
    x = await m.answer(f'{E["check"]} Deep re-validating...')
    pool = [k for k in keys.KEYS if k["alive"]]
    res = await asyncio.gather(*(validate_deep(k["key"]) for k in pool)) if pool else []
    drop = 0
    for k, ok in zip(pool, res):
        if not ok: k["alive"] = False; drop += 1
    keys.prune()
    await x.edit_text(f'{E["check"]} {drop} dead removed\n{E["key"]} Alive: {len(keys.alive())}')

@router.message(Command("revoke"))
@adm
async def h_revoke(m: Message, cmd: CommandObject):
    arg = (cmd.args or "").strip()
    if arg:
        try: uid = int(arg)
        except Exception: return await m.answer(f'{E["warn"]} /revoke 123')
        storage.ALLOWED.discard(uid)
        return await m.answer(f'{E["revoke"]} {uid} access removed')
    x = await m.answer(f'{E["revoke"]} Pool flush — 1 best rakh raha hun, baaki fresh...')
    keys.wipe(keep=C.KEEP_KEYS)
    n = await harvest(120, deep=True)
    await x.edit_text(f'{E["fresh"]} Fresh pool ready\n{E["harvest"]} +{n} new keys\n'
                      f'{E["key"]} Alive: {len(keys.alive())}/{storage.MIN_KEYS}')

@router.message(Command("proxy"))
@adm
async def h_proxy(m: Message):
    await m.answer(f'{E["proxy"]} <b>Proxy</b>\nCurrent: <code>{proxy.show()}</code>\n'
                   f'Pool: {len(proxy.POOL)} ({len(proxy.healthy())} healthy)\n'
                   f'{E["net"]} Mode: strict (real IP hidden)')

@router.message(Command("iprotate"))
@adm
async def h_iprotate(m: Message):
    x = await m.answer(f'{E["reload"]} IP rotate ho raha hai...')
    n = await proxy.force_rotate()
    await x.edit_text(f'{E["net"]} Rotated\n{E["proxy"]} {proxy.show()}\n{E["ok"]} +{n} new proxies')

@router.message(Command("min"))
@adm
async def h_min(m: Message, cmd: CommandObject):
    try: storage.MIN_KEYS = max(3, min(200, int(cmd.args)))
    except Exception: return await m.answer(f'{E["warn"]} /min 25')
    await m.answer(f'{E["pool"]} Min: {storage.MIN_KEYS}')
    if len(keys.alive()) < storage.MIN_KEYS: asyncio.create_task(ensure(storage.MIN_KEYS))

@router.message(Command("amt"))
@adm
async def h_amt(m: Message, cmd: CommandObject):
    try:
        a = round(float(cmd.args.replace("$","")) * 100); assert 50 <= a <= 50000
    except Exception: return await m.answer(f'{E["warn"]} /amt 1')
    p = storage.prof(m.from_user.id); p.kill = a
    await m.answer(f'{E["money"]} Kill amount: ${a/100:.2f}')

@router.message(Command("live"))
@adm
async def h_live(m: Message):
    p = storage.prof(m.from_user.id); p.live = not p.live
    await m.answer(f'{E["feed"]} Feed: {"🟢 on" if p.live else "🔴 off"}')

@router.message(Command("mode"))
@adm
async def h_mode(m: Message, cmd: CommandObject):
    v = (cmd.args or "").strip().lower()
    if v not in ("open","closed"): return await m.answer(f'{E["mode"]} /mode open | closed')
    storage.MODE = v
    await m.answer(f'{E["mode"]} Mode: <b>{v}</b>')

@router.message(Command("allow"))
@adm
async def h_allow(m: Message, cmd: CommandObject):
    arg = (cmd.args or "").strip().lstrip("@")
    uid = int(arg) if arg.isdigit() else storage.resolve(arg)
    if not uid: return await m.answer(f'{E["warn"]} /allow 123 ya /allow @user')
    storage.ALLOWED.add(uid); storage.BLOCKED.discard(uid)
    storage.BLOCKED_NAMES.discard(arg.lower())
    await m.answer(f'{E["allow"]} {uid} allowed')

@router.message(Command("block"))
@adm
async def h_block(m: Message, cmd: CommandObject):
    arg = (cmd.args or "").strip()
    uid = None; uname = None
    if m.reply_to_message:
        uid = m.reply_to_message.from_user.id
        uname = m.reply_to_message.from_user.username
    elif arg:
        if arg.lstrip("@").isdigit(): uid = int(arg.lstrip("@"))
        else:
            uname = arg.lstrip("@").lower()
            uid = storage.resolve(uname)
    if not uid and not uname:
        return await m.answer(f'{E["warn"]} /block @user | 123 | reply')
    if uid: storage.BLOCKED.add(uid)
    if uname: storage.BLOCKED_NAMES.add(uname.lower())
    await m.answer(f'{E["block"]} Blocked: {("@"+uname) if uname else uid}')
    if uid:
        try: await m.bot.send_message(uid, f'{E["block"]} Tumhe block kar diya gaya')
        except Exception: pass

@router.message(Command("unblock"))
@adm
async def h_unblock(m: Message, cmd: CommandObject):
    arg = (cmd.args or "").strip()
    if not arg: return await m.answer(f'{E["warn"]} /unblock @user | 123')
    if arg.lstrip("@").isdigit(): storage.BLOCKED.discard(int(arg.lstrip("@")))
    else:
        storage.BLOCKED_NAMES.discard(arg.lstrip("@").lower())
        u = storage.resolve(arg)
        if u: storage.BLOCKED.discard(u)
    await m.answer(f'{E["unblock"]} Unblocked: {arg}')

@router.message(Command("blocked"))
@adm
async def h_blocked(m: Message):
    if not storage.BLOCKED and not storage.BLOCKED_NAMES:
        return await m.answer(f'{E["ok"]} Koi blocked nahi')
    out = [f'{E["block"]} <b>Blocked</b>']
    for u in list(storage.BLOCKED)[:50]: out.append(f'• <code>{u}</code>')
    for n in list(storage.BLOCKED_NAMES)[:50]: out.append(f'• @{n}')
    await m.answer("\n".join(out))

@router.message(Command("user"))
@adm
async def h_user(m: Message, cmd: CommandObject):
    arg = (cmd.args or "").strip().lstrip("@")
    uid = int(arg) if arg.isdigit() else storage.resolve(arg)
    if not uid: return await m.answer(f'{E["warn"]} /user @name | 123')
    p = storage.PROFILES.get(uid)
    if not p: return await m.answer(f'{E["no"]} No data')
    await m.answer(f'{E["user"]} <code>{uid}</code> @{p.username or "—"}\n'
                   f'{E["memory"]} Killed: {len(p.killed)}\n'
                   f'{E["stats"]} Checked: {p.stats["checked"]}')

@router.message(Command("health"))
@adm
async def h_health(m: Message):
    await m.answer(f'{E["health"]} <b>OK</b>\n{E["proxy"]} {proxy.show()}\n'
                   f'{E["key"]} Pool: {len(keys.alive())}/{storage.MIN_KEYS}\n'
                   f'{E["net"]} Proxies: {len(proxy.healthy())}\n'
                   f'{E["user"]} Users: {len(storage.PROFILES)}\n{E["up"]} {storage.uptime()}')

@router.message(Command("broadcast"))
@adm
async def h_broadcast(m: Message, cmd: CommandObject):
    if not cmd.args: return await m.answer(f'{E["warn"]} /broadcast text')
    ok = bad = 0
    for uid in list(storage.PROFILES):
        try: await m.bot.send_message(uid, f'{E["broadcast"]} {cmd.args}'); ok += 1
        except Exception: bad += 1
        await asyncio.sleep(0.05)
    await m.answer(f'{E["ok"]} {ok} sent, {bad} fail')