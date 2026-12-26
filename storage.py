import time
import config as C

E = C.EMOJI

class Profile:
    __slots__ = ("uid","name","username","killed","stats","kill","chk","live","last")
    def __init__(s, uid, name="", username=""):
        s.uid=uid; s.name=name; s.username=username
        s.killed=set(); s.live=False; s.last=0.0
        s.kill=C.DEFAULT_KILL; s.chk=C.DEFAULT_CHK
        s.stats={"checked":0,"live":0,"dead":0,"killed":0,"already":0,"ms":0,"n":0}
    def remember(s, pan):
        s.killed.add(pan)
        if len(s.killed) > C.KILLED_CAP:
            s.killed = set(list(s.killed)[-C.KILLED_CAP:])

PROFILES: dict[int, Profile] = {}
BLOCKED: set[int] = set()
BLOCKED_NAMES: set[str] = set()
ALLOWED: set[int] = set()
NAMES: dict[str, int] = {}
MODE = "open"
MIN_KEYS = C.DEFAULT_MIN_KEYS
START = time.time()

def prof(uid, name="", username=""):
    if uid not in PROFILES: PROFILES[uid] = Profile(uid, name, username)
    p = PROFILES[uid]
    if name: p.name = name
    if username:
        p.username = username
        NAMES[username.lower()] = uid
    return p

def touch(u):
    p = prof(u.id, u.first_name or "", u.username or "")
    p.last = time.time()
    return p

def is_admin(u): return u in C.ADMIN_IDS

def gate(u, username=""):
    if u in BLOCKED or (username and username.lower() in BLOCKED_NAMES):
        return f"{E['block']} Tumhe block kar diya gaya hai"
    if MODE == "closed" and not is_admin(u) and u not in ALLOWED:
        return f"{E['lock']} Bot abhi closed hai. Admin se /allow karwao"
    return None

def cool(u):
    p = PROFILES.get(u)
    if not p: return 0
    left = C.COOLDOWN - (time.time() - p.last)
    return int(left) + 1 if left > 0 else 0

def resolve(name):
    return NAMES.get(name.lower().lstrip("@"))

def uptime():
    s = int(time.time() - START)
    return f"{s//3600}h {(s%3600)//60}m {s%60}s"