-- coding: utf-8 --
"""
Adopt Me & MM2 Shop + Upgrader — Telegram-бот + Mini App + адмінка (весь проєкт в одному файлі).
Це самодостатній bot.py: при першому запуску він сам розпаковує всі файли проєкту
в папку shopbot/ (поруч із ним) і запускає бота. Наступні запуски просто стартують бота.
Свої правки в shopbot/ та базу data/ він НЕ перезаписує.
Потрібні змінні середовища (або файл shopbot/.env):
BOT_TOKEN, ADMIN_ID, WEBAPP_URL (HTTPS), PORT (необов'язково)
Залежності: див. requirements.txt
Запуск: python bot.py
"""
import os
import runpy
import sys
from pathlib import Path
ROOT = Path(file).resolve().parent
APP = ROOT / "shopbot"
P = "#|"
def extract():
lines = Path(file).read_text(encoding="utf-8").splitlines()
cur, buf, n = None, [], 0
for ln in lines:
if not ln.startswith(P):
continue
body = ln[len(P):]
if cur is None and body.startswith("@@FILE "):
cur, buf = body[7:].strip(), []
elif cur is not None and body == "@@END":
p = ROOT / cur
if not p.exists():
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(buf) + "\n", encoding="utf-8")
n += 1
cur = None
elif cur is not None:
buf.append(body)
return n
def main():
if not (APP / "bot.py").exists():
print("Перший запуск: розпаковую файли проєкту...")
print("Створено файлів:", extract())
os.chdir(APP)
sys.path.insert(0, str(APP))
runpy.run_path(str(APP / "bot.py"), run_name="main")
if name == "main":
main()
#|@@FILE shopbot/requirements.txt
#|aiogram>=3.13,<4
#|aiohttp>=3.9
#|aiosqlite>=0.20
#|@@END
#|@@FILE shopbot/.env.example
#|BOT_TOKEN=123456:ABC-токен-від-BotFather
#|ADMIN_ID=123456789
#|WEBAPP_URL=https://your-domain.com
#|PORT=8080
#|DEV=0
#|@@END
#|@@FILE shopbot/README.md
#|# Adopt Me & MM2 Shop + Upgrader — Telegram-бот + Mini App
#|
#|## Що всередині
#|- ⁠bot.py⁠ — бот (aiogram 3): каталог, кошик, оформлення, чек, інвентар, виведення, адмін-команди (⁠/admin⁠, ⁠/upgrader⁠, ⁠/grant⁠)
#|- ⁠server.py⁠ — веб-сервер (aiohttp): міні-апка + API апгрейдера/інвентаря + API адмінки
#|- ⁠db.py⁠, ⁠services.py⁠, ⁠seed.py⁠, ⁠config.py⁠ — база SQLite, логіка замовлень і чесного апгрейдера, стартові дані/тексти
#|- ⁠webapp/⁠ — Mini App (⁠index.html⁠, ⁠style.css⁠, ⁠app.js⁠, ⁠effects.js⁠) та адмінка (⁠admin.html⁠, ⁠admin.js⁠)
#|
#|## Чесний апгрейдер (Provably Fair)
#|- Формула шансу: ⁠chance = min(max_chance, (stake_value / target_price) * (1 - house_edge))⁠.
#|- До гри гравцю видається ⁠server_seed_hash⁠ (SHA-256 від ⁠server_seed⁠), а після гри розкривається ⁠server_seed⁠ + ⁠client_seed⁠ + ⁠nonce⁠, щоб результат можна було перевірити.
#|- Управління в адмінці (вкладка ⁠🎰 Апгрейдер⁠), у ⁠/admin⁠ бота та командою ⁠/upgrader on|off⁠.
#|@@END
#|@@FILE shopbot/config.py
#|"""Налаштування проєкту. Значення беруться зі змінних середовища або з файлу .env"""
#|import os
#|from pathlib import Path
#|
#|BASE = Path(file).resolve().parent
#|_env = BASE / ".env"
#|if _env.exists():
#|    for _line in _env.read_text(encoding="utf-8").splitlines():
#|        _line = _line.strip()
#|        if _line and not _line.startswith("#") and "=" in _line:
#|            _k, _v = _line.split("=", 1)
#|            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
#|
#|BOT_TOKEN = os.getenv("BOT_TOKEN", "")
#|ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or 0)          # твій Telegram ID (єдиний адмін)
#|WEBAPP_URL = os.getenv("WEBAPP_URL", "").rstrip("/")      # https://твій-домен (HTTPS обовʼязково)
#|HOST = os.getenv("HOST", "0.0.0.0")
#|PORT = int(os.getenv("PORT", "8080"))
#|DEV = os.getenv("DEV", "0") == "1"                        # DEV=1 вимикає перевірку initData (лише для тестів!)
#|
#|DATA_DIR = BASE / "data"
#|DB_PATH = DATA_DIR / "shop.db"
#|UPLOAD_DIR = DATA_DIR / "uploads"
#|WEBAPP_DIR = BASE / "webapp"
#|MAX_UPLOAD_MB = 8
#|LANGS = ("uk", "ru")
#|ALLOWED_IMG = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
#|@@END
#|@@FILE shopbot/db.py
#|"""Робота з SQLite (aiosqlite): схема, початкове наповнення, усі запити."""
#|import asyncio
#|import json
#|import time
#|import aiosqlite
#|
#|import config
#|import seed
#|
#|_db: aiosqlite.Connection | None = None
#|_db_lock = asyncio.Lock()
#|_settings: dict | None = None
#|_texts: dict | None = None
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
#|CREATE TABLE IF NOT EXISTS texts (key TEXT PRIMARY KEY, grp TEXT, uk TEXT, ru TEXT);
#|CREATE TABLE IF NOT EXISTS users (
#|    id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, lang TEXT DEFAULT 'uk',
#|    joined INTEGER, last_seen INTEGER, banned INTEGER DEFAULT 0, upg_banned INTEGER DEFAULT 0,
#|    age_verified INTEGER DEFAULT 0,
#|    orders_count INTEGER DEFAULT 0, spent REAL DEFAULT 0, ref_by INTEGER, roblox_nick TEXT DEFAULT ''
#|);
#|CREATE TABLE IF NOT EXISTS products (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, game TEXT, category TEXT, name TEXT,
#|    desc_uk TEXT DEFAULT '', desc_ru TEXT DEFAULT '', price REAL DEFAULT 0, old_price REAL DEFAULT 0,
#|    photo TEXT DEFAULT '', rarity TEXT DEFAULT 'common', variant TEXT DEFAULT 'normal',
#|    fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0, stock INTEGER DEFAULT 0,
#|    active INTEGER DEFAULT 1, hot INTEGER DEFAULT 0, sort INTEGER DEFAULT 0,
#|    views INTEGER DEFAULT 0, sold INTEGER DEFAULT 0, created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS cart (user_id INTEGER, product_id INTEGER, qty INTEGER, PRIMARY KEY (user_id, product_id));
#|CREATE TABLE IF NOT EXISTS favs (user_id INTEGER, product_id INTEGER, PRIMARY KEY (user_id, product_id));
#|CREATE TABLE IF NOT EXISTS orders (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, items TEXT, subtotal REAL, discount REAL,
#|    total REAL, promo TEXT DEFAULT '', status TEXT DEFAULT 'new', payment_id INTEGER, payment_title TEXT DEFAULT '',
#|    roblox_nick TEXT DEFAULT '', comment TEXT DEFAULT '', receipt TEXT DEFAULT '', source TEXT DEFAULT 'bot',
#|    to_inventory INTEGER DEFAULT 0,
#|    created INTEGER, updated INTEGER, admin_note TEXT DEFAULT ''
#|);
#|CREATE TABLE IF NOT EXISTS payments (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, details TEXT, note TEXT DEFAULT '',
#|    active INTEGER DEFAULT 1, sort INTEGER DEFAULT 0
#|);
#|CREATE TABLE IF NOT EXISTS promos (
#|    code TEXT PRIMARY KEY, percent REAL DEFAULT 0, fixed REAL DEFAULT 0, uses_left INTEGER DEFAULT -1,
#|    min_total REAL DEFAULT 0, active INTEGER DEFAULT 1, created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS banners (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, emoji TEXT DEFAULT '🎁', title_uk TEXT, title_ru TEXT,
#|    text_uk TEXT, text_ru TEXT, link_game TEXT DEFAULT '', active INTEGER DEFAULT 1, sort INTEGER DEFAULT 0
#|);
#|CREATE TABLE IF NOT EXISTS reviews (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER, order_id INTEGER,
#|    rating INTEGER, text TEXT, created INTEGER, visible INTEGER DEFAULT 1
#|);
#|CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, actor INTEGER, action TEXT, details TEXT);
#|CREATE TABLE IF NOT EXISTS inventory (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER,
#|    item_name TEXT, game TEXT DEFAULT 'adopt', category TEXT DEFAULT 'pet',
#|    photo TEXT DEFAULT '', rarity TEXT DEFAULT 'common', variant TEXT DEFAULT 'normal',
#|    fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0, value REAL DEFAULT 0,
#|    source TEXT DEFAULT 'grant', status TEXT DEFAULT 'available',
#|    roblox_nick TEXT DEFAULT '', created INTEGER, updated INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS upgrader_seeds (
#|    user_id INTEGER PRIMARY KEY,
#|    server_seed TEXT NOT NULL,
#|    server_seed_hash TEXT NOT NULL,
#|    client_seed TEXT NOT NULL,
#|    nonce INTEGER DEFAULT 0,
#|    updated INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS upgrader_games (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT,
#|    user_id INTEGER,
#|    username TEXT DEFAULT '',
#|    first_name TEXT DEFAULT '',
#|    input_items TEXT NOT NULL,
#|    target_product_id INTEGER,
#|    target_name TEXT NOT NULL,
#|    target_photo TEXT DEFAULT '',
#|    target_game TEXT DEFAULT 'adopt',
#|    target_category TEXT DEFAULT 'pet',
#|    target_rarity TEXT DEFAULT 'common',
#|    target_variant TEXT DEFAULT 'normal',
#|    target_fly INTEGER DEFAULT 0,
#|    target_ride INTEGER DEFAULT 0,
#|    stake_value REAL NOT NULL,
#|    target_value REAL NOT NULL,
#|    house_edge REAL NOT NULL,
#|    chance REAL NOT NULL,
#|    multiplier REAL NOT NULL,
#|    roll REAL NOT NULL,
#|    won INTEGER NOT NULL,
#|    profit REAL NOT NULL,
#|    server_seed TEXT NOT NULL,
#|    server_seed_hash TEXT NOT NULL,
#|    client_seed TEXT NOT NULL,
#|    nonce INTEGER NOT NULL,
#|    created INTEGER
#|);
#|CREATE INDEX IF NOT EXISTS idx_products_game ON products(game, active);
#|CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
#|CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
#|CREATE INDEX IF NOT EXISTS idx_inv_user_status ON inventory(user_id, status);
#|CREATE INDEX IF NOT EXISTS idx_upg_user_created ON upgrader_games(user_id, created);
#|CREATE INDEX IF NOT EXISTS idx_upg_created ON upgrader_games(created DESC);
#|"""
#|
#|
#|def now() -> int:
#|    return int(time.time())
#|
#|
#|async def _ensure_migrations():
#|    cols_users = {r["name"] for r in await fetchall("PRAGMA table_info(users)")}
#|    if "upg_banned" not in cols_users:
#|        await _db.execute("ALTER TABLE users ADD COLUMN upg_banned INTEGER DEFAULT 0")
#|    if "age_verified" not in cols_users:
#|        await _db.execute("ALTER TABLE users ADD COLUMN age_verified INTEGER DEFAULT 0")
#|    cols_orders = {r["name"] for r in await fetchall("PRAGMA table_info(orders)")}
#|    if "to_inventory" not in cols_orders:
#|        await _db.execute("ALTER TABLE orders ADD COLUMN to_inventory INTEGER DEFAULT 0")
#|    await _db.commit()
#|
#|
#|async def init():
#|    global _db
#|    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
#|    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
#|    _db = await aiosqlite.connect(config.DB_PATH)
#|    _db.row_factory = aiosqlite.Row
#|    await _db.execute("PRAGMA journal_mode=WAL")
#|    await _db.execute("PRAGMA foreign_keys=ON")
#|    await _db.executescript(SCHEMA)
#|    await _ensure_migrations()
#|    await _db.commit()
#|    await _seed()
#|
#|
#|async def close():
#|    global _db
#|    if _db:
#|        await _db.close()
#|        _db = None
#|
#|
#|async def fetchall(sql, params=()):
#|    async with _db_lock:
#|        async with _db.execute(sql, params) as cur:
#|            return [dict(r) for r in await cur.fetchall()]
#|
#|
#|async def fetchone(sql, params=()):
#|    async with _db_lock:
#|        async with _db.execute(sql, params) as cur:
#|            r = await cur.fetchone()
#|            return dict(r) if r else None
#|
#|
#|async def execute(sql, params=()):
#|    async with _db_lock:
#|        cur = await db.execute(sql, params)
#|        await db.commit()
#|        return cur.lastrowid
#|
#|
#|async def seed():
#|    for k, v in seed.DEFAULT_SETTINGS.items():
#|        await execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    for k, (grp, uk, ru) in seed.TEXTS.items():
#|        await execute("INSERT OR IGNORE INTO texts(key,grp,uk,ru) VALUES(?,?,?,?)", (k, grp, uk, ru))
#|    if not await fetchone("SELECT id FROM products LIMIT 1"):
#|        for i, p in enumerate(seed.DEMO_PRODUCTS):
#|            await execute(
#|                "INSERT INTO products(game,category,name,desc_uk,desc_ru,price,old_price,rarity,variant,fly,ride,stock,hot,sort,created)"
#|                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (p, i, now()))
#|        for i, b in enumerate(seed.DEMO_BANNERS):
#|            await execute("INSERT INTO banners(emoji,title_uk,title_ru,text_uk,text_ru,link_game,sort) VALUES(?,?,?,?,?,?,?)", (b, i))
#|        for i, p in enumerate(seed.DEMO_PAYMENTS):
#|            await execute("INSERT INTO payments(title,details,note,sort) VALUES(?,?,?,?)", (p, i))
#|
#|
#|# ───────────── налаштування ─────────────
#|async def settings(refresh=False) -> dict:
#|    global _settings
#|    if _settings is None or refresh:
#|        _settings = {r["key"]: r["value"] for r in await fetchall("SELECT key,value FROM settings")}
#|    return _settings
#|
#|
#|async def setting(key, default=""):
#|    return (await settings()).get(key, default)
#|
#|
#|async def set_settings(values: dict):
#|    for k, v in values.items():
#|        if k in seed.DEFAULT_SETTINGS:
#|            await execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, str(v)))
#|    await settings(refresh=True)
#|
#|
#|async def public_settings() -> dict:
#|    s = await settings()
#|    return {k: s.get(k, "") for k in seed.PUBLIC_SETTINGS}
#|
#|
#|# ───────────── тексти ─────────────
#|async def texts(refresh=False) -> dict:
#|    global _texts
#|    if _texts is None or refresh:
#|        rows = await fetchall("SELECT key,uk,ru FROM texts")
#|        _texts = {"uk": {r["key"]: r["uk"] for r in rows}, "ru": {r["key"]: r["ru"] for r in rows}}
#|    return _texts
#|
#|
#|async def t(key: str, lang: str = "uk", kw) -> str:
#|    tx = await texts()
#|    lang = lang if lang in config.LANGS else "uk"
#|    s = tx[lang].get(key) or tx["uk"].get(key) or key
#|    try:
#|        return s.format(kw) if kw else s
#|    except (KeyError, IndexError, ValueError):
#|        return s
#|
#|
#|async def all_texts():
#|    return await fetchall("SELECT key,grp,uk,ru FROM texts ORDER BY grp,key")
#|
#|
#|async def set_text(key, uk, ru):
#|    await execute("INSERT INTO texts(key,grp,uk,ru) VALUES(?,'custom',?,?) ON CONFLICT(key) DO UPDATE SET uk=excluded.uk, ru=excluded.ru", (key, uk, ru))
#|    await texts(refresh=True)
#|
#|
#|async def reset_text(key):
#|    if key in seed.TEXTS:
#|        _, uk, ru = seed.TEXTS[key]
#|        await execute("UPDATE texts SET uk=?, ru=? WHERE key=?", (uk, ru, key))
#|        await texts(refresh=True)
#|
#|
#|# ───────────── користувачі ─────────────
#|async def upsert_user(uid, username, first_name, ref_by=None):
#|    u = await fetchone("SELECT * FROM users WHERE id=?", (uid,))
#|    ts = now()
#|    if u:
#|        await execute("UPDATE users SET username=?, first_name=?, last_seen=? WHERE id=?", (username or "", first_name or "", ts, uid))
#|        u.update(username=username or "", first_name=first_name or "")
#|        return u, False
#|    lang = await setting("default_lang", "uk")
#|    if ref_by == uid:
#|        ref_by = None
#|    await execute("INSERT INTO users(id,username,first_name,lang,joined,last_seen,ref_by) VALUES(?,?,?,?,?,?,?)",
#|                  (uid, username or "", first_name or "", lang, ts, ts, ref_by))
#|    return await fetchone("SELECT * FROM users WHERE id=?", (uid,)), True
#|
#|
#|async def get_user(uid):
#|    return await fetchone("SELECT * FROM users WHERE id=?", (uid,))
#|
#|
#|async def set_lang(uid, lang):
#|    if lang in config.LANGS:
#|        await execute("UPDATE users SET lang=? WHERE id=?", (lang, uid))
#|
#|
#|async def set_nick(uid, nick):
#|    await execute("UPDATE users SET roblox_nick=? WHERE id=?", (nick[:40], uid))
#|
#|
#|async def set_banned(uid, banned):
#|    await execute("UPDATE users SET banned=? WHERE id=?", (1 if banned else 0, uid))
#|
#|
#|async def set_upg_banned(uid, banned):
#|    await execute("UPDATE users SET upg_banned=? WHERE id=?", (1 if banned else 0, uid))
#|
#|
#|async def set_age_verified(uid, verified=True):
#|    await execute("UPDATE users SET age_verified=? WHERE id=?", (1 if verified else 0, uid))
#|
#|
#|async def list_users(q="", limit=100, offset=0):
#|    if q:
#|        like = f"%{q}%"
#|        return await fetchall("SELECT * FROM users WHERE username LIKE ? OR first_name LIKE ? OR CAST(id AS TEXT)=? ORDER BY last_seen DESC LIMIT ? OFFSET ?",
#|                              (like, like, q, limit, offset))
#|    return await fetchall("SELECT * FROM users ORDER BY last_seen DESC LIMIT ? OFFSET ?", (limit, offset))
#|
#|
#|async def all_user_ids(lang=None):
#|    if lang:
#|        rows = await fetchall("SELECT id FROM users WHERE banned=0 AND lang=?", (lang,))
#|    else:
#|        rows = await fetchall("SELECT id FROM users WHERE banned=0")
#|    return [r["id"] for r in rows]
#|
#|
#|# ───────────── товари ─────────────
#|async def list_products(game=None, q=None, rarity=None, category=None, variant=None, sort="new",
#|                        only_active=True, in_stock=False, hot=False, ids=None, limit=60, offset=0):
#|    where, args = [], []
#|    if only_active:
#|        where.append("active=1")
#|    if game:
#|        where.append("game=?"); args.append(game)
#|    if q:
#|        where.append("(name LIKE ? OR desc_uk LIKE ? OR desc_ru LIKE ?)"); args += [f"%{q}%"] * 3
#|    if rarity:
#|        where.append("rarity=?"); args.append(rarity)
#|    if category:
#|        where.append("category=?"); args.append(category)
#|    if variant:
#|        where.append("variant=?"); args.append(variant)
#|    if in_stock:
#|        where.append("stock<>0")
#|    if hot:
#|        where.append("hot=1")
#|    if ids is not None:
#|        if not ids:
#|            return [], 0
#|        where.append(f"id IN ({','.join('?' * len(ids))})"); args += list(ids)
#|    order = {
#|        "new": "id DESC", "price_asc": "price ASC", "price_desc": "price DESC",
#|        "popular": "sold DESC, views DESC", "manual": "sort ASC, id DESC",
#|    }.get(sort, "id DESC")
#|    w = (" WHERE " + " AND ".join(where)) if where else ""
#|    total = (await fetchone(f"SELECT COUNT() c FROM products{w}", args))["c"]
#|    rows = await fetchall(f"SELECT * FROM products{w} ORDER BY (stock=0) ASC, {order} LIMIT ? OFFSET ?", (args, limit, offset))
#|    return rows, total
#|
#|
#|async def get_product(pid):
#|    return await fetchone("SELECT * FROM products WHERE id=?", (pid,))
#|
#|
#|async def save_product(data: dict) -> int:
#|    fields = ["game", "category", "name", "desc_uk", "desc_ru", "price", "old_price", "photo", "rarity", "variant",
#|              "fly", "ride", "stock", "active", "hot", "sort"]
#|    vals = {f: data.get(f) for f in fields if f in data}
#|    for f in ("price", "old_price"):
#|        if f in vals:
#|            vals[f] = float(vals[f] or 0)
#|    for f in ("fly", "ride", "stock", "active", "hot", "sort"):
#|        if f in vals:
#|            vals[f] = int(vals[f] or 0)
#|    pid = data.get("id")
#|    if pid:
#|        sets = ", ".join(f"{k}=?" for k in vals)
#|        await execute(f"UPDATE products SET {sets} WHERE id=?", (vals.values(), pid))
#|        return int(pid)
#|    vals["created"] = now()
#|    cols = ", ".join(vals)
#|    return await execute(f"INSERT INTO products({cols}) VALUES({','.join('?' * len(vals))})", tuple(vals.values()))
#|
#|
#|async def delete_product(pid):
#|    await execute("DELETE FROM products WHERE id=?", (pid,))
#|    await execute("DELETE FROM cart WHERE product_id=?", (pid,))
#|    await execute("DELETE FROM favs WHERE product_id=?", (pid,))
#|
#|
#|async def add_view(pid):
#|    await execute("UPDATE products SET views=views+1 WHERE id=?", (pid,))
#|
#|
#|async def change_stock(pid, delta):
#|    """Змінює залишок; для безлімітних (-1) нічого не робить."""
#|    await execute("UPDATE products SET stock=MAX(0, stock+?) WHERE id=? AND stock>=0", (delta, pid))
#|
#|
#|# ───────────── кошик, обране ─────────────
#|async def cart_get(uid):
#|    return await fetchall("SELECT c.qty, p. FROM cart c JOIN products p ON p.id=c.product_id WHERE c.user_id=? AND p.active=1 ORDER BY p.id", (uid,))
#|
#|
#|async def cart_set(uid, pid, qty):
#|    if qty <= 0:
#|        await execute("DELETE FROM cart WHERE user_id=? AND product_id=?", (uid, pid))
#|    else:
#|        await execute("INSERT INTO cart(user_id,product_id,qty) VALUES(?,?,?) ON CONFLICT(user_id,product_id) DO UPDATE SET qty=excluded.qty", (uid, pid, qty))
#|
#|
#|async def cart_qty(uid, pid) -> int:
#|    r = await fetchone("SELECT qty FROM cart WHERE user_id=? AND product_id=?", (uid, pid))
#|    return r["qty"] if r else 0
#|
#|
#|async def cart_clear(uid):
#|    await execute("DELETE FROM cart WHERE user_id=?", (uid,))
#|
#|
#|async def fav_toggle(uid, pid) -> bool:
#|    if await fetchone("SELECT 1 FROM favs WHERE user_id=? AND product_id=?", (uid, pid)):
#|        await execute("DELETE FROM favs WHERE user_id=? AND product_id=?", (uid, pid))
#|        return False
#|    await execute("INSERT INTO favs(user_id,product_id) VALUES(?,?)", (uid, pid))
#|    return True
#|
#|
#|async def fav_ids(uid):
#|    return [r["product_id"] for r in await fetchall("SELECT product_id FROM favs WHERE user_id=?", (uid,))]
#|
#|
#|# ───────────── інвентар ─────────────
#|async def add_inventory_item(uid: int, p: dict, source: str = "grant", value: float | None = None) -> int:
#|    ts = now()
#|    val = float(p.get("price") or 0) if value is None else float(value)
#|    item_name = p.get("item_name") or p.get("name") or "Item"
#|    return await execute(
#|        "INSERT INTO inventory(user_id,product_id,item_name,game,category,photo,rarity,variant,fly,ride,value,source,status,created,updated)"
#|        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
#|        (uid, p.get("product_id") or p.get("id"), item_name, p.get("game") or "adopt", p.get("category") or "pet",
#|         p.get("photo") or "", p.get("rarity") or "common", p.get("variant") or "normal",
#|         int(p.get("fly") or 0), int(p.get("ride") or 0), val, source, "available", ts, ts)
#|    )
#|
#|
#|async def user_inventory(uid: int, statuses=("available", "withdrawing"), limit=100):
#|    ph = ",".join("?" * len(statuses))
#|    return await fetchall(
#|        f"SELECT * FROM inventory WHERE user_id=? AND status IN ({ph}) ORDER BY id DESC LIMIT ?",
#|        (uid, statuses, limit)
#|    )
#|
#|
#|async def get_inventory_item(iid: int):
#|    return await fetchone("SELECT * FROM inventory WHERE id=?", (iid,))
#|
#|
#|async def consume_inventory_items(uid: int, item_ids: list[int]) -> list[dict]:
#|    if not item_ids:
#|        return []
#|    uniq_ids = list(dict.fromkeys(int(x) for x in item_ids if int(x) > 0))
#|    if not uniq_ids:
#|        return []
#|    async with _db_lock:
#|        ph = ",".join("?" * len(uniq_ids))
#|        async with _db.execute(
#|            f"SELECT * FROM inventory WHERE user_id=? AND status='available' AND id IN ({ph}) ORDER BY id ASC",
#|            (uid, uniq_ids)
#|        ) as cur:
#|            rows = [dict(r) for r in await cur.fetchall()]
#|        if len(rows) != len(uniq_ids):
#|            return []
#|        ts = now()
#|        await _db.execute(
#|            f"UPDATE inventory SET status='upgraded', updated=? WHERE user_id=? AND status='available' AND id IN ({ph})",
#|            (ts, uid, uniq_ids)
#|        )
#|        await _db.commit()
#|        return rows
#|
#|
#|async def request_withdraw_inventory(uid: int, item_id: int, nick: str) -> dict | None:
#|    item = await fetchone("SELECT * FROM inventory WHERE id=? AND user_id=? AND status='available'", (item_id, uid))
#|    if not item:
#|        return None
#|    ts = now()
#|    await execute(
#|        "UPDATE inventory SET status='withdrawing', roblox_nick=?, updated=? WHERE id=?",
#|        (nick[:40], ts, item_id)
#|    )
#|    return await get_inventory_item(item_id)
#|
#|
#|async def set_withdraw_status(item_id: int, new_status: str) -> dict | None:
#|    item = await get_inventory_item(item_id)
#|    if not item:
#|        return None
#|    await execute("UPDATE inventory SET status=?, updated=? WHERE id=?", (new_status, now(), item_id))
#|    return await get_inventory_item(item_id)
#|
#|
#|async def list_withdraw_requests(limit=50):
#|    return await fetchall(
#|        "SELECT inv., u.username, u.first_name FROM inventory inv LEFT JOIN users u ON u.id=inv.user_id"
#|        " WHERE inv.status='withdrawing' ORDER BY inv.updated ASC LIMIT ?",
#|        (limit,)
#|    )
#|
#|
#|# ───────────── замовлення ─────────────
#|async def create_order_row(uid, items, subtotal, discount, total, promo, payment, nick, comment, source, to_inventory=0) -> int:
#|    ts = now()
#|    return await execute(
#|        "INSERT INTO orders(user_id,items,subtotal,discount,total,promo,status,payment_id,payment_title,roblox_nick,comment,source,to_inventory,created,updated)"
#|        " VALUES(?,?,?,?,?,?,'new',?,?,?,?,?,?,?,?)",
#|        (uid, json.dumps(items, ensure_ascii=False), subtotal, discount, total, promo or "",
#|         payment["id"], payment["title"], nick, comment or "", source, 1 if to_inventory else 0, ts, ts))
#|
#|
#|async def get_order(oid):
#|    o = await fetchone("SELECT * FROM orders WHERE id=?", (oid,))
#|    if o:
#|        o["items"] = json.loads(o["items"] or "[]")
#|    return o
#|
#|
#|async def user_orders(uid, limit=30):
#|    rows = await fetchall("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|    for o in rows:
#|        o["items"] = json.loads(o["items"] or "[]")
#|    return rows
#|
#|
#|async def list_orders(status=None, q="", limit=100, offset=0):
#|    where, args = [], []
#|    if status:
#|        where.append("o.status=?"); args.append(status)
#|    if q:
#|        where.append("(CAST(o.id AS TEXT)=? OR o.roblox_nick LIKE ? OR u.username LIKE ? OR CAST(o.user_id AS TEXT)=?)")
#|        args += [q, f"%{q}%", f"%{q}%", q]
#|    w = (" WHERE " + " AND ".join(where)) if where else ""
#|    rows = await fetchall(
#|        f"SELECT o., u.username, u.first_name FROM orders o LEFT JOIN users u ON u.id=o.user_id{w} ORDER BY o.id DESC LIMIT ? OFFSET ?",
#|        (args, limit, offset))
#|    for o in rows:
#|        o["items"] = json.loads(o["items"] or "[]")
#|    return rows
#|
#|
#|async def update_order(oid, fields):
#|    fields["updated"] = now()
#|    sets = ", ".join(f"{k}=?" for k in fields)
#|    await execute(f"UPDATE orders SET {sets} WHERE id=?", (fields.values(), oid))
#|
#|
#|async def stale_orders(minutes):
#|    return await fetchall("SELECT id FROM orders WHERE status='new' AND created<?", (now() - minutes * 60,))
#|
#|
#|# ───────────── оплата, промокоди, банери ─────────────
#|async def payments(active_only=True):
#|    sql = "SELECT * FROM payments" + (" WHERE active=1" if active_only else "") + " ORDER BY sort, id"
#|    return await fetchall(sql)
#|
#|
#|async def get_payment(pid):
#|    return await fetchone("SELECT * FROM payments WHERE id=?", (pid,))
#|
#|
#|async def save_payment(d):
#|    if d.get("id"):
#|        await execute("UPDATE payments SET title=?, details=?, note=?, active=?, sort=? WHERE id=?",
#|                      (d["title"], d["details"], d.get("note", ""), int(d.get("active", 1)), int(d.get("sort", 0)), d["id"]))
#|        return d["id"]
#|    return await execute("INSERT INTO payments(title,details,note,active,sort) VALUES(?,?,?,?,?)",
#|                         (d["title"], d["details"], d.get("note", ""), int(d.get("active", 1)), int(d.get("sort", 0))))
#|
#|
#|async def delete_payment(pid):
#|    await execute("DELETE FROM payments WHERE id=?", (pid,))
#|
#|
#|async def get_promo(code):
#|    return await fetchone("SELECT * FROM promos WHERE code=? COLLATE NOCASE AND active=1", (code.strip(),))
#|
#|
#|async def promos():
#|    return await fetchall("SELECT * FROM promos ORDER BY created DESC")
#|
#|
#|async def save_promo(d):
#|    code = d["code"].strip().upper()
#|    await execute(
#|        "INSERT INTO promos(code,percent,fixed,uses_left,min_total,active,created) VALUES(?,?,?,?,?,?,?)"
#|        " ON CONFLICT(code) DO UPDATE SET percent=excluded.percent, fixed=excluded.fixed, uses_left=excluded.uses_left,"
#|        " min_total=excluded.min_total, active=excluded.active",
#|        (code, float(d.get("percent") or 0), float(d.get("fixed") or 0), int(d.get("uses_left", -1)),
#|         float(d.get("min_total") or 0), int(d.get("active", 1)), now()))
#|
#|
#|async def delete_promo(code):
#|    await execute("DELETE FROM promos WHERE code=?", (code,))
#|
#|
#|async def use_promo(code):
#|    await execute("UPDATE promos SET uses_left=uses_left-1 WHERE code=? AND uses_left>0", (code,))
#|    await execute("UPDATE promos SET active=0 WHERE code=? AND uses_left=0", (code,))
#|
#|
#|async def banners(active_only=True):
#|    sql = "SELECT * FROM banners" + (" WHERE active=1" if active_only else "") + " ORDER BY sort, id"
#|    return await fetchall(sql)
#|
#|
#|async def save_banner(d):
#|    vals = (d.get("emoji", "🎁"), d.get("title_uk", ""), d.get("title_ru", ""), d.get("text_uk", ""), d.get("text_ru", ""),
#|            d.get("link_game", ""), int(d.get("active", 1)), int(d.get("sort", 0)))
#|    if d.get("id"):
#|        await execute("UPDATE banners SET emoji=?,title_uk=?,title_ru=?,text_uk=?,text_ru=?,link_game=?,active=?,sort=? WHERE id=?", (vals, d["id"]))
#|        return d["id"]
#|    return await execute("INSERT INTO banners(emoji,title_uk,title_ru,text_uk,text_ru,link_game,active,sort) VALUES(?,?,?,?,?,?,?,?)", vals)
#|
#|
#|async def delete_banner(bid):
#|    await execute("DELETE FROM banners WHERE id=?", (bid,))
#|
#|
#|# ───────────── апгрейдер ─────────────
#|async def get_user_seed(uid: int):
#|    return await fetchone("SELECT * FROM upgrader_seeds WHERE user_id=?", (uid,))
#|
#|
#|async def upsert_user_seed(uid: int, server_seed: str, server_seed_hash: str, client_seed: str, nonce: int = 0):
#|    ts = now()
#|    await execute(
#|        "INSERT INTO upgrader_seeds(user_id,server_seed,server_seed_hash,client_seed,nonce,updated)"
#|        " VALUES(?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET"
#|        " server_seed=excluded.server_seed, server_seed_hash=excluded.server_seed_hash,"
#|        " client_seed=excluded.client_seed, nonce=excluded.nonce, updated=excluded.updated",
#|        (uid, server_seed, server_seed_hash, client_seed, int(nonce), ts)
#|    )
#|    return await get_user_seed(uid)
#|
#|
#|async def user_games_today(uid: int) -> int:
#|    since = now() - 86400
#|    r = await fetchone("SELECT COUNT() c FROM upgrader_games WHERE user_id=? AND created>?", (uid, since))
#|    return r["c"] if r else 0
#|
#|
#|async def save_upgrader_game(d: dict) -> int:
#|    return await execute(
#|        "INSERT INTO upgrader_games(user_id,username,first_name,input_items,target_product_id,target_name,target_photo,"
#|        "target_game,target_category,target_rarity,target_variant,target_fly,target_ride,stake_value,target_value,"
#|        "house_edge,chance,multiplier,roll,won,profit,server_seed,server_seed_hash,client_seed,nonce,created)"
#|        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
#|        (d["user_id"], d.get("username", ""), d.get("first_name", ""), json.dumps(d.get("input_items", []), ensure_ascii=False),
#|         d.get("target_product_id"), d["target_name"], d.get("target_photo", ""), d.get("target_game", "adopt"),
#|         d.get("target_category", "pet"), d.get("target_rarity", "common"), d.get("target_variant", "normal"),
#|         int(d.get("target_fly") or 0), int(d.get("target_ride") or 0), float(d["stake_value"]), float(d["target_value"]),
#|         float(d["house_edge"]), float(d["chance"]), float(d["multiplier"]), float(d["roll"]),
#|         1 if d["won"] else 0, float(d["profit"]), d["server_seed"], d["server_seed_hash"],
#|         d["client_seed"], int(d["nonce"]), now())
#|    )
#|
#|
#|async def recent_upgrader_games(limit=20):
#|    rows = await fetchall("SELECT * FROM upgrader_games ORDER BY id DESC LIMIT ?", (limit,))
#|    for r in rows:
#|        r["input_items"] = json.loads(r["input_items"] or "[]")
#|    return rows
#|
#|
#|async def user_upgrader_games(uid: int, limit=30):
#|    rows = await fetchall("SELECT * FROM upgrader_games WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|    for r in rows:
#|        r["input_items"] = json.loads(r["input_items"] or "[]")
#|    return rows
#|
#|
#|async def top_upgrader_wins(limit=10):
#|    rows = await fetchall(
#|        "SELECT id, user_id, username, first_name, target_name, target_photo, stake_value, target_value, chance, multiplier, created"
#|        " FROM upgrader_games WHERE won=1 ORDER BY target_value DESC, id DESC LIMIT ?",
#|        (limit,)
#|    )
#|    return rows
#|
#|
#|async def upgrader_stats() -> dict:
#|    day = now() - 86400
#|    total_row = await fetchone(
#|        "SELECT COUNT() games, COALESCE(SUM(won),0) wins, COALESCE(SUM(stake_value),0) wagered,"
#|        " COALESCE(SUM(CASE WHEN won=1 THEN target_value ELSE 0 END),0) payouts,"
#|        " COALESCE(SUM(profit),0) profit FROM upgrader_games"
#|    )
#|    day_row = await fetchone(
#|        "SELECT COUNT() games, COALESCE(SUM(won),0) wins, COALESCE(SUM(profit),0) profit"
#|        " FROM upgrader_games WHERE created>?",
#|        (day,)
#|    )
#|    return {
#|        "games": total_row["games"],
#|        "wins": total_row["wins"],
#|        "wagered": round(float(total_row["wagered"] or 0), 2),
#|        "payouts": round(float(total_row["payouts"] or 0), 2),
#|        "profit": round(float(total_row["profit"] or 0), 2),
#|        "games_today": day_row["games"],
#|        "wins_today": day_row["wins"],
#|        "profit_today": round(float(day_row["profit"] or 0), 2),
#|    }
#|
#|
#|# ───────────── відгуки, логи, статистика ─────────────
#|async def add_review(uid, pid, oid, rating, text):
#|    await execute("INSERT INTO reviews(user_id,product_id,order_id,rating,text,created) VALUES(?,?,?,?,?,?)",
#|                  (uid, pid, oid, max(1, min(5, int(rating))), text[:500], now()))
#|
#|
#|async def reviews(product_id=None, limit=20, visible_only=True):
#|    where, args = [], []
#|    if visible_only:
#|        where.append("r.visible=1")
#|    if product_id:
#|        where.append("r.product_id=?"); args.append(product_id)
#|    w = (" WHERE " + " AND ".join(where)) if where else ""
#|    return await fetchall(
#|        f"SELECT r., u.first_name, u.username FROM reviews r LEFT JOIN users u ON u.id=r.user_id{w} ORDER BY r.id DESC LIMIT ?",
#|        (args, limit))
#|
#|
#|async def review_toggle(rid):
#|    await execute("UPDATE reviews SET visible=1-visible WHERE id=?", (rid,))
#|
#|
#|async def log(actor, action, details=""):
#|    await execute("INSERT INTO logs(ts,actor,action,details) VALUES(?,?,?,?)", (now(), actor, action, details[:500]))
#|
#|
#|async def recent_logs(limit=100):
#|    return await fetchall("SELECT * FROM logs ORDER BY id DESC LIMIT ?", (limit,))
#|
#|
#|async def stats() -> dict:
#|    day = now() - 86400
#|    week = now() - 7 * 86400
#|    ok = "status IN ('paid','done')"
#|    s = {
#|        "users": (await fetchone("SELECT COUNT() c FROM users"))["c"],
#|        "users_today": (await fetchone("SELECT COUNT() c FROM users WHERE joined>?", (day,)))["c"],
#|        "products": (await fetchone("SELECT COUNT() c FROM products"))["c"],
#|        "out_of_stock": (await fetchone("SELECT COUNT() c FROM products WHERE stock=0"))["c"],
#|        "orders": (await fetchone("SELECT COUNT() c FROM orders"))["c"],
#|        "revenue": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok}"))["s"],
#|        "revenue_week": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (week,)))["s"],
#|        "revenue_today": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (day,)))["s"],
#|        "by_status": {r["status"]: r["c"] for r in await fetchall("SELECT status, COUNT() c FROM orders GROUP BY status")},
#|        "top": await fetchall("SELECT id,name,game,sold,views FROM products ORDER BY sold DESC, views DESC LIMIT 5"),
#|        "by_game": await fetchall("SELECT game, COUNT() c, COALESCE(SUM(stock),0) stock FROM products GROUP BY game"),
#|        "upgrader": await upgrader_stats(),
#|    }
#|    days = []
#|    for i in range(6, -1, -1):
#|        a = now() - (i + 1) * 86400
#|        b = now() - i * 86400
#|        r = await fetchone(f"SELECT COUNT() c, COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>? AND created<=?", (a, b))
#|        days.append({"orders": r["c"], "sum": r["s"]})
#|    s["days"] = days
#|    return s
#|@@END
#|@@FILE shopbot/services.py
#|"""Бізнес-логіка, спільна для бота та веб-API: замовлення, інвентар, чесний апгрейдер, сповіщення."""
#|import asyncio
#|import hashlib
#|import hmac
#|import html
#|import json
#|import logging
#|import secrets
#|
#|from aiogram import Bot
#|from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
#|
#|import config
#|import db
#|
#|log = logging.getLogger("services")
#|
#|ACTIVE_STATUSES = ("new", "checking", "paid")
#|
#|
#|def money(v, cur="₴") -> str:
#|    v = float(v or 0)
#|    s = f"{v:,.2f}".replace(",", " ").rstrip("0").rstrip(".")
#|    return f"{s} {cur}"
#|
#|
#|async def cur() -> str:
#|    return await db.setting("currency", "₴")
#|
#|
#|def esc(s) -> str:
#|    return html.escape(str(s or ""))
#|
#|
#|def user_link(u: dict) -> str:
#|    name = esc(u.get("first_name") or u.get("username") or u.get("id"))
#|    uname = f" (@{esc(u['username'])})" if u.get("username") else ""
#|    return f'<a href="tg://user?id={u["id"]}">{name}</a>{uname}'
#|
#|
#|# ───────────── розрахунок ─────────────
#|async def calc_totals(rows: list[dict], promo_code: str = "") -> dict:
#|    """rows — товари з полем qty. Повертає суми та інформацію про промокод."""
#|    subtotal = sum(float(r["price"]) * int(r["qty"]) for r in rows)
#|    discount, promo, promo_ok = 0.0, None, False
#|    if promo_code:
#|        promo = await db.get_promo(promo_code)
#|        if promo and promo["uses_left"] != 0 and subtotal >= float(promo["min_total"] or 0):
#|            promo_ok = True
#|            discount = subtotal * float(promo["percent"] or 0) / 100 + float(promo["fixed"] or 0)
#|            discount = round(min(discount, subtotal), 2)
#|    return {"subtotal": round(subtotal, 2), "discount": discount, "total": round(subtotal - discount, 2),
#|            "promo": promo["code"] if promo_ok else "", "promo_ok": promo_ok}
#|
#|
#|def check_stock(rows: list[dict]) -> bool:
#|    for r in rows:
#|        if r["stock"] == 0 or (r["stock"] > 0 and r["qty"] > r["stock"]):
#|            return False
#|    return True
#|
#|
#|# ───────────── створення замовлення ─────────────
#|async def create_order(bot: Bot, user: dict, nick: str, payment_id: int, promo_code: str = "",
#|                       comment: str = "", source: str = "bot", to_inventory: bool = False):
#|    """Створює замовлення з кошика користувача. Повертає (order, error_key)."""
#|    s = await db.settings()
#|    if s.get("shop_open") != "1":
#|        return None, "shop_closed"
#|    rows = await db.cart_get(user["id"])
#|    if not rows:
#|        return None, "cart_empty"
#|    if not check_stock(rows):
#|        return None, "stock_err"
#|    nick = (nick or "").strip()[:40]
#|    if not nick:
#|        return None, "nick_required"
#|    pay = await db.get_payment(payment_id)
#|    if not pay or not pay["active"]:
#|        return None, "no_payments"
#|    totals = await calc_totals(rows, promo_code)
#|    min_order = float(s.get("min_order") or 0)
#|    if totals["total"] < min_order:
#|        return None, "min_order_err"
#|    items = [{"id": r["id"], "name": r["name"], "game": r["game"], "qty": r["qty"], "price": r["price"],
#|              "variant": r["variant"], "fly": r["fly"], "ride": r["ride"],
#|              "category": r.get("category", "pet"), "photo": r.get("photo", ""), "rarity": r.get("rarity", "common")}
#|             for r in rows]
#|    oid = await db.create_order_row(user["id"], items, totals["subtotal"], totals["discount"], totals["total"],
#|                                    totals["promo"], pay, nick, comment, source, to_inventory=1 if to_inventory else 0)
#|    for r in rows:
#|        await db.change_stock(r["id"], -r["qty"])
#|    if totals["promo"]:
#|        await db.use_promo(totals["promo"])
#|    await db.cart_clear(user["id"])
#|    await db.set_nick(user["id"], nick)
#|    order = await db.get_order(oid)
#|    await db.log(user["id"], "order_create", f"#{oid} {totals['total']}")
#|    await send_payment_instructions(bot, order, user)
#|    await notify_admin(bot, order, user, "🆕 <b>Нове замовлення</b>")
#|    return order, None
#|
#|
#|def items_text(order: dict) -> str:
#|    lines = []
#|    for it in order["items"]:
#|        tags = []
#|        if it.get("variant") and it["variant"] != "normal":
#|            tags.append(it["variant"].replace("mega", "Mega Neon").replace("neon", "Neon") if it["variant"] in ("mega", "neon") else it["variant"])
#|        if it.get("fly"):
#|            tags.append("F")
#|        if it.get("ride"):
#|            tags.append("R")
#|        suffix = f" [{' '.join(tags)}]" if tags else ""
#|        lines.append(f"• {esc(it['name'])}{suffix} × {it['qty']} — {it['price'] * it['qty']:g}")
#|    return "\n".join(lines)
#|
#|
#|async def order_text(order: dict, lang: str = "uk") -> str:
#|    c = await cur()
#|    status = await db.t(f"status{order['status']}", lang)
#|    t_total = await db.t("total", lang)
#|    parts = [f"<b>№{order['id']}</b> · {status}", items_text(order)]
#|    if order.get("to_inventory"):
#|        parts.append("🎒 <i>Зарахувати в інвентар після оплати</i>")
#|    if order["discount"]:
#|        parts.append(f"{await db.t('discount', lang)}: -{money(order['discount'], c)}")
#|    parts.append(f"<b>{t_total}: {money(order['total'], c)}</b>")
#|    parts.append(f"Roblox: <code>{esc(order['roblox_nick'])}</code>")
#|    return "\n".join(parts)
#|
#|
#|def admin_order_kb(order: dict) -> InlineKeyboardMarkup:
#|    oid = order["id"]
#|    rows = []
#|    if order["status"] in ("new", "checking"):
#|        rows.append([InlineKeyboardButton(text="✅ Підтвердити оплату", callback_data=f"oa:ok:{oid}"),
#|                     InlineKeyboardButton(text="❌ Відхилити", callback_data=f"oa:rej:{oid}")])
#|    if order["status"] == "paid":
#|        rows.append([InlineKeyboardButton(text="📦 Видано", callback_data=f"oa:done:{oid}"),
#|                     InlineKeyboardButton(text="❌ Відхилити", callback_data=f"oa:rej:{oid}")])
#|    rows.append([InlineKeyboardButton(text="💬 Написати клієнту", url=f"tg://user?id={order['user_id']}")])
#|    return InlineKeyboardMarkup(inline_keyboard=rows)
#|
#|
#|async def notify_admin(bot: Bot, order: dict, user: dict | None, title: str, extra: str = ""):
#|    if not config.ADMIN_ID:
#|        return
#|    user = user or await db.get_user(order["user_id"]) or {"id": order["user_id"]}
#|    text = f"{title}\n\n{await order_text(order, 'uk')}\n\n👤 {user_link(user)}\n💳 {esc(order['payment_title'])}"
#|    if order["comment"]:
#|        text += f"\n💬 {esc(order['comment'])}"
#|    if order["promo"]:
#|        text += f"\n🏷 {esc(order['promo'])}"
#|    text += f"\n📲 {order['source']}"
#|    if extra:
#|        text += f"\n{extra}"
#|    try:
#|        await bot.send_message(config.ADMIN_ID, text, reply_markup=admin_order_kb(order))
#|    except Exception as e:
#|        log.warning("notify_admin failed: %s", e)
#|
#|
#|async def send_payment_instructions(bot: Bot, order: dict, user: dict):
#|    lang = user.get("lang", "uk")
#|    pay = await db.get_payment(order["payment_id"]) or {"title": order["payment_title"], "details": "", "note": ""}
#|    c = await cur()
#|    text = await db.t("bot_pay_instr", lang, id=order["id"], total=money(order["total"], c), title=esc(pay["title"]),
#|                      details=esc(pay["details"]), note=esc(pay.get("note", "")))
#|    kb = InlineKeyboardMarkup(inline_keyboard=[
#|        [InlineKeyboardButton(text=await db.t("bot_paid_btn", lang), callback_data=f"paid:{order['id']}")],
#|        [InlineKeyboardButton(text=await db.t("cancel_order", lang), callback_data=f"ocancel:{order['id']}")],
#|        [InlineKeyboardButton(text=await db.t("bot_menu", lang), callback_data="menu")],
#|    ])
#|    try:
#|        await bot.send_message(order["user_id"], text, reply_markup=kb)
#|    except Exception as e:
#|        log.warning("send_payment_instructions failed: %s", e)
#|
#|
#|async def credit_order_to_inventory(order: dict):
#|    if not order.get("to_inventory"):
#|        return
#|    for it in order.get("items", []):
#|        qty = max(1, int(it.get("qty") or 1))
#|        prod = await db.get_product(it.get("id")) if it.get("id") else None
#|        base = dict(prod or it)
#|        if prod:
#|            base["id"] = prod["id"]
#|        for _ in range(qty):
#|            await db.add_inventory_item(
#|                order["user_id"],
#|                base,
#|                source=f"order#{order['id']}",
#|                value=float(it.get("price") or (prod["price"] if prod else 0) or 0),
#|            )
#|
#|
#|# ───────────── зміна статусу ─────────────
#|async def set_status(bot: Bot, oid: int, new: str, actor: int, note: str = "") -> tuple[dict | None, str | None]:
#|    order = await db.get_order(oid)
#|    if not order:
#|        return None, "not_found"
#|    old = order["status"]
#|    if old == new:
#|        return order, None
#|    paid_states = ("paid", "done")
#|    dead_states = ("rejected", "cancelled")
#|    # склад
#|    if new in dead_states and old not in dead_states:
#|        for it in order["items"]:
#|            await db.change_stock(it["id"], it["qty"])
#|        if old in paid_states:
#|            for it in order["items"]:
#|                await db.execute("UPDATE products SET sold=MAX(0,sold-?) WHERE id=?", (it["qty"], it["id"]))
#|            await db.execute("UPDATE users SET orders_count=MAX(0,orders_count-1), spent=MAX(0,spent-?) WHERE id=?",
#|                             (order["total"], order["user_id"]))
#|    if new in paid_states and old not in paid_states:
#|        if old in dead_states:
#|            for it in order["items"]:
#|                await db.change_stock(it["id"], -it["qty"])
#|        for it in order["items"]:
#|            await db.execute("UPDATE products SET sold=sold+? WHERE id=?", (it["qty"], it["id"]))
#|        await db.execute("UPDATE users SET orders_count=orders_count+1, spent=spent+? WHERE id=?",
#|                         (order["total"], order["user_id"]))
#|        if order.get("to_inventory"):
#|            await credit_order_to_inventory(order)
#|    fields = {"status": new}
#|    if note:
#|        fields["admin_note"] = note
#|    await db.update_order(oid, fields)
#|    await db.log(actor, "order_status", f"#{oid} {old}->{new}")
#|    order = await db.get_order(oid)
#|    # повідомлення клієнту
#|    user = await db.get_user(order["user_id"]) or {}
#|    lang = user.get("lang", "uk")
#|    msg = None
#|    if new == "paid":
#|        if order.get("to_inventory"):
#|            msg = await db.t("bot_order_inv_credited", lang, id=oid)
#|        else:
#|            msg = await db.t("bot_order_confirmed", lang, id=oid, nick=esc(order["roblox_nick"]))
#|    elif new == "done":
#|        msg = await db.t("bot_order_done", lang, id=oid)
#|    elif new == "rejected":
#|        msg = await db.t("bot_order_rejected", lang, id=oid, note=esc(note))
#|    if msg:
#|        try:
#|            await bot.send_message(order["user_id"], msg)
#|        except Exception as e:
#|            log.warning("notify user failed: %s", e)
#|    return order, None
#|
#|
#|# ───────────── чесний апгрейдер (Provably Fair) ─────────────
#|def hash_seed(server_seed: str) -> str:
#|    return hashlib.sha256(server_seed.encode("utf-8")).hexdigest()
#|
#|
#|def compute_roll(server_seed: str, client_seed: str, nonce: int) -> float:
#|    msg = f"{client_seed}:{nonce}".encode("utf-8")
#|    digest = hmac.new(server_seed.encode("utf-8"), msg, hashlib.sha256).hexdigest()
#|    val = int(digest[:13], 16) / float(1 << 52)
#|    return round(val * 100.0, 6)
#|
#|
#|async def ensure_seed(uid: int, client_seed: str | None = None) -> dict:
#|    row = await db.get_user_seed(uid)
#|    if not row:
#|        s_seed = secrets.token_hex(24)
#|        c_seed = (client_seed or secrets.token_hex(8)).strip()[:64] or secrets.token_hex(8)
#|        return await db.upsert_user_seed(uid, s_seed, hash_seed(s_seed), c_seed, nonce=0)
#|    if client_seed:
#|        c_seed = client_seed.strip()[:64]
#|        if c_seed and c_seed != row["client_seed"]:
#|            # При зміні client_seed оновлюємо раунд
#|            s_seed = secrets.token_hex(24)
#|            return await db.upsert_user_seed(uid, s_seed, hash_seed(s_seed), c_seed, nonce=0)
#|    return row
#|
#|
#|async def upgrader_config() -> dict:
#|    s = await db.settings()
#|    enabled = s.get("upgrader_enabled", "1") == "1"
#|    house_edge = max(0.0, min(0.9, float(s.get("upgrader_house_edge", "0.20") or 0.20)))
#|    max_chance = max(1.0, min(95.0, float(s.get("upgrader_max_chance", "70") or 70)))
#|    min_mult = max(1.05, float(s.get("upgrader_min_mult", "1.15") or 1.15))
#|    max_mult = max(min_mult, float(s.get("upgrader_max_mult", "50") or 50))
#|    daily_limit = max(0, int(float(s.get("upgrader_daily_limit", "50") or 50)))
#|    require_18 = s.get("upgrader_require_18", "1") == "1"
#|    big_win_mult = max(1.0, float(s.get("upgrader_big_win_mult", "3") or 3))
#|    return {
#|        "enabled": enabled,
#|        "house_edge": round(house_edge, 4),
#|        "max_chance": round(max_chance, 2),
#|        "min_mult": round(min_mult, 2),
#|        "max_mult": round(max_mult, 2),
#|        "daily_limit": daily_limit,
#|        "require_18": require_18,
#|        "big_win_mult": round(big_win_mult, 2),
#|    }
#|
#|
#|def calc_upgrade_odds(stake_value: float, target_value: float, cfg: dict) -> dict:
#|    stake_value = float(stake_value or 0)
#|    target_value = float(target_value or 0)
#|    if stake_value <= 0 or target_value <= stake_value:
#|        return {"ok": False, "reason": "target_must_be_higher", "chance": 0.0, "multiplier": 0.0}
#|    mult = target_value / stake_value
#|    if mult < cfg["min_mult"]:
#|        return {"ok": False, "reason": "min_mult", "chance": 0.0, "multiplier": round(mult, 2)}
#|    if mult > cfg["max_mult"]:
#|        return {"ok": False, "reason": "max_mult", "chance": 0.0, "multiplier": round(mult, 2)}
#|    raw_chance = (stake_value / target_value) * (1.0 - cfg["house_edge"]) * 100.0
#|    chance = round(max(0.01, min(cfg["max_chance"], raw_chance)), 2)
#|    return {"ok": True, "reason": "", "chance": chance, "multiplier": round(mult, 2)}
#|
#|
#|async def run_upgrade(bot: Bot, user: dict, inv_ids: list[int], target_product_id: int, client_seed: str = "") -> tuple[dict | None, str | None]:
#|    cfg = await upgrader_config()
#|    if not cfg["enabled"]:
#|        return None, "upg_closed"
#|    if user.get("upg_banned"):
#|        return None, "upg_banned"
#|    if cfg["require_18"] and not user.get("age_verified"):
#|        return None, "upg_need_18"
#|    if cfg["daily_limit"] > 0:
#|        used_today = await db.user_games_today(user["id"])
#|        if used_today >= cfg["daily_limit"]:
#|            return None, "upg_daily_limit"
#|    target = await db.get_product(int(target_product_id or 0))
#|    if not target or not target["active"]:
#|        return None, "upg_bad_target"
#|    target_val = float(target["price"] or 0)
#|    if target_val <= 0:
#|        return None, "upg_bad_target"
#|    clean_ids = [int(x) for x in (inv_ids or []) if int(x) > 0]
#|    if not clean_ids:
#|        return None, "upg_no_items"
#|
#|    # Перевіряємо предмети та споживаємо їх
#|    consumed = await db.consume_inventory_items(user["id"], clean_ids)
#|    if not consumed:
#|        return None, "upg_items_unavailable"
#|
#|    stake_val = round(sum(float(it.get("value") or 0) for it in consumed), 2)
#|    odds = calc_upgrade_odds(stake_val, target_val, cfg)
#|    if not odds["ok"]:
#|        # Повертаємо предмети назад в інвентар
#|        for it in consumed:
#|            await db.add_inventory_item(user["id"], it, source="upg_refund", value=float(it.get("value") or 0))
#|        return None, odds["reason"]
#|
#|    seed_row = await ensure_seed(user["id"], client_seed=client_seed)
#|    server_seed = seed_row["server_seed"]
#|    server_seed_hash = seed_row["server_seed_hash"]
#|    c_seed = seed_row["client_seed"]
#|    nonce = int(seed_row["nonce"] or 0) + 1
#|
#|    roll = compute_roll(server_seed, c_seed, nonce)
#|    won = roll < odds["chance"]
#|    profit = round((target_val - stake_val) if won else (-stake_val), 2)
#|
#|    # Генеруємо наступний server_seed заздалегідь для наступного раунду, а поточний розкриваємо в записі гри
#|    next_s_seed = secrets.token_hex(24)
#|    await db.upsert_user_seed(user["id"], next_s_seed, hash_seed(next_s_seed), c_seed, nonce=nonce)
#|
#|    won_inv_id = None
#|    if won:
#|        won_inv_id = await db.add_inventory_item(user["id"], target, source="upgrader_win", value=target_val)
#|
#|    game_id = await db.save_upgrader_game({
#|        "user_id": user["id"],
#|        "username": user.get("username", ""),
#|        "first_name": user.get("first_name", ""),
#|        "input_items": [{"id": x["id"], "name": x["item_name"], "value": x["value"], "photo": x["photo"], "category": x["category"]} for x in consumed],
#|        "target_product_id": target["id"],
#|        "target_name": target["name"],
#|        "target_photo": target.get("photo", ""),
#|        "target_game": target.get("game", "adopt"),
#|        "target_category": target.get("category", "pet"),
#|        "target_rarity": target.get("rarity", "common"),
#|        "target_variant": target.get("variant", "normal"),
#|        "target_fly": int(target.get("fly") or 0),
#|        "target_ride": int(target.get("ride") or 0),
#|        "stake_value": stake_val,
#|        "target_value": target_val,
#|        "house_edge": cfg["house_edge"],
#|        "chance": odds["chance"],
#|        "multiplier": odds["multiplier"],
#|        "roll": roll,
#|        "won": won,
#|        "profit": profit,
#|        "server_seed": server_seed,
#|        "server_seed_hash": server_seed_hash,
#|        "client_seed": c_seed,
#|        "nonce": nonce,
#|    })
#|    await db.log(user["id"], "upgrade_win" if won else "upgrade_loss", f"#{game_id} stake={stake_val} -> {target['name']} ({odds['chance']}%)")
#|
#|    if won and odds["multiplier"] >= cfg["big_win_mult"] and config.ADMIN_ID:
#|        c = await cur()
#|        try:
#|            await bot.send_message(
#|                config.ADMIN_ID,
#|                f"🎰 <b>Великий виграш в апгрейдері!</b>\n"
#|                f"👤 {user_link(user)}\n"
#|                f"🎁 Предмет: <b>{esc(target['name'])}</b> ({money(target_val, c)})\n"
#|                f"💎 Ставка: {money(stake_val, c)} · Шанс: {odds['chance']}% · Множник: ×{odds['multiplier']}"
#|            )
#|        except Exception as e:
#|            log.warning("big win notify failed: %s", e)
#|
#|    next_seed = await db.get_user_seed(user["id"])
#|    return {
#|        "id": game_id,
#|        "won": won,
#|        "roll": roll,
#|        "chance": odds["chance"],
#|        "multiplier": odds["multiplier"],
#|        "stake_value": stake_val,
#|        "target_value": target_val,
#|        "profit": profit,
#|        "won_inventory_id": won_inv_id,
#|        "target": {
#|            "id": target["id"],
#|            "name": target["name"],
#|            "photo": target.get("photo", ""),
#|            "game": target.get("game", "adopt"),
#|            "category": target.get("category", "pet"),
#|            "price": target_val,
#|        },
#|        "proof": {
#|            "server_seed": server_seed,
#|            "server_seed_hash": server_seed_hash,
#|            "client_seed": c_seed,
#|            "nonce": nonce,
#|        },
#|        "next_server_seed_hash": next_seed["server_seed_hash"],
#|    }, None
#|
#|
#|# ───────────── фонові задачі ─────────────
#|async def expire_loop(bot: Bot):
#|    """Скасовує замовлення, які не оплачені довше за заданий час."""
#|    while True:
#|        try:
#|            minutes = int(await db.setting("payment_timeout_min", "60") or 0)
#|            if minutes > 0:
#|                for row in await db.stale_orders(minutes):
#|                    order, _ = await set_status(bot, row["id"], "cancelled", 0, "timeout")
#|                    if order:
#|                        user = await db.get_user(order["user_id"]) or {}
#|                        try:
#|                            await bot.send_message(order["user_id"], await db.t("bot_order_expired", user.get("lang", "uk"), id=order["id"]))
#|                        except Exception:
#|                            pass
#|        except Exception as e:
#|            log.exception("expire_loop: %s", e)
#|        await asyncio.sleep(120)
#|
#|
#|async def broadcast(bot: Bot, text_uk: str, text_ru: str = "", only_lang: str | None = None, photo: str = "") -> dict:
#|    """Розсилка всім користувачам. Текст підбирається за мовою користувача."""
#|    ids = await db.all_user_ids(only_lang)
#|    ok = fail = 0
#|    for uid in ids:
#|        u = await db.get_user(uid)
#|        text = (text_ru if (u and u["lang"] == "ru" and text_ru) else text_uk)
#|        try:
#|            if photo:
#|                await bot.send_photo(uid, photo, caption=text)
#|            else:
#|                await bot.send_message(uid, text)
#|            ok += 1
#|        except Exception:
#|            fail += 1
#|        await asyncio.sleep(0.05)
#|    result = {"ok": ok, "fail": fail, "total": len(ids), "ts": db.now()}
#|    await db.set_settings({"last_broadcast": json.dumps(result)})
#|    return result
#|@@END
#|@@FILE shopbot/seed.py
#|"""Початкові дані: налаштування, тексти (uk/ru), демо-товари. Усе це потім редагується в адмінці."""
#|
#|DEFAULT_SETTINGS = {
#|    "shop_name": "RKEFY Shop",
#|    "logo_emoji": "⭐",
#|    "logo": "",
#|    "support_username": "@rkefy",
#|    "currency": "₴",
#|    "shop_open": "1",
#|    "default_lang": "uk",
#|    # дизайн
#|    "accent": "#FFD60A",
#|    "accent2": "#FF9F0A",
#|    "ink": "#2B1B00",
#|    "bg_from": "#FFF6BF",
#|    "bg_to": "#FFD60A",
#|    "card_radius": "22",
#|    "anim_bg": "1",
#|    # ефекти (сніг тощо)
#|    "effect": "snow",
#|    "effect_on": "1",
#|    "effect_density": "55",
#|    "effect_speed": "1",
#|    "effect_size": "1",
#|    "effect_opacity": "0.9",
#|    "effect_color": "#FFFFFF",
#|    "effect_emoji": "",
#|    # секції
#|    "show_adopt": "1",
#|    "show_mm2": "1",
#|    "show_upgrader": "1",
#|    "show_banners": "1",
#|    "show_hot": "1",
#|    "show_reviews": "1",
#|    "show_faq": "1",
#|    "show_stock_left": "1",
#|    "show_sold": "1",
#|    # апгрейдер
#|    "upgrader_enabled": "1",
#|    "upgrader_house_edge": "0.20",
#|    "upgrader_max_chance": "70",
#|    "upgrader_min_mult": "1.15",
#|    "upgrader_max_mult": "50",
#|    "upgrader_daily_limit": "50",
#|    "upgrader_require_18": "1",
#|    "upgrader_big_win_mult": "3",
#|    # магазин
#|    "min_order": "0",
#|    "max_cart_items": "30",
#|    "payment_timeout_min": "60",
#|    "announcement_on": "0",
#|    "channel": "",
#|    "welcome_photo": "",
#|    "last_broadcast": "",
#|}
#|
#|# ключі, які можна віддавати всім користувачам міні-апки
#|PUBLIC_SETTINGS = [
#|    "shop_name", "logo_emoji", "logo", "support_username", "currency", "shop_open", "default_lang",
#|    "accent", "accent2", "ink", "bg_from", "bg_to", "card_radius", "anim_bg",
#|    "effect", "effect_on", "effect_density", "effect_speed", "effect_size", "effect_opacity",
#|    "effect_color", "effect_emoji",
#|    "show_adopt", "show_mm2", "show_upgrader", "show_banners", "show_hot", "show_reviews", "show_faq",
#|    "show_stock_left", "show_sold", "min_order", "max_cart_items", "announcement_on", "channel",
#|    "upgrader_enabled", "upgrader_house_edge", "upgrader_max_chance", "upgrader_min_mult",
#|    "upgrader_max_mult", "upgrader_daily_limit", "upgrader_require_18",
#|]
#|
#|# key: (група, укр, рос)
#|TEXTS = {
#|    # --- загальне
#|    "app_title": ("general", "RKEFY Shop", "RKEFY Shop"),
#|    "tab_home": ("general", "Головна", "Главная"),
#|    "tab_adopt": ("general", "Adopt Me", "Adopt Me"),
#|    "tab_mm2": ("general", "MM2", "MM2"),
#|    "tab_upgrade": ("general", "Апгрейд", "Апгрейд"),
#|    "tab_cart": ("general", "Кошик", "Корзина"),
#|    "tab_profile": ("general", "Профіль", "Профиль"),
#|    "loading": ("general", "Завантаження…", "Загрузка…"),
#|    "error": ("general", "Щось пішло не так. Спробуй ще раз.", "Что-то пошло не так. Попробуй ещё раз."),
#|    "close": ("general", "Закрити", "Закрыть"),
#|    "back": ("general", "Назад", "Назад"),
#|    "all": ("general", "Усі", "Все"),
#|    "search_ph": ("general", "Пошук предмета…", "Поиск предмета…"),
#|    "nothing_found": ("general", "Нічого не знайдено", "Ничего не найдено"),
#|    "shop_closed": ("general", "Магазин тимчасово зачинений. Напиши нам — відповімо щойно зможемо.", "Магазин временно закрыт. Напиши нам — ответим, как только сможем."),
#|    "announcement": ("general", "🎄 Новорічні знижки! Дивись гарячі пропозиції.", "🎄 Новогодние скидки! Смотри горячие предложения."),
#|    # --- головна
#|    "hero_title": ("home", "Предмети для Adopt Me та MM2", "Предметы для Adopt Me и MM2"),
#|    "hero_sub": ("home", "Швидка видача, чесні ціни, підтримка 24/7", "Быстрая выдача, честные цены, поддержка 24/7"),
#|    "hero_btn": ("home", "Відкрити каталог", "Открыть каталог"),
#|    "hot_title": ("home", "Гарячі пропозиції", "Горячие предложения"),
#|    "new_title": ("home", "Новинки", "Новинки"),
#|    "games_title": ("home", "Обери гру", "Выбери игру"),
#|    "game_adopt_sub": ("home", "Пети, неони, зілля, транспорт", "Петы, неоны, зелья, транспорт"),
#|    "game_mm2_sub": ("home", "Godly, Ancient, Chroma, набори", "Godly, Ancient, Chroma, наборы"),
#|    "stat_sold": ("home", "Продано предметів", "Продано предметов"),
#|    "stat_items": ("home", "Позицій у каталозі", "Позиций в каталоге"),
#|    "stat_rating": ("home", "Середня оцінка", "Средняя оценка"),
#|    # --- каталог
#|    "in_stock": ("catalog", "В наявності", "В наличии"),
#|    "out_of_stock": ("catalog", "Немає в наявності", "Нет в наличии"),
#|    "stock_left": ("catalog", "Залишилось: {n}", "Осталось: {n}"),
#|    "sold_n": ("catalog", "Продано: {n}", "Продано: {n}"),
#|    "add_to_cart": ("catalog", "В кошик", "В корзину"),
#|    "in_cart": ("catalog", "В кошику ✓", "В корзине ✓"),
#|    "buy_now": ("catalog", "Купити зараз", "Купить сейчас"),
#|    "details": ("catalog", "Детальніше", "Подробнее"),
#|    "sort_new": ("catalog", "Новіші", "Новые"),
#|    "sort_price_asc": ("catalog", "Дешевші", "Дешевле"),
#|    "sort_price_desc": ("catalog", "Дорожчі", "Дороже"),
#|    "sort_popular": ("catalog", "Популярні", "Популярные"),
#|    "filter_rarity": ("catalog", "Рідкість", "Редкость"),
#|    "filter_category": ("catalog", "Категорія", "Категория"),
#|    "filter_variant": ("catalog", "Версія", "Версия"),
#|    "only_stock": ("catalog", "Тільки в наявності", "Только в наличии"),
#|    "added": ("catalog", "Додано в кошик", "Добавлено в корзину"),
#|    "fav_added": ("catalog", "Додано в обране", "Добавлено в избранное"),
#|    "fav_removed": ("catalog", "Прибрано з обраного", "Убрано из избранного"),
#|    "discount_badge": ("catalog", "-{p}%", "-{p}%"),
#|    "badge_hot": ("catalog", "ХІТ", "ХИТ"),
#|    "badge_fly": ("catalog", "Fly", "Fly"),
#|    "badge_ride": ("catalog", "Ride", "Ride"),
#|    "adopt_intro": ("catalog",
#|        "Adopt Me: пети поділяються на 5 рідкостей — від Common до Legendary. Пета можна прокачати до Neon (4 повнорослі пети) і Mega Neon (4 Neon). Зілля Fly та Ride суттєво піднімають цінність.",
#|        "Adopt Me: петы делятся на 5 редкостей — от Common до Legendary. Пета можно прокачать до Neon (4 взрослых пета) и Mega Neon (4 Neon). Зелья Fly и Ride заметно повышают ценность."),
#|    "mm2_intro": ("catalog",
#|        "Murder Mystery 2: предмети діляться на рідкості від Common до Godly, Ancient, Vintage та Chroma. Чим рідкісніший ніж чи пістолет — тим вища його вартість у трейдах.",
#|        "Murder Mystery 2: предметы делятся на редкости от Common до Godly, Ancient, Vintage и Chroma. Чем реже нож или пистолет — тем выше его стоимость в трейдах."),
#|    # --- рідкості, версії, категорії
#|    "r_common": ("labels", "Common", "Common"),
#|    "r_uncommon": ("labels", "Uncommon", "Uncommon"),
#|    "r_rare": ("labels", "Rare", "Rare"),
#|    "r_ultra_rare": ("labels", "Ultra-Rare", "Ultra-Rare"),
#|    "r_legendary": ("labels", "Legendary", "Legendary"),
#|    "r_godly": ("labels", "Godly", "Godly"),
#|    "r_ancient": ("labels", "Ancient", "Ancient"),
#|    "r_vintage": ("labels", "Vintage", "Vintage"),
#|    "r_chroma": ("labels", "Chroma", "Chroma"),
#|    "r_unique": ("labels", "Unique", "Unique"),
#|    "v_normal": ("labels", "Звичайний", "Обычный"),
#|    "v_neon": ("labels", "Neon", "Neon"),
#|    "v_mega": ("labels", "Mega Neon", "Mega Neon"),
#|    "c_pet": ("labels", "Пети", "Петы"),
#|    "c_potion": ("labels", "Зілля", "Зелья"),
#|    "c_egg": ("labels", "Яйця", "Яйца"),
#|    "c_vehicle": ("labels", "Транспорт", "Транспорт"),
#|    "c_toy": ("labels", "Іграшки", "Игрушки"),
#|    "c_knife": ("labels", "Ножі", "Ножи"),
#|    "c_gun": ("labels", "Пістолети", "Пистолеты"),
#|    "c_set": ("labels", "Набори", "Наборы"),
#|    "c_bundle": ("labels", "Бандли", "Бандлы"),
#|    "c_other": ("labels", "Інше", "Другое"),
#|    # --- кошик та оформлення
#|    "cart_title": ("cart", "Кошик", "Корзина"),
#|    "cart_empty": ("cart", "Кошик порожній. Обери щось у каталозі!", "Корзина пуста. Выбери что-нибудь в каталоге!"),
#|    "subtotal": ("cart", "Сума", "Сумма"),
#|    "discount": ("cart", "Знижка", "Скидка"),
#|    "total": ("cart", "Разом", "Итого"),
#|    "promo_ph": ("cart", "Промокод", "Промокод"),
#|    "promo_apply": ("cart", "Застосувати", "Применить"),
#|    "promo_ok": ("cart", "Промокод застосовано", "Промокод применён"),
#|    "promo_bad": ("cart", "Невірний або неактивний промокод", "Неверный или неактивный промокод"),
#|    "checkout": ("cart", "Оформити замовлення", "Оформить заказ"),
#|    "nick_ph": ("cart", "Твій нік у Roblox", "Твой ник в Roblox"),
#|    "nick_required": ("cart", "Вкажи нік у Roblox — туди ми передамо предмет", "Укажи ник в Roblox — туда мы передадим предмет"),
#|    "comment_ph": ("cart", "Коментар (необовʼязково)", "Комментарий (необязательно)"),
#|    "choose_payment": ("cart", "Спосіб оплати", "Способ оплаты"),
#|    "no_payments": ("cart", "Способи оплати ще не додані. Напиши в підтримку.", "Способы оплаты ещё не добавлены. Напиши в поддержку."),
#|    "place_order": ("cart", "Підтвердити замовлення", "Подтвердить заказ"),
#|    "order_created": ("cart", "Замовлення №{id} створено! Реквізити та інструкція — у чаті з ботом.", "Заказ №{id} создан! Реквизиты и инструкция — в чате с ботом."),
#|    "min_order_err": ("cart", "Мінімальна сума замовлення: {n}", "Минимальная сумма заказа: {n}"),
#|    "stock_err": ("cart", "Деяких предметів уже немає в потрібній кількості", "Некоторых предметов уже нет в нужном количестве"),
#|    "open_bot": ("cart", "Відкрити чат з ботом", "Открыть чат с ботом"),
#|    "pay_note": ("cart", "Після замовлення бот покаже реквізити. Оплати та надішли чек.", "После заказа бот покажет реквизиты. Оплати и отправь чек."),
#|    "to_inventory_chk": ("cart", "Зарахувати в мій інвентар (для апгрейдера / виведення пізніше)", "Зачислить в мой инвентарь (для апгрейдера / вывода позже)"),
#|    # --- апгрейдер та інвентар
#|    "upg_title": ("upgrader", "Апгрейдер", "Апгрейдер"),
#|    "upg_fair": ("upgrader", "Чесна гра", "Честная игра"),
#|    "upg_closed": ("upgrader", "Апгрейдер тимчасово закритий адміністратором.", "Апгрейдер временно закрыт администратором."),
#|    "upg_banned": ("upgrader", "Доступ до апгрейдера обмежено.", "Доступ к апгрейдеру ограничен."),
#|    "upg_need_18": ("upgrader", "Підтвердь вік 18+ для гри в апгрейдері.", "Подтверди возраст 18+ для игры в апгрейдере."),
#|    "upg_18_btn": ("upgrader", "Мені є 18+ — Підтвердити", "Мне есть 18+ — Подтвердить"),
#|    "upg_daily_limit": ("upgrader", "Досягнуто добовий ліміт ігор в апгрейдері.", "Достигнут суточный лимит игр в апгрейдере."),
#|    "upg_pick_inv": ("upgrader", "Обери предмети", "Выберите предметы"),
#|    "upg_your_items": ("upgrader", "Твій інвентар", "Ваш инвентарь"),
#|    "upg_pick_target": ("upgrader", "Обери ціль", "Выберите предмет для апгрейда"),
#|    "upg_target_item": ("upgrader", "Предмет для апгрейду", "Предмет для апгрейда"),
#|    "upg_chance": ("upgrader", "Шанс", "Шанс"),
#|    "upg_mult": ("upgrader", "Множник", "Множитель"),
#|    "upg_spin": ("upgrader", "Прокрутити колесо", "Крутить колесо"),
#|    "upg_win_msg": ("upgrader", "Вітаємо! Виграно: {name}!", "Поздравляем! Выиграно: {name}!"),
#|    "upg_lose_msg": ("upgrader", "Цього разу не пощастило. Перевір seed в історії.", "В этот раз не повезло. Проверь seed в истории."),
#|    "upg_inv_empty": ("upgrader", "Інвентар порожній. Купуй товари з галочкою «в інвентар» або отримай видачу.", "Инвентарь пуст. Покупай товары с галочкой «в инвентарь» или получи выдачу."),
#|    "upg_withdraw": ("upgrader", "Вивести в гру", "Вывести в игру"),
#|    "upg_withdrawing": ("upgrader", "Очікує видачі в грі", "Ожидает выдачи в игре"),
#|    "upg_withdraw_sent": ("upgrader", "Запит на виведення надіслано адміну!", "Запрос на вывод отправлен админу!"),
#|    "upg_history": ("upgrader", "Історія", "История"),
#|    "upg_top": ("upgrader", "Топ виграшів", "Топ выигрышей"),
#|    "upg_live": ("upgrader", "Останні ігри", "Последние игры"),
#|    "target_must_be_higher": ("upgrader", "Ціль має бути дорожчою за обрану ставку.", "Цель должна быть дороже выбранной ставки."),
#|    "min_mult": ("upgrader", "Занадто малий множник для обраної цілі.", "Слишком маленький множитель для выбранной цели."),
#|    "max_mult": ("upgrader", "Занадто великий множник для обраної цілі.", "Слишком большой множитель для выбранной цели."),
#|    "upg_no_items": ("upgrader", "Обери хоча б один предмет зі свого інвентаря.", "Выбери хотя бы один предмет из своего инвентаря."),
#|    "upg_items_unavailable": ("upgrader", "Обрані предмети вже недоступні.", "Выбранные предметы уже недоступны."),
#|    "upg_bad_target": ("upgrader", "Обрана ціль недоступна.", "Выбранная цель недоступна."),
#|    # --- профіль
#|    "profile_title": ("profile", "Профіль", "Профиль"),
#|    "my_orders": ("profile", "Мої замовлення", "Мои заказы"),
#|    "no_orders": ("profile", "Замовлень ще немає", "Заказов пока нет"),
#|    "favorites": ("profile", "Обране", "Избранное"),
#|    "no_favs": ("profile", "В обраному порожньо", "В избранном пусто"),
#|    "language": ("profile", "Мова", "Язык"),
#|    "support": ("profile", "Підтримка", "Поддержка"),
#|    "support_text": ("profile", "Питання по замовленню? Пиши — відповімо швидко.", "Вопрос по заказу? Пиши — ответим быстро."),
#|    "write_support": ("profile", "Написати в підтримку", "Написать в поддержку"),
#|    "order_n": ("profile", "Замовлення №{id}", "Заказ №{id}"),
#|    "cancel_order": ("profile", "Скасувати замовлення", "Отменить заказ"),
#|    "order_cancelled": ("profile", "Замовлення скасовано", "Заказ отменён"),
#|    "status_new": ("profile", "Очікує оплати", "Ожидает оплаты"),
#|    "status_checking": ("profile", "Перевіряємо оплату", "Проверяем оплату"),
#|    "status_paid": ("profile", "Оплачено, готуємо видачу", "Оплачено, готовим выдачу"),
#|    "status_done": ("profile", "Видано ✅", "Выдано ✅"),
#|    "status_rejected": ("profile", "Відхилено", "Отклонено"),
#|    "status_cancelled": ("profile", "Скасовано", "Отменён"),
#|    "reviews_title": ("profile", "Відгуки покупців", "Отзывы покупателей"),
#|    "write_review": ("profile", "Залишити відгук", "Оставить отзыв"),
#|    "review_ph": ("profile", "Як усе пройшло?", "Как всё прошло?"),
#|    "review_thanks": ("profile", "Дякуємо за відгук!", "Спасибо за отзыв!"),
#|    "no_reviews": ("profile", "Відгуків поки немає", "Отзывов пока нет"),
#|    # --- FAQ
#|    "faq_title": ("faq", "Часті питання", "Частые вопросы"),
#|    "faq_1_q": ("faq", "Як відбувається видача?", "Как происходит выдача?"),
#|    "faq_1_a": ("faq", "Після підтвердження оплати ми домовляємось про трейд у грі. Потрібен лише твій нік у Roblox.", "После подтверждения оплаты мы договариваемся о трейде в игре. Нужен только твой ник в Roblox."),
#|    "faq_2_q": ("faq", "Скільки чекати?", "Сколько ждать?"),
#|    "faq_2_a": ("faq", "Зазвичай від 5 до 30 хвилин після підтвердження оплати.", "Обычно от 5 до 30 минут после подтверждения оплаты."),
#|    "faq_3_q": ("faq", "Як оплатити?", "Как оплатить?"),
#|    "faq_3_a": ("faq", "Обери спосіб оплати при оформленні — бот покаже реквізити. Після оплати надішли скріншот чека.", "Выбери способ оплаты при оформлении — бот покажет реквизиты. После оплаты отправь скриншот чека."),
#|    "faq_4_q": ("faq", "Що, якщо щось не так?", "Что, если что-то не так?"),
#|    "faq_4_a": ("faq", "Напиши в підтримку — розберемось і виправимо ситуацію.", "Напиши в поддержку — разберёмся и исправим ситуацию."),
#|    # --- бот
#|    "bot_choose_lang": ("bot", "Обери мову / Выбери язык:", "Обери мову / Выбери язык:"),
#|    "bot_welcome": ("bot",
#|        "Привіт, {name}! 👋\nТут можна купити предмети для <b>Adopt Me</b> та <b>MM2</b>. Відкривай магазин або обирай товар прямо в чаті.",
#|        "Привет, {name}! 👋\nЗдесь можно купить предметы для <b>Adopt Me</b> и <b>MM2</b>. Открывай магазин или выбирай товар прямо в чате."),
#|    "bot_menu_shop": ("bot", "🛍 Відкрити магазин", "🛍 Открыть магазин"),
#|    "bot_menu_catalog": ("bot", "📚 Каталог у чаті", "📚 Каталог в чате"),
#|    "bot_menu_cart": ("bot", "🛒 Кошик", "🛒 Корзина"),
#|    "bot_menu_inv": ("bot", "🎒 Мій інвентар", "🎒 Мой инвентарь"),
#|    "bot_menu_orders": ("bot", "📦 Мої замовлення", "📦 Мои заказы"),
#|    "bot_menu_support": ("bot", "💬 Підтримка", "💬 Поддержка"),
#|    "bot_menu_lang": ("bot", "🌐 Мова", "🌐 Язык"),
#|    "bot_menu_title": ("bot", "Головне меню", "Главное меню"),
#|    "bot_games": ("bot", "Обери гру:", "Выбери игру:"),
#|    "bot_page": ("bot", "Сторінка {p}/{n}", "Страница {p}/{n}"),
#|    "bot_empty_cat": ("bot", "Тут поки порожньо.", "Здесь пока пусто."),
#|    "bot_back": ("bot", "⬅️ Назад", "⬅️ Назад"),
#|    "bot_menu": ("bot", "🏠 Меню", "🏠 Меню"),
#|    "bot_cart_cleared": ("bot", "Кошик очищено", "Корзина очищена"),
#|    "bot_clear": ("bot", "🗑 Очистити", "🗑 Очистить"),
#|    "bot_enter_nick": ("bot", "Напиши свій <b>нік у Roblox</b> (саме туди передамо предмет):", "Напиши свой <b>ник в Roblox</b> (именно туда передадим предмет):"),
#|    "bot_enter_promo": ("bot", "Є промокод? Напиши його або натисни «Пропустити».", "Есть промокод? Напиши его или нажми «Пропустить»."),
#|    "bot_skip": ("bot", "Пропустити", "Пропустить"),
#|    "bot_choose_pay": ("bot", "Обери спосіб оплати:", "Выбери способ оплаты:"),
#|    "bot_pay_instr": ("bot",
#|        "🧾 <b>Замовлення №{id}</b>\nДо сплати: <b>{total}</b>\n\n<b>{title}</b>\n<code>{details}</code>\n{note}\n\nПісля оплати натисни кнопку нижче та надішли скріншот чека.",
#|        "🧾 <b>Заказ №{id}</b>\nК оплате: <b>{total}</b>\n\n<b>{title}</b>\n<code>{details}</code>\n{note}\n\nПосле оплаты нажми кнопку ниже и отправь скриншот чека."),
#|    "bot_paid_btn": ("bot", "✅ Я оплатив(ла)", "✅ Я оплатил(а)"),
#|    "bot_send_receipt": ("bot", "Надішли скріншот чека (фото або файл) одним повідомленням:", "Отправь скриншот чека (фото или файл) одним сообщением:"),
#|    "bot_receipt_ok": ("bot", "Чек отримано ✅ Перевіряємо оплату, це займе кілька хвилин.", "Чек получен ✅ Проверяем оплату, это займёт несколько минут."),
#|    "bot_order_confirmed": ("bot", "💛 Оплату по замовленню №{id} підтверджено! Скоро напишемо для передачі в грі. Нік: <b>{nick}</b>.", "💛 Оплата по заказу №{id} подтверждена! Скоро напишем для передачи в игре. Ник: <b>{nick}</b>."),
#|    "bot_order_inv_credited": ("bot", "🎒 Оплату по замовленню №{id} підтверджено! Предмети зараховано у твій інвентар.", "🎒 Оплата по заказу №{id} подтверждена! Предметы зачислены в твой инвентарь."),
#|    "bot_order_rejected": ("bot", "❌ Замовлення №{id} відхилено. {note}\nНапиши в підтримку, якщо це помилка.", "❌ Заказ №{id} отклонён. {note}\nНапиши в поддержку, если это ошибка."),
#|    "bot_order_done": ("bot", "🎉 Замовлення №{id} видано! Дякуємо за покупку. Залишити відгук можна в міні-апці (Профіль).", "🎉 Заказ №{id} выдан! Спасибо за покупку. Оставить отзыв можно в мини-аппе (Профиль)."),
#|    "bot_order_expired": ("bot", "⌛ Замовлення №{id} скасовано: час на оплату вийшов.", "⌛ Заказ №{id} отменён: время на оплату истекло."),
#|    "bot_banned": ("bot", "Доступ обмежено.", "Доступ ограничен."),
#|    "bot_cancel": ("bot", "Скасувати", "Отмена"),
#|    "bot_cancelled": ("bot", "Скасовано.", "Отменено."),
#|    "bot_not_found": ("bot", "Не знайдено.", "Не найдено."),
#|    "bot_support": ("bot", "Підтримка: {contact}\nПиши, якщо є питання по замовленню.", "Поддержка: {contact}\nПиши, если есть вопросы по заказу."),
#|    "bot_no_orders": ("bot", "Замовлень ще немає.", "Заказов пока нет."),
#|    "bot_orders_title": ("bot", "<b>Мої замовлення</b>", "<b>Мои заказы</b>"),
#|    "bot_added": ("bot", "Додано в кошик ✅", "Добавлено в корзину ✅"),
#|    "bot_buy": ("bot", "🛒 В кошик", "🛒 В корзину"),
#|    "bot_checkout": ("bot", "✅ Оформити", "✅ Оформить"),
#|    "bot_use_saved_nick": ("bot", "Використати: {nick}", "Использовать: {nick}"),
#|    "bot_lang_set": ("bot", "Мову змінено ✅", "Язык изменён ✅"),
#|}
#|
#|DEMO_PRODUCTS = [
#|    ("adopt", "pet", "Shadow Dragon", "Легендарний пет з Halloween-події. Один із найрідкісніших у грі.", "Легендарный пет с Halloween-события. Один из самых редких в игре.", 1500, 1800, "legendary", "normal", 1, 1, 1, 1),
#|    ("adopt", "pet", "Frost Dragon", "Легендарний дракон. Дуже популярний у трейдах.", "Легендарный дракон. Очень популярен в трейдах.", 900, 0, "legendary", "normal", 1, 1, 2, 1),
#|    ("adopt", "pet", "Bat Dragon", "Легендарний пет із Halloween-яйця.", "Легендарный пет из Halloween-яйца.", 650, 0, "legendary", "normal", 1, 1, 3, 0),
#|    ("adopt", "pet", "Giraffe", "Легендарний пет. Fly + Ride.", "Легендарный пет. Fly + Ride.", 220, 250, "legendary", "normal", 1, 1, 5, 0),
#|    ("adopt", "pet", "Neon Owl", "Neon-версія ультра-рідкісного пета.", "Neon-версия ультра-редкого пета.", 180, 0, "ultra_rare", "neon", 1, 1, 4, 0),
#|    ("adopt", "pet", "Mega Neon Parrot", "Mega Neon — найвищий рівень трансформації пета.", "Mega Neon — высший уровень трансформации пета.", 480, 0, "ultra_rare", "mega", 1, 1, 2, 1),
#|    ("adopt", "pet", "Flamingo", "Ультра-рідкісний пет. Fly + Ride.", "Ультра-редкий пет. Fly + Ride.", 120, 0, "ultra_rare", "normal", 1, 1, 6, 0),
#|    ("adopt", "pet", "Crow", "Ультра-рідкісний пет з Pet Shop.", "Ультра-редкий пет из Pet Shop.", 90, 0, "ultra_rare", "normal", 1, 1, 6, 0),
#|    ("adopt", "potion", "Fly Potion", "Зілля Fly: пет отримує крила і може літати з тобою.", "Зелье Fly: пет получает крылья и может летать с тобой.", 25, 0, "common", "normal", 0, 0, 40, 0),
#|    ("adopt", "potion", "Ride Potion", "Зілля Ride: на пета можна їздити верхи.", "Зелье Ride: на пета можно ездить верхом.", 25, 0, "common", "normal", 0, 0, 40, 0),
#|    ("adopt", "egg", "Royal Egg", "Яйце з шансом випасти рідкісним петам.", "Яйцо с шансом выпадения редких петов.", 60, 0, "rare", "normal", 0, 0, 10, 0),
#|    ("mm2", "knife", "Harvester", "Ancient Godly ніж. Культовий скін для колекціонерів.", "Ancient Godly нож. Культовый скин для коллекционеров.", 190, 0, "ancient", "normal", 0, 0, 3, 1),
#|    ("mm2", "knife", "Icepiercer", "Ancient Godly ніж із зимової події.", "Ancient Godly нож из зимнего события.", 230, 260, "ancient", "normal", 0, 0, 2, 1),
#|    ("mm2", "knife", "Heartblade", "Godly ніж із Valentine-події.", "Godly нож из Valentine-события.", 90, 0, "godly", "normal", 0, 0, 5, 0),
#|    ("mm2", "gun", "Chroma Swirly Gun", "Chroma-пістолет з анімованим переливом кольорів.", "Chroma-пистолет с анимированным переливом цветов.", 75, 0, "chroma", "normal", 0, 0, 5, 0),
#|    ("mm2", "gun", "Luger", "Godly пістолет — класика для трейдів.", "Godly пистолет — классика для трейдов.", 55, 0, "godly", "normal", 0, 0, 8, 0),
#|    ("mm2", "set", "Batwing Set", "Ancient набір: ніж + пістолет у стилі Halloween.", "Ancient набор: нож + пистолет в стиле Halloween.", 150, 170, "ancient", "normal", 0, 0, 4, 0),
#|    ("mm2", "set", "Vampire Set", "Рідкісний набір Godly-предметів.", "Редкий набор Godly-предметов.", 1300, 0, "godly", "normal", 0, 0, 1, 0),
#|    ("mm2", "bundle", "Vintage Bundle", "Бандл із винтажних предметів.", "Бандл из винтажных предметов.", 110, 0, "vintage", "normal", 0, 0, 6, 0),
#|]
#|
#|DEMO_BANNERS = [
#|    ("🎁", "Знижки на Adopt Me", "Скидки на Adopt Me", "Пети, неони та зілля за вигідними цінами", "Петы, неоны и зелья по выгодным ценам", "adopt"),
#|    ("🔪", "Нові ножі в MM2", "Новые ножи в MM2", "Godly та Ancient — вже в каталозі", "Godly и Ancient — уже в каталоге", "mm2"),
#|]
#|
#|DEMO_PAYMENTS = [
#|    ("Картка (Monobank / Privat)", "0000 0000 0000 0000", "Вкажи в коментарі номер замовлення"),
#|]
#|@@END
#|@@FILE shopbot/server.py
#|"""Веб-сервер (aiohttp): віддає міні-апку, API для покупців та API адмін-панелі."""
#|import asyncio
#|import csv
#|import hashlib
#|import hmac
#|import io
#|import json
#|import logging
#|import secrets
#|import time
#|from pathlib import Path
#|from urllib.parse import parse_qsl
#|
#|from aiohttp import web
#|from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
#|
#|import config
#|import db
#|import seed
#|import services
#|
#|log = logging.getLogger("server")
#|ORDER_STATUSES = ("new", "checking", "paid", "done", "rejected", "cancelled")
#|
#|
#|def j(data, status=200):
#|    return web.json_response(data, status=status, dumps=lambda o: json.dumps(o, ensure_ascii=False))
#|
#|
#|async def body(request) -> dict:
#|    try:
#|        data = await request.json()
#|        return data if isinstance(data, dict) else {}
#|    except Exception:
#|        return {}
#|
#|
#|def to_int(v, default=0):
#|    try:
#|        return int(v)
#|    except (TypeError, ValueError):
#|        return default
#|
#|
#|# ───────────── авторизація Telegram WebApp ─────────────
#|def verify_init_data(init_data: str):
#|    if not init_data:
#|        return None
#|    try:
#|        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
#|        got = pairs.pop("hash", None)
#|        if not got:
#|            return None
#|        check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
#|        secret = hmac.new(b"WebAppData", config.BOT_TOKEN.encode(), hashlib.sha256).digest()
#|        calc = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
#|        if not hmac.compare_digest(calc, got):
#|            return None
#|        if time.time() - int(pairs.get("auth_date", 0)) > 7 * 86400:
#|            return None
#|        return json.loads(pairs["user"])
#|    except Exception:
#|        return None
#|
#|
#|@web.middleware
#|async def auth_mw(request, handler):
#|    path = request.path
#|    if path.startswith("/api/"):
#|        tgu = verify_init_data(request.headers.get("X-Init-Data", ""))
#|        if not tgu and config.DEV:
#|            tgu = {"id": config.ADMIN_ID or 1, "first_name": "Dev", "username": "dev"}
#|        if not tgu:
#|            return j({"error": "auth"}, 401)
#|        user, _ = await db.upsert_user(tgu["id"], tgu.get("username"), tgu.get("first_name"))
#|        is_admin = bool(config.ADMIN_ID) and tgu["id"] == config.ADMIN_ID
#|        if user["banned"] and not is_admin:
#|            return j({"error": "banned"}, 403)
#|        request["user"] = user
#|        request["is_admin"] = is_admin
#|        if path.startswith("/api/admin/") and not is_admin:
#|            return j({"error": "forbidden"}, 403)
#|    try:
#|        return await handler(request)
#|    except web.HTTPException:
#|        raise
#|    except Exception as e:
#|        log.exception("API error: %s", e)
#|        return j({"error": "server", "message": str(e)}, 500)
#|
#|
#|# ───────────── публічне API ─────────────
#|def product_public(p: dict) -> dict:
#|    return {k: p[k] for k in ("id", "game", "category", "name", "desc_uk", "desc_ru", "price", "old_price", "photo",
#|                              "rarity", "variant", "fly", "ride", "stock", "hot", "sold", "views")}
#|
#|
#|async def cart_payload(uid: int, promo: str = "") -> dict:
#|    rows = await db.cart_get(uid)
#|    totals = await services.calc_totals(rows, promo)
#|    return {"items": [{product_public(r), "qty": r["qty"]} for r in rows], totals}
#|
#|
#|async def api_bootstrap(request):
#|    u = request["user"]
#|    s = await db.public_settings()
#|    numbers = await db.fetchone("SELECT COALESCE(SUM(sold),0) sold, COUNT() items FROM products WHERE active=1")
#|    rating = await db.fetchone("SELECT COALESCE(AVG(rating),0) r, COUNT() c FROM reviews WHERE visible=1")
#|    seed_row = await services.ensure_seed(u["id"])
#|    return j({
#|        "user": {"id": u["id"], "first_name": u["first_name"], "username": u["username"], "lang": u["lang"],
#|                 "roblox_nick": u["roblox_nick"], "is_admin": request["is_admin"],
#|                 "upg_banned": bool(u.get("upg_banned")), "age_verified": bool(u.get("age_verified"))},
#|        "settings": s,
#|        "texts": await db.texts(),
#|        "banners": await db.banners() if s.get("show_banners") == "1" else [],
#|        "favs": await db.fav_ids(u["id"]),
#|        "cart": await cart_payload(u["id"]),
#|        "numbers": {"sold": numbers["sold"], "items": numbers["items"], "rating": round(rating["r"], 1), "reviews": rating["c"]},
#|        "upgrader": {
#|            "config": await services.upgrader_config(),
#|            "server_seed_hash": seed_row["server_seed_hash"],
#|            "client_seed": seed_row["client_seed"],
#|            "nonce": seed_row["nonce"],
#|            "games_today": await db.user_games_today(u["id"]),
#|        },
#|    })
#|
#|
#|async def api_products(request):
#|    q = request.query
#|    u = request["user"]
#|    ids = await db.fav_ids(u["id"]) if q.get("fav") == "1" else None
#|    items, total = await db.list_products(
#|        game=q.get("game") or None, q=q.get("q") or None, rarity=q.get("rarity") or None,
#|        category=q.get("category") or None, variant=q.get("variant") or None, sort=q.get("sort", "new"),
#|        in_stock=q.get("in_stock") == "1", hot=q.get("hot") == "1", ids=ids,
#|        limit=min(to_int(q.get("limit"), 60), 200), offset=to_int(q.get("offset"), 0))
#|    return j({"items": [product_public(p) for p in items], "total": total})
#|
#|
#|async def api_product(request):
#|    p = await db.get_product(to_int(request.match_info["id"]))
#|    if not p or not p["active"]:
#|        return j({"error": "not_found"}, 404)
#|    await db.add_view(p["id"])
#|    revs = await db.reviews(product_id=p["id"], limit=10)
#|    return j({"product": product_public(p), "reviews": [
#|        {"rating": r["rating"], "text": r["text"], "name": r["first_name"], "created": r["created"]} for r in revs]})
#|
#|
#|async def api_fav(request):
#|    b = await body(request)
#|    state = await db.fav_toggle(request["user"]["id"], to_int(b.get("product_id")))
#|    return j({"fav": state})
#|
#|
#|async def api_cart(request):
#|    return j(await cart_payload(request["user"]["id"], request.query.get("promo", "")))
#|
#|
#|async def api_cart_set(request):
#|    u, b = request["user"], await body(request)
#|    p = await db.get_product(to_int(b.get("product_id")))
#|    if not p or not p["active"]:
#|        return j({"error": "not_found"}, 404)
#|    qty = max(0, to_int(b.get("qty")))
#|    limit_cfg = to_int(await db.setting("max_cart_items", "30"), 30)
#|    cap = p["stock"] if p["stock"] >= 0 else limit_cfg
#|    qty = min(qty, cap, limit_cfg)
#|    await db.cart_set(u["id"], p["id"], qty)
#|    return j(await cart_payload(u["id"], b.get("promo", "")))
#|
#|
#|async def api_cart_clear(request):
#|    await db.cart_clear(request["user"]["id"])
#|    return j(await cart_payload(request["user"]["id"]))
#|
#|
#|async def api_promo(request):
#|    b = await body(request)
#|    return j(await cart_payload(request["user"]["id"], (b.get("code") or "").strip()))
#|
#|
#|async def api_payments(request):
#|    return j([{"id": p["id"], "title": p["title"], "note": p["note"]} for p in await db.payments()])
#|
#|
#|async def api_order_create(request):
#|    u, b = request["user"], await body(request)
#|    order, err = await services.create_order(
#|        request.app["bot"], u, b.get("nick", ""), to_int(b.get("payment_id")), (b.get("promo") or "").strip(),
#|        (b.get("comment") or "")[:300], source="miniapp", to_inventory=bool(b.get("to_inventory")))
#|    if err:
#|        s = await db.settings()
#|        msg = await db.t(err, u["lang"], n=services.money(s.get("min_order", 0), s.get("currency", "₴")))
#|        return j({"ok": False, "error": err, "message": msg}, 400)
#|    return j({"ok": True, "order": order})
#|
#|
#|async def api_orders(request):
#|    return j(await db.user_orders(request["user"]["id"], 30))
#|
#|
#|async def api_order_cancel(request):
#|    u, b = request["user"], await body(request)
#|    order = await db.get_order(to_int(b.get("id")))
#|    if not order or order["user_id"] != u["id"] or order["status"] != "new":
#|        return j({"ok": False}, 400)
#|    await services.set_status(request.app["bot"], order["id"], "cancelled", u["id"])
#|    return j({"ok": True})
#|
#|
#|async def api_lang(request):
#|    b = await body(request)
#|    await db.set_lang(request["user"]["id"], b.get("lang", "uk"))
#|    return j({"ok": True})
#|
#|
#|async def api_nick(request):
#|    b = await body(request)
#|    await db.set_nick(request["user"]["id"], (b.get("nick") or "").strip())
#|    return j({"ok": True})
#|
#|
#|async def api_review(request):
#|    u, b = request["user"], await body(request)
#|    done = await db.fetchone("SELECT id FROM orders WHERE user_id=? AND status='done' ORDER BY id DESC LIMIT 1", (u["id"],))
#|    if not done:
#|        return j({"ok": False, "error": "no_done_order"}, 400)
#|    text = (b.get("text") or "").strip()
#|    if len(text) < 2:
#|        return j({"ok": False}, 400)
#|    await db.add_review(u["id"], to_int(b.get("product_id")), done["id"], to_int(b.get("rating"), 5), text)
#|    return j({"ok": True})
#|
#|
#|async def api_reviews(request):
#|    rows = await db.reviews(limit=20)
#|    return j([{"rating": r["rating"], "text": r["text"], "name": r["first_name"], "created": r["created"]} for r in rows])
#|
#|
#|# ───────────── інвентар та виведення ─────────────
#|async def api_inventory(request):
#|    u = request["user"]
#|    items = await db.user_inventory(u["id"], statuses=("available", "withdrawing"), limit=100)
#|    return j({"items": items})
#|
#|
#|async def api_inventory_withdraw(request):
#|    u, b = request["user"], await body(request)
#|    item_id = to_int(b.get("item_id"))
#|    nick = (b.get("nick") or u.get("roblox_nick") or "").strip()[:40]
#|    if not nick:
#|        return j({"ok": False, "error": "nick_required", "message": await db.t("nick_required", u["lang"])}, 400)
#|    item = await db.request_withdraw_inventory(u["id"], item_id, nick)
#|    if not item:
#|        return j({"ok": False, "error": "not_found", "message": await db.t("bot_not_found", u["lang"])}, 404)
#|    await db.set_nick(u["id"], nick)
#|    await db.log(u["id"], "inv_withdraw", f"inv#{item_id} -> {nick}")
#|    if config.ADMIN_ID:
#|        cur = await services.cur()
#|        kb = InlineKeyboardMarkup(inline_keyboard=[
#|            [InlineKeyboardButton(text="✅ Передано", callback_data=f"wd:done:{item['id']}"),
#|             InlineKeyboardButton(text="↩️ Повернути", callback_data=f"wd:ret:{item['id']}")],
#|            [InlineKeyboardButton(text="💬 Написати гравцю", url=f"tg://user?id={u['id']}")]
#|        ])
#|        try:
#|            await request.app["bot"].send_message(
#|                config.ADMIN_ID,
#|                f"🎒 <b>Запит на виведення з інвентаря</b>\n"
#|                f"👤 {services.user_link(u)}\n"
#|                f"🎁 Предмет: <b>{services.esc(item['item_name'])}</b> ({services.money(item['value'], cur)})\n"
#|                f"🎮 Roblox нік: <code>{services.esc(nick)}</code>\n"
#|                f"🔑 Запис інвентаря: <code>#{item['id']}</code>",
#|                reply_markup=kb
#|            )
#|        except Exception as e:
#|            log.warning("withdraw notify failed: %s", e)
#|    return j({"ok": True, "item": item})
#|
#|
#|# ───────────── API апгрейдера ─────────────
#|async def api_upg_state(request):
#|    u = request["user"]
#|    cfg = await services.upgrader_config()
#|    seed_row = await services.ensure_seed(u["id"])
#|    inv = await db.user_inventory(u["id"], statuses=("available", "withdrawing"), limit=100)
#|    targets, _ = await db.list_products(only_active=True, sort="price_asc", limit=200)
#|    return j({
#|        "config": cfg,
#|        "user": {"upg_banned": bool(u.get("upg_banned")), "age_verified": bool(u.get("age_verified")), "roblox_nick": u.get("roblox_nick") or ""},
#|        "server_seed_hash": seed_row["server_seed_hash"],
#|        "client_seed": seed_row["client_seed"],
#|        "nonce": seed_row["nonce"],
#|        "games_today": await db.user_games_today(u["id"]),
#|        "inventory": inv,
#|        "targets": [product_public(p) for p in targets if float(p.get("price") or 0) > 0],
#|        "history": await db.user_upgrader_games(u["id"], 25),
#|        "top": await db.top_upgrader_wins(10),
#|        "live": await db.recent_upgrader_games(20),
#|    })
#|
#|
#|async def api_upg_verify_age(request):
#|    u = request["user"]
#|    await db.set_age_verified(u["id"], True)
#|    return j({"ok": True, "age_verified": True})
#|
#|
#|async def api_upg_seed(request):
#|    u = request["user"]
#|    b = await body(request)
#|    c_seed = (b.get("client_seed") or "").strip()[:64]
#|    if not c_seed:
#|        c_seed = secrets.token_hex(8)
#|    row = await services.ensure_seed(u["id"], client_seed=c_seed)
#|    return j({"ok": True, "server_seed_hash": row["server_seed_hash"], "client_seed": row["client_seed"], "nonce": row["nonce"]})
#|
#|
#|async def api_upg_spin(request):
#|    u, b = request["user"], await body(request)
#|    inv_ids = b.get("inventory_ids") or []
#|    target_id = to_int(b.get("target_product_id"))
#|    client_seed = (b.get("client_seed") or "").strip()[:64]
#|    res, err = await services.run_upgrade(request.app["bot"], u, inv_ids, target_id, client_seed=client_seed)
#|    if err:
#|        msg = await db.t(err, u["lang"])
#|        return j({"ok": False, "error": err, "message": msg}, 400)
#|    return j({"ok": True, "result": res, "games_today": await db.user_games_today(u["id"])})
#|
#|
#|# ───────────── адмін API ─────────────
#|async def adm_stats(request):
#|    s = await db.stats()
#|    s["last_broadcast"] = await db.setting("last_broadcast", "")
#|    return j(s)
#|
#|
#|async def adm_products(request):
#|    q = request.query
#|    items, total = await db.list_products(
#|        game=q.get("game") or None, q=q.get("q") or None, sort=q.get("sort", "manual"), only_active=False,
#|        limit=min(to_int(q.get("limit"), 200), 500), offset=to_int(q.get("offset"), 0))
#|    return j({"items": items, "total": total})
#|
#|
#|async def adm_product_save(request):
#|    b = await body(request)
#|    if not (b.get("name") or "").strip():
#|        return j({"ok": False, "error": "name"}, 400)
#|    if b.get("game") not in ("adopt", "mm2"):
#|        return j({"ok": False, "error": "game"}, 400)
#|    pid = await db.save_product(b)
#|    await db.log(request["user"]["id"], "product_save", f"#{pid} {b.get('name')}")
#|    return j({"ok": True, "id": pid})
#|
#|
#|async def adm_product_delete(request):
#|    b = await body(request)
#|    await db.delete_product(to_int(b.get("id")))
#|    await db.log(request["user"]["id"], "product_delete", str(b.get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_product_dup(request):
#|    b = await body(request)
#|    p = await db.get_product(to_int(b.get("id")))
#|    if not p:
#|        return j({"ok": False}, 404)
#|    p.pop("id")
#|    p.update(name=p["name"] + " (копія)", sold=0, views=0)
#|    return j({"ok": True, "id": await db.save_product(p)})
#|
#|
#|async def adm_product_quick(request):
#|    """Швидка зміна одного поля: stock / price / active / hot."""
#|    b = await body(request)
#|    field = b.get("field")
#|    if field not in ("stock", "price", "old_price", "active", "hot", "sort"):
#|        return j({"ok": False}, 400)
#|    val = float(b.get("value") or 0) if field in ("price", "old_price") else to_int(b.get("value"))
#|    await db.execute(f"UPDATE products SET {field}=? WHERE id=?", (val, to_int(b.get("id"))))
#|    return j({"ok": True})
#|
#|
#|async def adm_products_bulk(request):
#|    b = await body(request)
#|    ids = [to_int(i) for i in b.get("ids", [])]
#|    action, val = b.get("action"), b.get("value")
#|    if not ids:
#|        return j({"ok": False}, 400)
#|    ph = ",".join("?" * len(ids))
#|    if action == "activate":
#|        await db.execute(f"UPDATE products SET active=1 WHERE id IN ({ph})", ids)
#|    elif action == "deactivate":
#|        await db.execute(f"UPDATE products SET active=0 WHERE id IN ({ph})", ids)
#|    elif action == "hot":
#|        await db.execute(f"UPDATE products SET hot=? WHERE id IN ({ph})", [to_int(val, 1), *ids])
#|    elif action == "stock":
#|        await db.execute(f"UPDATE products SET stock=? WHERE id IN ({ph})", [to_int(val), ids])
#|    elif action == "price_pct":
#|        await db.execute(f"UPDATE products SET price=ROUND(price(1+?/100.0),2) WHERE id IN ({ph})", [float(val or 0), *ids])
#|    elif action == "delete":
#|        for i in ids:
#|            await db.delete_product(i)
#|    else:
#|        return j({"ok": False}, 400)
#|    await db.log(request["user"]["id"], "bulk" + str(action), f"{len(ids)} шт.")
#|    return j({"ok": True})
#|
#|
#|async def adm_upload(request):
#|    reader = await request.multipart()
#|    field = await reader.next()
#|    if not field or field.name != "file":
#|        return j({"ok": False, "error": "no_file"}, 400)
#|    ext = Path(field.filename or "").suffix.lower()
#|    if ext not in config.ALLOWED_IMG:
#|        return j({"ok": False, "error": "bad_type"}, 400)
#|    name = secrets.token_hex(8) + ext
#|    path = config.UPLOAD_DIR / name
#|    size, limit = 0, config.MAX_UPLOAD_MB * 1024 * 1024
#|    with open(path, "wb") as f:
#|        while True:
#|            chunk = await field.read_chunk()
#|            if not chunk:
#|                break
#|            size += len(chunk)
#|            if size > limit:
#|                f.close()
#|                path.unlink(missing_ok=True)
#|                return j({"ok": False, "error": "too_big"}, 413)
#|            f.write(chunk)
#|    return j({"ok": True, "url": f"/uploads/{name}"})
#|
#|
#|async def adm_orders(request):
#|    q = request.query
#|    return j(await db.list_orders(status=q.get("status") or None, q=q.get("q", ""), limit=to_int(q.get("limit"), 100),
#|                                  offset=to_int(q.get("offset"), 0)))
#|
#|
#|async def adm_order_status(request):
#|    b = await body(request)
#|    if b.get("status") not in ORDER_STATUSES:
#|        return j({"ok": False}, 400)
#|    order, err = await services.set_status(request.app["bot"], to_int(b.get("id")), b["status"], request["user"]["id"],
#|                                           (b.get("note") or "")[:200])
#|    return j({"ok": bool(order), "order": order})
#|
#|
#|async def adm_texts(request):
#|    return j(await db.all_texts())
#|
#|
#|async def adm_text_save(request):
#|    b = await body(request)
#|    if not b.get("key"):
#|        return j({"ok": False}, 400)
#|    await db.set_text(b["key"], b.get("uk", ""), b.get("ru", ""))
#|    return j({"ok": True})
#|
#|
#|async def adm_text_reset(request):
#|    b = await body(request)
#|    await db.reset_text(b.get("key", ""))
#|    return j({"ok": True})
#|
#|
#|async def adm_settings(request):
#|    return j(await db.settings(refresh=True))
#|
#|
#|async def adm_settings_save(request):
#|    b = await body(request)
#|    values = b.get("values") or {}
#|    await db.set_settings(values)
#|    await db.log(request["user"]["id"], "settings", ", ".join(values.keys())[:200])
#|    return j({"ok": True})
#|
#|
#|async def adm_payments(request):
#|    return j(await db.payments(active_only=False))
#|
#|
#|async def adm_payment_save(request):
#|    b = await body(request)
#|    if not b.get("title") or not b.get("details"):
#|        return j({"ok": False}, 400)
#|    return j({"ok": True, "id": await db.save_payment(b)})
#|
#|
#|async def adm_payment_delete(request):
#|    await db.delete_payment(to_int((await body(request)).get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_promos(request):
#|    return j(await db.promos())
#|
#|
#|async def adm_promo_save(request):
#|    b = await body(request)
#|    if not (b.get("code") or "").strip():
#|        return j({"ok": False}, 400)
#|    await db.save_promo(b)
#|    return j({"ok": True})
#|
#|
#|async def adm_promo_delete(request):
#|    await db.delete_promo((await body(request)).get("code", ""))
#|    return j({"ok": True})
#|
#|
#|async def adm_banners(request):
#|    return j(await db.banners(active_only=False))
#|
#|
#|async def adm_banner_save(request):
#|    return j({"ok": True, "id": await db.save_banner(await body(request))})
#|
#|
#|async def adm_banner_delete(request):
#|    await db.delete_banner(to_int((await body(request)).get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_users(request):
#|    return j(await db.list_users(request.query.get("q", ""), limit=to_int(request.query.get("limit"), 100)))
#|
#|
#|async def adm_user_ban(request):
#|    b = await body(request)
#|    await db.set_banned(to_int(b.get("id")), bool(b.get("banned")))
#|    await db.log(request["user"]["id"], "ban" if b.get("banned") else "unban", str(b.get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_user_upg_ban(request):
#|    b = await body(request)
#|    await db.set_upg_banned(to_int(b.get("id")), bool(b.get("upg_banned")))
#|    await db.log(request["user"]["id"], "upg_ban" if b.get("upg_banned") else "upg_unban", str(b.get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_grant_item(request):
#|    b = await body(request)
#|    uid = to_int(b.get("user_id"))
#|    pid = to_int(b.get("product_id"))
#|    u = await db.get_user(uid)
#|    p = await db.get_product(pid)
#|    if not u or not p:
#|        return j({"ok": False, "message": "Користувача або товар не знайдено"}, 404)
#|    iid = await db.add_inventory_item(uid, p, source="admin_grant", value=float(p.get("price") or 0))
#|    await db.log(request["user"]["id"], "grant_item", f"user={uid} prod={pid} inv#{iid}")
#|    try:
#|        await request.app["bot"].send_message(uid, f"🎁 Тобі видано предмет в інвентар: <b>{services.esc(p['name'])}</b>!")
#|    except Exception:
#|        pass
#|    return j({"ok": True, "inventory_id": iid})
#|
#|
#|async def adm_withdrawals(request):
#|    return j(await db.list_withdraw_requests(100))
#|
#|
#|async def adm_withdrawal_resolve(request):
#|    b = await body(request)
#|    iid = to_int(b.get("item_id"))
#|    act = b.get("action")
#|    item = await db.get_inventory_item(iid)
#|    if not item:
#|        return j({"ok": False}, 404)
#|    if act == "done":
#|        await db.set_withdraw_status(iid, "withdrawn")
#|        await db.log(request["user"]["id"], "withdraw_done", f"inv#{iid}")
#|        try:
#|            await request.app["bot"].send_message(item["user_id"], f"✅ Предмет <b>{services.esc(item['item_name'])}</b> передано в грі!")
#|        except Exception:
#|            pass
#|    elif act == "return":
#|        await db.set_withdraw_status(iid, "available")
#|        await db.log(request["user"]["id"], "withdraw_return", f"inv#{iid}")
#|    else:
#|        return j({"ok": False}, 400)
#|    return j({"ok": True})
#|
#|
#|async def adm_upgrader_data(request):
#|    return j({
#|        "stats": await db.upgrader_stats(),
#|        "games": await db.recent_upgrader_games(40),
#|        "withdrawals": await db.list_withdraw_requests(50),
#|    })
#|
#|
#|async def adm_user_msg(request):
#|    b = await body(request)
#|    try:
#|        await request.app["bot"].send_message(to_int(b.get("id")), b.get("text", ""))
#|        return j({"ok": True})
#|    except Exception as e:
#|        return j({"ok": False, "message": str(e)}, 400)
#|
#|
#|async def adm_broadcast(request):
#|    b = await body(request)
#|    text_uk = (b.get("text_uk") or "").strip()
#|    if not text_uk:
#|        return j({"ok": False}, 400)
#|    lang = b.get("lang") if b.get("lang") in config.LANGS else None
#|    total = len(await db.all_user_ids(lang))
#|    asyncio.create_task(services.broadcast(request.app["bot"], text_uk, (b.get("text_ru") or "").strip(), lang, b.get("photo", "")))
#|    await db.log(request["user"]["id"], "broadcast", text_uk[:100])
#|    return j({"ok": True, "total": total})
#|
#|
#|async def adm_reviews(request):
#|    return j(await db.reviews(limit=100, visible_only=False))
#|
#|
#|async def adm_review_toggle(request):
#|    await db.review_toggle(to_int((await body(request)).get("id")))
#|    return j({"ok": True})
#|
#|
#|async def adm_logs(request):
#|    return j(await db.recent_logs(150))
#|
#|
#|async def adm_export_orders(request):
#|    rows = await db.list_orders(limit=100000)
#|    buf = io.StringIO()
#|    w = csv.writer(buf)
#|    w.writerow(["id", "created", "user_id", "username", "nick", "status", "total", "discount", "promo", "payment", "items"])
#|    for o in rows:
#|        items = "; ".join(f"{i['name']} x{i['qty']}" for i in o["items"])
#|        w.writerow([o["id"], time.strftime("%Y-%m-%d %H:%M", time.localtime(o["created"])), o["user_id"], o.get("username", ""),
#|                    o["roblox_nick"], o["status"], o["total"], o["discount"], o["promo"], o["payment_title"], items])
#|    return web.Response(text="\ufeff" + buf.getvalue(), content_type="text/csv", charset="utf-8")
#|
#|
#|async def adm_export_products(request):
#|    items, _ = await db.list_products(only_active=False, limit=100000)
#|    return web.Response(text=json.dumps(items, ensure_ascii=False, indent=1), content_type="application/json", charset="utf-8")
#|
#|
#|async def adm_import_products(request):
#|    b = await body(request)
#|    n = 0
#|    for p in b.get("items", []):
#|        if p.get("name") and p.get("game") in ("adopt", "mm2"):
#|            p.pop("id", None)
#|            await db.save_product(p)
#|            n += 1
#|    return j({"ok": True, "count": n})
#|
#|
#|# ───────────── статика ─────────────
#|async def index(request):
#|    return web.FileResponse(config.WEBAPP_DIR / "index.html")
#|
#|
#|async def admin_page(request):
#|    return web.FileResponse(config.WEBAPP_DIR / "admin.html")
#|
#|
#|@web.middleware
#|async def nocache_mw(request, handler):
#|    resp = await handler(request)
#|    if request.path.endswith((".html", ".js", ".css")) or request.path == "/":
#|        resp.headers["Cache-Control"] = "no-cache"
#|    return resp
#|
#|
#|def make_app(bot) -> web.Application:
#|    app = web.Application(middlewares=[nocache_mw, auth_mw], client_max_size=(config.MAX_UPLOAD_MB + 1) * 1024 * 1024)
#|    app["bot"] = bot
#|    r = app.router
#|    r.add_get("/", index)
#|    r.add_get("/admin", admin_page)
#|    r.add_get("/admin.html", admin_page)
#|    # публічне
#|    r.add_get("/api/bootstrap", api_bootstrap)
#|    r.add_get("/api/products", api_products)
#|    r.add_get("/api/product/{id}", api_product)
#|    r.add_post("/api/fav", api_fav)
#|    r.add_get("/api/cart", api_cart)
#|    r.add_post("/api/cart", api_cart_set)
#|    r.add_post("/api/cart/clear", api_cart_clear)
#|    r.add_post("/api/promo", api_promo)
#|    r.add_get("/api/payments", api_payments)
#|    r.add_post("/api/order", api_order_create)
#|    r.add_get("/api/orders", api_orders)
#|    r.add_post("/api/order/cancel", api_order_cancel)
#|    r.add_post("/api/lang", api_lang)
#|    r.add_post("/api/nick", api_nick)
#|    r.add_post("/api/review", api_review)
#|    r.add_get("/api/reviews", api_reviews)
#|    r.add_get("/api/inventory", api_inventory)
#|    r.add_post("/api/inventory/withdraw", api_inventory_withdraw)
#|    r.add_get("/api/upgrader/state", api_upg_state)
#|    r.add_post("/api/upgrader/verify-age", api_upg_verify_age)
#|    r.add_post("/api/upgrader/seed", api_upg_seed)
#|    r.add_post("/api/upgrader/spin", api_upg_spin)
#|    # адмін
#|    a = "/api/admin/"
#|    r.add_get(a + "stats", adm_stats)
#|    r.add_get(a + "products", adm_products)
#|    r.add_post(a + "product", adm_product_save)
#|    r.add_post(a + "product/delete", adm_product_delete)
#|    r.add_post(a + "product/dup", adm_product_dup)
#|    r.add_post(a + "product/quick", adm_product_quick)
#|    r.add_post(a + "products/bulk", adm_products_bulk)
#|    r.add_post(a + "upload", adm_upload)
#|    r.add_get(a + "orders", adm_orders)
#|    r.add_post(a + "order/status", adm_order_status)
#|    r.add_get(a + "texts", adm_texts)
#|    r.add_post(a + "text", adm_text_save)
#|    r.add_post(a + "text/reset", adm_text_reset)
#|    r.add_get(a + "settings", adm_settings)
#|    r.add_post(a + "settings", adm_settings_save)
#|    r.add_get(a + "payments", adm_payments)
#|    r.add_post(a + "payment", adm_payment_save)
#|    r.add_post(a + "payment/delete", adm_payment_delete)
#|    r.add_get(a + "promos", adm_promos)
#|    r.add_post(a + "promo", adm_promo_save)
#|    r.add_post(a + "promo/delete", adm_promo_delete)
#|    r.add_get(a + "banners", adm_banners)
#|    r.add_post(a + "banner", adm_banner_save)
#|    r.add_post(a + "banner/delete", adm_banner_delete)
#|    r.add_get(a + "users", adm_users)
#|    r.add_post(a + "user/ban", adm_user_ban)
#|    r.add_post(a + "user/upg-ban", adm_user_upg_ban)
#|    r.add_post(a + "user/msg", adm_user_msg)
#|    r.add_post(a + "grant", adm_grant_item)
#|    r.add_get(a + "withdrawals", adm_withdrawals)
#|    r.add_post(a + "withdrawal/resolve", adm_withdrawal_resolve)
#|    r.add_get(a + "upgrader", adm_upgrader_data)
#|    r.add_post(a + "broadcast", adm_broadcast)
#|    r.add_get(a + "reviews", adm_reviews)
#|    r.add_post(a + "review/toggle", adm_review_toggle)
#|    r.add_get(a + "logs", adm_logs)
#|    r.add_get(a + "export/orders", adm_export_orders)
#|    r.add_get(a + "export/products", adm_export_products)
#|    r.add_post(a + "import/products", adm_import_products)
#|    # файли
#|    r.add_static("/uploads", config.UPLOAD_DIR)
#|    r.add_static("/", config.WEBAPP_DIR, show_index=False)
#|    return app
#|
#|
#|async def start(bot) -> web.AppRunner:
#|    app = make_app(bot)
#|    runner = web.AppRunner(app)
#|    await runner.setup()
#|    await web.TCPSite(runner, config.HOST, config.PORT).start()
#|    return runner
#|@@END
#|@@FILE shopbot/bot.py
#|"""Telegram-бот магазину Adopt Me / MM2: каталог, кошик, оформлення, інвентар, адмін-команди."""
#|import asyncio
#|import logging
#|
#|from aiogram import Bot, Dispatcher, F, Router, BaseMiddleware
#|from aiogram.client.default import DefaultBotProperties
#|from aiogram.enums import ParseMode
#|from aiogram.exceptions import TelegramBadRequest
#|from aiogram.filters import Command, CommandObject, CommandStart
#|from aiogram.fsm.context import FSMContext
#|from aiogram.fsm.state import State, StatesGroup
#|from aiogram.fsm.storage.memory import MemoryStorage
#|from aiogram.types import (BotCommand, CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
#|                           MenuButtonWebApp, Message, WebAppInfo)
#|
#|import config
#|import db
#|import server
#|import services
#|from services import esc, money
#|
#|log = logging.getLogger("bot")
#|router = Router()
#|admin = Router()
#|if config.ADMIN_ID:
#|    admin.message.filter(F.from_user.id == config.ADMIN_ID)
#|    admin.callback_query.filter(F.from_user.id == config.ADMIN_ID)
#|
#|PAGE_SIZE = 6
#|GAME_TITLES = {"adopt": "Adopt Me", "mm2": "MM2"}
#|
#|
#|class Checkout(StatesGroup):
#|    nick = State()
#|    promo = State()
#|    pay = State()
#|    receipt = State()
#|
#|
#|class AdminFlow(StatesGroup):
#|    reject_note = State()
#|    broadcast = State()
#|    broadcast_confirm = State()
#|
#|
#|# ───────────── middleware ─────────────
#|class UserMiddleware(BaseMiddleware):
#|    async def call(self, handler, event, data):
#|        tg = data.get("event_from_user")
#|        if tg and not tg.is_bot:
#|            user, is_new = await db.upsert_user(tg.id, tg.username, tg.first_name)
#|            if user["banned"] and tg.id != config.ADMIN_ID:
#|                text = await db.t("bot_banned", user["lang"])
#|                if isinstance(event, Message):
#|                    await event.answer(text)
#|                elif isinstance(event, CallbackQuery):
#|                    await event.answer(text, show_alert=True)
#|                return
#|            data["user"] = user
#|            data["is_new"] = is_new
#|        return await handler(event, data)
#|
#|
#|# ───────────── допоміжне ─────────────
#|def photo_ref(p: str):
#|    if not p:
#|        return None
#|    if p.startswith("/uploads/"):
#|        f = config.UPLOAD_DIR / p.split("/uploads/", 1)[1]
#|        return FSInputFile(f) if f.exists() else None
#|    return p
#|
#|
#|async def show(ev, text, kb=None):
#|    """Редагує повідомлення (для callback) або відправляє нове."""
#|    if isinstance(ev, CallbackQuery):
#|        msg = ev.message
#|        try:
#|            if msg.photo or msg.document:
#|                await msg.delete()
#|                await msg.answer(text, reply_markup=kb)
#|            else:
#|                await msg.edit_text(text, reply_markup=kb)
#|        except TelegramBadRequest as e:
#|            if "not modified" not in str(e):
#|                await msg.answer(text, reply_markup=kb)
#|        await ev.answer()
#|    else:
#|        await ev.answer(text, reply_markup=kb)
#|
#|
#|def btn(text, cb=None, url=None, web=None):
#|    if web:
#|        return InlineKeyboardButton(text=text, web_app=WebAppInfo(url=web))
#|    if url:
#|        return InlineKeyboardButton(text=text, url=url)
#|    return InlineKeyboardButton(text=text, callback_data=cb)
#|
#|
#|def kb(rows):
#|    return InlineKeyboardMarkup(inline_keyboard=rows)
#|
#|
#|async def main_menu(lang):
#|    t = lambda k: db.t(k, lang)
#|    rows = []
#|    if config.WEBAPP_URL:
#|        rows.append([btn(await t("bot_menu_shop"), web=config.WEBAPP_URL + "/")])
#|    rows.append([btn(await t("bot_menu_catalog"), "catalog"), btn(await t("bot_menu_cart"), "cart")])
#|    rows.append([btn(await t("bot_menu_inv"), "inv"), btn(await t("bot_menu_orders"), "orders")])
#|    rows.append([btn(await t("bot_menu_support"), "support"), btn(await t("bot_menu_lang"), "langmenu")])
#|    return kb(rows)
#|
#|
#|async def send_menu(ev, user, greeting=False):
#|    lang = user["lang"]
#|    key = "bot_welcome" if greeting else "bot_menu_title"
#|    text = await db.t(key, lang, name=esc(user["first_name"] or ""))
#|    markup = await main_menu(lang)
#|    photo = photo_ref(await db.setting("welcome_photo", "")) if greeting else None
#|    if photo and isinstance(ev, Message):
#|        try:
#|            await ev.answer_photo(photo, caption=text, reply_markup=markup)
#|            return
#|        except Exception:
#|            pass
#|    await show(ev, text, markup)
#|
#|
#|def contact_url(username: str) -> str:
#|    clean = (username or "rkefy").lstrip("@")
#|    return "https://t.me/" + clean
#|
#|
#|# ───────────── /start, мова ─────────────
#|@router.message(CommandStart())
#|async def cmd_start(m: Message, command: CommandObject, user: dict, is_new: bool, state: FSMContext):
#|    await state.clear()
#|    if is_new and command.args and command.args.startswith("ref"):
#|        try:
#|            ref = int(command.args[4:])
#|            if ref != user["id"]:
#|                await db.execute("UPDATE users SET ref_by=? WHERE id=? AND ref_by IS NULL", (ref, user["id"]))
#|        except ValueError:
#|            pass
#|    if is_new:
#|        await m.answer(await db.t("bot_choose_lang", "uk"), reply_markup=kb([[
#|            btn("🇺🇦 Українська", "setlang:uk"), btn("🇷🇺 Русский", "setlang:ru")]]))
#|        return
#|    await send_menu(m, user, greeting=True)
#|
#|
#|@router.callback_query(F.data == "langmenu")
#|async def cb_langmenu(c: CallbackQuery, user: dict):
#|    await show(c, await db.t("bot_choose_lang", user["lang"]), kb([[
#|        btn("🇺🇦 Українська", "setlang:uk"), btn("🇷🇺 Русский", "setlang:ru")]]))
#|
#|
#|@router.callback_query(F.data.startswith("setlang:"))
#|async def cb_setlang(c: CallbackQuery, user: dict):
#|    lang = c.data.split(":")[1]
#|    await db.set_lang(user["id"], lang)
#|    user["lang"] = lang
#|    await send_menu(c, user, greeting=True)
#|
#|
#|@router.callback_query(F.data == "menu")
#|async def cb_menu(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.clear()
#|    await send_menu(c, user)
#|
#|
#|@router.callback_query(F.data == "fsm_cancel")
#|async def cb_fsm_cancel(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.clear()
#|    await c.answer(await db.t("bot_cancelled", user["lang"]))
#|    await send_menu(c, user)
#|
#|
#|# ───────────── каталог ─────────────
#|@router.callback_query(F.data == "catalog")
#|async def cb_catalog(c: CallbackQuery, user: dict):
#|    lang, s = user["lang"], await db.settings()
#|    rows = []
#|    if s.get("show_adopt") == "1":
#|        rows.append([btn("🐾 Adopt Me", "pl:adopt:0")])
#|    if s.get("show_mm2") == "1":
#|        rows.append([btn("🔪 MM2", "pl:mm2:0")])
#|    rows.append([btn(await db.t("bot_menu", lang), "menu")])
#|    await show(c, await db.t("bot_games", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("pl:"))
#|async def cb_product_list(c: CallbackQuery, user: dict):
#|    , game, page = c.data.split(":")
#|    page = int(page)
#|    lang = user["lang"]
#|    cur = await services.cur()
#|    items, total = await db.list_products(game=game, sort="manual", limit=PAGE_SIZE, offset=page * PAGE_SIZE)
#|    pages = max(1, -(-total // PAGE_SIZE))
#|    intro = await db.t(f"{'adopt' if game == 'adopt' else 'mm2'}intro", lang)
#|    if not items:
#|        text = f"<b>{GAME_TITLES.get(game, game)}</b>\n\n{await db.t('bot_empty_cat', lang)}"
#|    else:
#|        text = f"<b>{GAME_TITLES.get(game, game)}</b>\n<i>{esc(intro)}</i>\n\n{await db.t('bot_page', lang, p=page + 1, n=pages)}"
#|    rows = []
#|    for p in items:
#|        mark = "🔥 " if p["hot"] else ""
#|        stock = "" if p["stock"] != 0 else " ✖"
#|        rows.append([btn(f"{mark}{p['name']} — {money(p['price'], cur)}{stock}", f"pr:{p['id']}:{game}:{page}")])
#|    nav = []
#|    if page > 0:
#|        nav.append(btn("◀️", f"pl:{game}:{page - 1}"))
#|    if page + 1 < pages:
#|        nav.append(btn("▶️", f"pl:{game}:{page + 1}"))
#|    if nav:
#|        rows.append(nav)
#|    rows.append([btn(await db.t("bot_back", lang), "catalog")])
#|    await show(c, text, kb(rows))
#|
#|
#|async def product_caption(p: dict, lang: str) -> str:
#|    cur = await services.cur()
#|    desc = p["desc_ru"] if lang == "ru" and p["desc_ru"] else p["desc_uk"]
#|    tx = lambda k: db.t(k, lang)
#|    lines = [f"<b>{esc(p['name'])}</b>"]
#|    tags = [await tx(f"r{p['rarity']}")]
#|    if p["variant"] != "normal":
#|        tags.append(await tx(f"v{p['variant']}"))
#|    if p["fly"]:
#|        tags.append("Fly")
#|    if p["ride"]:
#|        tags.append("Ride")
#|    lines.append(" · ".join(tags))
#|    if desc:
#|        lines.append(f"\n{esc(desc)}")
#|    price = money(p["price"], cur)
#|    if p["old_price"] and p["old_price"] > p["price"]:
#|        price = f"<s>{money(p['old_price'], cur)}</s> <b>{price}</b>"
#|    else:
#|        price = f"<b>{price}</b>"
#|    lines.append(f"\n{price}")
#|    if p["stock"] == 0:
#|        lines.append(f"❌ {await tx('out_of_stock')}")
#|    elif p["stock"] > 0 and await db.setting("show_stock_left") == "1":
#|        lines.append(f"✅ {await db.t('stock_left', lang, n=p['stock'])}")
#|    else:
#|        lines.append(f"✅ {await tx('in_stock')}")
#|    return "\n".join(lines)
#|
#|
#|@router.callback_query(F.data.startswith("pr:"))
#|async def cb_product(c: CallbackQuery, user: dict):
#|    _, pid, game, page = c.data.split(":")
#|    p = await db.get_product(int(pid))
#|    lang = user["lang"]
#|    if not p or not p["active"]:
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    await db.add_view(p["id"])
#|    caption = await product_caption(p, lang)
#|    rows = []
#|    if p["stock"] != 0:
#|        rows.append([btn(await db.t("bot_buy", lang), f"ad:{p['id']}:{game}:{page}")])
#|    rows.append([btn(await db.t("bot_menu_cart", lang), "cart"), btn(await db.t("bot_back", lang), f"pl:{game}:{page}")])
#|    markup = kb(rows)
#|    photo = photo_ref(p["photo"])
#|    if photo:
#|        try:
#|            await c.message.delete()
#|        except TelegramBadRequest:
#|            pass
#|        try:
#|            await c.message.answer_photo(photo, caption=caption, reply_markup=markup)
#|            await c.answer()
#|            return
#|        except TelegramBadRequest:
#|            pass
#|    await show(c, caption, markup)
#|
#|
#|@router.callback_query(F.data.startswith("ad:"))
#|async def cb_add(c: CallbackQuery, user: dict):
#|    , pid, * = c.data.split(":")
#|    p = await db.get_product(int(pid))
#|    lang = user["lang"]
#|    if not p or p["stock"] == 0:
#|        await c.answer(await db.t("out_of_stock", lang), show_alert=True)
#|        return
#|    qty = await db.cart_qty(user["id"], p["id"])
#|    limit = p["stock"] if p["stock"] > 0 else 99
#|    if qty + 1 > limit:
#|        await c.answer(await db.t("stock_err", lang), show_alert=True)
#|        return
#|    await db.cart_set(user["id"], p["id"], qty + 1)
#|    await c.answer(await db.t("bot_added", lang))
#|
#|
#|# ───────────── кошик ─────────────
#|async def render_cart(ev, user):
#|    lang = user["lang"]
#|    rows_db = await db.cart_get(user["id"])
#|    if not rows_db:
#|        await show(ev, await db.t("cart_empty", lang), kb([[btn(await db.t("bot_menu_catalog", lang), "catalog")],
#|                                                            [btn(await db.t("bot_menu", lang), "menu")]]))
#|        return
#|    cur = await services.cur()
#|    totals = await services.calc_totals(rows_db)
#|    lines = [f"🛒 <b>{await db.t('cart_title', lang)}</b>\n"]
#|    rows = []
#|    for r in rows_db:
#|        lines.append(f"• {esc(r['name'])} × {r['qty']} — {money(r['price'] * r['qty'], cur)}")
#|        rows.append([btn("➖", f"cq:{r['id']}:-1"), btn(f"{r['name'][:18]} ×{r['qty']}", f"pr:{r['id']}:{r['game']}:0"),
#|                     btn("➕", f"cq:{r['id']}:1")])
#|    lines.append(f"\n<b>{await db.t('total', lang)}: {money(totals['total'], cur)}</b>")
#|    rows.append([btn(await db.t("bot_checkout", lang), "co")])
#|    rows.append([btn(await db.t("bot_clear", lang), "cclear"), btn(await db.t("bot_menu", lang), "menu")])
#|    await show(ev, "\n".join(lines), kb(rows))
#|
#|
#|@router.callback_query(F.data == "cart")
#|async def cb_cart(c: CallbackQuery, user: dict):
#|    await render_cart(c, user)
#|
#|
#|@router.callback_query(F.data.startswith("cq:"))
#|async def cb_cart_qty(c: CallbackQuery, user: dict):
#|    , pid, delta = c.data.split(":")
#|    p = await db.get_product(int(pid))
#|    if p:
#|        qty = await db.cart_qty(user["id"], p["id"]) + int(delta)
#|        limit = p["stock"] if p["stock"] >= 0 else 99
#|        qty = min(qty, limit)
#|        await db.cart_set(user["id"], p["id"], qty)
#|    await render_cart(c, user)
#|
#|
#|@router.callback_query(F.data == "cclear")
#|async def cb_cart_clear(c: CallbackQuery, user: dict):
#|    await db.cart_clear(user["id"])
#|    await c.answer(await db.t("bot_cart_cleared", user["lang"]))
#|    await render_cart(c, user)
#|
#|
#|# ───────────── інвентар у боті ─────────────
#|@router.callback_query(F.data == "inv")
#|async def cb_inv(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    cur = await services.cur()
#|    items = await db.user_inventory(user["id"], statuses=("available", "withdrawing"), limit=20)
#|    if not items:
#|        await show(c, await db.t("upg_inv_empty", lang), kb([[btn(await db.t("bot_menu", lang), "menu")]]))
#|        return
#|    lines = [f"🎒 <b>{await db.t('upg_your_items', lang)}</b>\n"]
#|    rows = []
#|    for it in items:
#|        st = "⏳" if it["status"] == "withdrawing" else "✅"
#|        lines.append(f"{st} <b>{esc(it['item_name'])}</b> — {money(it['value'], cur)}")
#|        if it["status"] == "available":
#|            rows.append([btn(f"🎮 {await db.t('upg_withdraw', lang)}: {it['item_name'][:20]}", f"wd:{it['id']}")])
#|    rows.append([btn(await db.t("bot_menu", lang), "menu")])
#|    await show(c, "\n".join(lines), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("wd:"))
#|async def cb_withdraw(c: CallbackQuery, user: dict):
#|    iid = int(c.data.split(":")[1])
#|    nick = (user.get("roblox_nick") or "").strip()
#|    if not nick:
#|        await c.answer(await db.t("nick_required", user["lang"]), show_alert=True)
#|        return
#|    item = await db.request_withdraw_inventory(user["id"], iid, nick)
#|    if not item:
#|        await c.answer(await db.t("bot_not_found", user["lang"]), show_alert=True)
#|        return
#|    if config.ADMIN_ID:
#|        cur = await services.cur()
#|        admin_kb = kb([
#|            [btn("✅ Передано", f"wd:done:{item['id']}"), btn("↩️ Повернути", f"wd:ret:{item['id']}")],
#|            [btn("💬 Написати гравцю", url=f"tg://user?id={user['id']}")]
#|        ])
#|        try:
#|            await c.bot.send_message(
#|                config.ADMIN_ID,
#|                f"🎒 <b>Запит на виведення з інвентаря</b>\n"
#|                f"👤 {services.user_link(user)}\n"
#|                f"🎁 Предмет: <b>{esc(item['item_name'])}</b> ({money(item['value'], cur)})\n"
#|                f"🎮 Roblox нік: <code>{esc(nick)}</code>\n"
#|                f"🔑 Запис інвентаря: <code>#{item['id']}</code>",
#|                reply_markup=admin_kb
#|            )
#|        except Exception:
#|            pass
#|    await c.answer(await db.t("upg_withdraw_sent", user["lang"]), show_alert=True)
#|    await cb_inv(c, user)
#|
#|
#|# ───────────── оформлення ─────────────
#|def cancel_row(lang_text):
#|    return [btn(lang_text, "fsm_cancel")]
#|
#|
#|@router.callback_query(F.data == "co")
#|async def cb_checkout(c: CallbackQuery, user: dict, state: FSMContext):
#|    lang = user["lang"]
#|    s = await db.settings()
#|    if s.get("shop_open") != "1":
#|        await c.answer(await db.t("shop_closed", lang), show_alert=True)
#|        return
#|    rows_db = await db.cart_get(user["id"])
#|    if not rows_db:
#|        await c.answer(await db.t("cart_empty", lang), show_alert=True)
#|        return
#|    if not services.check_stock(rows_db):
#|        await c.answer(await db.t("stock_err", lang), show_alert=True)
#|        return
#|    totals = await services.calc_totals(rows_db)
#|    cur = await services.cur()
#|    if totals["total"] < float(s.get("min_order") or 0):
#|        await c.answer(await db.t("min_order_err", lang, n=money(s["min_order"], cur)), show_alert=True)
#|        return
#|    await state.set_state(Checkout.nick)
#|    await state.update_data(promo="")
#|    rows = []
#|    if user.get("roblox_nick"):
#|        rows.append([btn(await db.t("bot_use_saved_nick", lang, nick=user["roblox_nick"]), "nick_saved")])
#|    rows.append(cancel_row(await db.t("bot_cancel", lang)))
#|    await show(c, await db.t("bot_enter_nick", lang), kb(rows))
#|
#|
#|async def ask_promo(ev, user, state):
#|    lang = user["lang"]
#|    await state.set_state(Checkout.promo)
#|    await show(ev, await db.t("bot_enter_promo", lang), kb([[btn(await db.t("bot_skip", lang), "promo_skip")],
#|                                                             cancel_row(await db.t("bot_cancel", lang))]))
#|
#|
#|@router.callback_query(F.data == "nick_saved", Checkout.nick)
#|async def cb_nick_saved(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.update_data(nick=user["roblox_nick"])
#|    await ask_promo(c, user, state)
#|
#|
#|@router.message(Checkout.nick, F.text)
#|async def msg_nick(m: Message, user: dict, state: FSMContext):
#|    nick = m.text.strip()
#|    if not 2 <= len(nick) <= 40:
#|        await m.answer(await db.t("nick_required", user["lang"]))
#|        return
#|    await state.update_data(nick=nick)
#|    await ask_promo(m, user, state)
#|
#|
#|async def ask_payment(ev, user, state):
#|    lang = user["lang"]
#|    pays = await db.payments()
#|    if not pays:
#|        await show(ev, await db.t("no_payments", lang), kb([[btn(await db.t("bot_menu_support", lang), "support")]]))
#|        await state.clear()
#|        return
#|    await state.set_state(Checkout.pay)
#|    rows = [[btn(p["title"], f"pay:{p['id']}")] for p in pays]
#|    rows.append(cancel_row(await db.t("bot_cancel", lang)))
#|    await show(ev, await db.t("bot_choose_pay", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data == "promo_skip", Checkout.promo)
#|async def cb_promo_skip(c: CallbackQuery, user: dict, state: FSMContext):
#|    await ask_payment(c, user, state)
#|
#|
#|@router.message(Checkout.promo, F.text)
#|async def msg_promo(m: Message, user: dict, state: FSMContext):
#|    rows_db = await db.cart_get(user["id"])
#|    totals = await services.calc_totals(rows_db, m.text.strip())
#|    if not totals["promo_ok"]:
#|        await m.answer(await db.t("promo_bad", user["lang"]))
#|        return
#|    await state.update_data(promo=totals["promo"])
#|    await m.answer(f"✅ {await db.t('promo_ok', user['lang'])}: <b>{esc(totals['promo'])}</b>")
#|    await ask_payment(m, user, state)
#|
#|
#|@router.callback_query(F.data.startswith("pay:"), Checkout.pay)
#|async def cb_pay(c: CallbackQuery, user: dict, state: FSMContext):
#|    data = await state.get_data()
#|    await state.clear()
#|    order, err = await services.create_order(c.bot, user, data.get("nick", ""), int(c.data.split(":")[1]),
#|                                              data.get("promo", ""), source="bot")
#|    if err:
#|        await c.answer(await db.t(err, user["lang"], n=""), show_alert=True)
#|        return
#|    await c.answer()
#|    try:
#|        await c.message.delete()
#|    except TelegramBadRequest:
#|        pass
#|
#|
#|@router.callback_query(F.data.startswith("paid:"))
#|async def cb_paid(c: CallbackQuery, user: dict, state: FSMContext):
#|    order = await db.get_order(int(c.data.split(":")[1]))
#|    if not order or order["user_id"] != user["id"] or order["status"] not in ("new", "checking"):
#|        await c.answer(await db.t("bot_not_found", user["lang"]), show_alert=True)
#|        return
#|    await state.set_state(Checkout.receipt)
#|    await state.update_data(order_id=order["id"])
#|    await c.message.answer(await db.t("bot_send_receipt", user["lang"]),
#|                           reply_markup=kb([cancel_row(await db.t("bot_cancel", user["lang"]))]))
#|    await c.answer()
#|
#|
#|@router.message(Checkout.receipt)
#|async def msg_receipt(m: Message, user: dict, state: FSMContext):
#|    data = await state.get_data()
#|    order = await db.get_order(data.get("order_id", 0))
#|    if not order or order["status"] not in ("new", "checking"):
#|        await state.clear()
#|        return
#|    if not (m.photo or m.document or m.text):
#|        await m.answer(await db.t("bot_send_receipt", user["lang"]))
#|        return
#|    file_id = m.photo[-1].file_id if m.photo else (m.document.file_id if m.document else (m.text or "")[:200])
#|    await db.update_order(order["id"], status="checking", receipt=file_id)
#|    await state.clear()
#|    await m.answer(await db.t("bot_receipt_ok", user["lang"]), reply_markup=await main_menu(user["lang"]))
#|    order = await db.get_order(order["id"])
#|    if config.ADMIN_ID:
#|        try:
#|            await m.copy_to(config.ADMIN_ID)
#|        except Exception as e:
#|            log.warning("copy receipt failed: %s", e)
#|        await services.notify_admin(m.bot, order, user, "🧾 <b>Чек на перевірку</b>")
#|
#|
#|# ───────────── мої замовлення ─────────────
#|@router.callback_query(F.data == "orders")
#|async def cb_orders(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    orders = await db.user_orders(user["id"], 10)
#|    if not orders:
#|        await show(c, await db.t("bot_no_orders", lang), kb([[btn(await db.t("bot_menu", lang), "menu")]]))
#|        return
#|    cur = await services.cur()
#|    rows = []
#|    for o in orders:
#|        st = await db.t(f"status{o['status']}", lang)
#|        rows.append([btn(f"№{o['id']} · {money(o['total'], cur)} · {st}", f"ord:{o['id']}")])
#|    rows.append([btn(await db.t("bot_menu", lang), "menu")])
#|    await show(c, await db.t("bot_orders_title", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("ord:"))
#|async def cb_order(c: CallbackQuery, user: dict):
#|    order = await db.get_order(int(c.data.split(":")[1]))
#|    lang = user["lang"]
#|    if not order or order["user_id"] != user["id"]:
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    rows = []
#|    if order["status"] in ("new", "checking"):
#|        rows.append([btn(await db.t("bot_paid_btn", lang), f"paid:{order['id']}")])
#|    if order["status"] == "new":
#|        rows.append([btn(await db.t("cancel_order", lang), f"ocancel:{order['id']}")])
#|    rows.append([btn(await db.t("bot_back", lang), "orders")])
#|    await show(c, await services.order_text(order, lang), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("ocancel:"))
#|async def cb_order_cancel(c: CallbackQuery, user: dict):
#|    order = await db.get_order(int(c.data.split(":")[1]))
#|    lang = user["lang"]
#|    if not order or order["user_id"] != user["id"] or order["status"] != "new":
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    await services.set_status(c.bot, order["id"], "cancelled", user["id"])
#|    await c.answer(await db.t("order_cancelled", lang))
#|    await send_menu(c, user)
#|
#|
#|@router.callback_query(F.data == "support")
#|async def cb_support(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    contact = await db.setting("support_username", "@rkefy")
#|    await show(c, await db.t("bot_support", lang, contact=esc(contact)), kb([
#|        [btn(await db.t("write_support", lang), url=contact_url(contact))],
#|        [btn(await db.t("bot_menu", lang), "menu")]]))
#|
#|
#|# ═════════════ АДМІН ═════════════
#|def admin_menu_kb(shop_open: bool, upg_open: bool):
#|    rows = []
#|    if config.WEBAPP_URL:
#|        rows.append([btn("🛠 Відкрити адмін-панель", web=config.WEBAPP_URL + "/admin.html")])
#|    rows.append([btn("📊 Статистика", "adm:stats"), btn("🧾 Очікують", "adm:pending")])
#|    rows.append([btn("🔴 Закрити магазин" if shop_open else "🟢 Відкрити магазин", "adm:toggle"),
#|                 btn("🎰 Закрити апгрейдер" if upg_open else "🎰 Відкрити апгрейдер", "adm:upg_toggle")])
#|    rows.append([btn("📣 Розсилка", "adm:bc"), btn("❓ Команди", "adm:help")])
#|    return kb(rows)
#|
#|
#|HELP_TEXT = (
#|    "<b>Команди адміна</b>\n"
#|    "/admin — меню\n/order <i>id</i> — картка замовлення\n/find <i>текст</i> — пошук товару\n"
#|    "/stock <i>id кількість</i> — змінити залишок (-1 = безліміт)\n/price <i>id ціна</i> — змінити ціну\n"
#|    "/grant <i>user_id product_id</i> — видати предмет в інвентар\n"
#|    "/upgrader <i>on|off</i> — увімкнути або вимкнути апгрейдер\n"
#|    "/user <i>id</i> — інфо про користувача\n/ban <i>id</i> · /unban <i>id</i>\n/say <i>id текст</i> — написати користувачу"
#|)
#|
#|
#|@admin.message(Command("admin"))
#|async def cmd_admin(m: Message, state: FSMContext):
#|    await state.clear()
#|    is_open = (await db.setting("shop_open")) == "1"
#|    upg_open = (await db.setting("upgrader_enabled", "1")) == "1"
#|    await m.answer("🛠 <b>Адмін-панель</b>", reply_markup=admin_menu_kb(is_open, upg_open))
#|
#|
#|@admin.message(Command("upgrader"))
#|async def cmd_upgrader(m: Message, command: CommandObject):
#|    arg = (command.args or "").strip().lower()
#|    if arg in ("off", "0", "close", "stop"):
#|        await db.set_settings({"upgrader_enabled": "0"})
#|        await db.log(m.from_user.id, "upgrader_toggle", "0")
#|        await m.answer("🎰 Апгрейдер закрито ✅")
#|    elif arg in ("on", "1", "open", "start"):
#|        await db.set_settings({"upgrader_enabled": "1"})
#|        await db.log(m.from_user.id, "upgrader_toggle", "1")
#|        await m.answer("🎰 Апгрейдер відкрито ✅")
#|    else:
#|        cur_state = "увімкнено" if (await db.setting("upgrader_enabled", "1")) == "1" else "вимкнено"
#|        await m.answer(f"🎰 Статус апгрейдера: <b>{cur_state}</b>\nВикористання: /upgrader on або /upgrader off")
#|
#|
#|@admin.message(Command("grant"))
#|async def cmd_grant(m: Message, command: CommandObject):
#|    parts = (command.args or "").split()
#|    if len(parts) < 2 or not parts[0].isdigit() or not parts[1].isdigit():
#|        return await m.answer("/grant <i>user_id product_id</i>")
#|    uid, pid = int(parts[0]), int(parts[1])
#|    u = await db.get_user(uid)
#|    p = await db.get_product(pid)
#|    if not u or not p:
#|        return await m.answer("Користувача або товар не знайдено")
#|    iid = await db.add_inventory_item(uid, p, source="cmd_grant", value=float(p.get("price") or 0))
#|    await db.log(m.from_user.id, "grant_item", f"user={uid} prod={pid} inv#{iid}")
#|    try:
#|        await m.bot.send_message(uid, f"🎁 Тобі видано предмет в інвентар: <b>{esc(p['name'])}</b>!")
#|    except Exception:
#|        pass
#|    await m.answer(f"Видано <b>{esc(p['name'])}</b> користувачу <code>{uid}</code> (інв. #{iid}) ✅")
#|
#|
#|@admin.callback_query(F.data.startswith("wd:"))
#|async def adm_wd_cb(c: CallbackQuery):
#|    _, act, iid = c.data.split(":")
#|    item = await db.get_inventory_item(int(iid))
#|    if not item:
#|        await c.answer("Не знайдено", show_alert=True)
#|        return
#|    if act == "done":
#|        await db.set_withdraw_status(item["id"], "withdrawn")
#|        try:
#|            await c.bot.send_message(item["user_id"], f"✅ Предмет <b>{esc(item['item_name'])}</b> передано в грі!")
#|        except Exception:
#|            pass
#|        await c.answer("Передано ✅")
#|    elif act == "ret":
#|        await db.set_withdraw_status(item["id"], "available")
#|        await c.answer("Повернуто в інвентар ↩️")
#|
#|
#|@admin.callback_query(F.data == "adm:help")
#|async def adm_help(c: CallbackQuery):
#|    await c.message.answer(HELP_TEXT)
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "adm:stats")
#|async def adm_stats(c: CallbackQuery):
#|    s = await db.stats()
#|    cur = await services.cur()
#|    st = s["by_status"]
#|    upg = s.get("upgrader", {})
#|    text = (f"📊 <b>Статистика</b>\n👥 Користувачі: {s['users']} (+{s['users_today']} за добу)\n"
#|            f"📦 Товарів: {s['products']} (немає в наявності: {s['out_of_stock']})\n"
#|            f"🧾 Замовлень: {s['orders']}\n"
#|            f"💰 Дохід: {money(s['revenue'], cur)}\n   тиждень: {money(s['revenue_week'], cur)} · доба: {money(s['revenue_today'], cur)}\n"
#|            f"⏳ Очікують оплати: {st.get('new', 0)} · перевірка: {st.get('checking', 0)} · до видачі: {st.get('paid', 0)}\n\n"
#|            f"🎰 <b>Апгрейдер</b>: ігор {upg.get('games', 0)} (перемог {upg.get('wins', 0)}) · профіт {money(upg.get('profit', 0), cur)}\n\n"
#|            "🏆 <b>Топ товарів</b>\n" + "\n".join(f"{i + 1}. {esc(t['name'])} — {t['sold']} шт." for i, t in enumerate(s["top"])))
#|    await c.message.answer(text)
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "adm:pending")
#|async def adm_pending(c: CallbackQuery):
#|    rows = []
#|    for status in ("checking", "paid", "new"):
#|        rows += await db.list_orders(status=status, limit=10)
#|    if not rows:
#|        await c.answer("Немає активних замовлень", show_alert=True)
#|        return
#|    cur = await services.cur()
#|    markup = kb([[btn(f"№{o['id']} · {o['status']} · {money(o['total'], cur)} · {o['roblox_nick']}", f"adm:o:{o['id']}")]
#|                 for o in rows[:20]])
#|    await c.message.answer("🧾 <b>Активні замовлення</b>", reply_markup=markup)
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data.startswith("adm:o:"))
#|async def adm_order_open(c: CallbackQuery):
#|    order = await db.get_order(int(c.data.split(":")[2]))
#|    if order:
#|        await services.notify_admin(c.bot, order, None, "🧾 <b>Замовлення</b>")
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "adm:toggle")
#|async def adm_toggle(c: CallbackQuery):
#|    new = "0" if (await db.setting("shop_open")) == "1" else "1"
#|    await db.set_settings({"shop_open": new})
#|    await db.log(c.from_user.id, "shop_toggle", new)
#|    upg_open = (await db.setting("upgrader_enabled", "1")) == "1"
#|    await c.message.edit_reply_markup(reply_markup=admin_menu_kb(new == "1", upg_open))
#|    await c.answer("Магазин відкрито" if new == "1" else "Магазин закрито")
#|
#|
#|@admin.callback_query(F.data == "adm:upg_toggle")
#|async def adm_upg_toggle(c: CallbackQuery):
#|    new = "0" if (await db.setting("upgrader_enabled", "1")) == "1" else "1"
#|    await db.set_settings({"upgrader_enabled": new})
#|    await db.log(c.from_user.id, "upgrader_toggle", new)
#|    shop_open = (await db.setting("shop_open")) == "1"
#|    await c.message.edit_reply_markup(reply_markup=admin_menu_kb(shop_open, new == "1"))
#|    await c.answer("Апгрейдер відкрито" if new == "1" else "Апгрейдер закрито")
#|
#|
#|async def refresh_admin_card(c: CallbackQuery, order):
#|    user = await db.get_user(order["user_id"]) or {"id": order["user_id"]}
#|    text = f"🧾 <b>Замовлення</b>\n\n{await services.order_text(order, 'uk')}\n\n👤 {services.user_link(user)}"
#|    try:
#|        await c.message.edit_text(text, reply_markup=services.admin_order_kb(order))
#|    except TelegramBadRequest:
#|        pass
#|
#|
#|@admin.callback_query(F.data.startswith("oa:"))
#|async def adm_order_action(c: CallbackQuery, state: FSMContext):
#|    , act, oid = c.data.split(":")
#|    oid = int(oid)
#|    if act == "rej":
#|        await state.set_state(AdminFlow.reject_note)
#|        await state.update_data(oid=oid)
#|        await c.message.answer(f"Напиши причину відхилення для №{oid} (або /skip):")
#|        await c.answer()
#|        return
#|    new = {"ok": "paid", "done": "done"}.get(act)
#|    order, err = await services.set_status(c.bot, oid, new, c.from_user.id)
#|    if err:
#|        await c.answer("Не знайдено", show_alert=True)
#|        return
#|    await refresh_admin_card(c, order)
#|    await c.answer("Готово")
#|
#|
#|@admin.message(AdminFlow.reject_note)
#|async def adm_reject_note(m: Message, state: FSMContext):
#|    data = await state.get_data()
#|    await state.clear()
#|    note = "" if (m.text or "").startswith("/skip") else (m.text or "")
#|    order, err = await services.set_status(m.bot, data["oid"], "rejected", m.from_user.id, note)
#|    await m.answer("Відхилено ❌" if order else "Не знайдено")
#|
#|
#|@admin.callback_query(F.data == "adm:bc")
#|async def adm_bc(c: CallbackQuery, state: FSMContext):
#|    await state.set_state(AdminFlow.broadcast)
#|    await c.message.answer("Надішли текст розсилки (HTML дозволено). /cancel — скасувати.")
#|    await c.answer()
#|
#|
#|@admin.message(Command("cancel"))
#|async def adm_cancel(m: Message, state: FSMContext):
#|    await state.clear()
#|    await m.answer("Скасовано.")
#|
#|
#|@admin.message(AdminFlow.broadcast, F.text)
#|async def adm_bc_text(m: Message, state: FSMContext):
#|    await state.update_data(text=m.html_text)
#|    await state.set_state(AdminFlow.broadcast_confirm)
#|    total = len(await db.all_user_ids())
#|    await m.answer(f"Надіслати {total} користувачам?\n\n{m.html_text}",
#|                   reply_markup=kb([[btn("✅ Надіслати", "bc:go"), btn("✖️ Скасувати", "bc:no")]]))
#|
#|
#|@admin.callback_query(F.data.in({"bc:go", "bc:no"}), AdminFlow.broadcast_confirm)
#|async def adm_bc_confirm(c: CallbackQuery, state: FSMContext):
#|    data = await state.get_data()
#|    await state.clear()
#|    if c.data == "bc:no":
#|        await c.message.answer("Скасовано.")
#|    else:
#|        asyncio.create_task(run_broadcast(c.bot, data["text"]))
#|        await c.message.answer("Розсилку запущено у фоні.")
#|    await c.answer()
#|
#|
#|async def run_broadcast(bot: Bot, text: str):
#|    res = await services.broadcast(bot, text, text)
#|    await bot.send_message(config.ADMIN_ID, f"📣 Розсилку завершено: {res['ok']}/{res['total']} (помилок: {res['fail']})")
#|
#|
#|@admin.message(Command("order"))
#|async def cmd_order(m: Message, command: CommandObject):
#|    if not (command.args or "").isdigit():
#|        return await m.answer("/order <i>id</i>")
#|    order = await db.get_order(int(command.args))
#|    if not order:
#|        return await m.answer("Не знайдено")
#|    await services.notify_admin(m.bot, order, None, "🧾 <b>Замовлення</b>")
#|
#|
#|@admin.message(Command("find"))
#|async def cmd_find(m: Message, command: CommandObject):
#|    items, total = await db.list_products(q=command.args or "", only_active=False, limit=15)
#|    cur = await services.cur()
#|    await m.answer("\n".join(f"#{p['id']} {esc(p['name'])} [{p['game']}] — {money(p['price'], cur)} · склад {p['stock']}"
#|                             for p in items) or "Нічого")
#|
#|
#|@admin.message(Command("stock"))
#|async def cmd_stock(m: Message, command: CommandObject):
#|    try:
#|        pid, n = (command.args or "").split()
#|        await db.execute("UPDATE products SET stock=? WHERE id=?", (int(n), int(pid)))
#|        await m.answer("Склад оновлено ✅")
#|    except ValueError:
#|        await m.answer("/stock <i>id кількість</i>")
#|
#|
#|@admin.message(Command("price"))
#|async def cmd_price(m: Message, command: CommandObject):
#|    try:
#|        pid, v = (command.args or "").split()
#|        await db.execute("UPDATE products SET price=? WHERE id=?", (float(v), int(pid)))
#|        await m.answer("Ціну оновлено ✅")
#|    except ValueError:
#|        await m.answer("/price <i>id ціна</i>")
#|
#|
#|@admin.message(Command("user"))
#|async def cmd_user(m: Message, command: CommandObject):
#|    if not (command.args or "").isdigit():
#|        return await m.answer("/user <i>id</i>")
#|    u = await db.get_user(int(command.args))
#|    if not u:
#|        return await m.answer("Не знайдено")
#|    cur = await services.cur()
#|    await m.answer(f"{services.user_link(u)}\nID: <code>{u['id']}</code>\nМова: {u['lang']}\nЗамовлень: {u['orders_count']}\n"
#|                   f"Витратив: {money(u['spent'], cur)}\nНік: {esc(u['roblox_nick'])}\n"
#|                   f"Бан: {'так' if u['banned'] else 'ні'} · Бан апгрейдера: {'так' if u.get('upg_banned') else 'ні'}")
#|
#|
#|@admin.message(Command("ban", "unban"))
#|async def cmd_ban(m: Message, command: CommandObject):
#|    if not (command.args or "").isdigit():
#|        return await m.answer("/ban <i>id</i>")
#|    await db.set_banned(int(command.args), command.command == "ban")
#|    await m.answer("Готово ✅")
#|
#|
#|@admin.message(Command("say"))
#|async def cmd_say(m: Message, command: CommandObject):
#|    parts = (command.args or "").split(maxsplit=1)
#|    if len(parts) < 2 or not parts[0].isdigit():
#|        return await m.answer("/say <i>id текст</i>")
#|    try:
#|        await m.bot.send_message(int(parts[0]), parts[1])
#|        await m.answer("Надіслано ✅")
#|    except Exception as e:
#|        await m.answer(f"Помилка: {esc(e)}")
#|
#|
#|# ═════════════ запуск ═════════════
#|async def setup_bot(bot: Bot):
#|    await bot.set_my_commands([BotCommand(command="start", description="Меню / Menu")])
#|    if config.ADMIN_ID:
#|        from aiogram.types import BotCommandScopeChat
#|        await bot.set_my_commands(
#|            [BotCommand(command="start", description="Меню"), BotCommand(command="admin", description="Адмін-меню")],
#|            scope=BotCommandScopeChat(chat_id=config.ADMIN_ID))
#|    if config.WEBAPP_URL:
#|        await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="🛍 Shop", web_app=WebAppInfo(url=config.WEBAPP_URL + "/")))
#|
#|
#|async def main():
#|    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
#|    if not config.BOT_TOKEN:
#|        raise SystemExit("Задай BOT_TOKEN у файлі .env")
#|    await db.init()
#|    bot = Bot(config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
#|    dp = Dispatcher(storage=MemoryStorage())
#|    dp.message.outer_middleware(UserMiddleware())
#|    dp.callback_query.outer_middleware(UserMiddleware())
#|    dp.include_router(admin)
#|    dp.include_router(router)
#|    runner = await server.start(bot)
#|    asyncio.create_task(services.expire_loop(bot))
#|    await setup_bot(bot)
#|    await bot.delete_webhook(drop_pending_updates=True)
#|    log.info("Бот запущено. Веб-сервер: http://%s:%s", config.HOST, config.PORT)
#|    try:
#|        await dp.start_polling(bot)
#|    finally:
#|        await runner.cleanup()
#|        await db.close()
#|
#|
#|if name == "main":
#|    asyncio.run(main())
#|@@END
#|@@FILE shopbot/webapp/index.html
#|<!doctype html>
#|<html lang="uk">
#|<head>
#|<meta charset="utf-8">
#|<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">
#|<meta name="theme-color" content="#FFD60A">
#|<title>RKEFY Shop</title>
#|<link rel="preconnect" href="https://fonts.googleapis.com">
#|<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
#|<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;800&family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
#|<link rel="stylesheet" href="/style.css">
#|<script src="https://telegram.org/js/telegram-web-app.js"></script>
#|</head>
#|<body>
#|<div class="bg" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
#|<div id="splash"><div class="splash-star">⭐</div></div>
#|
#|<header class="top">
#|  <div class="brand"><span id="logo" class="logo">⭐</span><b id="shopName">RKEFY Shop</b></div>
#|  <div class="top-actions">
#|    <button id="langBtn" class="chip" aria-label="Language">UK</button>
#|    <button id="adminBtn" class="chip chip-dark hidden">⚙</button>
#|  </div>
#|</header>
#|
#|<div id="announce" class="announce hidden"></div>
#|<main id="view" class="view"></main>
#|
#|<nav class="tabbar" id="tabbar">
#|  <button data-tab="home"><span>🏠</span><em id="t_home"></em></button>
#|  <button data-tab="adopt"><span>🐾</span><em id="t_adopt"></em></button>
#|  <button data-tab="mm2"><span>🔪</span><em id="t_mm2"></em></button>
#|  <button data-tab="upgrade"><span>🎰</span><em id="t_upgrade"></em></button>
#|  <button data-tab="cart"><span>🛒<b id="cartBadge" class="badge hidden">0</b></span><em id="t_cart"></em></button>
#|  <button data-tab="profile"><span>👤</span><em id="t_profile"></em></button>
#|</nav>
#|
#|<div id="sheet" class="sheet hidden"><div class="sheet-bg"></div><div class="sheet-body" id="sheetBody"></div></div>
#|<div id="toast" class="toast"></div>
#|
#|<script src="/effects.js"></script>
#|<script src="/app.js"></script>
#|</body>
#|</html>
#|@@END
#|@@FILE shopbot/webapp/admin.html
#|<!doctype html>
#|<html lang="uk">
#|<head>
#|<meta charset="utf-8">
#|<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">
#|<title>Адмін-панель</title>
#|<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700&family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
#|<link rel="stylesheet" href="/style.css">
#|<script src="https://telegram.org/js/telegram-web-app.js"></script>
#|<style>
#|  body { padding-bottom: 40px; }
#|  .adm-top { position: sticky; top: 0; z-index: 30; padding: calc(10px + var(--safe-top)) 14px 8px; background: color-mix(in srgb, var(--accent) 70%, transparent); backdrop-filter: blur(14px); border-bottom: 1px solid var(--line); }
#|  .adm-top h1 { font-size: 16px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
#|  .adm-top a { font-family: var(--body); font-size: 13px; font-weight: 800; text-decoration: none; padding: 6px 12px; border-radius: 999px; background: var(--ink); color: var(--accent); }
#|  .wrap { padding: 14px; max-width: 900px; margin: 0 auto; }
#|  .kpis { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
#|  .kpi { padding: 14px; border-radius: 18px; background: var(--card); box-shadow: var(--shadow); }
#|  .kpi b { display: block; font-family: var(--display); font-size: 20px; }
#|  .kpi span { font-size: 12px; color: var(--muted); font-weight: 700; }
#|  .bars { display: flex; align-items: flex-end; gap: 8px; height: 120px; padding: 10px 4px 0; }
#|  .bars div { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; height: 100%; font-size: 10px; font-weight: 800; }
#|  .bars i { display: block; width: 100%; border-radius: 8px 8px 2px 2px; background: linear-gradient(var(--accent2), var(--accent)); min-height: 3px; transition: height .6s; }
#|  .arow { display: flex; gap: 10px; align-items: center; padding: 10px; margin-bottom: 8px; border-radius: 16px; background: var(--card); box-shadow: var(--shadow); }
#|  .arow .th { width: 52px; height: 52px; flex: none; border-radius: 12px; background: var(--accent); display: grid; place-items: center; overflow: hidden; font-size: 24px; }
#|  .arow .th img { width: 100%; height: 100%; object-fit: cover; }
#|  .arow .mid { flex: 1; min-width: 0; }
#|  .arow .mid b { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#|  .mini { width: 76px; min-height: 34px; padding: 0 8px; border-radius: 10px; border: 1.5px solid var(--line); background: #fff; font-weight: 800; }
#|  .inline { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; margin-top: 4px; }
#|  .ibtn { min-width: 34px; height: 34px; padding: 0 8px; border-radius: 10px; background: #fff; border: 1px solid var(--line); font-weight: 800; font-size: 13px; }
#|  .ibtn.on { background: var(--ink); color: var(--accent); }
#|  .ibtn.red { color: var(--bad); }
#|  .bulk { position: sticky; top: 92px; z-index: 20; display: flex; gap: 6px; flex-wrap: wrap; padding: 8px; margin-bottom: 10px; border-radius: 16px; background: var(--ink); }
#|  .bulk button { padding: 6px 10px; border-radius: 10px; background: var(--accent); font-weight: 800; font-size: 12px; }
#|  .two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
#|  .three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
#|  .switch { display: flex; align-items: center; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid var(--line); font-weight: 700; }
#|  .switch input { width: 22px; height: 22px; accent-color: var(--ink); }
#|  .color { padding: 2px; height: 46px; }
#|  .upl { display: flex; gap: 8px; align-items: center; }
#|  .upl img { width: 56px; height: 56px; object-fit: cover; border-radius: 12px; }
#|  .log { font-size: 12px; padding: 6px 0; border-bottom: 1px solid var(--line); }
#|  .textrow { padding: 10px 0; border-bottom: 1px solid var(--line); }
#|  .textrow code { font-size: 11px; color: var(--muted); }
#|  .textrow textarea { min-height: 54px; margin-top: 6px; font-size: 14px; }
#|  .kv { display: flex; justify-content: space-between; gap: 8px; padding: 3px 0; }
#|</style>
#|</head>
#|<body>
#|<div class="bg" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
#|<header class="adm-top">
#|  <h1><span>🛠 Адмін-панель</span><a href="/">← Магазин</a></h1>
#|  <div class="pills" id="tabs"></div>
#|</header>
#|<main class="wrap" id="main"><div class="empty"><span class="big">⏳</span>Завантаження…</div></main>
#|<div id="sheet" class="sheet hidden"><div class="sheet-bg"></div><div class="sheet-body" id="sheetBody"></div></div>
#|<div id="toast" class="toast"></div>
#|<script src="/effects.js"></script>
#|<script src="/admin.js"></script>
#|</body>
#|</html>
#|@@END
#|@@FILE shopbot/webapp/style.css
#|/* RKEFY Shop — жовта анімована тема + чесний апгрейдер у стилі колесо-апгрейд. /
#|:root {
#|  --accent: #FFD60A;
#|  --accent2: #FF9F0A;
#|  --ink: #2B1B00;
#|  --bg-from: #FFF6BF;
#|  --bg-to: #FFD60A;
#|  --radius: 22px;
#|  --card: #FFFDF0;
#|  --muted: #7A6320;
#|  --line: rgba(43, 27, 0, .12);
#|  --good: #1E9E57;
#|  --bad: #D93A2B;
#|  --shadow: 0 10px 28px -12px rgba(122, 78, 0, .45);
#|  --safe-top: env(safe-area-inset-top, 0px);
#|  --safe-bottom: env(safe-area-inset-bottom, 0px);
#|  --display: 'Unbounded', 'Manrope', system-ui, sans-serif;
#|  --body: 'Manrope', system-ui, -apple-system, 'Segoe UI', sans-serif;
#|}
#| { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
#|html, body { margin: 0; min-height: 100%; }
#|body {
#|  font-family: var(--body); color: var(--ink); font-size: 15px; line-height: 1.4;
#|  background: linear-gradient(160deg, var(--bg-from), var(--bg-to) 70%, var(--accent2));
#|  background-size: 220% 220%;
#|  padding-bottom: calc(86px + var(--safe-bottom));
#|  overflow-x: hidden;
#|}
#|body.anim { animation: bgshift 18s ease-in-out infinite alternate; }
#|@keyframes bgshift { from { background-position: 0% 20%; } to { background-position: 100% 80%; } }
#|button { font-family: inherit; color: inherit; border: 0; background: none; cursor: pointer; }
#|input, select, textarea { font-family: inherit; font-size: 15px; color: var(--ink); }
#|.hidden { display: none !important; }
#|a { color: inherit; }
#|
#|/* плаваючі «сонячні» плями на фоні /
#|.bg { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none; }
#|.bg i { position: absolute; border-radius: 50%; filter: blur(40px); opacity: .55; background: radial-gradient(circle, #fff7, transparent 70%); animation: float 14s ease-in-out infinite alternate; }
#|.bg i:nth-child(1) { width: 280px; height: 280px; left: -80px; top: 10%; }
#|.bg i:nth-child(2) { width: 220px; height: 220px; right: -60px; top: 35%; animation-delay: -4s; background: radial-gradient(circle, #FF9F0A66, transparent 70%); }
#|.bg i:nth-child(3) { width: 320px; height: 320px; left: 20%; bottom: -120px; animation-delay: -8s; }
#|.bg i:nth-child(4) { width: 160px; height: 160px; right: 15%; top: 4%; animation-delay: -2s; }
#|@keyframes float { from { transform: translate(0, 0) scale(1); } to { transform: translate(40px, -50px) scale(1.15); } }
#|
#|#splash { position: fixed; inset: 0; z-index: 200; display: grid; place-items: center; background: var(--accent); transition: opacity .5s, visibility .5s; }
#|#splash.gone { opacity: 0; visibility: hidden; }
#|.splash-star { font-size: 72px; animation: spin 1.4s cubic-bezier(.6, 0, .3, 1) infinite; }
#|@keyframes spin { 0% { transform: rotate(0) scale(.8); } 50% { transform: rotate(180deg) scale(1.25); } 100% { transform: rotate(360deg) scale(.8); } }
#|
#|/ шапка /
#|.top { position: sticky; top: 0; z-index: 30; display: flex; align-items: center; justify-content: space-between; padding: calc(10px + var(--safe-top)) 16px 10px; backdrop-filter: blur(14px); background: color-mix(in srgb, var(--accent) 55%, transparent); border-bottom: 1px solid var(--line); }
#|.brand { display: flex; align-items: center; gap: 10px; font-family: var(--display); font-size: 15px; font-weight: 700; }
#|.logo { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 12px; background: var(--ink); color: var(--accent); font-size: 18px; overflow: hidden; animation: wobble 5s ease-in-out infinite; }
#|.logo img { width: 100%; height: 100%; object-fit: cover; }
#|@keyframes wobble { 0%, 90%, 100% { transform: rotate(0); } 93% { transform: rotate(-12deg); } 96% { transform: rotate(10deg); } }
#|.top-actions { display: flex; gap: 8px; }
#|.chip { min-width: 40px; height: 34px; padding: 0 12px; border-radius: 999px; background: #fff9; border: 1px solid var(--line); font-weight: 800; font-size: 13px; }
#|.chip-dark { background: var(--ink); color: var(--accent); }
#|.announce { margin: 10px 16px 0; padding: 9px 14px; border-radius: 14px; background: var(--ink); color: var(--accent); font-weight: 700; font-size: 13px; text-align: center; animation: pulse 3s ease-in-out infinite; }
#|@keyframes pulse { 50% { box-shadow: 0 0 0 6px #2B1B0022; } }
#|
#|.view { padding: 14px 16px 20px; max-width: 720px; margin: 0 auto; }
#|.page { animation: pagein .35s ease both; }
#|@keyframes pagein { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
#|
#|/ типографіка /
#|h1, h2, h3 { font-family: var(--display); margin: 0; letter-spacing: -.02em; }
#|.section-title { display: flex; align-items: center; justify-content: space-between; margin: 22px 2px 10px; font-family: var(--display); font-size: 16px; font-weight: 700; }
#|.muted { color: var(--muted); font-size: 13px; }
#|
#|/ hero /
#|.hero { position: relative; overflow: hidden; padding: 22px 20px 20px; border-radius: calc(var(--radius) + 6px); background: var(--ink); color: var(--accent); box-shadow: var(--shadow); }
#|.hero::after { content: ''; position: absolute; inset: 0; background: linear-gradient(110deg, transparent 35%, #FFD60A33 50%, transparent 65%); transform: translateX(-100%); animation: shine 5s ease-in-out infinite; }
#|@keyframes shine { 40%, 100% { transform: translateX(100%); } }
#|.hero h1 { font-size: 24px; line-height: 1.12; font-weight: 800; max-width: 85%; }
#|.hero p { margin: 10px 0 16px; color: #FFE88A; max-width: 80%; }
#|.hero .emoji { position: absolute; right: 14px; top: 12px; font-size: 64px; animation: bob 3.6s ease-in-out infinite; }
#|@keyframes bob { 50% { transform: translateY(-10px) rotate(8deg); } }
#|
#|.btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 46px; padding: 0 20px; border-radius: 16px; font-weight: 800; font-size: 15px; background: var(--accent); color: var(--ink); box-shadow: inset 0 -3px 0 #0002; transition: transform .15s, filter .15s; }
#|.btn:active { transform: scale(.96); }
#|.btn-dark { background: var(--ink); color: var(--accent); box-shadow: none; }
#|.btn-ghost { background: #fff8; box-shadow: none; border: 1px solid var(--line); }
#|.btn-block { width: 100%; }
#|.btn-sm { min-height: 36px; padding: 0 14px; font-size: 13px; border-radius: 12px; }
#|.btn[disabled] { opacity: .5; pointer-events: none; }
#|.btn-buy { background: linear-gradient(135deg, var(--accent), var(--accent2)); animation: glow 2.6s ease-in-out infinite; }
#|@keyframes glow { 50% { filter: brightness(1.08) saturate(1.2); box-shadow: 0 0 18px #FF9F0A99, inset 0 -3px 0 #0002; } }
#|
#|/ вибір гри /
#|.games { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 14px; }
#|.game { position: relative; overflow: hidden; text-align: left; padding: 16px 14px; min-height: 124px; border-radius: var(--radius); background: var(--card); box-shadow: var(--shadow); transition: transform .2s; }
#|.game:active { transform: scale(.97); }
#|.game .ico { font-size: 40px; display: block; transition: transform .3s; }
#|.game:hover .ico { transform: rotate(-8deg) scale(1.1); }
#|.game b { display: block; margin-top: 6px; font-family: var(--display); font-size: 16px; }
#|.game span.sub { font-size: 12px; color: var(--muted); }
#|.game::before { content: ''; position: absolute; right: -30px; bottom: -30px; width: 100px; height: 100px; border-radius: 50%; background: var(--accent); opacity: .5; }
#|
#|.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
#|.stat { padding: 12px 8px; text-align: center; border-radius: 18px; background: #fff9; border: 1px solid var(--line); }
#|.stat b { display: block; font-family: var(--display); font-size: 18px; }
#|.stat span { font-size: 11px; color: var(--muted); }
#|
#|/ банери /
#|.banners { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 2px 2px 8px; margin: 0 -16px; padding-inline: 16px; scrollbar-width: none; }
#|.banners::-webkit-scrollbar { display: none; }
#|.banner { flex: 0 0 82%; scroll-snap-align: start; display: flex; gap: 12px; align-items: center; padding: 14px; border-radius: var(--radius); background: linear-gradient(120deg, #fff, var(--card)); border: 1px solid var(--line); text-align: left; }
#|.banner .e { font-size: 34px; }
#|.banner b { font-family: var(--display); font-size: 14px; display: block; }
#|.banner span { font-size: 12px; color: var(--muted); }
#|
#|/ пошук і фільтри /
#|.searchbar { display: flex; gap: 8px; margin-bottom: 10px; }
#|.input, .textarea, .select { width: 100%; min-height: 46px; padding: 0 14px; border-radius: 14px; border: 1.5px solid var(--line); background: #fffc; outline: none; transition: border-color .2s, box-shadow .2s; }
#|.textarea { padding: 12px 14px; min-height: 80px; resize: vertical; }
#|.input:focus, .textarea:focus, .select:focus { border-color: var(--ink); box-shadow: 0 0 0 4px #FFD60A66; }
#|.pills { display: flex; gap: 8px; overflow-x: auto; padding: 2px 0 10px; scrollbar-width: none; }
#|.pills::-webkit-scrollbar { display: none; }
#|.pill { flex: none; padding: 8px 14px; border-radius: 999px; background: #fff9; border: 1px solid var(--line); font-weight: 700; font-size: 13px; transition: .2s; }
#|.pill.on { background: var(--ink); color: var(--accent); border-color: var(--ink); }
#|.toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 10px; }
#|.toolbar .select { min-height: 38px; font-size: 13px; }
#|.check { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 700; white-space: nowrap; }
#|.intro { padding: 12px 14px; margin-bottom: 12px; border-radius: 16px; background: #fff8; border: 1px dashed var(--ink); font-size: 13px; }
#|
#|/ картки товарів /
#|.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
#|.card { position: relative; display: flex; flex-direction: column; overflow: hidden; border-radius: var(--radius); background: var(--card); box-shadow: var(--shadow); animation: pop .4s ease both; transition: transform .2s; }
#|.card:active { transform: scale(.98); }
#|@keyframes pop { from { opacity: 0; transform: translateY(14px) scale(.97); } to { opacity: 1; transform: none; } }
#|.card.out { opacity: .65; }
#|.card.out .ph { filter: grayscale(.8); }
#|.ph { position: relative; aspect-ratio: 1 / 1; display: grid; place-items: center; background: linear-gradient(135deg, #FFF3A8, var(--accent)); overflow: hidden; }
#|.ph img { width: 100%; height: 100%; object-fit: cover; transition: transform .4s; }
#|.card:hover .ph img { transform: scale(1.06); }
#|.ph .noimg { font-size: 54px; animation: bob 4s ease-in-out infinite; }
#|.badges { position: absolute; left: 8px; top: 8px; display: flex; flex-wrap: wrap; gap: 4px; max-width: 80%; }
#|.tag { padding: 3px 8px; border-radius: 8px; font-size: 11px; font-weight: 800; background: var(--ink); color: var(--accent); }
#|.tag.hot { background: #D93A2B; color: #fff; }
#|.tag.fly { background: #2EC4B6; color: #06322e; }
#|.tag.ride { background: #7B61FF; color: #fff; }
#|.tag.sale { background: #fff; color: #D93A2B; }
#|.tag.rar { background: #fff; color: var(--ink); }
#|.fav { position: absolute; right: 8px; top: 8px; width: 34px; height: 34px; border-radius: 50%; background: #fffd; font-size: 17px; display: grid; place-items: center; transition: transform .2s; }
#|.fav.on { animation: heart .4s; }
#|@keyframes heart { 50% { transform: scale(1.4); } }
#|.info { padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
#|.info h3 { font-family: var(--body); font-weight: 800; font-size: 14px; letter-spacing: 0; }
#|.price { display: flex; align-items: baseline; gap: 6px; font-family: var(--display); font-weight: 700; font-size: 15px; }
#|.price s { font-family: var(--body); font-size: 12px; color: var(--muted); font-weight: 600; }
#|.stock { font-size: 12px; font-weight: 700; color: var(--good); }
#|.stock.no { color: var(--bad); }
#|.info .btn { margin-top: auto; }
#|
#|/ skeleton /
#|.skel { border-radius: var(--radius); min-height: 220px; background: linear-gradient(90deg, #fff6, #fffc, #fff6); background-size: 200% 100%; animation: sk 1.2s infinite; }
#|@keyframes sk { to { background-position: -200% 0; } }
#|.empty { text-align: center; padding: 44px 16px; color: var(--muted); font-weight: 700; }
#|.empty .big { font-size: 54px; display: block; margin-bottom: 8px; animation: bob 3s ease-in-out infinite; }
#|
#|/ нижня навігація /
#|.tabbar { position: fixed; left: 10px; right: 10px; bottom: calc(10px + var(--safe-bottom)); z-index: 40; display: grid; grid-template-columns: repeat(6, 1fr); padding: 6px 4px; border-radius: 26px; background: var(--ink); box-shadow: 0 14px 30px -10px #000a; max-width: 620px; margin: 0 auto; }
#|.tabbar button { position: relative; display: flex; flex-direction: column; align-items: center; gap: 1px; padding: 6px 2px; border-radius: 20px; color: #FFE88A; transition: .25s; }
#|.tabbar button span { position: relative; font-size: 19px; transition: transform .25s; }
#|.tabbar button em { font-style: normal; font-size: 9.5px; font-weight: 800; white-space: nowrap; }
#|.tabbar button.on { background: var(--accent); color: var(--ink); }
#|.tabbar button.on span { transform: translateY(-2px) scale(1.15); }
#|.badge { position: absolute; top: -6px; right: -10px; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #D93A2B; color: #fff; font-size: 11px; font-weight: 800; display: grid; place-items: center; font-style: normal; }
#|.badge.bump { animation: heart .4s; }
#|
#|/ апгрейдер у стилі колесо-апгрейд /
#|.upg-card { border-radius: 26px; padding: 16px; background: linear-gradient(175deg, #241706, #140c03); color: #FFF5D6; box-shadow: 0 18px 36px -14px #000c; border: 1px solid #FFD60A33; }
#|.upg-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 12px; }
#|.upg-brand { display: flex; align-items: center; gap: 8px; font-family: var(--display); font-size: 15px; font-weight: 800; color: var(--accent); }
#|.upg-fair-btn { padding: 6px 12px; border-radius: 999px; background: #ffffff14; border: 1px solid #FFD60A44; color: #FFF5D6; font-size: 12px; font-weight: 800; }
#|.upg-meta-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; font-size: 12px; color: #FFE88A; }
#|.upg-wheel-wrap { position: relative; width: 248px; height: 248px; margin: 10px auto 14px; display: grid; place-items: center; }
#|.upg-pointer { position: absolute; top: -6px; left: 50%; transform: translateX(-50%); z-index: 6; width: 0; height: 0; border-left: 11px solid transparent; border-right: 11px solid transparent; border-top: 20px solid var(--accent2); filter: drop-shadow(0 3px 6px #000a); }
#|.upg-ring { position: relative; width: 100%; height: 100%; border-radius: 50%; background: conic-gradient(var(--accent2) 0deg var(--win-deg, 90deg), #2b1a06 var(--win-deg, 90deg) 360deg); padding: 12px; box-shadow: inset 0 0 24px #000c, 0 0 28px #FF9F0A22; transition: transform 3.8s cubic-bezier(.14, .82, .2, 1); }
#|.upg-ring-inner { width: 100%; height: 100%; border-radius: 50%; background: radial-gradient(circle at 50% 35%, #2e1b05, #120b02); border: 2px solid #FFD60A44; display: grid; place-items: center; }
#|.upg-center { position: relative; z-index: 4; width: 132px; height: 132px; border-radius: 50%; background: radial-gradient(circle at 50% 35%, #3a2307, #190f04); border: 2px solid #FFD60A66; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 8px; box-shadow: 0 8px 20px #000a; }
#|.upg-center-chev { font-size: 26px; color: var(--accent2); line-height: 1; }
#|.upg-center b { font-family: var(--display); font-size: 16px; color: var(--accent); margin-top: 4px; }
#|.upg-center span { font-size: 11px; color: #FFE88A; }
#|.upg-center img { width: 52px; height: 52px; border-radius: 14px; object-fit: cover; margin-bottom: 2px; }
#|.upg-slots { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }
#|.upg-slot { min-height: 138px; border-radius: 20px; padding: 12px; background: #261705; border: 1.5px dashed #FFD60A44; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 6px; transition: .2s; }
#|.upg-slot.filled { border-style: solid; border-color: var(--accent); background: #2e1c06; }
#|.upg-slot .st-title { font-size: 11px; font-weight: 800; letter-spacing: .04em; color: #FFE88A; text-transform: uppercase; }
#|.upg-slot .st-sub { font-size: 12px; color: #d8c088; }
#|.upg-slot img { width: 46px; height: 46px; border-radius: 12px; object-fit: cover; }
#|.upg-picker-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-top: 8px; }
#|.upg-pick-item { border-radius: 16px; padding: 10px; background: #fff; border: 2px solid var(--line); text-align: left; display: flex; flex-direction: column; gap: 4px; }
#|.upg-pick-item.on { border-color: var(--ink); background: #FFF3A8; }
#|.upg-pick-item img { width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 12px; }
#|.upg-feed-item { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 13px; }
#|.win-pill { padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 800; }
#|.win-pill.yes { background: #CFF5DC; color: #0b4a25; }
#|.win-pill.no { background: #FFD5D0; color: #6e150c; }
#|
#|/ нижній шторка /
#|.sheet { position: fixed; inset: 0; z-index: 90; display: flex; align-items: flex-end; justify-content: center; }
#|.sheet-bg { position: absolute; inset: 0; background: #2B1B0088; animation: fade .25s; }
#|@keyframes fade { from { opacity: 0; } }
#|.sheet-body { position: relative; width: 100%; max-width: 720px; max-height: 92vh; overflow-y: auto; padding: 18px 16px calc(22px + var(--safe-bottom)); border-radius: 28px 28px 0 0; background: var(--card); animation: slideup .32s cubic-bezier(.2, .9, .3, 1); }
#|@keyframes slideup { from { transform: translateY(100%); } }
#|.sheet-body .grab { width: 44px; height: 5px; border-radius: 3px; background: var(--line); margin: -6px auto 12px; }
#|.sheet .ph { border-radius: 20px; max-height: 320px; margin-bottom: 14px; }
#|.sheet h2 { font-size: 20px; margin-bottom: 6px; }
#|.desc { margin: 10px 0; white-space: pre-wrap; }
#|.tags-row { display: flex; gap: 6px; flex-wrap: wrap; margin: 8px 0; }
#|.qty { display: inline-flex; align-items: center; gap: 4px; border-radius: 14px; background: #fff; border: 1px solid var(--line); padding: 3px; }
#|.qty button { width: 32px; height: 32px; border-radius: 11px; background: var(--accent); font-weight: 800; font-size: 17px; }
#|.qty b { min-width: 26px; text-align: center; }
#|
#|/ кошик та замовлення */
#|.row { display: flex; align-items: center; gap: 12px; padding: 10px; margin-bottom: 10px; border-radius: 18px; background: var(--card); box-shadow: var(--shadow); }
#|.row .th { width: 60px; height: 60px; flex: none; border-radius: 14px; overflow: hidden; display: grid; place-items: center; background: var(--accent); font-size: 28px; }
#|.row .th img { width: 100%; height: 100%; object-fit: cover; }
#|.row .mid { flex: 1; min-width: 0; }
#|.row .mid b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#|.summary { padding: 14px; border-radius: 20px; background: var(--ink); color: #FFE88A; margin-top: 14px; }
#|.summary .line { display: flex; justify-content: space-between; padding: 3px 0; }
#|.summary .line.big { font-family: var(--display); font-size: 18px; color: var(--accent); padding-top: 8px; border-top: 1px dashed #FFD60A55; margin-top: 6px; }
#|.promo-row { display: flex; gap: 8px; margin-top: 12px; }
#|.field { margin-bottom: 12px; }
#|.field label { display: block; margin-bottom: 5px; font-weight: 800; font-size: 13px; }
#|.pay-opt { display: flex; align-items: center; gap: 10px; padding: 12px; margin-bottom: 8px; border-radius: 16px; border: 2px solid var(--line); background: #fff; font-weight: 700; width: 100%; text-align: left; transition: .2s; }
#|.pay-opt.on { border-color: var(--ink); background: #FFF3A8; }
#|.pay-opt small { display: block; color: var(--muted); font-weight: 600; }
#|.panel { padding: 14px; margin-bottom: 12px; border-radius: 20px; background: var(--card); box-shadow: var(--shadow); }
#|.panel h3 { font-size: 14px; margin-bottom: 10px; }
#|.profile-head { display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }
#|.avatar { width: 58px; height: 58px; border-radius: 20px; background: var(--ink); color: var(--accent); display: grid; place-items: center; font-family: var(--display); font-size: 24px; }
#|.status { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 800; background: #fff; border: 1px solid var(--line); }
#|.status.new, .status.checking { background: #FFF3A8; }
#|.status.paid { background: #CFF5DC; }
#|.status.done { background: #1E9E57; color: #fff; border-color: transparent; }
#|.status.rejected, .status.cancelled { background: #FFD5D0; }
#|.seg { display: flex; padding: 4px; border-radius: 16px; background: #fff9; border: 1px solid var(--line); }
#|.seg button { flex: 1; padding: 9px; border-radius: 12px; font-weight: 800; }
#|.seg button.on { background: var(--ink); color: var(--accent); }
#|.faq details { padding: 10px 0; border-bottom: 1px solid var(--line); }
#|.faq summary { font-weight: 800; cursor: pointer; }
#|.faq p { margin: 8px 0 0; color: var(--muted); }
#|.review { padding: 10px 0; border-bottom: 1px solid var(--line); }
#|.stars { color: var(--accent2); letter-spacing: 2px; }
#|.stars-input button { font-size: 28px; filter: grayscale(1); opacity: .5; }
#|.stars-input button.on { filter: none; opacity: 1; }
#|
#|.toast { position: fixed; left: 50%; bottom: calc(100px + var(--safe-bottom)); z-index: 120; transform: translate(-50%, 30px); opacity: 0; padding: 11px 18px; border-radius: 16px; background: var(--ink); color: var(--accent); font-weight: 800; pointer-events: none; transition: .3s; max-width: 90%; text-align: center; }
#|.toast.show { opacity: 1; transform: translate(-50%, 0); }
#|
#|@media (min-width: 640px) { .grid { grid-template-columns: repeat(3, 1fr); } }
#|@media (prefers-reduced-motion: reduce) { *, *::before, ::after { animation: none !important; transition: none !important; } }
#|@@END
#|@@FILE shopbot/webapp/app.js
#|/ Міні-апка магазину Adopt Me / MM2 + Чесний Апгрейдер + Інвентар */
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  if (tg) { tg.ready(); tg.expand(); }
#|
#|  const RARITIES = {
#|    adopt: ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary'],
#|    mm2: ['common', 'uncommon', 'rare', 'legendary', 'godly', 'ancient', 'vintage', 'chroma', 'unique'],
#|  };
#|  const CATEGORIES = {
#|    adopt: ['pet', 'potion', 'egg', 'vehicle', 'toy', 'other'],
#|    mm2: ['knife', 'gun', 'set', 'bundle', 'other'],
#|  };
#|  const CAT_ICON = { pet: '🐾', potion: '🧪', egg: '🥚', vehicle: '🛴', toy: '🧸', knife: '🔪', gun: '🔫', set: '🎁', bundle: '📦', other: '✨' };
#|
#|  const S = {
#|    me: null, settings: {}, texts: { uk: {}, ru: {} }, lang: 'uk', banners: [], favs: new Set(),
#|    cart: { items: [], subtotal: 0, discount: 0, total: 0, promo: '' }, numbers: {},
#|    tab: 'home', filters: { adopt: {}, mm2: {} }, payments: [], payId: null, promo: '', nick: '', comment: '', toInventory: false,
#|    upg: {
#|      config: {}, inventory: [], targets: [], selectedInv: new Set(), targetId: null,
#|      serverSeedHash: '', clientSeed: '', nonce: 0, gamesToday: 0,
#|      history: [], top: [], live: [], subTab: 'wheel', spinning: false, wheelAngle: 0, lastResult: null,
#|    },
#|  };
#|
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&', '<': '<', '>': '>', '"': '"', "'": ''' }[c]));
#|  const t = (k, vars) => {
#|    let s = (S.texts[S.lang] && S.texts[S.lang][k]) || (S.texts.uk && S.texts.uk[k]) || k;
#|    if (vars) for (const [a, b] of Object.entries(vars)) s = s.replaceAll('{' + a + '}', b);
#|    return s;
#|  };
#|  const num = v => { const n = Number(v || 0); return (Math.round(n * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.'); };
#|  const money = v => ⁠${num(v)} ${S.settings.currency || '₴'}⁠;
#|  const hap = (k = 'light') => { try { tg && tg.HapticFeedback.impactOccurred(k); } catch (e) {} };
#|
#|  function toast(msg) {
#|    const el = $('#toast');
#|    el.textContent = msg; el.classList.add('show');
#|    clearTimeout(toast.tm); toast.tm = setTimeout(() => el.classList.remove('show'), 2400);
#|  }
#|
#|  async function api(path, body) {
#|    const opts = { headers: { 'X-Init-Data': tg ? tg.initData : '' } };
#|    if (body !== undefined) { opts.method = 'POST'; opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
#|    const r = await fetch('/api' + path, opts);
#|    const data = await r.json().catch(() => ({}));
#|    if (!r.ok && !data.error) data.error = 'http' + r.status;
#|    data.status = r.status;
#|    return data;
#|  }
#|
#|  // ───────────── тема та ефекти ─────────────
#|  function applyTheme() {
#|    const s = S.settings, r = document.documentElement.style;
#|    r.setProperty('--accent', s.accent); r.setProperty('--accent2', s.accent2); r.setProperty('--ink', s.ink);
#|    r.setProperty('--bg-from', s.bg_from); r.setProperty('--bg-to', s.bg_to);
#|    r.setProperty('--radius', (s.card_radius || 22) + 'px');
#|    document.body.classList.toggle('anim', s.anim_bg === '1');
#|    const meta = $('meta[name=theme-color]'); if (meta) meta.content = s.accent;
#|    try { tg && tg.setHeaderColor(s.accent); tg && tg.setBackgroundColor(s.bg_from); } catch (e) {}
#|    $('#shopName').textContent = s.shop_name;
#|    const logo = $('#logo');
#|    logo.innerHTML = s.logo ? ⁠<img src="${esc(s.logo)}" alt="">⁠ : esc(s.logo_emoji || '⭐');
#|    document.title = s.shop_name;
#|    window.Effects.apply(s);
#|  }
#|
#|  function applyLabels() {
#|    document.documentElement.lang = S.lang;
#|    $('#t_home').textContent = t('tab_home'); $('#t_adopt').textContent = t('tab_adopt');
#|    $('#t_mm2').textContent = t('tab_mm2'); $('#t_upgrade').textContent = t('tab_upgrade');
#|    $('#t_cart').textContent = t('tab_cart'); $('#t_profile').textContent = t('tab_profile');
#|    $('#langBtn').textContent = S.lang.toUpperCase();
#|    $('#tabbar [data-tab=adopt]').classList.toggle('hidden', S.settings.show_adopt !== '1');
#|    $('#tabbar [data-tab=mm2]').classList.toggle('hidden', S.settings.show_mm2 !== '1');
#|    $('#tabbar [data-tab=upgrade]').classList.toggle('hidden', S.settings.show_upgrader === '0');
#|    const vis = $$('#tabbar button').filter(b => !b.classList.contains('hidden')).length;
#|    $('#tabbar').style.gridTemplateColumns = ⁠repeat(${vis}, 1fr)⁠;
#|    const an = $('#announce');
#|    if (S.settings.announcement_on === '1') { an.textContent = t('announcement'); an.classList.remove('hidden'); } else an.classList.add('hidden');
#|    $('#adminBtn').classList.toggle('hidden', !S.me.is_admin);
#|  }
#|
#|  function updateBadge() {
#|    const n = S.cart.items.reduce((a, i) => a + i.qty, 0);
#|    const b = $('#cartBadge');
#|    b.textContent = n; b.classList.toggle('hidden', n === 0);
#|    b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump');
#|  }
#|
#|  // ───────────── допоміжні шаблони ─────────────
#|  const desc = p => (S.lang === 'ru' && p.desc_ru) ? p.desc_ru : p.desc_uk;
#|  const photoUrl = p => (p && p.photo && (p.photo.startsWith('/') || p.photo.startsWith('http'))) ? p.photo : '';
#|  const inCart = id => (S.cart.items.find(i => i.id === id) || {}).qty || 0;
#|  const rarLabel = r => t('r' + r);
#|
#|  function tagsHTML(p, full) {
#|    const out = [];
#|    if (p.hot) out.push(⁠<span class="tag hot">🔥 ${esc(t('badge_hot'))}</span>⁠);
#|    if (p.old_price > p.price) out.push(⁠<span class="tag sale">${esc(t('discount_badge', { p: Math.round((1 - p.price / p.old_price) * 100) }))}</span>⁠);
#|    if (full || p.rarity !== 'common') out.push(⁠<span class="tag rar">${esc(rarLabel(p.rarity))}</span>⁠);
#|    if (p.variant && p.variant !== 'normal') out.push(⁠<span class="tag">${esc(t('v_' + p.variant))}</span>⁠);
#|    if (p.fly) out.push('<span class="tag fly">Fly</span>');
#|    if (p.ride) out.push('<span class="tag ride">Ride</span>');
#|    return out.join('');
#|  }
#|
#|  function stockHTML(p) {
#|    if (p.stock === 0) return ⁠<div class="stock no">${esc(t('out_of_stock'))}</div>⁠;
#|    if (p.stock > 0 && S.settings.show_stock_left === '1') return ⁠<div class="stock">${esc(t('stock_left', { n: p.stock }))}</div>⁠;
#|    return ⁠<div class="stock">${esc(t('in_stock'))}</div>⁠;
#|  }
#|
#|  function priceHTML(p) {
#|    return ⁠<div class="price">${money(p.price)}${p.old_price > p.price ? ⁠<s>{money(p.old_price)}</s>` : ''}</div>`;
#|  }
￼
#|  function phHTML(p) {
￼
￼
#|  }
￼
#|  function cardHTML(p, i = 0) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|  }
￼
#|  function skelGrid(n = 4) {
￼
#|  }
￼
￼
#|  function go(tab) {
￼
￼
￼
￼
#|  }
￼
#|  function render() {
￼
￼
￼
￼
￼
￼
#|  }
￼
￼
#|  async function renderHome(v) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${S.settings.show_mm2 === '1' ? `<button class="game" data-go="mm2"><span class="ico">🔪</span><b>MM2</b><span class="sub">{esc(t('game_mm2_sub'))}</span></button>⁠ : ''} #|      </div> #|      <div id="homeNew"></div> #|    </div>⁠;
#|    $('#heroGo').onclick = () => go(S.settings.show_adopt === '1' ? 'adopt' : 'mm2');
#|    $$('.game[data-go]', v).forEach(b => b.onclick = () => go(b.dataset.go));
#|    if (S.banners.length && S.settings.show_banners === '1') {
#|      $('#homeBanners').innerHTML = ⁠<div class="section-title"></div><div class="banners">⁠ + S.banners.map(b => ⁠ #|        <button class="banner" data-game="${esc(b.link_game)}"> #|          <span class="e">${esc(b.emoji || '🎁')}</span> #|          <span><b>${esc(S.lang === 'ru' && b.title_ru ? b.title_ru : b.title_uk)}</b><span>${esc(S.lang === 'ru' && b.text_ru ? b.text_ru : b.text_uk)}</span></span> #|        </button>⁠).join('') + ⁠</div>⁠;
#|      $$('.banner', v).forEach(el => el.onclick = () => { if (el.dataset.game === 'adopt' || el.dataset.game === 'mm2') go(el.dataset.game); });
#|    }
#|    if (S.settings.show_hot === '1') {
#|      $('#homeHot').innerHTML = ⁠<div class="section-title"><span>🔥 ${esc(t('hot_title'))}</span></div>⁠ + skelGrid(2);
#|      const d = await api('/products?hot=1&limit=4');
#|      $('#homeHot').innerHTML = d.items && d.items.length
#|        ? ⁠<div class="section-title"><span>🔥 ${esc(t('hot_title'))}</span></div><div class="grid">⁠ + d.items.map(cardHTML).join('') + ⁠</div>⁠ : '';
#|    }
#|    $('#homeNew').innerHTML = ⁠<div class="section-title"><span>✨ ${esc(t('new_title'))}</span></div>⁠ + skelGrid(2);
#|    const d2 = await api('/products?limit=6&sort=new');
#|    $('#homeNew').innerHTML = d2.items && d2.items.length
#|      ? ⁠<div class="section-title"><span>✨ ${esc(t('new_title'))}</span></div><div class="grid">⁠ + d2.items.map(cardHTML).join('') + ⁠</div>⁠ : '';
#|  }
#|
#|  // ───────────── каталог ─────────────
#|  function renderCatalog(v, game) {
#|    const f = S.filters[game];
#|    v.innerHTML = ⁠<div class="page"> #|      <div class="searchbar"> #|        <input class="input" id="qInput" placeholder="${esc(t('search_ph'))}" value="${esc(f.q || '')}"> #|        <button class="btn btn-ghost btn-sm" id="qClear">✕</button> #|      </div> #|      <div class="pills" id="catPills"></div> #|      <div class="toolbar"> #|        <select class="select" id="rarSel"></select> #|        <select class="select" id="sortSel"> #|          <option value="new">${esc(t('sort_new'))}</option> #|          <option value="price_asc">${esc(t('sort_price_asc'))}</option> #|          <option value="price_desc">${esc(t('sort_price_desc'))}</option> #|          <option value="popular">${esc(t('sort_popular'))}</option> #|        </select> #|        <label class="check"><input type="checkbox" id="stockChk" ${f.in_stock ? 'checked' : ''}>${esc(t('only_stock'))}</label> #|      </div> #|      <div class="intro">${esc(t(game + '_intro'))}</div> #|      <div id="catGrid">${skelGrid(4)}</div> #|    </div>⁠;
#|    const cats = ['', ...CATEGORIES[game]];
#|    $('#catPills').innerHTML = cats.map(c => ⁠<button class="pill ${(f.category || '') === c ? 'on' : ''}" data-c="${c}">${esc(c ? t('c_' + c) : t('all'))}</button>⁠).join('');
#|    $$('#catPills button').forEach(b => b.onclick = () => { f.category = b.dataset.c; renderCatalog(v, game); });
#|    $('#rarSel').innerHTML = ⁠<option value="">${esc(t('filter_rarity'))}: ${esc(t('all'))}</option>⁠
#|      + RARITIES[game].map(r => ⁠<option value="${r}" ${f.rarity === r ? 'selected' : ''}>${esc(rarLabel(r))}</option>⁠).join('');
#|    $('#rarSel').onchange = e => { f.rarity = e.target.value; loadProducts(game); };
#|    $('#sortSel').value = f.sort || 'new';
#|    $('#sortSel').onchange = e => { f.sort = e.target.value; loadProducts(game); };
#|    $('#stockChk').onchange = e => { f.in_stock = e.target.checked; loadProducts(game); };
#|    $('#qInput').oninput = e => { f.q = e.target.value.trim(); clearTimeout(renderCatalog.tm); renderCatalog.tm = setTimeout(() => loadProducts(game), 220); };
#|    $('#qClear').onclick = () => { f.q = ''; ('#qInput').value = ''; loadProducts(game); };
￼
#|  }
￼
#|  async function loadProducts(game) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    if (!d.items || !d.items.length) {
￼
￼
#|    }
￼
#|  }
￼
￼
#|  async function openProduct(id) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|      ${S.settings.show_reviews === '1' ? `<div class="section-title"><span>${esc(t('reviews_title'))}</span></div>{revs || ⁠<p class="muted">${esc(t('no_reviews'))}</p>⁠}⁠: ''} #|   ⁠);
#|    const cap = p.stock > 0 ? p.stock : 99;
#|    const qVal = $('#qVal');
#|    $('#qMinus').onclick = () => { qVal.textContent = Math.max(1, +qVal.textContent - 1); };
#|    $('#qPlus').onclick = () => { qVal.textContent = Math.min(cap, +qVal.textContent + 1); };
#|    $('#shAdd').onclick = async () => { await setCart(p.id, +qVal.textContent); closeSheet(); };
#|    ￼
￼
#|  }
￼
￼
#|  function upgSelectedItems() {
￼
#|    return S.upg.inventory.filter(it => it.status === 'available' && ids.has(it.id));
#|  }
￼
#|  function upgTargetItem() {
￼
#|  }
￼
#|  function upgCurrentStats() {
￼
￼
￼
￼
￼
￼
￼
￼
#|    if (!target || stake <= 0 || Number(target.price || 0) <= stake) {
￼
#|    }
￼
￼
￼
￼
￼
￼
￼
#|  }
￼
#|  async function refreshUpgraderState() {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    if (d.user) {
￼
￼
￼
#|    }
￼
￼
￼
￼
￼
￼
#|    }
#|  }
￼
#|  async function renderUpgrader(v) {
￼
￼
￼
￼
￼
￼
￼
￼
#|    if (!cfg.enabled) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    }
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|            ${target && photoUrl(target) ? `<img src="${esc(photoUrl(target))}" alt="">` : ''}
￼
￼
￼
￼
#|        <button class="btn btn-buy btn-block" id="upgSpinBtn" ${(!cfg.enabled || S.me.upg_banned || (cfg.require_18 && !S.me.age_verified) || !st.ok || S.upg.spinning) ? 'disabled' : ''}>
￼
￼
￼
￼
￼
#|            ${selItems.length && photoUrl(selItems[0]) ? `<img src="${esc(photoUrl(selItems[0]))}" alt="">` : `<span style="font-size:26px">🎒</span>`}
#|            <b>${selItems.length ? `{selItems.length} шт · {money(st.stake)}` : esc(t('upg_pick_inv'))}</b>
￼
￼
￼
￼
#|            ${target && photoUrl(target) ? `<img src="${esc(photoUrl(target))}" alt="">` : `<span style="font-size:26px">🎯</span>`}
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼('#upgAgeBtn')) {
#|      $('#upgAgeBtn').onclick = async () => {
#|        const r = await api('/upgrader/verify-age', {});
#|        if (r.ok) { S.me.age_verified = true; renderUpgrader(v); }
#|      };
#|    }
#|    $('#upgFairBtn').onclick = () => openFairModal();
#|    ￼
￼
￼
￼
￼
￼
#|  }
￼
#|  function renderUpgraderInventory(v) {
￼
￼
#|    if (!S.upg.inventory.length) {
￼
￼
#|    }
#|    el.innerHTML = S.upg.inventory.map(it => {
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${avail ? `
￼
￼
#|        ` : ''}
￼
#|    }).join('');
#|    $$('[data-insel]', el).forEach(b => b.onclick = () => {
￼
￼
￼
￼
#|    });
#|    $$('[data-inwd]', el).forEach(b => b.onclick = async () => {
￼
￼
￼
￼
￼
￼
￼
￼
#|    });
#|  }
￼
#|  function renderUpgraderSubPanel() {
￼
￼
#|    if (S.upg.subTab === 'wheel') {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    }
#|  }
￼
#|  function openInvPickerModal(v) {
￼
￼
￼
￼
#|      ${avail.length ? `<div class="upg-picker-grid">${avail.map(it => `
￼
￼
￼
￼
#|        </button>`).join('')}</div>` : `<p class="muted">{esc(t('upg_inv_empty'))}</p>⁠} #|      <button class="btn btn-dark btn-block" style="margin-top:14px" id="upgInvDoneBtn">${esc(t('close'))}</button> #|    ⁠);
#|    $$('[data-pickid]', ('#sheetBody')).forEach(b => b.onclick = () => {
￼
￼
￼
￼
#|    });
￼
#|  }
￼
#|  function openTargetPickerModal(v) {
￼
￼
￼
#|    const list = S.upg.targets.filter(x => {
￼
￼
#|      if (stake > 0) {
￼
#|        return m >= minM && m <= maxM;
#|      }
￼
#|    });
￼
￼
#|      <div class="upg-picker-grid">${list.map(x => `
￼
￼
￼
￼{stake > 0 ? ⁠ · ×${(Number(x.price) / stake).toFixed(2)}⁠ : ''}</span>
#|        </button>⁠).join('')}</div> #|    ⁠);
#|    $$('[data-tid]', $('#sheetBody')).forEach(b => b.onclick = () => {
#|      S.upg.targetId = Number(b.dataset.tid);
#|      closeSheet();
#|      renderUpgrader(v);
#|    });
#|  }
#|
#|  function openFairModal() {
#|    openSheet(⁠#|      <h3>🛡 Provably Fair</h3> #|      <p class="muted">Результат кожного раунду обчислюється через HMAC-SHA256(server_seed, client_seed:nonce) і перевіряється після гри.</p> #|      <div class="field"><label>Next Server Seed Hash (SHA-256)</label><input class="input" readonly value="${esc(S.upg.serverSeedHash)}"></div> #|      <div class="field"><label>Client Seed</label><input class="input" id="upgClientSeedInp" value="${esc(S.upg.clientSeed)}"></div> #|      <p class="muted">Nonce: <b>#${S.upg.nonce}</b></p> #|      <button class="btn btn-dark btn-block" id="upgSaveSeedBtn">Оновити Client Seed</button> #|   ⁠);
#|    ('#upgSaveSeedBtn').onclick = async () => {
￼('#upgClientSeedInp').value || '').trim();
#|      const r = await api('/upgrader/seed', { client_seed: cs });
#|      if (r.ok) {
#|        S.upg.serverSeedHash = r.server_seed_hash;
#|        S.upg.clientSeed = r.client_seed;
#|        S.upg.nonce = r.nonce;
#|        toast('Seed оновлено ✅');
#|        closeSheet();
#|      }
#|    };
#|  }
#|
#|  async function spinUpgrader(v) {
#|    if (S.upg.spinning) return;
#|    const st = upgCurrentStats();
#|    if (!st.ok) return toast(t(st.reason || 'error'));
#|    S.upg.spinning = true;
#|    const btn = $('#upgSpinBtn');
#|    if (btn) btn.disabled = true;
#|    const d = await api('/upgrader/spin', {
#|      inventory_ids: [...S.upg.selectedInv],
#|      target_product_id: S.upg.targetId,
#|      client_seed: S.upg.clientSeed,
#|    });
#|    if (!d.ok) {
#|      S.upg.spinning = false;
#|      toast(d.message || t(d.error || 'error'));
#|      await renderUpgrader(v);
#|      return;
#|    }
#|    const res = d.result;
#|    const targetDeg = (res.roll / 100) * 360;
#|    const currentMod = ((S.upg.wheelAngle % 360) + 360) % 360;
#|    const delta = ((360 - targetDeg - currentMod) % 360 + 360) % 360;
#|    S.upg.wheelAngle += 360 * 5 + delta;
#|    const ring = ￼
#|    if (ring) {
￼
￼
#|    }
￼
#|    setTimeout(async () => {
￼
￼
￼
￼
#|    }, 3900);
#|  }
￼
￼
#|  async function setCart(product_id, qty, promo) {
￼
￼
￼
￼
#|  }
￼
#|  async function toggleFav(product_id) {
￼
￼
￼
#|  }
￼
#|  async function renderCart(v) {
￼
￼
#|    if (!S.cart.items.length) {
￼
￼
￼
#|    }
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${S.cart.discount > 0 ? `<div class="line"><span>${esc(t('discount'))}</span><b>−{money(S.cart.discount)}</b></div>⁠ : ''} #|        <div class="line big"><span>${esc(t('total'))}</span><b>${money(S.cart.total)}</b></div> #|      </div> #|      <br> #|      <button class="btn btn-buy btn-block" id="goCheckout">${esc(t('checkout'))}</button> #|    </div>⁠;
#|    $$('[data-open]', v).forEach(el => el.onclick = () => openProduct(el.dataset.open));
#|    $$('[data-q]', v).forEach(b => b.onclick = async () => {
#|      const cur = inCart(+b.dataset.q);
#|      await setCart(+b.dataset.q, cur + (+b.dataset.d));
#|      renderCart(v);
#|    });
#|    $('#promoBtn').onclick = async () => {
#|      const code = ￼
￼
￼
￼
￼
#|    };
￼
#|  }
￼
#|  async function openCheckout(v) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${S.payments.map(p => `<button class="pay-opt ${p.id === S.payId ? 'on' : ''}" data-pay="${p.id}"><div>💳 <b>${esc(p.title)}</b>{p.note ? ⁠<small>${esc(p.note)}</small>⁠ : ''}</div></button>⁠).join('')} #|      </div> #|      <div class="field"><label class="check"><input type="checkbox" id="coToInv" ${S.toInventory ? 'checked' : ''}>${esc(t('to_inventory_chk'))}</label></div> #|      <div class="field"><input class="input" id="coComment" value="${esc(S.comment)}" placeholder="${esc(t('comment_ph'))}"></div> #|      <p class="muted">${esc(t('pay_note'))}</p><br> #|      <button class="btn btn-buy btn-block" id="coSubmit">${esc(t('place_order'))} · ${money(S.cart.total)}</button> #|    ⁠);
#|    $$('[data-pay]', $('#sheetBody')).forEach(b => b.onclick = () => {
#|      S.payId = +b.dataset.pay;
#|      $$('[data-pay]', $('#sheetBody')).forEach(x => x.classList.toggle('on', +x.dataset.pay === S.payId));
#|    });
#|    $('#coSubmit').onclick = async () => {
#|      const nick = $('#coNick').value.trim();
#|      if (!nick) return toast(t('nick_required'));
#|      S.nick = nick; S.comment = $('#coComment').value.trim(); S.toInventory = $('#coToInv').checked;
#|      const btn = $('#coSubmit'); btn.disabled = true;
#|      const d = await api('/order', {
#|        nick, payment_id: S.payId, promo: S.promo, comment: S.comment, to_inventory: S.toInventory
#|      });
#|      btn.disabled = false;
#|      if (!d.ok) return toast(d.message || t('error'));
#|      S.promo = ''; S.cart = { items: [], subtotal: 0, discount: 0, total: 0, promo: '' };
#|      updateBadge(); closeSheet(); hap('heavy');
#|      openSheet(⁠ #|        <div class="empty" style="padding:20px 8px"> #|          <span class="big">🎉</span> #|          <h2>${esc(t('order_created', { id: d.order.id }))}</h2><br> #|          <button class="btn btn-dark btn-block" id="coBot">${esc(t('open_bot'))}</button> #|        </div>⁠);
#|      $('#coBot').onclick = () => { closeSheet(); if (tg) tg.close(); };
#|      if (S.tab === 'cart') renderCart(v);
#|    };
#|  }
#|
#|  // ───────────── профіль ─────────────
#|  async function renderProfile(v) {
#|    const u = S.me;
#|    v.innerHTML = ⁠<div class="page"> #|      <div class="panel profile-head"> #|        <div class="avatar">${esc((u.first_name || 'U')[0]).toUpperCase()}</div> #|        <div><h3>${esc(u.first_name || '')}</h3><div class="muted">${u.username ? '@' + esc(u.username) : 'ID ' + u.id}</div></div> #|      </div> #|      <div class="panel"> #|        <div class="field"><label>${esc(t('nick_ph'))}</label> #|          <div style="display:flex;gap:8px"><input class="input" id="profNick" value="${esc(u.roblox_nick || '')}" placeholder="${esc(t('nick_ph'))}"><button class="btn btn-dark btn-sm" id="profNickSave">OK</button></div></div> #|        <div class="field"><label>${esc(t('language'))}</label> #|          <div class="seg" id="langSeg"><button data-l="uk" class="${S.lang === 'uk' ? 'on' : ''}">🇺🇦 Українська</button><button data-l="ru" class="${S.lang === 'ru' ? 'on' : ''}">🇷🇺 Русский</button></div></div> #|      </div> #|      <div class="seg" id="pTabs"> #|        <button class="on" data-pt="orders">${esc(t('my_orders'))}</button> #|        <button data-pt="favs">${esc(t('favorites'))}</button> #|        <button data-pt="info">FAQ & ${esc(t('reviews_title').split(' ')[0])}</button> #|      </div> #|      <br><div id="pBody"></div> #|    </div>⁠;
#|    ('#profNickSave').onclick = async () => {
￼
￼
#|    };
#|    $$('#langSeg button').forEach(b => b.onclick = async () => {
￼
#|    });
#|    $$('#pTabs button').forEach(b => b.onclick = () => {
￼
￼
#|    });
￼
#|  }
￼
#|  async function renderProfTab(pt) {
￼
#|    if (pt === 'orders') {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|            ${o.status === 'new' ? `<button class="btn btn-ghost btn-sm" data-cancel="${o.id}">{esc(t('cancel_order'))}</button>⁠ : ''} #|          </div> #|        </div>⁠).join('');
#|      $$('[data-cancel]', b).forEach(btn => btn.onclick = async () => {
#|        await api('/order/cancel', { id: +btn.dataset.cancel }); toast(t('order_cancelled')); renderProfTab('orders');
#|      });
#|    } else if (pt === 'favs') {
#|      const d = await api('/products?fav=1');
#|      if (!d.items.length) { b.innerHTML = ⁠<div class="empty"><span class="big">🤍</span>${esc(t('no_favs'))}</div>⁠; return; }
#|      b.innerHTML = '<div class="grid">' + d.items.map(cardHTML).join('') + '</div>';
#|    } else {
#|      const revs = await api('/reviews');
#|      const faqs = [1, 2, 3, 4].map(i => ⁠<details><summary>${esc(t(⁠faq￼{i}a⁠))}</p></details>⁠).join('');
#|      b.innerHTML = ⁠#|        ${S.settings.show_faq === '1' ?⁠<div class="panel faq"><h3>￼{faqs}</div>⁠: ''} #|        ${S.settings.show_reviews === '1' ?⁠<div class="panel"><h3>￼
￼
￼{[1, 2, 3, 4, 5].map(n => ⁠<button data-s="${n}" class="${n <= 5 ? 'on' : ''}">★</button>⁠).join('')}</div>
#|            <textarea class="textarea" id="revTxt" placeholder="${esc(t('review_ph'))}"></textarea>

#|            <button class="btn btn-dark btn-sm" id="revSend">${esc(t('write_review'))}</button>
#|          </div>
#|          ￼
#|        </div>` : ''}
￼
￼
￼
￼('#starsIn')) {
#|        let rating = 5;
#|        $$('#starsIn button').forEach(sb => sb.onclick = () => {
#|          rating = +sb.dataset.s;
#|          $$('#starsIn button').forEach((x, idx) => x.classList.toggle('on', idx < rating));
#|        });
#|        $('#revSend').onclick = async () => {
#|          const text = $('#revTxt').value.trim();
#|          const r = await api('/review', { rating, text });
#|          if (!r.ok) return toast(r.error === 'no_done_order' ? t('no_orders') : t('error'));
#|          toast(t('review_thanks')); renderProfTab('info');
#|        };
#|      }
#|    }
#|  }
#|
#|  // ───────────── шторка та події ─────────────
#|  function openSheet(html) { $('#sheetBody').innerHTML = '<div class="grab"></div>' + html; $('#sheet').classList.remove('hidden'); }
#|  function closeSheet() { $('#sheet').classList.add('hidden'); }
#|  $('#sheet .sheet-bg').onclick = closeSheet;
#|
#|  document.addEventListener('click', async e => {
#|    const el = e.target.closest('[data-act]');
#|    if (!el) return;
#|    const id = +el.dataset.id, act = el.dataset.act;
#|    if (act === 'open') openProduct(id);
#|    else if (act === 'fav') { await toggleFav(id); el.classList.toggle('on', S.favs.has(id)); el.textContent = S.favs.has(id) ? '❤️' : '🤍'; }
#|    else if (act === 'add') {
#|      if (inCart(id)) return go('cart');
#|      await setCart(id, 1);
#|      el.classList.remove('btn-buy'); el.classList.add('btn-dark'); el.textContent = t('in_cart');
#|    }
#|  });
#|
#|  $$('#tabbar button').forEach(b => b.onclick = () => go(b.dataset.tab));
#|  $('#langBtn').onclick = async () => {
#|    S.lang = S.lang === 'uk' ? 'ru' : 'uk';
#|    await api('/lang', { lang: S.lang }); applyLabels(); render();
#|  };
#|  $('#adminBtn').onclick = () => { location.href = '/admin.html'; };
#|
#|  // ───────────── старт ─────────────
#|  async function boot() {
#|    const d = await api('/bootstrap');
#|    if (d.error) {
#|      $('#splash').classList.add('gone');
#|      $('#view').innerHTML = ⁠<div class="empty"><span class="big">🔐</span>${esc(t('error'))}<br><span class="muted">${esc(d.error)}</span></div>⁠;
#|      return;
#|    }
#|    S.me = d.user; S.settings = d.settings; S.texts = d.texts;
#|    S.lang = d.user.lang || d.settings.default_lang || 'uk';
#|    S.banners = d.banners; S.favs = new Set(d.favs); S.cart = d.cart; S.numbers = d.numbers;
#|    if (d.upgrader) {
#|      S.upg.config = d.upgrader.config || {};
#|      S.upg.serverSeedHash = d.upgrader.server_seed_hash || '';
#|      S.upg.clientSeed = d.upgrader.client_seed || '';
#|      S.upg.nonce = d.upgrader.nonce || 0;
#|      S.upg.gamesToday = d.upgrader.games_today || 0;
#|    }
#|    applyTheme(); applyLabels(); updateBadge(); render();
#|    setTimeout(() => $('#splash').classList.add('gone'), 350);
#|  }
#|  boot();
#|})();
#|@@END
#|@@FILE shopbot/webapp/effects.js
#|/* Анімовані погодні / святкові ефекти поверх міні-апки (canvas). /
#|(() => {
#|  const canvas = document.createElement('canvas');
#|  canvas.id = 'fx';
#|  Object.assign(canvas.style, {
#|    position: 'fixed', inset: 0, width: '100%', height: '100%',
#|    pointerEvents: 'none', zIndex: 25,
#|  });
#|  document.addEventListener('DOMContentLoaded', () => document.body.appendChild(canvas));
#|  const ctx = canvas.getContext('2d');
#|  let parts = [], cfg = { effect: 'none', on: false };
#|
#|  function resize() { canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
#|  window.addEventListener('resize', resize);
#|  resize();
#|
#|  function hexRgb(h) {
#|    h = (h || '#ffffff').replace('#', '');
#|    if (h.length === 3) h = h.split('').map(c => c + c).join('');
#|    const n = parseInt(h, 16) || 0xffffff;
#|    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
#|  }
#|
#|  function spawn(n) {
#|    const w = canvas.width || 390, h = canvas.height || 844;
#|    parts = Array.from({ length: n }, () => ({
#|      x: Math.random() * w, y: Math.random() * h,
#|      r: 2 + Math.random() * 4,
#|      sp: .6 + Math.random() * 1.6,
#|      dr: (Math.random() - .5) * .8,
#|      a: Math.random() * Math.PI * 2,
#|      va: (Math.random() - .5) * .04,
#|      ch: ['⭐', '💛', '✨', '🌟', '🎉'][Math.floor(Math.random() * 5)],
#|      col: ⁠hsl(${Math.random() * 360} 90% 60%)⁠,
#|    }));
#|  }
#|
#|  function apply(s) {
#|    const on = s.effect_on === '1' && s.effect && s.effect !== 'none';
#|    cfg = {
#|      effect: s.effect || 'none', on,
#|      speed: Number(s.effect_speed || 1),
#|      size: Number(s.effect_size || 1),
#|      opacity: Number(s.effect_opacity ?? .9),
#|      rgb: hexRgb(s.effect_color || '#ffffff'),
#|      emoji: s.effect_emoji || '',
#|    };
#|    const count = on ? Math.min(140, Math.max(5, Number(s.effect_density || 40))) : 0;
#|    spawn(count);
#|  }
#|
#|  function step() {
#|    ctx.clearRect(0, 0, canvas.width, canvas.height);
#|    if (cfg.on && parts.length) {
#|      const [r, g, b] = cfg.rgb;
#|      ctx.save();
#|      ctx.globalAlpha = cfg.opacity;
#|      for (const p of parts) {
#|        p.y += p.sp * cfg.speed;
#|        p.x += (p.dr + Math.sin(p.a) * .4) * cfg.speed;
#|        p.a += p.va;
#|        if (p.y > canvas.height + 20) { p.y = -20; p.x = Math.random() * canvas.width; }
#|        if (p.x < -20) p.x = canvas.width + 20;
#|        if (p.x > canvas.width + 20) p.x = -20;
#|        if (cfg.effect === 'emoji' || cfg.effect === 'stars') {
#|          ctx.font = ⁠${p.r * 4.5 * cfg.size}px sans-serif⁠;
#|          ctx.fillText(cfg.effect === 'emoji' && cfg.emoji ? cfg.emoji : p.ch, p.x, p.y);
#|        } else if (cfg.effect === 'confetti') {
#|          ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a);
#|          ctx.fillStyle = p.col;
#|          ctx.fillRect(-p.r * cfg.size, -p.r * .6 * cfg.size, p.r * 2 * cfg.size, p.r * 1.2 * cfg.size);
#|          ctx.restore();
#|        } else if (cfg.effect === 'bubbles') {
#|          ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 1.6 * cfg.size, 0, Math.PI * 2);
#|          ctx.strokeStyle = ⁠rgb(${r},${g},${b})⁠; ctx.lineWidth = 1.5; ctx.stroke();
#|        } else {
#|          ctx.beginPath(); ctx.arc(p.x, p.y, p.r * cfg.size, 0, Math.PI * 2);
#|          ctx.fillStyle = ⁠rgb(${r},${g},${b})⁠; ctx.fill();
#|        }
#|      }
#|      ctx.restore();
#|    }
#|    requestAnimationFrame(step);
#|  }
#|  step();
#|  window.Effects = { apply };
#|})();
#|@@END
#|@@FILE shopbot/webapp/admin.js
#|/ Адмін-панель з керуванням товарами, замовленнями, інвентарем, чесним апгрейдером, темами й текстами. */
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  if (tg) { tg.ready(); tg.expand(); }
#|  const RARITIES = {
#|    adopt: ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary'],
#|    mm2: ['common', 'uncommon', 'rare', 'legendary', 'godly', 'ancient', 'vintage', 'chroma', 'unique'],
#|  };
#|  const CATEGORIES = {
#|    adopt: ['pet', 'potion', 'egg', 'vehicle', 'toy', 'other'],
#|    mm2: ['knife', 'gun', 'set', 'bundle', 'other'],
#|  };
#|  const STATUSES = ['new', 'checking', 'paid', 'done', 'rejected', 'cancelled'];
#|  const TABS = [
#|    ['stats', '📊 Статистика'],
#|    ['products', '📦 Товари'],
#|    ['orders', '🧾 Замовлення'],
#|    ['upgrader', '🎰 Апгрейдер'],
#|    ['users', '👥 Люди'],
#|    ['settings', '🎨 Вигляд і гра'],
#|    ['shop', '⚙️ Магазин'],
#|    ['texts', '📝 Тексти'],
#|    ['logs', '📜 Логи'],
#|  ];
#|
#|  const S = { tab: 'stats', data: null, sel: new Set(), pFilter: { game: '', q: '' }, oStatus: '', oQ: '', uQ: '', tQ: '', tGrp: '' };
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&', '<': '<', '>': '>', '"': '"', "'": ''' }[c]));
#|  const num = v => (Math.round(Number(v || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const cur = () => (S.data && S.data.cur) || '₴';
#|  const money = v => ⁠${num(v)} ${cur()}⁠;
#|
#|  function toast(m) {
#|    const t = $('#toast'); t.textContent = m; t.classList.add('show');
#|    clearTimeout(toast.tm); toast.tm = setTimeout(() => t.classList.remove('show'), 2400);
#|  }
#|
#|  async function api(path, body) {
#|    const opts = { headers: { 'X-Init-Data': tg ? tg.initData : '' } };
#|    if (body !== undefined) { opts.method = 'POST'; opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
#|    const r = await fetch('/api/admin' + path, opts);
#|    const d = await r.json().catch(() => ({}));
#|    if (!r.ok && !d.error) d.error = 'http' + r.status;
#|    return d;
#|  }
#|
#|  function applyTheme(s) {
#|    if (!s) return;
#|    const r = document.documentElement.style;
#|    if (s.accent) r.setProperty('--accent', s.accent);
#|    if (s.accent2) r.setProperty('--accent2', s.accent2);
#|    if (s.ink) r.setProperty('--ink', s.ink);
#|    if (s.bg_from) r.setProperty('--bg-from', s.bg_from);
#|    if (s.bg_to) r.setProperty('--bg-to', s.bg_to);
#|    if (s.card_radius) r.setProperty('--radius', s.card_radius + 'px');
#|    document.body.classList.toggle('anim', s.anim_bg === '1');
#|    window.Effects && window.Effects.apply(s);
#|  }
#|
#|  function renderTabs() {
#|    $('#tabs').innerHTML = TABS.map(([k, l]) => ⁠<button class="pill ${S.tab === k ? 'on' : ''}" data-t="${k}">${l}</button>⁠).join('');
#|    $$('#tabs button').forEach(b => b.onclick = () => { S.tab = b.dataset.t; S.sel.clear(); renderTabs(); render(); });
#|  }
#|
#|  async function render() {
#|    const m = ￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|  }
￼
￼
#|  async function renderStats(m) {
￼
￼
￼
￼
￼
￼
#|    const bars = s.days.map((d, i) => {
￼
￼
￼
#|    }).join('');
#|    const bySt = STATUSES.map(k => `<div class="kv"><span>${k}</span><b>${(s.by_status && s.by_status[k]) || 0}</b></div>`).join('');
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|  }
￼
￼
#|  async function renderProducts(m) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${[['', 'Усі'], ['adopt', '🐾 Adopt Me'], ['mm2', '🔪 MM2']].map(([g, l]) => `<button class="pill ${S.pFilter.game === g ? 'on' : ''}" data-g="${g}">{l}</button>⁠).join('')} #|      </div> #|      <input class="input" id="pSearch" placeholder="Пошук по назві…" value="${esc(S.pFilter.q)}" style="margin-bottom:10px"> #|      <div class="bulk ${S.sel.size ? '' : 'hidden'}" id="bulkBar"> #|        <span style="color:var(--accent);font-weight:800;padding:6px">Обрано: <b id="selN">${S.sel.size}</b></span> #|        <button data-b="activate">Увімк</button><button data-b="deactivate">Вимк</button> #|        <button data-b="hot">🔥 Хіт</button><button data-b="stock">Склад</button> #|        <button data-b="price_pct">% Ціни</button><button data-b="delete" style="background:#ff6b5b">Видалити</button> #|      </div> #|      <div id="pList"></div>⁠;
#|    $('#pNew').onclick = () => openProductForm({ game: S.pFilter.game || 'adopt', category: (S.pFilter.game || 'adopt') === 'adopt' ? 'pet' : 'knife', rarity: 'legendary', variant: 'normal', stock: 5, active: 1 });
#|    ('#pExp').onclick = async e => {
￼
￼
￼
￼
#|    };
￼
￼
#|        try { const res = await api('/import/products', { items: JSON.parse(('#impJson').value) }); toast(⁠Додано: ${res.count}⁠); closeSheet(); renderProducts(m); }
#|        catch (err) { toast('Помилка JSON'); }
#|      });
#|    $$('[data-g]', m).forEach(b => b.onclick = () => { S.pFilter.game = b.dataset.g; renderProducts(m); });
#|    let tm; $('#pSearch').oninput = e => { S.pFilter.q = e.target.value.trim(); clearTimeout(tm); tm = setTimeout(() => renderProducts(m), 250); };
#|
#|    $('#pList').innerHTML = items.map(p => ⁠#|      <div class="arow" data-id="${p.id}"> #|        <input type="checkbox" class="chk" ${S.sel.has(p.id) ? 'checked' : ''} style="width:20px;height:20px"> #|        <div class="th">${p.photo ?⁠<img src="${esc(p.photo)}" alt="">⁠ : '🎁'}</div> #|        <div class="mid"> #|          <b>${esc(p.name)}</b> #|          <span class="muted">${p.game} · ${p.category} · ${p.rarity} · продано ${p.sold}</span> #|          <div class="inline"> #|            <input class="mini qprice" type="number" step="0.01" value="${p.price}" title="Ціна"> #|            <input class="mini qstock" type="number" value="${p.stock}" title="Склад (-1=∞)"> #|            <button class="ibtn qhot ${p.hot ? 'on' : ''}" title="Хіт">🔥</button> #|            <button class="ibtn qact ${p.active ? 'on' : ''}" title="Активний">${p.active ? '✓' : '✕'}</button> #|            <button class="ibtn qedit" title="Редагувати">✏️</button> #|            <button class="ibtn qdup" title="Дублювати">📄</button> #|            <button class="ibtn red qdel" title="Видалити">🗑</button> #|          </div> #|        </div> #|      </div>⁠).join('') || '<div class="empty">Порожньо</div>';
#|
#|    const syncSel = () => { $('#selN').textContent = S.sel.size; $('#bulkBar').classList.toggle('hidden', !S.sel.size); };
#|    $$('.chk', m).forEach(c => c.onchange = () => { const id = +c.closest('.arow').dataset.id; c.checked ? S.sel.add(id) : S.sel.delete(id); syncSel(); });
#|    $$('#bulkBar button[data-b]').forEach(b => b.onclick = async () => {
#|      const act = b.dataset.b; let val;
#|      if (act === 'stock' || act === 'price_pct') { val = prompt(act === 'stock' ? 'Новий залишок (-1=∞):' : 'Змінити ціну на % (напр. 10 або -15):'); if (val === null) return; }
#|      if (act === 'delete' && !confirm(⁠Видалити обрані (${S.sel.size})?⁠)) return;
#|      await api('/products/bulk', { ids: [...S.sel], action: act, value: val });
#|      S.sel.clear(); toast('Готово'); renderProducts(m);
#|    });
#|    const quick = async (row, field, value) => { await api('/product/quick', { id: +row.dataset.id, field, value }); toast('Збережено'); };
#|    $$('.arow', m).forEach(row => {
#|      const id = +row.dataset.id;
#|      row.querySelector('.qprice').onchange = e => quick(row, 'price', e.target.value);
#|      row.querySelector('.qstock').onchange = e => quick(row, 'stock', e.target.value);
#|      row.querySelector('.qhot').onclick = e => { const on = !e.target.classList.contains('on'); e.target.classList.toggle('on', on); quick(row, 'hot', on ? 1 : 0); };
#|      row.querySelector('.qact').onclick = e => { const on = !e.target.classList.contains('on'); e.target.classList.toggle('on', on); quick(row, 'active', on ? 1 : 0); };
#|      row.querySelector('.qedit').onclick = async () => { const p = items.find(x => x.id === id); if (p) openProductForm(p); };
#|      row.querySelector('.qdup').onclick = async () => { await api('/product/dup', { id }); toast('Скопійовано'); renderProducts(m); };
#|      row.querySelector('.qdel').onclick = async () => { if (!confirm('Видалити предмет?')) return; await api('/product/delete', { id }); toast('Видалено'); renderProducts(m); };
#|    });
#|  }
#|
#|  function openProductForm(p) {
#|    const fillCats = g => {
#|      $('#pfCat').innerHTML = (CATEGORIES[g] || []).map(c => ⁠<option value="${c}" ${p.category === c ? 'selected' : ''}>${c}</option>⁠).join('');
#|      ￼
#|    };
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        <div class="field"><label>Версія</label><select class="select" id="pfVar">${['normal', 'neon', 'mega'].map(v => `<option value="{v}" ￼{v}</option>⁠).join('')}</select></div> #|        <div class="field"><label>Залишок (-1=∞)</label><input class="input" type="number" id="pfStock" value="${p.stock ?? 1}"></div> #|      </div> #|      <div class="field"><label>Фото (URL або завантажити)</label> #|        <div class="upl"><img id="pfPrev" src="${esc(p.photo || '')}" style="${p.photo ? '' : 'display:none'}"><input class="input" id="pfPhoto" value="${esc(p.photo || '')}" placeholder="/uploads/... або https://..."><label class="btn btn-ghost btn-sm">📁<input type="file" id="pfFile" accept="image/*" hidden></label></div> #|      </div> #|      <div class="field"><label>Опис (UA)</label><textarea class="textarea" id="pfDescUk">${esc(p.desc_uk || '')}</textarea></div> #|      <div class="field"><label>Опис (RU)</label><textarea class="textarea" id="pfDescRu">${esc(p.desc_ru || '')}</textarea></div> #|      <div class="three"> #|        <label class="check"><input type="checkbox" id="pfFly" ${p.fly ? 'checked' : ''}>Fly</label> #|        <label class="check"><input type="checkbox" id="pfRide" ${p.ride ? 'checked' : ''}>Ride</label> #|        <label class="check"><input type="checkbox" id="pfHot" ${p.hot ? 'checked' : ''}>🔥 Хіт</label> #|      </div> #|      <label class="check" style="margin:10px 0"><input type="checkbox" id="pfAct" ${p.active !== 0 ? 'checked' : ''}>Активний у каталозі</label> #|      <button class="btn btn-buy btn-block" id="pfSave">Зберегти</button> #|    ⁠);
#|    fillCats(p.game || 'adopt');
#|    $('#pfGame').onchange = e => fillCats(e.target.value);
#|    $('#pfPhoto').oninput = e => { $('#pfPrev').src = e.target.value; $('#pfPrev').style.display = e.target.value ? '' : 'none'; };
#|    $('#pfFile').onchange = async e => {
#|      const f = e.target.files[0]; if (!f) return;
#|      const fd = new FormData(); fd.append('file', f);
#|      const r = await fetch('/api/admin/upload', { method: 'POST', headers: { 'X-Init-Data': tg ? tg.initData : '' }, body: fd });
#|      const d = await r.json();
#|      if (d.ok) { $('#pfPhoto').value = d.url; $('#pfPrev').src = d.url; $('#pfPrev').style.display = ''; toast('Завантажено'); } else toast(d.error || 'Помилка');
#|    };
#|    $('#pfSave').onclick = async () => {
#|      const data = {
#|        id: p.id, game: $('#pfGame').value, category: $('#pfCat').value, name: $('#pfName').value.trim(),
#|        price: $('#pfPrice').value, old_price: $('#pfOld').value, rarity: $('#pfRar').value, variant: $('#pfVar').value,
#|        stock: $('#pfStock').value, photo: $('#pfPhoto').value.trim(), desc_uk: $('#pfDescUk').value, desc_ru: $('#pfDescRu').value,
#|        fly: ￼
#|      };
￼
￼
￼
#|    };
#|  }
￼
￼
#|  async function renderOrders(m) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    $('#oCsv').onclick = async () => {
￼
￼
#|    };
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    $$('[data-oid]', m).forEach(b => b.onclick = async () => {
￼
￼
￼
￼
#|    });
#|  }
￼
￼
#|  async function renderUpgraderAdmin(m) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|        ${wds.length ? wds.map(w => `
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|          </div>`).join('') : `<p class="muted">Немає запитів на виведення</p>`}
￼
￼
￼
￼
#|        ${games.length ? games.map(g => `
￼
￼
￼{g.id} ${esc(g.first_name || g.username || g.user_id)}</b> → ${esc(g.target_name)}

#|              <span class="muted">Chance ￼
￼
￼{g.won ? 'WIN' : 'LOSE'}</span>
#|          </div>⁠).join('') : ⁠<p class="muted">Ігор поки немає</p>⁠} #|      </div>⁠;
#|
#|    $('#uaSave').onclick = async () => {
#|      await api('/settings', {
#|        values: {
#|          upgrader_enabled: $('#uaEn').checked ? '1' : '0',
#|          upgrader_require_18: $('#ua18').checked ? '1' : '0',
#|          upgrader_house_edge: $('#uaEdge').value,
#|          upgrader_max_chance: $('#uaMaxC').value,
#|          upgrader_min_mult: $('#uaMinM').value,
#|          upgrader_max_mult: $('#uaMaxM').value,
#|          upgrader_daily_limit: $('#uaLim').value,
#|        }
#|      });
#|      toast('Збережено');
#|      renderUpgraderAdmin(m);
#|    };
#|
#|    $$('[data-wdi]', m).forEach(b => b.onclick = async () => {
#|      await api('/withdrawal/resolve', { item_id: +b.dataset.wdi, action: b.dataset.wdact });
#|      toast('Оновлено');
#|      renderUpgraderAdmin(m);
#|    });
#|  }
#|
#|  // ───────────── користувачі ─────────────
#|  async function renderUsers(m) {
#|    const list = await api('/users?q=' + encodeURIComponent(S.uQ));
#|    m.innerHTML = ⁠ #|      <input class="input" id="uSearch" placeholder="Пошук по імені, @username або ID…" value="${esc(S.uQ)}" style="margin-bottom:10px"> #|      <div id="uList"></div>⁠;
#|    let tm; ￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    $$('.umsg', m).forEach(b => b.onclick = async () => {
￼
￼
￼
#|    });
#|    $$('.ugrant', m).forEach(b => b.onclick = async () => {
￼
#|      if (!pid || !/^\d+$/.test(pid.trim())) return;
￼
￼
#|    });
#|    $$('.uupgban', m).forEach(b => b.onclick = async () => {
￼
￼
#|    });
#|    $$('.uban', m).forEach(b => b.onclick = async () => {
￼
￼
#|    });
#|  }
￼
￼
#|  async function renderSettings(m, mode) {
￼
￼
￼
#|    if (mode === 'theme') {
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|          <div class="field"><label>Ефект</label><select class="select" data-k="effect">${[['none', 'Вимкнено'], ['snow', '❄️ Сніг'], ['stars', '⭐ Зірки'], ['confetti', '🎉 Конфетті'], ['bubbles', '🫧 Бульбашки'], ['emoji', '😀 Свій емодзі']].map(([v, l]) => `<option value="{v}" ￼{l}</option>⁠).join('')}</select></div> #|          <div class="two">${sw('effect_on', 'Увімкнено')}${inp('effect_color', 'Колір', 'color')}</div> #|          <div class="two">${inp('effect_emoji', 'Свій емодзі')}${inp('effect_density', 'Кількість (5..140)', 'number')}</div> #|          <div class="three">${inp('effect_speed', 'Швидкість', 'number', 'step="0.1"')}${inp('effect_size', 'Розмір', 'number', 'step="0.1"')}${inp('effect_opacity', 'Прозорість 0..1', 'number', 'step="0.05" min="0" max="1"')}</div> #|        </div> #|        <div class="panel"><h3>Блоки на вітрині</h3> #|          ${sw('show_adopt', 'Вкладка Adopt Me')}${sw('show_mm2', 'Вкладка MM2')}${sw('show_upgrader', 'Вкладка Апгрейдер')} #|          ${sw('show_banners', 'Банери')}${sw('show_hot', 'Гарячі')}${sw('show_reviews', 'Відгуки')}${sw('show_faq', 'FAQ')} #|          ${sw('show_stock_left', 'Показувати залишок')}${sw('show_sold', 'Показувати продано')} #|        </div> #|        <button class="btn btn-buy btn-block" id="sSave">Зберегти вигляд</button>⁠;
#|      $('#lInp').oninput = e => { $('#lPrev').src = e.target.value; $('#lPrev').style.display = e.target.value ? '' : 'none'; };
#|      $('#lFile').onchange = async e => {
#|        const f = e.target.files[0]; if (!f) return;
#|        const fd = new FormData(); fd.append('file', f);
#|        const r = await fetch('/api/admin/upload', { method: 'POST', headers: { 'X-Init-Data': tg ? tg.initData : '' }, body: fd });
#|        const d = await r.json();
#|        if (d.ok) { $('#lInp').value = d.url; $('#lPrev').src = d.url; $('#lPrev').style.display = ''; }
#|      };
#|    } else {
#|      m.innerHTML = ⁠ #|        <div class="panel"><h3>Стан магазину</h3> #|          ${sw('shop_open', 'Магазин відкритий')}${sw('announcement_on', 'Оголошення зверху')} #|          <div class="two" style="margin-top:8px">${inp('currency', 'Валюта')}${inp('support_username', 'Підтримка (@username)')}</div> #|          <div class="three">${inp('min_order', 'Мін. замовлення', 'number')}${inp('max_cart_items', 'Макс. шт в кошику', 'number')}${inp('payment_timeout_min', 'Таймаут оплати (хв)', 'number')}</div> #|        </div> #|        <div class="panel"><h3>Способи оплати</h3><div id="payBox"></div><button class="btn btn-ghost btn-sm" id="payAdd">+ Додати</button></div> #|        <div class="panel"><h3>Промокоди</h3><div id="promoBox"></div><button class="btn btn-ghost btn-sm" id="promoAdd">+ Додати</button></div> #|        <div class="panel"><h3>Банери</h3><div id="banBox"></div><button class="btn btn-ghost btn-sm" id="banAdd">+ Додати</button></div> #|        <div class="panel"><h3>📣 Розсилка</h3> #|          <textarea class="textarea" id="bcUk" placeholder="Текст українською (HTML)"></textarea><br><br> #|          <textarea class="textarea" id="bcRu" placeholder="Текст російською (необовʼязково)"></textarea><br><br> #|          <button class="btn btn-dark btn-block" id="bcSend">Надіслати всім</button> #|        </div> #|        <button class="btn btn-buy btn-block" id="sSave">Зберегти налаштування</button>⁠;
#|      loadExtras();
#|      $('#bcSend').onclick = async () => {
#|        const text_uk = $('#bcUk').value.trim(); if (!text_uk) return toast('Введи текст');
#|        if (!confirm('Запустити розсилку?')) return;
#|        const r = await api('/broadcast', { text_uk, text_ru: $('#bcRu').value.trim() });
#|        toast(⁠Запущено для ${r.total} користувачів⁠);
#|      };
#|    }
#|    $('#sSave').onclick = async () => {
#|      const values = {};
#|      $$('[data-k]', m).forEach(el => { values[el.dataset.k] = el.type === 'checkbox' ? (el.checked ? '1' : '0') : el.value; });
#|      await api('/settings', { values });
#|      applyTheme(values); toast('Збережено ✅');
#|    };
#|  }
#|
#|  async function loadExtras() {
#|    const [pays, promos, bans] = await Promise.all([api('/payments'), api('/promos'), api('/banners')]);
#|    $('#payBox').innerHTML = (pays || []).map(p => ⁠<div class="arow"><div class="mid"><b>${esc(p.title)}</b><span class="muted">${esc(p.details)}</span></div><button class="ibtn red pdel" data-id="${p.id}">🗑</button></div>⁠).join('') || '<p class="muted">—</p>';
#|    $$('.pdel').forEach(b => b.onclick = async () => { await api('/payment/delete', { id: +b.dataset.id }); loadExtras(); });
#|    ￼
#|      && (('#ps').onclick = async () => { await api('/payment', { title: $('#pt').value, details: $('#pd').value, note: $('#pn').value }); closeSheet(); loadExtras(); });
#|
#|    $('#promoBox').innerHTML = (promos || []).map(p => ⁠<div class="arow"><div class="mid"><b>${esc(p.code)}</b><span class="muted">${p.percent ? p.percent + '%' : ''} ${p.fixed ? money(p.fixed) : ''} · залишок ${p.uses_left < 0 ? '∞' : p.uses_left}</span></div><button class="ibtn red prdel" data-c="${esc(p.code)}">🗑</button></div>⁠).join('') || '<p class="muted">—</p>';
#|    $$('.prdel').forEach(b => b.onclick = async () => { await api('/promo/delete', { code: b.dataset.c }); loadExtras(); });
#|    \bm{('#promoAdd').onclick = () => openSheet(`<h3>Промокод</h3><div class="field"><label>Код</label><input class="input" id="prc" placeholder="START10"></div><div class="two"><div class="field"><label>Знижка %</label><input class="input" type="number" id="prp" value="10"></div><div class="field"><label>Фіксована</label><input class="input" type="number" id="prf" value="0"></div></div><div class="two"><div class="field"><label>Кількість (-1=∞)</label><input class="input" type="number" id="pru" value="-1"></div><div class="field"><label>Мін. сума</label><input class="input" type="number" id="prm" value="0"></div></div><button class="btn btn-block" id="prs">Зберегти</button>`)}
#|      && (('#prs').onclick = async () => { await api('/promo', { code: $('#prc').value, percent: $('#prp').value, fixed: $('#prf').value, uses_left: $('#pru').value, min_total: $('#prm').value }); closeSheet(); loadExtras(); });
#|
#|    $('#banBox').innerHTML = (bans || []).map(b => ⁠<div class="arow"><div class="mid"><b>${esc(b.emoji)} ${esc(b.title_uk)}</b><span class="muted">${esc(b.text_uk)}</span></div><button class="ibtn red bdel" data-id="${b.id}">🗑</button></div>⁠).join('') || '<p class="muted">—</p>';
#|    $$('.bdel').forEach(b => b.onclick = async () => { await api('/banner/delete', { id: +b.dataset.id }); loadExtras(); });
#|    \bm{('#banAdd').onclick = () => openSheet(`<h3>Банер</h3><div class="two"><div class="field"><label>Емодзі</label><input class="input" id="be" value="🎁"></div><div class="field"><label>Гра (adopt/mm2)</label><input class="input" id="bg" placeholder="adopt"></div></div><div class="field"><label>Заголовок UA</label><input class="input" id="btu"></div><div class="field"><label>Текст UA</label><input class="input" id="bxu"></div><button class="btn btn-block" id="bs">Зберегти</button>`)}
#|      && (('#bs').onclick = async () => { await api('/banner', { emoji: $('#be').value, link_game: $('#bg').value, title_uk: $('#btu').value, title_ru: $('#btu').value, text_uk: ('#bxu').value, text_ru: $('#bxu').value }); closeSheet(); loadExtras(); });
#|  }
￼
￼
#|  async function renderTexts(m) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    const filt = (rows || []).filter(r => (!S.tGrp || r.grp === S.tGrp) && (!q || r.key.toLowerCase().includes(q) || (r.uk || '').toLowerCase().includes(q) || (r.ru || '').toLowerCase().includes(q)));
￼
￼
￼
￼
￼
￼
￼
#|    $$('.textrow', m).forEach(row => {
￼
￼
￼
#|    });
#|  }
￼
#|  async function renderLogs(m) {
￼
#|    m.innerHTML = `<div class="panel"><h3>Останні дії</h3>${(rows || []).map(l => `<div class="log"><b>${new Date(l.ts * 1000).toLocaleString('uk-UA')}</b> · <code>${l.actor}</code> · <b>{esc(l.action)}</b> · ${esc(l.details)}</div>⁠).join('') || '—'}</div>⁠;
#|  }
#|
#|  function openSheet(html) { $('#sheetBody').innerHTML = '<div class="grab"></div>' + html; $('#sheet').classList.remove('hidden'); }
#|  function closeSheet() { $('#sheet').classList.add('hidden'); }
#|  $('#sheet .sheet-bg').onclick = closeSheet;
#|
#|  renderTabs();
#|  render();
#|})();
#|@@END
