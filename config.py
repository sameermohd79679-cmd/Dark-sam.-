import os

BOT_TOKEN  = os.getenv("BOT_TOKEN", "")
ADMIN_ID   = os.getenv("ADMIN_ID", "")
ADMIN_IDS  = {int(x) for x in ADMIN_ID.replace(" ", "").split(",") if x.strip().isdigit()}
OWNER      = os.getenv("OWNER", "Samx4444")

MEMORY_ONLY = True
DATA_DIR    = "data"
BIND_IP     = ""
USE_PROXY   = True
ALLOW_DIRECT = os.getenv("ALLOW_DIRECT", "0") == "1"

WORKERS      = int(os.getenv("WORKERS", "90"))
MAX_CARDS    = int(os.getenv("MAX_CARDS", "10000"))
FILE_ABOVE   = int(os.getenv("FILE_ABOVE", "200"))
STREAM_BELOW = int(os.getenv("STREAM_BELOW", "200"))
HEDGE_MS     = int(os.getenv("HEDGE_MS", "180"))
KILL_TRIES   = int(os.getenv("KILL_TRIES", "8"))
CHK_TRIES    = int(os.getenv("CHK_TRIES", "4"))
SEND_GAP     = float(os.getenv("SEND_GAP", "0.035"))
CONN_LIMIT   = int(os.getenv("CONN_LIMIT", "1000"))
PER_HOST     = int(os.getenv("PER_HOST", "400"))
COOLDOWN     = int(os.getenv("COOLDOWN", "3"))

DEFAULT_MIN_KEYS = int(os.getenv("MIN_KEYS", "25"))
KEEP_KEYS        = 1
DEFAULT_KILL     = int(os.getenv("KILL_AMOUNT", "100"))
DEFAULT_CHK      = int(os.getenv("CHECK_AMOUNT", "50"))
POOL_CAP    = 500
KILLED_CAP  = 20000
BIN_CAP     = 5000
RETURN_URL  = "https://example.com/return"
STRIPE      = "https://api.stripe.com/v1"
PORT        = int(os.getenv("PORT", "8080"))
RENDER_URL  = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
KEEPALIVE   = 180
REVALIDATE  = 900
TIMEOUT_TOT = 20
TZ_OFFSET   = 0

PROXY_CAP    = 150
PROXY_MIN    = 15
PROXY_HEALTH = 600
PROXY_ROTATE = 604800

EMOJI = {
    "owner":"👑","bot":"🤖","live":"✅","dead":"❌","killed":"🔪","already":"♻️",
    "otp":"⚠️","error":"🛠","expired":"⌛","card":"💳","bank":"🏦","money":"💵",
    "code":"🩺","msg":"📝","link":"🔗","ms":"⏱","key":"🔑","clock":"🕒","pool":"🎯",
    "ping":"🏓","stats":"📊","harvest":"🌱","min":"📉","amt":"💵","feed":"📡",
    "allow":"✅","revoke":"🗑","block":"🚫","unblock":"🔓","id":"🆔","warn":"⚠️",
    "ok":"👍","no":"👎","bar":"▰","empty":"▱","final":"🏁","memory":"🧠",
    "shield":"🛡","lock":"🔒","admin":"⚙️","user":"👤","speed":"⚡","up":"⏳",
    "queue":"📦","file":"📄","health":"💚","mode":"🔀","broadcast":"📢",
    "start":"🚀","check":"🔄","net":"🌐","proxy":"🧅","cooldown":"⏳",
    "fresh":"🌟","quality":"💎","force":"💪","wait":"⌛","reload":"♻️",
    "sep":"┠───────────────────","top":"┏━━━━━━━━━━━━━━━━━━━",
    "bottom":"┗━━━━━━━━━━━━━━━━━━━",
}

BANNER = {
    "LIVE":    f"{EMOJI['live']} <b>𝗟 𝗜 𝗩 𝗘</b>",
    "DEAD":    f"{EMOJI['dead']} <b>𝗗 𝗘 𝗔 𝗗</b>",
    "KILLED":  f"{EMOJI['killed']} <b>𝗞 𝗜 𝗟 𝗟 𝗘 𝗗</b>",
    "ALREADY": f"{EMOJI['already']} <b>𝗔𝗟𝗥𝗘𝗔𝗗𝗬 𝗞𝗜𝗟𝗟𝗘𝗗</b>",
    "OTP":     f"{EMOJI['otp']} <b>𝗢𝗧𝗣 𝗥𝗘𝗤𝗨𝗜𝗥𝗘𝗗</b>",
    "ERROR":   f"{EMOJI['error']} <b>𝗘𝗥𝗥𝗢𝗥</b>",
    "EXPIRED": f"{EMOJI['expired']} <b>𝗘𝗫𝗣𝗜𝗥𝗘𝗗</b>",
}

TXT = {
    "generic_decline":"Generic decline","do_not_honor":"Do not honor",
    "insufficient_funds":"Insufficient funds","expired_card":"Expired card",
    "incorrect_cvc":"Incorrect CVC","incorrect_number":"Incorrect number",
    "invalid_expiry_month":"Invalid expiry month","invalid_expiry_year":"Invalid expiry year",
    "card_not_supported":"Not supported","transaction_not_allowed":"Not allowed",
    "not_permitted":"Not permitted","lost_card":"Lost card","stolen_card":"Stolen card",
    "pickup_card":"Pickup — already killed","restricted_card":"Card restricted / blocked",
    "fraudulent":"Fraud suspected","processing_error":"Processing error",
    "card_velocity_exceeded":"Limit already hit",
    "withdrawal_count_limit_exceeded":"Withdrawal limit hit",
    "call_issuer":"Call issuer","authentication_required":"3DS required",
    "approve_with_id":"Approve with ID",
}

VARIANTS = [
    {},
    {"payment_method_options[card][request_three_d_secure]": "any"},
    {"payment_method_options[card][request_three_d_secure]": "challenge"},
    {"payment_method_options[card][request_three_d_secure]": "any",
     "statement_descriptor_suffix": "KILL"},
]
BLOCKED_CODES = {"pickup_card","restricted_card","lost_card","stolen_card",
                 "card_velocity_exceeded","withdrawal_count_limit_exceeded"}
FRAUD_CODES   = {"generic_decline","do_not_honor","fraudulent","transaction_not_allowed",
                 "not_permitted","processing_error","try_again_later","approve_with_id"}
HARD_CODES    = {"incorrect_cvc","incorrect_number","invalid_expiry_month",
                 "invalid_expiry_year","expired_card","card_not_supported"}

TEST_CARD = {"type":"card","card[number]":"4242424242424242",
             "card[exp_month]":"12","card[exp_year]":"2030","card[cvc]":"123"}
FALLBACKS = ["https://api.chkr.cc/?data={card}"]