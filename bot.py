-- coding: utf-8 --
"""
Adopt Me & MM2 Shop + Upgrade + Inventory — Telegram-бот + Mini App + адмінка (весь проєкт в одному файлі).
Це самодостатній bot.py: при першому запуску він сам розпаковує всі файли проєкту
в папку shopbot/ (поруч із ним) і запускає бота. Наступні запуски просто стартують бота.
Свої правки в shopbot/ та базу data/ він НЕ перезаписує (для оновлення видаліть стару папку shopbot/, зберігши shopbot/data та shopbot/.env).
Потрібні змінні середовища (або файл shopbot/.env):
BOT_TOKEN, ADMIN_ID, WEBAPP_URL (HTTPS), PORT (необов'язково)
Залежності: pip install -r shopbot/requirements.txt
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
#|ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or 0)
#|WEBAPP_URL = os.getenv("WEBAPP_URL", "").rstrip("/")
#|HOST = os.getenv("HOST", "0.0.0.0")
#|PORT = int(os.getenv("PORT", "8080"))
#|DEV = os.getenv("DEV", "0") == "1"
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
#|"""Робота з SQLite (aiosqlite): схема, міграції, початкове наповнення, усі запити."""
#|import json
#|import time
#|import aiosqlite
#|
#|import config
#|import seed
#|
#|_db: aiosqlite.Connection | None = None
#|_settings: dict | None = None
#|_texts: dict | None = None
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
#|CREATE TABLE IF NOT EXISTS texts (key TEXT PRIMARY KEY, grp TEXT, uk TEXT, ru TEXT);
#|CREATE TABLE IF NOT EXISTS users (
#|    id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, lang TEXT DEFAULT 'uk',
#|    joined INTEGER, last_seen INTEGER, banned INTEGER DEFAULT 0,
#|    orders_count INTEGER DEFAULT 0, spent REAL DEFAULT 0, ref_by INTEGER, roblox_nick TEXT DEFAULT '',
#|    registered INTEGER DEFAULT 0, reg_date INTEGER DEFAULT 0, reg_note TEXT DEFAULT ''
#|);
#|CREATE TABLE IF NOT EXISTS products (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, game TEXT, category TEXT, name TEXT,
#|    desc_uk TEXT DEFAULT '', desc_ru TEXT DEFAULT '', price REAL DEFAULT 0, old_price REAL DEFAULT 0,
#|    photo TEXT DEFAULT '', rarity TEXT DEFAULT 'common', variant TEXT DEFAULT 'normal',
#|    fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0, stock INTEGER DEFAULT 0,
#|    active INTEGER DEFAULT 1, hot INTEGER DEFAULT 0, sort INTEGER DEFAULT 0,
#|    views INTEGER DEFAULT 0, sold INTEGER DEFAULT 0, created INTEGER,
#|    gem_value REAL DEFAULT 100, upgradable INTEGER DEFAULT 1, real_chance REAL DEFAULT -1
#|);
#|CREATE TABLE IF NOT EXISTS inventory (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER,
#|    name TEXT, game TEXT, photo TEXT DEFAULT '', rarity TEXT DEFAULT 'common',
#|    variant TEXT DEFAULT 'normal', fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0,
#|    gem_value REAL DEFAULT 100, status TEXT DEFAULT 'owned', created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS deposit_requests (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, roblox_nick TEXT,
#|    items_desc TEXT, status TEXT DEFAULT 'pending', admin_note TEXT DEFAULT '', created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS upgrade_logs (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
#|    from_name TEXT, to_name TEXT, fake_chance REAL, real_chance REAL,
#|    won INTEGER DEFAULT 0, created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS cart (user_id INTEGER, product_id INTEGER, qty INTEGER, PRIMARY KEY (user_id, product_id));
#|CREATE TABLE IF NOT EXISTS favs (user_id INTEGER, product_id INTEGER, PRIMARY KEY (user_id, product_id));
#|CREATE TABLE IF NOT EXISTS orders (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, items TEXT, subtotal REAL, discount REAL,
#|    total REAL, promo TEXT DEFAULT '', status TEXT DEFAULT 'new', payment_id INTEGER, payment_title TEXT DEFAULT '',
#|    roblox_nick TEXT DEFAULT '', comment TEXT DEFAULT '', receipt TEXT DEFAULT '', source TEXT DEFAULT 'bot',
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
#|CREATE INDEX IF NOT EXISTS idx_products_game ON products(game, active);
#|CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
#|CREATE INDEX IF NOT EXISTS idx_inv_user ON inventory(user_id, status);
#|"""
#|
#|
#|def now() -> int:
#|    return int(time.time())
#|
#|
#|async def _migrate():
#|    """Безпечно додає нові колонки, якщо база вже існувала раніше."""
#|    cols_users = {r["name"] for r in await fetchall("PRAGMA table_info(users)")}
#|    for col, sql in [
#|        ("registered", "ALTER TABLE users ADD COLUMN registered INTEGER DEFAULT 0"),
#|        ("reg_date", "ALTER TABLE users ADD COLUMN reg_date INTEGER DEFAULT 0"),
#|        ("reg_note", "ALTER TABLE users ADD COLUMN reg_note TEXT DEFAULT ''"),
#|    ]:
#|        if col not in cols_users:
#|            await _db.execute(sql)
#|    cols_prod = {r["name"] for r in await fetchall("PRAGMA table_info(products)")}
#|    for col, sql in [
#|        ("gem_value", "ALTER TABLE products ADD COLUMN gem_value REAL DEFAULT 100"),
#|        ("upgradable", "ALTER TABLE products ADD COLUMN upgradable INTEGER DEFAULT 1"),
#|        ("real_chance", "ALTER TABLE products ADD COLUMN real_chance REAL DEFAULT -1"),
#|    ]:
#|        if col not in cols_prod:
#|            await _db.execute(sql)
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
#|    await _db.commit()
#|    await _migrate()
#|    await _seed()
#|
#|
#|async def close():
#|    if _db:
#|        await _db.close()
#|
#|
#|async def fetchall(sql, params=()):
#|    async with _db.execute(sql, params) as cur:
#|        return [dict(r) for r in await cur.fetchall()]
#|
#|
#|async def fetchone(sql, params=()):
#|    async with _db.execute(sql, params) as cur:
#|        r = await cur.fetchone()
#|        return dict(r) if r else None
#|
#|
#|async def execute(sql, params=()):
#|    cur = await _db.execute(sql, params)
#|    await _db.commit()
#|    return cur.lastrowid
#|
#|
#|async def _seed():
#|    for k, v in seed.DEFAULT_SETTINGS.items():
#|        await _db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    for k, (grp, uk, ru) in seed.TEXTS.items():
#|        await db.execute("INSERT OR IGNORE INTO texts(key,grp,uk,ru) VALUES(?,?,?,?)", (k, grp, uk, ru))
#|    await db.commit()
#|    if not await fetchone("SELECT id FROM products LIMIT 1"):
#|        for i, p in enumerate(seed.DEMO_PRODUCTS):
#|            await db.execute(
#|                "INSERT INTO products(game,category,name,desc_uk,desc_ru,price,old_price,rarity,variant,fly,ride,stock,hot,gem_value,upgradable,real_chance,sort,created)"
#|                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (p, i, now()))
#|        for i, b in enumerate(seed.DEMO_BANNERS):
#|            await _db.execute("INSERT INTO banners(emoji,title_uk,title_ru,text_uk,text_ru,link_game,sort) VALUES(?,?,?,?,?,?,?)", (b, i))
#|        for i, p in enumerate(seed.DEMO_PAYMENTS):
#|            await _db.execute("INSERT INTO payments(title,details,note,sort) VALUES(?,?,?,?)", (p, i))
#|        await _db.commit()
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
#|            await _db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, str(v)))
#|    await _db.commit()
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
#|# ───────────── користувачі та реєстрація ─────────────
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
#|async def register_user(uid, nick, note=""):
#|    await execute("UPDATE users SET registered=1, reg_date=?, roblox_nick=?, reg_note=? WHERE id=?",
#|                  (now(), nick[:40], note[:200], uid))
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
#|async def list_users(q="", reg_only=False, limit=150, offset=0):
#|    where, args = [], []
#|    if reg_only:
#|        where.append("registered=1")
#|    if q:
#|        like = f"%{q}%"
#|        where.append("(username LIKE ? OR first_name LIKE ? OR roblox_nick LIKE ? OR CAST(id AS TEXT)=?)")
#|        args += [like, like, like, q]
#|    w = (" WHERE " + " AND ".join(where)) if where else ""
#|    return await fetchall(f"SELECT * FROM users{w} ORDER BY last_seen DESC LIMIT ? OFFSET ?", (args, limit, offset))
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
#|                        only_active=True, in_stock=False, hot=False, upgradable_only=False, ids=None, limit=60, offset=0):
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
#|    if upgradable_only:
#|        where.append("upgradable=1")
#|    if ids is not None:
#|        if not ids:
#|            return [], 0
#|        where.append(f"id IN ({','.join('?' * len(ids))})"); args += list(ids)
#|    order = {
#|        "new": "id DESC", "price_asc": "price ASC", "price_desc": "price DESC",
#|        "gems_asc": "gem_value ASC", "gems_desc": "gem_value DESC",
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
#|              "fly", "ride", "stock", "active", "hot", "sort", "gem_value", "upgradable", "real_chance"]
#|    vals = {f: data.get(f) for f in fields if f in data}
#|    for f in ("price", "old_price", "gem_value"):
#|        if f in vals:
#|            vals[f] = float(vals[f] or 0)
#|    if "real_chance" in vals:
#|        rc = vals["real_chance"]
#|        vals["real_chance"] = -1.0 if (rc is None or str(rc).strip() == "") else float(rc)
#|    for f in ("fly", "ride", "stock", "active", "hot", "sort", "upgradable"):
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
#|    await execute("UPDATE products SET stock=MAX(0, stock+?) WHERE id=? AND stock>=0", (delta, pid))
#|
#|
#|# ───────────── інвентар та депозити ─────────────
#|async def user_inventory(uid, status="owned"):
#|    if status:
#|        return await fetchall("SELECT * FROM inventory WHERE user_id=? AND status=? ORDER BY gem_value DESC, id DESC", (uid, status))
#|    return await fetchall("SELECT * FROM inventory WHERE user_id=? ORDER BY id DESC", (uid,))
#|
#|
#|async def get_inv_item(iid):
#|    return await fetchone("SELECT * FROM inventory WHERE id=?", (iid,))
#|
#|
#|async def add_inv_from_product(uid, p: dict) -> int:
#|    return await execute(
#|        "INSERT INTO inventory(user_id,product_id,name,game,photo,rarity,variant,fly,ride,gem_value,status,created) VALUES(?,?,?,?,?,?,?,?,?,?,'owned',?)",
#|        (uid, p.get("id", 0), p["name"], p.get("game", "adopt"), p.get("photo", ""), p.get("rarity", "common"),
#|         p.get("variant", "normal"), int(p.get("fly", 0)), int(p.get("ride", 0)), float(p.get("gem_value", 100)), now()))
#|
#|
#|async def add_inv_custom(uid, d: dict) -> int:
#|    return await execute(
#|        "INSERT INTO inventory(user_id,product_id,name,game,photo,rarity,variant,fly,ride,gem_value,status,created) VALUES(?,0,?,?,?,?,?,?,?,?,'owned',?)",
#|        (uid, d["name"], d.get("game", "adopt"), d.get("photo", ""), d.get("rarity", "common"),
#|         d.get("variant", "normal"), int(d.get("fly", 0)), int(d.get("ride", 0)), float(d.get("gem_value", 100)), now()))
#|
#|
#|async def set_inv_status(iid, status):
#|    await execute("UPDATE inventory SET status=? WHERE id=?", (status, iid))
#|
#|
#|async def delete_inv_item(iid):
#|    await execute("DELETE FROM inventory WHERE id=?", (iid,))
#|
#|
#|async def create_deposit_req(uid, nick, items_desc) -> int:
#|    return await execute(
#|        "INSERT INTO deposit_requests(user_id,roblox_nick,items_desc,status,created) VALUES(?,?,?,'pending',?)",
#|        (uid, nick[:40], items_desc[:500], now()))
#|
#|
#|async def list_deposits(status=None, limit=100):
#|    if status:
#|        return await fetchall(
#|            "SELECT d., u.username, u.first_name FROM deposit_requests d LEFT JOIN users u ON u.id=d.user_id WHERE d.status=? ORDER BY d.id DESC LIMIT ?",
#|            (status, limit))
#|    return await fetchall(
#|        "SELECT d., u.username, u.first_name FROM deposit_requests d LEFT JOIN users u ON u.id=d.user_id ORDER BY d.id DESC LIMIT ?",
#|        (limit,))
#|
#|
#|async def get_deposit(did):
#|    return await fetchone("SELECT * FROM deposit_requests WHERE id=?", (did,))
#|
#|
#|async def update_deposit(did, status, note=""):
#|    await execute("UPDATE deposit_requests SET status=?, admin_note=? WHERE id=?", (status, note[:200], did))
#|
#|
#|async def log_upgrade(uid, from_name, to_name, fake_c, real_c, won):
#|    await execute(
#|        "INSERT INTO upgrade_logs(user_id,from_name,to_name,fake_chance,real_chance,won,created) VALUES(?,?,?,?,?,?,?)",
#|        (uid, from_name, to_name, fake_c, real_c, 1 if won else 0, now()))
#|
#|
#|async def recent_upgrades(limit=50):
#|    return await fetchall(
#|        "SELECT g., u.first_name, u.username FROM upgrade_logs g LEFT JOIN users u ON u.id=g.user_id ORDER BY g.id DESC LIMIT ?",
#|        (limit,))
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
#|# ───────────── замовлення ─────────────
#|async def create_order_row(uid, items, subtotal, discount, total, promo, payment, nick, comment, source) -> int:
#|    ts = now()
#|    return await execute(
#|        "INSERT INTO orders(user_id,items,subtotal,discount,total,promo,status,payment_id,payment_title,roblox_nick,comment,source,created,updated)"
#|        " VALUES(?,?,?,?,?,?,'new',?,?,?,?,?,?,?)",
#|        (uid, json.dumps(items, ensure_ascii=False), subtotal, discount, total, promo or "",
#|         payment["id"], payment["title"], nick, comment or "", source, ts, ts))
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
#|        "users_reg": (await fetchone("SELECT COUNT() c FROM users WHERE registered=1"))["c"],
#|        "users_today": (await fetchone("SELECT COUNT() c FROM users WHERE joined>?", (day,)))["c"],
#|        "products": (await fetchone("SELECT COUNT() c FROM products"))["c"],
#|        "out_of_stock": (await fetchone("SELECT COUNT() c FROM products WHERE stock=0"))["c"],
#|        "orders": (await fetchone("SELECT COUNT() c FROM orders"))["c"],
#|        "deposits_pending": (await fetchone("SELECT COUNT() c FROM deposit_requests WHERE status='pending'"))["c"],
#|        "upgrades": (await fetchone("SELECT COUNT() c FROM upgrade_logs"))["c"],
#|        "revenue": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok}"))["s"],
#|        "revenue_week": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (week,)))["s"],
#|        "revenue_today": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (day,)))["s"],
#|        "by_status": {r["status"]: r["c"] for r in await fetchall("SELECT status, COUNT() c FROM orders GROUP BY status")},
#|        "top": await fetchall("SELECT id,name,game,sold,views FROM products ORDER BY sold DESC, views DESC LIMIT 5"),
#|    }
#|    days = []
#|    for i in range(6, -1, -1):
#|        a = now() - (i + 1) * 86400
#|        b = now() - i * 86400
#|        r = await fetchone(f"SELECT COUNT(*) c, COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>? AND created<=?", (a, b))
#|        days.append({"orders": r["c"], "sum": r["s"]})
#|    s["days"] = days
#|    return s
#|@@END
#|@@FILE shopbot/services.py
#|"""Бізнес-логіка: замовлення, апгрейд (візуальний та реальний шанс), інвентар, сповіщення."""
#|import asyncio
#|import html
#|import logging
#|import random
#|
#|from aiogram import Bot
#|from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
#|
#|import config
#|import db
#|
#|log = logging.getLogger("services")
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
#|# ───────────── логіка апгрейду ─────────────
#|def calc_visual_chance(from_gems: float, to_gems: float) -> float:
#|    """Розраховує «справедливий» візуальний відсоток для колеса (від 1% до 75%)."""
#|    from_gems = max(1.0, float(from_gems or 1))
#|    to_gems = max(1.0, float(to_gems or 1))
#|    raw = (from_gems / to_gems) * 90.0
#|    return round(max(1.0, min(75.0, raw)), 2)
#|
#|
#|async def perform_upgrade(uid: int, inv_id: int, target_prod_id: int) -> tuple[dict | None, str | None]:
#|    s = await db.settings()
#|    if s.get("show_upgrade") != "1":
#|        return None, "feature_disabled"
#|    inv = await db.get_inv_item(inv_id)
#|    if not inv or inv["user_id"] != uid or inv["status"] != "owned":
#|        return None, "inv_not_found"
#|    target = await db.get_product(target_prod_id)
#|    if not target or not target["active"] or not target["upgradable"]:
#|        return None, "target_not_found"
#|    if float(target["gem_value"]) <= float(inv["gem_value"]):
#|        return None, "upgrade_must_be_higher"
#|
#|    visual_chance = calc_visual_chance(inv["gem_value"], target["gem_value"])
#|    # Реальний шанс: якщо у товара задано individual real_chance >= 0 — беремо його, інакше з налаштувань
#|    if float(target.get("real_chance", -1)) >= 0:
#|        real_chance = float(target["real_chance"])
#|    else:
#|        mode = s.get("upgrade_chance_mode", "fixed")
#|        if mode == "mult":
#|            mult = float(s.get("upgrade_real_mult", "0.01") or 0)
#|            real_chance = visual_chance * mult
#|        else:
#|            real_chance = float(s.get("upgrade_real_fixed", "0.0001") or 0)
#|
#|    real_chance = max(0.0, min(100.0, real_chance))
#|    won = (random.random() * 100.0) < real_chance
#|
#|    # Розрахунок кута зупинки стрілки (0..360 градусів):
#|    # Виграшна зона на колесі завжди зверху: від 0 до (visual_chance * 3.6) градусів (з відступом від країв)
#|    win_arc = visual_chance * 3.6
#|    if won:
#|        margin = min(3.0, win_arc * 0.15)
#|        stop_angle = random.uniform(margin, max(margin + 0.5, win_arc - margin))
#|    else:
#|        margin = 4.0
#|        lo = min(355.0, win_arc + margin)
#|        hi = 360.0 - margin
#|        stop_angle = random.uniform(lo, hi) if hi > lo else (win_arc + 180.0) % 360.0
#|
#|    new_item_id = None
#|    if won:
#|        await db.set_inv_status(inv["id"], "upgraded")
#|        new_item_id = await db.add_inv_from_product(uid, target)
#|    else:
#|        await db.set_inv_status(inv["id"], "burned")
#|
#|    await db.log_upgrade(uid, inv["name"], target["name"], visual_chance, real_chance, won)
#|    await db.log(uid, "upgrade", f"{inv['name']} -> {target['name']} | vis:{visual_chance}% real:{real_chance}% | {'WIN' if won else 'LOSE'}")
#|
#|    return {
#|        "won": won,
#|        "visual_chance": visual_chance,
#|        "stop_angle": round(stop_angle, 2),
#|        "new_item_id": new_item_id,
#|        "target": target,
#|    }, None
#|
#|
#|# ───────────── розрахунок кошика ─────────────
#|async def calc_totals(rows: list[dict], promo_code: str = "") -> dict:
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
#|                       comment: str = "", source: str = "bot"):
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
#|              "variant": r["variant"], "fly": r["fly"], "ride": r["ride"]} for r in rows]
#|    oid = await db.create_order_row(user["id"], items, totals["subtotal"], totals["discount"], totals["total"],
#|                                    totals["promo"], pay, nick, comment, source)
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
#|    fields = {"status": new}
#|    if note:
#|        fields["admin_note"] = note
#|    await db.update_order(oid, fields)
#|    await db.log(actor, "order_status", f"#{oid} {old}->{new}")
#|    order = await db.get_order(oid)
#|    user = await db.get_user(order["user_id"]) or {}
#|    lang = user.get("lang", "uk")
#|    msg = None
#|    if new == "paid":
#|        msg = await db.t("bot_order_confirmed", lang, id=oid, nick=esc(order["roblox_nick"]))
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
#|# ───────────── фонові задачі ─────────────
#|async def expire_loop(bot: Bot):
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
#|    import json
#|    await db.set_settings({"last_broadcast": json.dumps(result)})
#|    return result
#|@@END
#|@@FILE shopbot/seed.py
#|"""Початкові дані: налаштування, тексти (uk/ru), демо-товари."""
#|
#|DEFAULT_SETTINGS = {
#|    "shop_name": "RKEFY Shop",
#|    "logo_emoji": "⭐",
#|    "logo": "",
#|    "support_username": "@rkefy",
#|    "trade_bot_nick": "RKEFY_TRADE",
#|    "currency": "₴",
#|    "gem_symbol": "💎",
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
#|    # ефекти
#|    "effect": "snow",
#|    "effect_on": "1",
#|    "effect_density": "55",
#|    "effect_speed": "1",
#|    "effect_size": "1",
#|    "effect_opacity": "0.9",
#|    "effect_color": "#FFFFFF",
#|    "effect_emoji": "",
#|    # модульні функції (можна закривати по одній в адмінці!)
#|    "show_home": "1",
#|    "show_adopt": "1",
#|    "show_mm2": "1",
#|    "show_upgrade": "1",
#|    "show_inventory": "1",
#|    "show_deposit": "1",
#|    "show_cart": "1",
#|    "show_promos": "1",
#|    "show_banners": "1",
#|    "show_hot": "1",
#|    "show_reviews": "1",
#|    "show_faq": "1",
#|    "show_stock_left": "1",
#|    "show_sold": "1",
#|    "require_reg": "1",
#|    # налаштування апгрейду
#|    "upgrade_chance_mode": "fixed",     # fixed (фіксований реальний %) або mult (множник від візуального)
#|    "upgrade_real_fixed": "0.0001",     # реальний шанс виграшу у % (наприклад 0.0001 = 0.0001%)
#|    "upgrade_real_mult": "0.01",        # множник якщо mode == mult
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
#|PUBLIC_SETTINGS = [
#|    "shop_name", "logo_emoji", "logo", "support_username", "trade_bot_nick", "currency", "gem_symbol",
#|    "shop_open", "default_lang",
#|    "accent", "accent2", "ink", "bg_from", "bg_to", "card_radius", "anim_bg",
#|    "effect", "effect_on", "effect_density", "effect_speed", "effect_size", "effect_opacity",
#|    "effect_color", "effect_emoji",
#|    "show_home", "show_adopt", "show_mm2", "show_upgrade", "show_inventory", "show_deposit",
#|    "show_cart", "show_promos", "show_banners", "show_hot", "show_reviews", "show_faq",
#|    "show_stock_left", "show_sold", "require_reg",
#|    "min_order", "max_cart_items", "announcement_on", "channel",
#|]
#|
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
#|    # --- реєстрація
#|    "reg_title": ("reg", "Реєстрація гравця", "Регистрация игрока"),
#|    "reg_sub": ("reg", "Зареєструйся, щоб купувати, зберігати предмети в інвентарі та робити апгрейди.", "Зарегистрируйся, чтобы покупать, хранить предметы в инвентаре и делать апгрейды."),
#|    "reg_nick_lbl": ("reg", "Твій точний нік у Roblox", "Твой точный ник в Roblox"),
#|    "reg_note_lbl": ("reg", "Звідки дізнався / контакт (необов'язково)", "Откуда узнал / контакт (необязательно)"),
#|    "reg_btn": ("reg", "✅ Зареєструватися", "✅ Зарегистрироваться"),
#|    "reg_done": ("reg", "Реєстрацію завершено! Ласкаво просимо 🎉", "Регистрация завершена! Добро пожаловать 🎉"),
#|    "reg_badge_ok": ("reg", "✅ Зареєстрований акаунт", "✅ Зарегистрированный аккаунт"),
#|    # --- апгрейд та інвентар
#|    "upg_title": ("upgrade", "Апгрейд предметів", "Апгрейд предметов"),
#|    "upg_fair": ("upgrade", "Чесна гра", "Честная игра"),
#|    "upg_your_item": ("upgrade", "Твій предмет", "Твой предмет"),
#|    "upg_target_item": ("upgrade", "Предмет для апгрейду", "Предмет для апгрейда"),
#|    "upg_pick_inv": ("upgrade", "Обери зі свого інвентарю", "Выбери из своего инвентаря"),
#|    "upg_pick_target": ("upgrade", "Обери бажаний предмет", "Выбери желаемый предмет"),
#|    "upg_btn": ("upgrade", "⚡ Апгрейднути", "⚡ Апгрейднуть"),
#|    "upg_spinning": ("upgrade", "Крутимо колесо…", "Крутим колесо…"),
#|    "upg_win": ("upgrade", "🎉 УСПІХ! Ти отримав {name} в інвентар!", "🎉 УСПЕХ! Ты получил {name} в инвентарь!"),
#|    "upg_lose": ("upgrade", "💥 Не пощастило цього разу! Спробуй ще.", "💥 Не повезло в этот раз! Попробуй ещё."),
#|    "upg_need_higher": ("upgrade", "Ціль має коштувати дорожче за твій предмет!", "Цель должна стоить дороже твоего предмета!"),
#|    "inv_title": ("upgrade", "Мій інвентар", "Мой инвентарь"),
#|    "inv_empty": ("upgrade", "Твій інвентар порожній. Передай пета в грі або купи в магазині!", "Твой инвентарь пуст. Передай пета в игре или купи в магазине!"),
#|    "inv_deposit_btn": ("upgrade", "➕ Поповнити інвентар (передати пета)", "➕ Пополнить инвентарь (передать пета)"),
#|    "inv_withdraw_btn": ("upgrade", "📤 Вивести в гру", "📤 Вывести в игру"),
#|    "inv_withdraw_ok": ("upgrade", "Запит на вивід у гру надіслано адміну! Очікуй трейд.", "Запрос на вывод в игру отправлен админу! Ожидай трейд."),
#|    "dep_title": ("upgrade", "Поповнення інвентарю", "Пополнение инвентаря"),
#|    "dep_instr": ("upgrade", "1. Додай у друзі в Roblox наш трейд-нік: {bot_nick}\n2. Передай своїх петів/предмети в трейді.\n3. Напиши нижче свій нік та які предмети ти передав — адмін перевірить і додасть їх у твій інвентар!", "1. Добавь в друзья в Roblox наш трейд-ник: {bot_nick}\n2. Передай своих петов/предметы в трейде.\n3. Напиши ниже свой ник и какие предметы ты передал — админ проверит и добавит их в твой инвентарь!"),
#|    "dep_items_ph": ("upgrade", "Наприклад: Fly Ride Frost Dragon, 2x Ride Potion", "Например: Fly Ride Frost Dragon, 2x Ride Potion"),
#|    "dep_send": ("upgrade", "📩 Я передав предмети в грі", "📩 Я передал предметы в игре"),
#|    "dep_sent_ok": ("upgrade", "Заявку на поповнення надіслано! Адмін додасть предмети після перевірки трейду.", "Заявка на пополнение отправлена! Админ добавит предметы после проверки трейда."),
#|    # --- головна
#|    "hero_title": ("home", "Предмети для Adopt Me та MM2", "Предметы для Adopt Me и MM2"),
#|    "hero_sub": ("home", "Швидка видача, апгрейди та чесні ціни 24/7", "Быстрая выдача, апгрейды и честные цены 24/7"),
#|    "hero_btn": ("home", "Відкрити каталог", "Открыть каталог"),
#|    "hot_title": ("home", "Гарячі пропозиції", "Горячие предложения"),
#|    "new_title": ("home", "Новинки", "Новинки"),
#|    "games_title": ("home", "Обери розділ", "Выбери раздел"),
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
#|    "only_stock": ("catalog", "Тільки в наявності", "Только в наличии"),
#|    "added": ("catalog", "Додано в кошик", "Добавлено в корзину"),
#|    "fav_added": ("catalog", "Додано в обране", "Добавлено в избранное"),
#|    "fav_removed": ("catalog", "Прибрано з обраного", "Убрано из избранного"),
#|    "discount_badge": ("catalog", "-{p}%", "-{p}%"),
#|    "badge_hot": ("catalog", "ХІТ", "ХИТ"),
#|    "adopt_intro": ("catalog",
#|        "Adopt Me: пети від Common до Legendary, Neon та Mega Neon, зілля Fly та Ride.",
#|        "Adopt Me: петы от Common до Legendary, Neon и Mega Neon, зелья Fly и Ride."),
#|    "mm2_intro": ("catalog",
#|        "Murder Mystery 2: ножі та пістолети від Common до Godly, Ancient, Vintage та Chroma.",
#|        "Murder Mystery 2: ножи и пистолеты от Common до Godly, Ancient, Vintage и Chroma."),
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
#|    "faq_2_q": ("faq", "Як працює інвентар та апгрейд?", "Как работает инвентарь и апгрейд?"),
#|    "faq_2_a": ("faq", "Ти можеш передати пета нашому трейд-акаунту в грі — адмін додасть його у твій інвентар, після чого його можна апгрейднути або вивести назад.", "Ты можешь передать пета нашему трейд-аккаунту в игре — админ добавит его в твой инвентарь, после чего его можно апгрейднуть или вывести обратно."),
#|    "faq_3_q": ("faq", "Як оплатити?", "Как оплатить?"),
#|    "faq_3_a": ("faq", "Обери спосіб оплати при оформленні — бот покаже реквізити. Після оплати надішли скріншот чека.", "Выбери способ оплаты при оформлении — бот покажет реквизиты. После оплаты отправь скриншот чека."),
#|    "faq_4_q": ("faq", "Що, якщо щось не так?", "Что, если что-то не так?"),
#|    "faq_4_a": ("faq", "Напиши в підтримку — розберемось і виправимо ситуацію.", "Напиши в поддержку — разберёмся и исправим ситуацию."),
#|    # --- бот
#|    "bot_choose_lang": ("bot", "Обери мову / Выбери язык:", "Обери мову / Выбери язык:"),
#|    "bot_welcome": ("bot",
#|        "Привіт, {name}! 👋\nТут можна купити предмети для <b>Adopt Me</b> та <b>MM2</b>, а також крутити апгрейди!",
#|        "Привет, {name}! 👋\nЗдесь можно купить предметы для <b>Adopt Me</b> и <b>MM2</b>, а также крутить апгрейды!"),
#|    "bot_menu_shop": ("bot", "🛍 Відкрити магазин та апгрейд", "🛍 Открыть магазин и апгрейд"),
#|    "bot_menu_catalog": ("bot", "📚 Каталог у чаті", "📚 Каталог в чате"),
#|    "bot_menu_cart": ("bot", "🛒 Кошик", "🛒 Корзина"),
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
#|    "bot_order_rejected": ("bot", "❌ Замовлення №{id} відхилено. {note}\nНапиши в підтримку, якщо це помилка.", "❌ Заказ №{id} отклонён. {note}\nНапиши в поддержку, если это ошибка."),
#|    "bot_order_done": ("bot", "🎉 Замовлення №{id} видано! Дякуємо за покупку.", "🎉 Заказ №{id} выдан! Спасибо за покупку."),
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
#|    # game, category, name, desc_uk, desc_ru, price, old, rarity, variant, fly, ride, stock, hot, gem_value, upgradable, real_chance
#|    ("adopt", "pet", "Shadow Dragon", "Легендарний пет з Halloween-події.", "Легендарный пет с Halloween-события.", 1500, 1800, "legendary", "normal", 1, 1, 1, 1, 15000, 1, -1),
#|    ("adopt", "pet", "Bat Dragon", "Легендарний пет із Halloween-яйця.", "Легендарный пет из Halloween-яйца.", 1200, 0, "legendary", "normal", 1, 1, 3, 1, 12000, 1, -1),
#|    ("adopt", "pet", "Frost Dragon", "Легендарний дракон. Дуже популярний у трейдах.", "Легендарный дракон.", 900, 0, "legendary", "normal", 1, 1, 2, 1, 9000, 1, -1),
#|    ("adopt", "pet", "Mega Neon Parrot", "Mega Neon — найвищий рівень трансформації пета.", "Mega Neon — высший уровень.", 480, 0, "ultra_rare", "mega", 1, 1, 2, 1, 5000, 1, -1),
#|    ("adopt", "pet", "Giraffe", "Легендарний пет. Fly + Ride.", "Легендарный пет. Fly + Ride.", 220, 250, "legendary", "normal", 1, 1, 5, 0, 2500, 1, -1),
#|    ("adopt", "pet", "Neon Owl", "Neon-версія ультра-рідкісного пета.", "Neon-версия ультра-редкого пета.", 180, 0, "ultra_rare", "neon", 1, 1, 4, 0, 1800, 1, -1),
#|    ("adopt", "pet", "Flamingo", "Ультра-рідкісний пет. Fly + Ride.", "Ультра-редкий пет.", 120, 0, "ultra_rare", "normal", 1, 1, 6, 0, 1200, 1, -1),
#|    ("adopt", "pet", "Crow", "Ультра-рідкісний пет з Pet Shop.", "Ультра-редкий пет из Pet Shop.", 90, 0, "ultra_rare", "normal", 1, 1, 6, 0, 900, 1, -1),
#|    ("adopt", "potion", "Fly Potion", "Зілля Fly: пет отримує крила.", "Зелье Fly.", 25, 0, "common", "normal", 0, 0, 40, 0, 250, 1, -1),
#|    ("adopt", "potion", "Ride Potion", "Зілля Ride: на пета можна їздити верхи.", "Зелье Ride.", 25, 0, "common", "normal", 0, 0, 40, 0, 250, 1, -1),
#|    ("mm2", "knife", "Harvester", "Ancient Godly ніж.", "Ancient Godly нож.", 190, 0, "ancient", "normal", 0, 0, 3, 1, 1900, 1, -1),
#|    ("mm2", "knife", "Icepiercer", "Ancient Godly ніж із зимової події.", "Ancient Godly нож.", 230, 260, "ancient", "normal", 0, 0, 2, 1, 2300, 1, -1),
#|    ("mm2", "knife", "Heartblade", "Godly ніж.", "Godly нож.", 90, 0, "godly", "normal", 0, 0, 5, 0, 900, 1, -1),
#|    ("mm2", "gun", "Luger", "Godly пістолет.", "Godly пистолет.", 55, 0, "godly", "normal", 0, 0, 8, 0, 550, 1, -1),
#|]
#|
#|DEMO_BANNERS = [
#|    ("⚡", "Апгрейди петів!", "Апгрейды петов!", "Крути колесо та отримуй рідкісних драконів", "Крути колесо и получай редких драконов", "upgrade"),
#|    ("🎁", "Знижки на Adopt Me", "Скидки на Adopt Me", "Пети, неони та зілля за вигідними цінами", "Петы, неоны и зелья по выгодным ценам", "adopt"),
#|]
#|
#|DEMO_PAYMENTS = [
#|    ("Картка (Monobank / Privat)", "0000 0000 0000 0000", "Вкажи в коментарі номер замовлення"),
#|]
#|@@END
#|@@FILE shopbot/server.py
#|"""Веб-сервер (aiohttp): Mini App API + Admin API."""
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
#|
#|import config
#|import db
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
#|                              "rarity", "variant", "fly", "ride", "stock", "hot", "sold", "views", "gem_value", "upgradable")}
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
#|    inv = await db.user_inventory(u["id"], "owned")
#|    return j({
#|        "user": {"id": u["id"], "first_name": u["first_name"], "username": u["username"], "lang": u["lang"],
#|                 "roblox_nick": u["roblox_nick"], "registered": u["registered"], "is_admin": request["is_admin"]},
#|        "settings": s,
#|        "texts": await db.texts(),
#|        "banners": await db.banners() if s.get("show_banners") == "1" else [],
#|        "favs": await db.fav_ids(u["id"]),
#|        "cart": await cart_payload(u["id"]),
#|        "inventory": inv,
#|        "numbers": {"sold": numbers["sold"], "items": numbers["items"], "rating": round(rating["r"], 1), "reviews": rating["c"]},
#|    })
#|
#|
#|async def api_register(request):
#|    u, b = request["user"], await body(request)
#|    nick = (b.get("nick") or "").strip()[:40]
#|    if len(nick) < 2:
#|        return j({"ok": False, "error": "nick_required"}, 400)
#|    await db.register_user(u["id"], nick, (b.get("note") or "").strip())
#|    await db.log(u["id"], "register", f"nick={nick}")
#|    if config.ADMIN_ID:
#|        try:
#|            await request.app["bot"].send_message(
#|                config.ADMIN_ID,
#|                f"📝 <b>Нова реєстрація!</b>\n👤 {services.user_link(u)}\n🎮 Roblox: <code>{services.esc(nick)}</code>"
#|            )
#|        except Exception:
#|            pass
#|    return j({"ok": True})
#|
#|
#|async def api_products(request):
#|    q = request.query
#|    u = request["user"]
#|    ids = await db.fav_ids(u["id"]) if q.get("fav") == "1" else None
#|    items, total = await db.list_products(
#|        game=q.get("game") or None, q=q.get("q") or None, rarity=q.get("rarity") or None,
#|        category=q.get("category") or None, variant=q.get("variant") or None, sort=q.get("sort", "new"),
#|        in_stock=q.get("in_stock") == "1", hot=q.get("hot") == "1",
#|        upgradable_only=q.get("upgradable") == "1", ids=ids,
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
#|# ───────────── інвентар та апгрейд API ─────────────
#|async def api_inventory(request):
#|    u = request["user"]
#|    return j({"items": await db.user_inventory(u["id"], "owned"), "deposits": await db.fetchall(
#|        "SELECT * FROM deposit_requests WHERE user_id=? ORDER BY id DESC LIMIT 10", (u["id"],))})
#|
#|
#|async def api_deposit(request):
#|    u, b = request["user"], await body(request)
#|    s = await db.settings()
#|    if s.get("show_deposit") != "1":
#|        return j({"ok": False, "error": "disabled"}, 400)
#|    nick = (b.get("nick") or u.get("roblox_nick") or "").strip()[:40]
#|    items_desc = (b.get("items_desc") or "").strip()[:500]
#|    if len(nick) < 2 or len(items_desc) < 2:
#|        return j({"ok": False, "error": "fill_fields"}, 400)
#|    await db.set_nick(u["id"], nick)
#|    did = await db.create_deposit_req(u["id"], nick, items_desc)
#|    await db.log(u["id"], "deposit_req", f"#{did} {nick}: {items_desc[:60]}")
#|    if config.ADMIN_ID:
#|        try:
#|            await request.app["bot"].send_message(
#|                config.ADMIN_ID,
#|                f"📥 <b>Заявка на поповнення інвентарю №{did}</b>\n"
#|                f"👤 {services.user_link(u)}\n🎮 Roblox нік: <code>{services.esc(nick)}</code>\n"
#|                f"🐾 Передав: <b>{services.esc(items_desc)}</b>\n\n"
#|                f"Зайди в адмінку → <b>Інвентар/Трейди</b>, щоб додати пета гравцю!"
#|            )
#|        except Exception:
#|            pass
#|    return j({"ok": True, "id": did})
#|
#|
#|async def api_inv_withdraw(request):
#|    u, b = request["user"], await body(request)
#|    inv = await db.get_inv_item(to_int(b.get("id")))
#|    if not inv or inv["user_id"] != u["id"] or inv["status"] != "owned":
#|        return j({"ok": False}, 400)
#|    nick = (b.get("nick") or u.get("roblox_nick") or "").strip()[:40]
#|    if len(nick) < 2:
#|        return j({"ok": False, "error": "nick_required"}, 400)
#|    await db.set_inv_status(inv["id"], "withdrawn")
#|    await db.log(u["id"], "inv_withdraw", f"#{inv['id']} {inv['name']} -> {nick}")
#|    if config.ADMIN_ID:
#|        try:
#|            await request.app["bot"].send_message(
#|                config.ADMIN_ID,
#|                f"📤 <b>Вивід предмета з інвентарю у гру!</b>\n"
#|                f"👤 {services.user_link(u)}\n🎮 Roblox нік: <code>{services.esc(nick)}</code>\n"
#|                f"🐾 Предмет: <b>{services.esc(inv['name'])}</b> [{inv['game']}]"
#|            )
#|        except Exception:
#|            pass
#|    return j({"ok": True})
#|
#|
#|async def api_upgrade(request):
#|    u, b = request["user"], await body(request)
#|    res, err = await services.perform_upgrade(u["id"], to_int(b.get("inv_id")), to_int(b.get("target_id")))
#|    if err:
#|        return j({"ok": False, "error": err}, 400)
#|    return j({"ok": True, res, "inventory": await db.user_inventory(u["id"], "owned")})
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
#|        (b.get("comment") or "")[:300], source="miniapp")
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
#|    b = await body(request)
#|    field = b.get("field")
#|    if field not in ("stock", "price", "old_price", "active", "hot", "sort", "gem_value", "upgradable"):
#|        return j({"ok": False}, 400)
#|    val = float(b.get("value") or 0) if field in ("price", "old_price", "gem_value") else to_int(b.get("value"))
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
#|# ───────────── адмін: інвентар та депозити ─────────────
#|async def adm_deposits(request):
#|    return j({
#|        "deposits": await db.list_deposits(limit=100),
#|        "upgrades": await db.recent_upgrades(50),
#|    })
#|
#|
#|async def adm_deposit_action(request):
#|    b = await body(request)
#|    did = to_int(b.get("id"))
#|    dep = await db.get_deposit(did)
#|    if not dep:
#|        return j({"ok": False}, 404)
#|    act = b.get("action")
#|    if act == "reject":
#|        await db.update_deposit(did, "rejected", (b.get("note") or "")[:200])
#|        try:
#|            await request.app["bot"].send_message(dep["user_id"], f"❌ Заявку на поповнення інвентарю №{did} відхилено.")
#|        except Exception:
#|            pass
#|        return j({"ok": True})
#|    # approve + додати предмет з каталогу в інвентар користувача
#|    pid = to_int(b.get("product_id"))
#|    qty = max(1, min(20, to_int(b.get("qty"), 1)))
#|    if pid:
#|        p = await db.get_product(pid)
#|        if p:
#|            for _ in range(qty):
#|                await db.add_inv_from_product(dep["user_id"], p)
#|            await db.update_deposit(did, "approved", f"+{qty}x {p['name']}")
#|            await db.log(request["user"]["id"], "inv_grant", f"user={dep['user_id']} +{qty}x {p['name']}")
#|            try:
#|                await request.app["bot"].send_message(
#|                    dep["user_id"],
#|                    f"✅ Твій трейд підтверджено! В інвентар додано: <b>{services.esc(p['name'])} ×{qty}</b>!"
#|                )
#|            except Exception:
#|                pass
#|            return j({"ok": True})
#|    await db.update_deposit(did, "approved")
#|    return j({"ok": True})
#|
#|
#|async def adm_user_inv(request):
#|    uid = to_int(request.query.get("user_id"))
#|    return j(await db.user_inventory(uid, status=None))
#|
#|
#|async def adm_inv_grant(request):
#|    b = await body(request)
#|    uid = to_int(b.get("user_id"))
#|    u = await db.get_user(uid)
#|    if not u:
#|        return j({"ok": False, "error": "user_not_found"}, 404)
#|    qty = max(1, min(20, to_int(b.get("qty"), 1)))
#|    pid = to_int(b.get("product_id"))
#|    if pid:
#|        p = await db.get_product(pid)
#|        if not p:
#|            return j({"ok": False}, 404)
#|        for _ in range(qty):
#|            await db.add_inv_from_product(uid, p)
#|        name = p["name"]
#|    else:
#|        name = (b.get("name") or "").strip()
#|        if not name:
#|            return j({"ok": False}, 400)
#|        for _ in range(qty):
#|            await db.add_inv_custom(uid, b)
#|    await db.log(request["user"]["id"], "inv_grant", f"user={uid} +{qty}x {name}")
#|    try:
#|        await request.app["bot"].send_message(uid, f"🎁 Тобі видано в інвентар: <b>{services.esc(name)} ×{qty}</b>!")
#|    except Exception:
#|        pass
#|    return j({"ok": True})
#|
#|
#|async def adm_inv_delete(request):
#|    b = await body(request)
#|    await db.delete_inv_item(to_int(b.get("id")))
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
#|    q = request.query
#|    return j(await db.list_users(q.get("q", ""), reg_only=q.get("reg") == "1", limit=to_int(q.get("limit"), 150)))
#|
#|
#|async def adm_user_ban(request):
#|    b = await body(request)
#|    await db.set_banned(to_int(b.get("id")), bool(b.get("banned")))
#|    await db.log(request["user"]["id"], "ban" if b.get("banned") else "unban", str(b.get("id")))
#|    return j({"ok": True})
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
#|    r.add_post("/api/register", api_register)
#|    r.add_get("/api/products", api_products)
#|    r.add_get("/api/product/{id}", api_product)
#|    r.add_get("/api/inventory", api_inventory)
#|    r.add_post("/api/deposit", api_deposit)
#|    r.add_post("/api/inventory/withdraw", api_inv_withdraw)
#|    r.add_post("/api/upgrade", api_upgrade)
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
#|    # адмін
#|    a = "/api/admin/"
#|    r.add_get(a + "stats", adm_stats)
#|    r.add_get(a + "products", adm_products)
#|    r.add_post(a + "product", adm_product_save)
#|    r.add_post(a + "product/delete", adm_product_delete)
#|    r.add_post(a + "product/dup", adm_product_dup)
#|    r.add_post(a + "product/quick", adm_product_quick)
#|    r.add_post(a + "products/bulk", adm_products_bulk)
#|    r.add_get(a + "deposits", adm_deposits)
#|    r.add_post(a + "deposit/action", adm_deposit_action)
#|    r.add_get(a + "user/inventory", adm_user_inv)
#|    r.add_post(a + "inventory/grant", adm_inv_grant)
#|    r.add_post(a + "inventory/delete", adm_inv_delete)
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
#|    r.add_post(a + "user/msg", adm_user_msg)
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
#|"""Telegram-бот магазину Adopt Me / MM2: каталог, кошик, оформлення, адмін-команди."""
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
#|admin.message.filter(F.from_user.id == config.ADMIN_ID)
#|admin.callback_query.filter(F.from_user.id == config.ADMIN_ID)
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
#|    rows.append([btn(await t("bot_menu_orders"), "orders"), btn(await t("bot_menu_support"), "support")])
#|    rows.append([btn(await t("bot_menu_lang"), "langmenu")])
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
#|    return "https://t.me/" + username.lstrip("@")
#|
#|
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
#|def admin_menu_kb(shop_open: bool):
#|    rows = []
#|    if config.WEBAPP_URL:
#|        rows.append([btn("🛠 Відкрити адмін-панель", web=config.WEBAPP_URL + "/admin.html")])
#|    rows.append([btn("📊 Статистика", "adm:stats"), btn("🧾 Очікують", "adm:pending")])
#|    rows.append([btn("🔴 Закрити магазин" if shop_open else "🟢 Відкрити магазин", "adm:toggle")])
#|    rows.append([btn("📣 Розсилка", "adm:bc"), btn("❓ Команди", "adm:help")])
#|    return kb(rows)
#|
#|
#|HELP_TEXT = (
#|    "<b>Команди адміна</b>\n"
#|    "/admin — меню\n/order <i>id</i> — картка замовлення\n/find <i>текст</i> — пошук товару\n"
#|    "/stock <i>id кількість</i> — змінити залишок\n/price <i>id ціна</i> — змінити ціну\n"
#|    "/give <i>user_id product_id</i> — видати пета в інвентар гравця\n"
#|    "/user <i>id</i> — інфо про користувача\n/ban <i>id</i> · /unban <i>id</i>\n/say <i>id текст</i> — написати користувачу"
#|)
#|
#|
#|@admin.message(Command("admin"))
#|async def cmd_admin(m: Message, state: FSMContext):
#|    await state.clear()
#|    is_open = (await db.setting("shop_open")) == "1"
#|    await m.answer("🛠 <b>Адмін-панель</b>", reply_markup=admin_menu_kb(is_open))
#|
#|
#|@admin.message(Command("give"))
#|async def cmd_give(m: Message, command: CommandObject):
#|    try:
#|        uid_s, pid_s = (command.args or "").split()
#|        uid, pid = int(uid_s), int(pid_s)
#|        u = await db.get_user(uid)
#|        p = await db.get_product(pid)
#|        if not u or not p:
#|            return await m.answer("Юзера або товар не знайдено")
#|        await db.add_inv_from_product(uid, p)
#|        await m.answer(f"✅ Видано <b>{esc(p['name'])}</b> в інвентар гравця {uid}")
#|        await m.bot.send_message(uid, f"🎁 Тобі додано в інвентар: <b>{esc(p['name'])}</b>!")
#|    except Exception:
#|        await m.answer("/give <i>user_id product_id</i>")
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
#|    text = (f"📊 <b>Статистика</b>\n👥 Користувачі: {s['users']} (зареєстровано: {s['users_reg']})\n"
#|            f"📦 Товарів: {s['products']} (немає: {s['out_of_stock']})\n"
#|            f"🧾 Замовлень: {s['orders']} · ⚡ Апгрейдів: {s['upgrades']}\n"
#|            f"📥 Заявок на інвентар: {s['deposits_pending']}\n"
#|            f"💰 Дохід: {money(s['revenue'], cur)} (доба: {money(s['revenue_today'], cur)})\n"
#|            f"⏳ Очікують: {st.get('new', 0)} · перевірка: {st.get('checking', 0)} · видача: {st.get('paid', 0)}")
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
#|    await c.message.edit_reply_markup(reply_markup=admin_menu_kb(new == "1"))
#|    await c.answer("Магазин відкрито" if new == "1" else "Магазин закрито")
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
#|    items, _ = await db.list_products(q=command.args or "", only_active=False, limit=15)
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
#|    await m.answer(f"{services.user_link(u)}\nID: <code>{u['id']}</code>\nРеєстрація: {'✅ так' if u['registered'] else '❌ ні'}\n"
#|                   f"Замовлень: {u['orders_count']} · Витратив: {money(u['spent'], cur)}\nНік: {esc(u['roblox_nick'])}")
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
#|  <button data-tab="upgrade"><span>⚡</span><em id="t_upgrade"></em></button>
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
#|  .mini { width: 72px; min-height: 34px; padding: 0 8px; border-radius: 10px; border: 1.5px solid var(--line); background: #fff; font-weight: 800; }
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
#|/* RKEFY Shop + Upgrade Arena /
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
#|.top { position: sticky; top: 0; z-index: 30; display: flex; align-items: center; justify-content: space-between; padding: calc(10px + var(--safe-top)) 16px 10px; backdrop-filter: blur(14px); background: color-mix(in srgb, var(--accent) 55%, transparent); border-bottom: 1px solid var(--line); }
#|.brand { display: flex; align-items: center; gap: 10px; font-family: var(--display); font-size: 15px; font-weight: 700; }
#|.logo { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 12px; background: var(--ink); color: var(--accent); font-size: 18px; overflow: hidden; animation: wobble 5s ease-in-out infinite; }
#|.logo img { width: 100%; height: 100%; object-fit: cover; }
#|@keyframes wobble { 0%, 90%, 100% { transform: rotate(0); } 93% { transform: rotate(-12deg); } 96% { transform: rotate(10deg); } }
#|.top-actions { display: flex; gap: 8px; }
#|.chip { min-width: 40px; height: 34px; padding: 0 12px; border-radius: 999px; background: #fff9; border: 1px solid var(--line); font-weight: 800; font-size: 13px; }
#|.chip-dark { background: var(--ink); color: var(--accent); }
#|.announce { margin: 10px 16px 0; padding: 9px 14px; border-radius: 14px; background: var(--ink); color: var(--accent); font-weight: 700; font-size: 13px; text-align: center; }
#|
#|.view { padding: 14px 16px 20px; max-width: 720px; margin: 0 auto; }
#|.page { animation: pagein .35s ease both; }
#|@keyframes pagein { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
#|
#|h1, h2, h3 { font-family: var(--display); margin: 0; letter-spacing: -.02em; }
#|.section-title { display: flex; align-items: center; justify-content: space-between; margin: 22px 2px 10px; font-family: var(--display); font-size: 16px; font-weight: 700; }
#|.muted { color: var(--muted); font-size: 13px; }
#|
#|.hero { position: relative; overflow: hidden; padding: 22px 20px 20px; border-radius: calc(var(--radius) + 6px); background: var(--ink); color: var(--accent); box-shadow: var(--shadow); }
#|.hero h1 { font-size: 24px; line-height: 1.12; font-weight: 800; max-width: 85%; }
#|.hero p { margin: 10px 0 16px; color: #FFE88A; max-width: 80%; }
#|.hero .emoji { position: absolute; right: 14px; top: 12px; font-size: 64px; animation: bob 3.6s ease-in-out infinite; }
#|@keyframes bob { 50% { transform: translateY(-10px) rotate(8deg); } }
#|
#|.btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 46px; padding: 0 20px; border-radius: 16px; font-weight: 800; font-size: 15px; background: var(--accent); color: var(--ink); box-shadow: inset 0 -3px 0 #0002; transition: transform .15s; }
#|.btn:active { transform: scale(.96); }
#|.btn-dark { background: var(--ink); color: var(--accent); box-shadow: none; }
#|.btn-ghost { background: #fff8; box-shadow: none; border: 1px solid var(--line); }
#|.btn-block { width: 100%; }
#|.btn-sm { min-height: 36px; padding: 0 14px; font-size: 13px; border-radius: 12px; }
#|.btn[disabled] { opacity: .45; pointer-events: none; }
#|.btn-buy { background: linear-gradient(135deg, var(--accent), var(--accent2)); }
#|
#|.games { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 14px; }
#|.game { position: relative; overflow: hidden; text-align: left; padding: 16px 14px; min-height: 124px; border-radius: var(--radius); background: var(--card); box-shadow: var(--shadow); }
#|.game .ico { font-size: 40px; display: block; }
#|.game b { display: block; margin-top: 6px; font-family: var(--display); font-size: 16px; }
#|.game span.sub { font-size: 12px; color: var(--muted); }
#|
#|.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
#|.stat { padding: 12px 8px; text-align: center; border-radius: 18px; background: #fff9; border: 1px solid var(--line); }
#|.stat b { display: block; font-family: var(--display); font-size: 18px; }
#|.stat span { font-size: 11px; color: var(--muted); }
#|
#|.banners { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 2px 2px 8px; margin: 0 -16px; padding-inline: 16px; scrollbar-width: none; }
#|.banners::-webkit-scrollbar { display: none; }
#|.banner { flex: 0 0 82%; scroll-snap-align: start; display: flex; gap: 12px; align-items: center; padding: 14px; border-radius: var(--radius); background: linear-gradient(120deg, #fff, var(--card)); border: 1px solid var(--line); text-align: left; }
#|.banner .e { font-size: 34px; }
#|.banner b { font-family: var(--display); font-size: 14px; display: block; }
#|.banner span { font-size: 12px; color: var(--muted); }
#|
#|.searchbar { display: flex; gap: 8px; margin-bottom: 10px; }
#|.input, .textarea, .select { width: 100%; min-height: 46px; padding: 0 14px; border-radius: 14px; border: 1.5px solid var(--line); background: #fffc; outline: none; }
#|.textarea { padding: 12px 14px; min-height: 80px; resize: vertical; }
#|.pills { display: flex; gap: 8px; overflow-x: auto; padding: 2px 0 10px; scrollbar-width: none; }
#|.pills::-webkit-scrollbar { display: none; }
#|.pill { flex: none; padding: 8px 14px; border-radius: 999px; background: #fff9; border: 1px solid var(--line); font-weight: 700; font-size: 13px; }
#|.pill.on { background: var(--ink); color: var(--accent); border-color: var(--ink); }
#|.toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 10px; }
#|.toolbar .select { min-height: 38px; font-size: 13px; }
#|.check { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 700; white-space: nowrap; }
#|.intro { padding: 12px 14px; margin-bottom: 12px; border-radius: 16px; background: #fff8; border: 1px dashed var(--ink); font-size: 13px; }
#|
#|.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
#|.card { position: relative; display: flex; flex-direction: column; overflow: hidden; border-radius: var(--radius); background: var(--card); box-shadow: var(--shadow); animation: pop .4s ease both; }
#|@keyframes pop { from { opacity: 0; transform: translateY(14px) scale(.97); } to { opacity: 1; transform: none; } }
#|.card.out { opacity: .65; }
#|.ph { position: relative; aspect-ratio: 1 / 1; display: grid; place-items: center; background: linear-gradient(135deg, #FFF3A8, var(--accent)); overflow: hidden; }
#|.ph img { width: 100%; height: 100%; object-fit: cover; }
#|.ph .noimg { font-size: 54px; }
#|.badges { position: absolute; left: 8px; top: 8px; display: flex; flex-wrap: wrap; gap: 4px; max-width: 80%; }
#|.tag { padding: 3px 8px; border-radius: 8px; font-size: 11px; font-weight: 800; background: var(--ink); color: var(--accent); }
#|.tag.hot { background: #D93A2B; color: #fff; }
#|.tag.fly { background: #2EC4B6; color: #06322e; }
#|.tag.ride { background: #7B61FF; color: #fff; }
#|.tag.sale { background: #fff; color: #D93A2B; }
#|.tag.rar { background: #fff; color: var(--ink); }
#|.tag.gem { background: #1c1200; color: #5ce1e6; }
#|.fav { position: absolute; right: 8px; top: 8px; width: 34px; height: 34px; border-radius: 50%; background: #fffd; font-size: 17px; display: grid; place-items: center; }
#|.info { padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
#|.info h3 { font-family: var(--body); font-weight: 800; font-size: 14px; }
#|.price { display: flex; align-items: baseline; gap: 6px; font-family: var(--display); font-weight: 700; font-size: 15px; }
#|.price s { font-family: var(--body); font-size: 12px; color: var(--muted); font-weight: 600; }
#|.stock { font-size: 12px; font-weight: 700; color: var(--good); }
#|.stock.no { color: var(--bad); }
#|.info .btn { margin-top: auto; }
#|
#|/* ═════════════ UPGRADE ARENA (Колесо Апгрейду) ═════════════ /
#|.upg-arena {
#|  padding: 18px 14px 20px; border-radius: 28px;
#|  background: radial-gradient(circle at 50% 35%, #2b1d08 0%, #140d03 75%, #0c0802 100%);
#|  color: #fff; box-shadow: 0 18px 40px -12px rgba(0,0,0,.65);
#|  border: 1px solid rgba(255, 214, 10, .22);
#|}
#|.upg-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
#|.upg-badge { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 999px; background: rgba(255,214,10,.12); border: 1px solid rgba(255,214,10,.3); color: var(--accent); font-size: 12px; font-weight: 800; }
#|.wheel-wrap { position: relative; width: 246px; height: 246px; margin: 8px auto 16px; display: grid; place-items: center; }
#|.wheel-pointer {
#|  position: absolute; top: -10px; left: 50%; transform: translateX(-50%); z-index: 10;
#|  width: 0; height: 0; border-left: 13px solid transparent; border-right: 13px solid transparent;
#|  border-top: 22px solid var(--accent); filter: drop-shadow(0 4px 8px rgba(255,159,10,.8));
#|}
#|.wheel-ring {
#|  width: 230px; height: 230px; border-radius: 50%; position: relative;
#|  background: conic-gradient(from 0deg, var(--accent) 0deg, var(--accent2) var(--deg, 0deg), rgba(255,255,255,.08) var(--deg, 0deg) 360deg);
#|  box-shadow: 0 0 35px rgba(255, 180, 10, .25), inset 0 0 20px rgba(0,0,0,.6);
#|  transition: transform 4.6s cubic-bezier(.12, .85, .18, 1);
#|}
#|.wheel-inner {
#|  position: absolute; inset: 22px; border-radius: 50%;
#|  background: radial-gradient(circle, #241806 0%, #120b02 100%);
#|  border: 2px solid rgba(255, 214, 10, .25);
#|  display: flex; flex-direction: column; align-items: center; justify-content: center;
#|  text-align: center; pointer-events: none;
#|}
#|.wheel-pct { font-family: var(--display); font-size: 28px; font-weight: 800; color: var(--accent); text-shadow: 0 2px 12px rgba(255,214,10,.4); }
#|.wheel-lbl { font-size: 11px; color: #cbb682; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; margin-top: 2px; }
#|.upg-slots { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
#|.upg-slot {
#|  padding: 12px 10px; border-radius: 20px; background: rgba(255,255,255,.06);
#|  border: 1.5px dashed rgba(255, 214, 10, .35); text-align: center; color: #fff;
#|  min-height: 138px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
#|}
#|.upg-slot.filled { border-style: solid; border-color: var(--accent); background: rgba(255, 214, 10, .1); }
#|.upg-slot img { width: 58px; height: 58px; border-radius: 14px; object-fit: cover; }
#|.upg-slot .ico { font-size: 36px; }
#|.upg-slot b { font-size: 13px; display: block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#|.upg-slot small { font-size: 11px; color: #5ce1e6; font-weight: 800; }
#|
#|.skel { border-radius: var(--radius); min-height: 220px; background: linear-gradient(90deg, #fff6, #fffc, #fff6); background-size: 200% 100%; animation: sk 1.2s infinite; }
#|@keyframes sk { to { background-position: -200% 0; } }
#|.empty { text-align: center; padding: 36px 16px; color: var(--muted); font-weight: 700; }
#|.empty .big { font-size: 48px; display: block; margin-bottom: 8px; }
#|
#|.tabbar { position: fixed; left: 10px; right: 10px; bottom: calc(10px + var(--safe-bottom)); z-index: 40; display: grid; grid-template-columns: repeat(6, 1fr); padding: 5px; border-radius: 26px; background: var(--ink); box-shadow: 0 14px 30px -10px #000a; max-width: 580px; margin: 0 auto; }
#|.tabbar button { position: relative; display: flex; flex-direction: column; align-items: center; gap: 1px; padding: 6px 0; border-radius: 20px; color: #FFE88A; transition: .25s; }
#|.tabbar button span { position: relative; font-size: 19px; }
#|.tabbar button em { font-style: normal; font-size: 10px; font-weight: 800; }
#|.tabbar button.on { background: var(--accent); color: var(--ink); }
#|.badge { position: absolute; top: -6px; right: -10px; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #D93A2B; color: #fff; font-size: 11px; font-weight: 800; display: grid; place-items: center; font-style: normal; }
#|
#|.sheet { position: fixed; inset: 0; z-index: 90; display: flex; align-items: flex-end; justify-content: center; }
#|.sheet-bg { position: absolute; inset: 0; background: #2B1B0088; }
#|.sheet-body { position: relative; width: 100%; max-width: 720px; max-height: 92vh; overflow-y: auto; padding: 18px 16px calc(22px + var(--safe-bottom)); border-radius: 28px 28px 0 0; background: var(--card); animation: slideup .3s ease; }
#|@keyframes slideup { from { transform: translateY(100%); } }
#|.sheet-body .grab { width: 44px; height: 5px; border-radius: 3px; background: var(--line); margin: -6px auto 12px; }
#|.sheet .ph { border-radius: 20px; max-height: 300px; margin-bottom: 14px; }
#|
#|.row { display: flex; align-items: center; gap: 12px; padding: 10px; margin-bottom: 10px; border-radius: 18px; background: var(--card); box-shadow: var(--shadow); }
#|.row .th { width: 56px; height: 56px; flex: none; border-radius: 14px; overflow: hidden; display: grid; place-items: center; background: var(--accent); font-size: 26px; }
#|.row .th img { width: 100%; height: 100%; object-fit: cover; }
#|.row .mid { flex: 1; min-width: 0; }
#|.row .mid b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#|.summary { padding: 14px; border-radius: 20px; background: var(--ink); color: #FFE88A; margin-top: 14px; }
#|.summary .line { display: flex; justify-content: space-between; padding: 3px 0; }
#|.summary .line.big { font-family: var(--display); font-size: 18px; color: var(--accent); padding-top: 8px; border-top: 1px dashed #FFD60A55; margin-top: 6px; }
#|.promo-row { display: flex; gap: 8px; margin-top: 12px; }
#|.field { margin-bottom: 12px; }
#|.field label { display: block; margin-bottom: 5px; font-weight: 800; font-size: 13px; }
#|.pay-opt { display: flex; align-items: center; gap: 10px; padding: 12px; margin-bottom: 8px; border-radius: 16px; border: 2px solid var(--line); background: #fff; font-weight: 700; width: 100%; text-align: left; }
#|.pay-opt.on { border-color: var(--ink); background: #FFF3A8; }
#|.panel { padding: 14px; margin-bottom: 12px; border-radius: 20px; background: var(--card); box-shadow: var(--shadow); }
#|.panel h3 { font-size: 14px; margin-bottom: 10px; }
#|.profile-head { display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }
#|.avatar { width: 58px; height: 58px; border-radius: 20px; background: var(--ink); color: var(--accent); display: grid; place-items: center; font-family: var(--display); font-size: 24px; }
#|.status { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 800; background: #fff; border: 1px solid var(--line); }
#|.status.new, .status.checking, .status.pending { background: #FFF3A8; }
#|.status.paid, .status.approved { background: #CFF5DC; }
#|.status.done { background: #1E9E57; color: #fff; border-color: transparent; }
#|.status.rejected, .status.cancelled { background: #FFD5D0; }
#|.seg { display: flex; padding: 4px; border-radius: 16px; background: #fff9; border: 1px solid var(--line); }
#|.seg button { flex: 1; padding: 9px; border-radius: 12px; font-weight: 800; }
#|.seg button.on { background: var(--ink); color: var(--accent); }
#|.qty { display: inline-flex; align-items: center; gap: 4px; border-radius: 14px; background: #fff; border: 1px solid var(--line); padding: 3px; }
#|.qty button { width: 32px; height: 32px; border-radius: 11px; background: var(--accent); font-weight: 800; font-size: 17px; }
#|.qty b { min-width: 26px; text-align: center; }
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
#|@media (min-width: 640px) { .grid { grid-template-columns: repeat(3, 1fr); } }
#|@@END
#|@@FILE shopbot/webapp/app.js
#|/ Міні-апка магазину Adopt Me / MM2 + Апгрейд + Інвентар + Реєстрація */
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
#|    cart: { items: [], subtotal: 0, discount: 0, total: 0, promo: '' }, inventory: [], numbers: {},
#|    tab: 'home', filters: { adopt: {}, mm2: {} }, payments: [], payId: null, promo: '', nick: '', comment: '',
#|    upgFrom: null, upgTo: null, upgTargets: [], spinning: false, wheelRot: 0,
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
#|  const gems = v => ⁠${num(v)} ${S.settings.gem_symbol || '💎'}⁠;
#|  const hap = (k = 'light') => { try { tg && tg.HapticFeedback.impactOccurred(k); } catch (e) {} };
#|
#|  function toast(msg) {
#|    const el = $('#toast');
#|    el.textContent = msg; el.classList.add('show');
#|    clearTimeout(toast.tm); toast.tm = setTimeout(() => el.classList.remove('show'), 2500);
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
#|  function applyTheme() {
#|    const s = S.settings, r = document.documentElement.style;
#|    r.setProperty('--accent', s.accent); r.setProperty('--accent2', s.accent2); r.setProperty('--ink', s.ink);
#|    r.setProperty('--bg-from', s.bg_from); r.setProperty('--bg-to', s.bg_to);
#|    r.setProperty('--radius', (s.card_radius || 22) + 'px');
#|    document.body.classList.toggle('anim', s.anim_bg === '1');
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
#|
#|    const s = S.settings;
#|    $('#tabbar [data-tab=home]').classList.toggle('hidden', s.show_home !== '1');
#|    $('#tabbar [data-tab=adopt]').classList.toggle('hidden', s.show_adopt !== '1');
#|    $('#tabbar [data-tab=mm2]').classList.toggle('hidden', s.show_mm2 !== '1');
#|    $('#tabbar [data-tab=upgrade]').classList.toggle('hidden', s.show_upgrade !== '1');
#|    $('#tabbar [data-tab=cart]').classList.toggle('hidden', s.show_cart !== '1');
#|
#|    const vis = $$('#tabbar button').filter(b => !b.classList.contains('hidden'));
#|    $('#tabbar').style.gridTemplateColumns = ⁠repeat(${Math.max(1, vis.length)}, 1fr)⁠;
#|
#|    const an = $('#announce');
#|    if (s.announcement_on === '1') { an.textContent = t('announcement'); an.classList.remove('hidden'); } else an.classList.add('hidden');
#|    $('#adminBtn').classList.toggle('hidden', !S.me.is_admin);
#|  }
#|
#|  function updateBadge() {
#|    const n = S.cart.items.reduce((a, i) => a + i.qty, 0);
#|    const b = $('#cartBadge');
#|    b.textContent = n; b.classList.toggle('hidden', n === 0);
#|  }
#|
#|  const desc = p => (S.lang === 'ru' && p.desc_ru) ? p.desc_ru : p.desc_uk;
#|  const photoUrl = p => (p && p.photo && (p.photo.startsWith('/') || p.photo.startsWith('http'))) ? p.photo : '';
#|  const inCart = id => (S.cart.items.find(i => i.id === id) || {}).qty || 0;
#|  const rarLabel = r => t('r' + r);
#|
#|  function tagsHTML(p, full) {
#|    const out = [];
#|    if (p.hot) out.push(⁠<span class="tag hot">🔥 ${esc(t('badge_hot'))}</span>⁠);
#|    if (p.old_price > p.price) out.push(⁠<span class="tag sale">${esc(t('discount_badge', { p: Math.round((1 - p.price / p.old_price) * 100) }))}</span>⁠);
#|    if (S.settings.show_upgrade === '1' && p.gem_value) out.push(⁠<span class="tag gem">${gems(p.gem_value)}</span>⁠);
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
#|    const canBuy = S.settings.show_cart === '1' && !out;
￼
￼
￼
￼
￼
￼
#|        ${canBuy ? `<button class="btn btn-sm ${q ? 'btn-dark' : ''}" data-act="add" data-id="${p.id}">{esc(q ? t('in_cart') : t('add_to_cart'))}</button>⁠ : ''} #|      </div></article>⁠;
#|  }
#|
#|  const skeletons = n => ⁠<div class="grid">${'<div class="skel"></div>'.repeat(n)}</div>⁠;
#|  const empty = (icon, text) => ⁠<div class="empty"><span class="big">${icon}</span>${esc(text)}</div>⁠;
#|
#|  const view = $('#view');
#|  function setView(html) { view.innerHTML = ⁠<div class="page">${html}</div>⁠; window.scrollTo({ top: 0 }); }
#|
#|  function checkRegistrationModal() {
#|    if (S.settings.require_reg === '1' && !S.me.registered) {
#|      openSheet(⁠<h2>📝 ${esc(t('reg_title'))}</h2> #|        <p class="muted" style="margin:8px 0 14px">${esc(t('reg_sub'))}</p> #|        <div class="field"><label>${esc(t('reg_nick_lbl'))}</label><input class="input" id="regNick" value="${esc(S.me.roblox_nick || '')}" maxlength="40" placeholder="RobloxUsername"></div> #|        <div class="field"><label>${esc(t('reg_note_lbl'))}</label><input class="input" id="regNote" maxlength="120"></div> #|        <button class="btn btn-buy btn-block" id="regSubmit">${esc(t('reg_btn'))}</button>⁠, true);
#|      $('#regSubmit').onclick = async () => {
#|        const nick = $('#regNick').value.trim();
#|        if (nick.length < 2) { toast(t('nick_required')); return; }
#|        const r = await api('/register', { nick, note: $('#regNote').value.trim() });
#|        if (r.ok) {
#|          S.me.registered = 1; S.me.roblox_nick = nick; S.nick = nick;
#|          closeSheet(true); toast(t('reg_done'));
#|          if (S.tab === 'profile') renderProfile();
#|        } else toast(t('error'));
#|      };
#|    }
#|  }
#|
#|  function go(tab) {
#|    S.tab = tab;
#|    $$('#tabbar button').forEach(b => b.classList.toggle('on', b.dataset.tab === tab));
#|    ({
#|      home: renderHome,
#|      adopt: () => renderCatalog('adopt'),
#|      mm2: () => renderCatalog('mm2'),
#|      upgrade: renderUpgrade,
#|      cart: renderCart,
#|      profile: renderProfile
#|    }[tab] || renderProfile)();
#|  }
#|
#|  // ───────────── ГОЛОВНА ─────────────
#|  async function renderHome() {
#|    const s = S.settings;
#|    const firstTab = s.show_adopt === '1' ? 'adopt' : (s.show_mm2 === '1' ? 'mm2' : 'upgrade');
#|    let html = ⁠<section class="hero"><span class="emoji">🐾</span><h1>${esc(t('hero_title'))}</h1><p>${esc(t('hero_sub'))}</p> #|      <button class="btn" data-go="${firstTab}">${esc(t('hero_btn'))}</button></section>⁠;
#|    if (s.shop_open !== '1') html += ⁠<div class="intro">🔒 ${esc(t('shop_closed'))}</div>⁠;
#|    if (s.show_banners === '1' && S.banners.length) {
#|      html += ⁠<div class="section-title">${esc(t('new_title'))}</div><div class="banners">⁠ + S.banners.map(b => ⁠ #|        <button class="banner" data-go="${esc(b.link_game || '')}"><span class="e">${esc(b.emoji)}</span> #|        <div><b>${esc(S.lang === 'ru' ? b.title_ru : b.title_uk)}</b><span>${esc(S.lang === 'ru' ? b.text_ru : b.text_uk)}</span></div></button>⁠).join('') + '</div>';
#|    }
#|    html += ⁠<div class="section-title">${esc(t('games_title'))}</div><div class="games">⁠;
#|    if (s.show_adopt === '1') html += ⁠<button class="game" data-go="adopt"><span class="ico">🐾</span><b>Adopt Me</b><span class="sub">${esc(t('game_adopt_sub'))}</span></button>⁠;
#|    if (s.show_mm2 === '1') html += ⁠<button class="game" data-go="mm2"><span class="ico">🔪</span><b>MM2</b><span class="sub">${esc(t('game_mm2_sub'))}</span></button>⁠;
#|    if (s.show_upgrade === '1') html += ⁠<button class="game" data-go="upgrade"><span class="ico">⚡</span><b>${esc(t('tab_upgrade'))}</b><span class="sub">${esc(t('upg_title'))}</span></button>⁠;
#|    html += '</div>';
#|    const n = S.numbers;
#|    html += ⁠<div class="stats"><div class="stat"><b>${num(n.sold)}</b><span>${esc(t('stat_sold'))}</span></div> #|      <div class="stat"><b>${num(n.items)}</b><span>${esc(t('stat_items'))}</span></div> #|      <div class="stat"><b>${n.rating ? n.rating + ' ★' : '—'}</b><span>${esc(t('stat_rating'))}</span></div></div>⁠;
#|    if (s.show_hot === '1') html += ⁠<div class="section-title">🔥 ${esc(t('hot_title'))}</div><div id="hotBox">${skeletons(2)}</div>⁠;
#|    if (s.show_reviews === '1') html += ⁠<div class="section-title">${esc(t('reviews_title'))}</div><div id="revBox"></div>⁠;
#|    if (s.show_faq === '1') html += faqHTML();
#|    html += supportCard();
#|    setView(html);
#|    if (s.show_hot === '1') {
#|      const r = await api('/products?hot=1&in_stock=1&limit=6&sort=popular');
#|      const box = $('#hotBox'); if (!box) return;
#|      box.innerHTML = r.items && r.items.length ? ⁠<div class="grid">${r.items.map(cardHTML).join('')}</div>⁠ : empty('🔥', t('nothing_found'));
#|    }
#|    if (s.show_reviews === '1') {
#|      const r = await api('/reviews');
#|      const box = $('#revBox'); if (!box) return;
#|      box.innerHTML = Array.isArray(r) && r.length ? ⁠<div class="panel">${r.slice(0, 5).map(reviewHTML).join('')}</div>⁠ : ⁠<div class="muted">${esc(t('no_reviews'))}</div>⁠;
#|    }
#|  }
#|
#|  const reviewHTML = r => ⁠<div class="review"><div class="stars">${'★'.repeat(r.rating)}${'☆'.repeat(5 - r.rating)}</div> #|    <div>${esc(r.text)}</div><div class="muted">${esc(r.name || '')}</div></div>⁠;
#|
#|  function faqHTML() {
#|    let items = '';
#|    for (let i = 1; i <= 8; i++) {
#|      const q = S.texts[S.lang]['faq' + i + 'q'], a = S.texts[S.lang]['faq' + i + 'a'];
#|      if (q && a) items += ⁠<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>⁠;
#|    }
#|    return ⁠<div class="section-title">${esc(t('faq_title'))}</div><div class="panel faq">${items}</div>⁠;
#|  }
#|
#|  function supportCard() {
#|    const u = (S.settings.support_username || '').replace('@', '');
#|    return ⁠<div class="panel" style="margin-top:16px"><h3>💬 ${esc(t('support'))}</h3><p class="muted" style="margin:0 0 10px">${esc(t('support_text'))}</p> #|      <button class="btn btn-dark btn-block" data-act="support" data-u="${esc(u)}">${esc(t('write_support'))} @${esc(u)}</button></div>⁠;
#|  }
#|
#|  // ───────────── АПГРЕЙД (КОЛЕСО) ─────────────
#|  function calcVisualChance(fromGems, toGems) {
#|    if (!fromGems || !toGems || toGems <= fromGems) return 0;
#|    const raw = (Number(fromGems) / Number(toGems)) * 90.0;
#|    return Math.round(Math.max(1.0, Math.min(75.0, raw)) * 100) / 100;
#|  }
#|
#|  async function renderUpgrade() {
#|    if (!S.upgTargets.length) {
#|      const r = await api('/products?upgradable=1&sort=gems_asc&limit=200');
#|      S.upgTargets = r.items || [];
#|    }
#|    const invRes = await api('/inventory');
#|    if (invRes.items) S.inventory = invRes.items;
#|    if (S.upgFrom && !S.inventory.find(x => x.id === S.upgFrom.id)) S.upgFrom = null;
#|
#|    const chance = (S.upgFrom && S.upgTo) ? calcVisualChance(S.upgFrom.gem_value, S.upgTo.gem_value) : 0;
#|    const deg = chance * 3.6;
#|
#|    const fromHTML = S.upgFrom
#|      ? ⁠${photoUrl(S.upgFrom) ? ⁠<img src="${esc(photoUrl(S.upgFrom))}">⁠ : '<span class="ico">🐾</span>'}<b>${esc(S.upgFrom.name)}</b><small>${gems(S.upgFrom.gem_value)}</small>⁠
#|      : ⁠<span class="ico">📦</span><b>${esc(t('upg_your_item'))}</b><small>${esc(t('upg_pick_inv'))}</small>⁠;
#|
#|    const toHTML = S.upgTo
#|      ? ⁠${photoUrl(S.upgTo) ? ⁠<img src="${esc(photoUrl(S.upgTo))}">⁠ : '<span class="ico">⭐</span>'}<b>${esc(S.upgTo.name)}</b><small>${gems(S.upgTo.gem_value)}</small>⁠
#|      : ⁠<span class="ico">⭐</span><b>${esc(t('upg_target_item'))}</b><small>${esc(t('upg_pick_target'))}</small>⁠;
#|
#|    setView(⁠#|      <div class="upg-arena"> #|        <div class="upg-head"> #|          <span style="font-family:var(--display);font-weight:800;font-size:15px">⚡ ${esc(t('upg_title'))}</span> #|          <span class="upg-badge">🛡 ${esc(t('upg_fair'))}</span> #|        </div> #|        <div class="wheel-wrap"> #|          <div class="wheel-pointer"></div> #|          <div class="wheel-ring" id="wheelRing" style="--deg:${deg}deg;transform:rotate(0deg)"></div> #|          <div class="wheel-inner"> #|            <div class="wheel-pct" id="wheelPct">${chance ? chance + '%' : '0%'}</div> #|            <div class="wheel-lbl">ШАНС</div> #|          </div> #|        </div> #|        <div class="upg-slots"> #|          <button class="upg-slot ${S.upgFrom ? 'filled' : ''}" data-act="pickfrom">${fromHTML}</button> #|          <button class="upg-slot ${S.upgTo ? 'filled' : ''}" data-act="pickto">${toHTML}</button> #|        </div> #|        <button class="btn btn-buy btn-block" id="spinBtn" data-act="spin" ${(!S.upgFrom || !S.upgTo || chance <= 0) ? 'disabled' : ''}> #|          ${esc(t('upg_btn'))} #|        </button> #|      </div> #|      ${S.settings.show_deposit === '1' ?⁠<button class="btn btn-dark btn-block" style="margin-top:12px" data-act="depositform">{esc(t('inv_deposit_btn'))}</button>` : ''}
￼
#|  }
￼
#|  function openPickFrom() {
#|    if (!S.inventory.length) {
￼
#|        ${S.settings.show_deposit === '1' ? `<button class="btn btn-buy btn-block" data-act="depositform">{esc(t('inv_deposit_btn'))}</button>⁠ : ''}⁠);
#|      return;
#|    }
#|    openSheet(⁠<h2>${esc(t('upg_pick_inv'))}</h2>⁠ + S.inventory.map(it => ⁠#|      <div class="row" data-act="setfrom" data-id="${it.id}" style="cursor:pointer"> #|        <div class="th">${photoUrl(it) ?⁠<img src="${esc(photoUrl(it))}">⁠ : '🐾'}</div> #|        <div class="mid"><b>${esc(it.name)}</b><span class="muted">${gems(it.gem_value)}</span></div> #|        <button class="btn btn-sm btn-dark">OK</button> #|      </div>⁠).join(''));
#|  }
#|
#|  function openPickTo() {
#|    const minGems = S.upgFrom ? Number(S.upgFrom.gem_value) : 0;
#|    const list = S.upgTargets.filter(p => Number(p.gem_value) > minGems);
#|    openSheet(⁠<h2>${esc(t('upg_pick_target'))}</h2>⁠ + (list.length ? list.map(p => {
#|      const ch = S.upgFrom ? calcVisualChance(S.upgFrom.gem_value, p.gem_value) : 0;
#|      return ⁠<div class="row" data-act="setto" data-id="${p.id}" style="cursor:pointer"> #|        <div class="th">${photoUrl(p) ? ⁠<img src="${esc(photoUrl(p))}">⁠: (CAT_ICON[p.category] || '⭐')}</div> #|        <div class="mid"><b>${esc(p.name)}</b><span class="muted">${gems(p.gem_value)} ${ch ?⁠· ${ch}%⁠ : ''}</span></div> #|        <button class="btn btn-sm btn-buy">OK</button> #|      </div>⁠;
#|    }).join('') : empty('⭐', t('nothing_found'))));
#|  }
#|
#|  async function doSpin() {
#|    if (S.spinning || !S.upgFrom || !S.upgTo) return;
#|    S.spinning = true;
#|    const btn = $('#spinBtn');
#|    btn.disabled = true; btn.textContent = t('upg_spinning');
#|    hap('medium');
#|
#|    const r = await api('/upgrade', { inv_id: S.upgFrom.id, target_id: S.upgTo.id });
#|    if (!r.ok) {
#|      S.spinning = false;
#|      toast(r.error === 'upgrade_must_be_higher' ? t('upg_need_higher') : t('error'));
#|      renderUpgrade();
#|      return;
#|    }
#|
#|    // Обертаємо кільце так, щоб потрібний сектор (stop_angle) опинився точно під верхньою стрілкою (0 deg)
#|    const ring = $('#wheelRing');
#|    const targetRot = 360 * 6 + (360 - r.stop_angle);
#|    ring.style.transform = ⁠rotate(${targetRot}deg)⁠;
#|
#|    setTimeout(() => {
#|      S.spinning = false;
#|      S.inventory = r.inventory || [];
#|      S.upgFrom = null;
#|      if (r.won) {
#|        hap('heavy');
#|        openSheet(⁠<div class="empty"><span class="big">🎉</span><h2>${esc(t('upg_win', { name: r.target.name }))}</h2></div> #|          <button class="btn btn-buy btn-block" data-act="closesheet">OK</button>⁠);
#|      } else {
#|        hap('rigid');
#|        toast(t('upg_lose'));
#|      }
#|      renderUpgrade();
#|    }, 4800);
#|  }
#|
#|  function openDepositForm() {
#|    const botNick = S.settings.trade_bot_nick || 'RKEFY_TRADE';
#|    openSheet(⁠<h2>📥 ${esc(t('dep_title'))}</h2> #|      <div class="intro" style="white-space:pre-line">${esc(t('dep_instr', { bot_nick: botNick }))}</div> #|      <div class="field"><label>${esc(t('nick_ph'))}</label><input class="input" id="depNick" value="${esc(S.me.roblox_nick || '')}" maxlength="40"></div> #|      <div class="field"><label>${esc(t('dep_items_ph'))}</label><textarea class="textarea" id="depItems" placeholder="${esc(t('dep_items_ph'))}"></textarea></div> #|      <button class="btn btn-buy btn-block" id="depSend">${esc(t('dep_send'))}</button>⁠);
#|    $('#depSend').onclick = async () => {
#|      const nick = $('#depNick').value.trim();
#|      const items_desc = ￼
￼
￼
#|      if (r.ok) {
￼
￼
￼
￼
#|      } else toast(t('error'));
#|    };
#|  }
￼
￼
#|  async function renderCatalog(game) {
￼
￼
￼
￼
￼
￼
￼
￼
￼
#|    html += `<div class="toolbar"><select class="select" id="sort">${['new', 'price_asc', 'price_desc', 'popular'].map(k => `<option value="{k}" ￼{esc(t('sort' + k))}</option>⁠).join('')}</select> #|      <label class="check"><input type="checkbox" id="instock" ${f.in_stock ? 'checked' : ''}> ${esc(t('only_stock'))}</label></div> #|      <div id="list">${skeletons(4)}</div>⁠;
#|    setView(html);
#|    ￼
￼
￼
￼
#|  }
￼
#|  async function loadList(game) {
￼
￼
#|    ['q', 'rarity', 'category', 'variant'].forEach(k => f[k] && qs.set(k, f[k]));
￼
￼
￼
#|    box.innerHTML = r.items && r.items.length ? `<div class="grid">${r.items.map(cardHTML).join('')}</div>` : empty('🔍', t('nothing_found'));
#|  }
￼
￼
#|  async function renderCart() {
￼
￼
￼
#|    if (S.payId === null && S.payments.length) S.payId = S.payments[0].id;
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
#|  async function checkout() {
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
#|  async function renderProfile() {
￼
￼
￼
￼
￼
#|    if (s.show_inventory === '1') {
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
#|  async function loadOrders() {
￼
￼
￼
￼
￼
￼
#|      <div class="muted" style="margin:6px 0">${o.items.map(i => `${esc(i.name)} ×{i.qty}⁠).join(', ')}</div> #|      <div style="display:flex;justify-content:space-between;align-items:center"><b>${money(o.total)}</b> #|      ${o.status === 'new' ? ⁠<button class="btn btn-sm btn-ghost" data-act="ocancel" data-id="${o.id}">${esc(t('cancel_order'))}</button>⁠ : ''}</div></div>⁠).join('')
#|      + (canReview && S.settings.show_reviews === '1' ? ⁠<button class="btn btn-dark btn-block" data-act="revform">⭐ ${esc(t('write_review'))}</button>⁠ : '');
#|  }
#|
#|  async function loadFavs() {
#|    const box = ￼
￼
￼
#|    box.innerHTML = r.items && r.items.length ? `<div class="grid">${r.items.map(cardHTML).join('')}</div>` : `<div class="muted">${esc(t('no_favs'))}</div>`;
#|  }
￼
￼
￼
￼
#|  function openSheet(html, locked = false) {
￼
￼
￼
#|  }
#|  function closeSheet(force = false) {
#|    if (sheetLocked && !force) return;
￼
￼
#|  }
￼
￼
#|  async function openProduct(id) {
￼
￼
￼
#|    const canBuy = S.settings.show_cart === '1' && !out;
￼
￼
￼
￼
￼
￼
￼
￼
#|      ${r.reviews && r.reviews.length ? `<div class="section-title">${esc(t('reviews_title'))}</div>{r.reviews.map(reviewHTML).join('')}⁠ : ''}⁠);
#|  }
#|
#|  function openReviewForm() {
#|    let stars = 5;
#|    openSheet(⁠<h2>⭐ ${esc(t('write_review'))}</h2> #|      <div class="stars-input" style="margin:12px 0">${[1, 2, 3, 4, 5].map(n => ⁠<button type="button" class="on" data-star="${n}">⭐</button>⁠).join('')}</div> #|      <textarea class="textarea" id="revText" placeholder="${esc(t('review_ph'))}" maxlength="500"></textarea> #|      <button class="btn btn-buy btn-block" style="margin-top:12px" id="revSend">OK</button>⁠);
#|    $$('[data-star]', sheetBody).forEach(b => b.onclick = () => {
#|      stars = Number(b.dataset.star);
#|      $$('[data-star]', sheetBody).forEach(x => x.classList.toggle('on', Number(x.dataset.star) <= stars));
#|    });
#|    $('#revSend').onclick = async () => {
#|      const text = $('#revText').value.trim(); if (text.length < 2) return;
#|      const r = await api('/review', { rating: stars, text });
#|      closeSheet(); if (r.ok) toast(t('review_thanks'));
#|    };
#|  }
#|
#|  // ───────────── ПОДІЇ ─────────────
#|  document.addEventListener('click', async e => {
#|    const goEl = e.target.closest('[data-go]');
#|    if (goEl) { const dest = goEl.dataset.go; if (['adopt', 'mm2', 'upgrade', 'cart', 'profile'].includes(dest)) go(dest); return; }
#|    const el = e.target.closest('[data-act]'); if (!el) return;
#|    const act = el.dataset.act, id = Number(el.dataset.id);
#|
#|    if (act === 'open') return openProduct(id);
#|    if (act === 'closesheet') return closeSheet(true);
#|    if (act === 'openreg') { S.me.registered = 0; return checkRegistrationModal(); }
#|    if (act === 'pickfrom') return openPickFrom();
#|    if (act === 'pickto') return openPickTo();
#|    if (act === 'setfrom') {
#|      S.upgFrom = S.inventory.find(x => x.id === id) || null;
#|      if (S.upgTo && S.upgFrom && Number(S.upgTo.gem_value) <= Number(S.upgFrom.gem_value)) S.upgTo = null;
#|      closeSheet(); return renderUpgrade();
#|    }
#|    if (act === 'setto') {
#|      S.upgTo = S.upgTargets.find(x => x.id === id) || null;
#|      closeSheet(); return renderUpgrade();
#|    }
#|    if (act === 'spin') return doSpin();
#|    if (act === 'depositform') return openDepositForm();
#|    if (act === 'withdraw') {
#|      const r = await api('/inventory/withdraw', { id, nick: S.me.roblox_nick });
#|      if (r.ok) { toast(t('inv_withdraw_ok')); renderProfile(); } else toast(t('nick_required'));
#|      return;
#|    }
#|    if (act === 'fav') {
#|      hap(); const r = await api('/fav', { product_id: id });
#|      r.fav ? S.favs.add(id) : S.favs.delete(id);
#|      toast(t(r.fav ? 'fav_added' : 'fav_removed'));
#|      $$(⁠.fav[data-id="${id}"]⁠).forEach(b => { b.textContent = r.fav ? '💛' : '🤍'; b.classList.toggle('on', r.fav); });
#|      if (S.tab === 'profile') loadFavs(); return;
#|    }
#|    if (act === 'add') {
#|      hap(); const r = await api('/cart', { product_id: id, qty: inCart(id) + 1, promo: S.cart.promo || '' });
#|      if (r.items) { S.cart = r; updateBadge(); toast(t('added')); el.textContent = t('in_cart'); el.classList.add('btn-dark'); } return;
#|    }
#|    if (act === 'qty') {
#|      hap(); const r = await api('/cart', { product_id: id, qty: inCart(id) + Number(el.dataset.d), promo: S.cart.promo || '' });
#|      if (r.items) { S.cart = r; updateBadge(); renderCart(); } return;
#|    }
#|    if (act === 'filter') {
#|      S.filters[el.dataset.game][el.dataset.key] = el.dataset.val; renderCatalog(el.dataset.game); return;
#|    }
#|    if (act === 'pay') { S.payId = id; renderCart(); return; }
#|    if (act === 'promo') {
#|      const r = await api('/promo', { code: $('#promo').value.trim() });
#|      if (r.items) { S.cart = r; toast(r.promo_ok ? t('promo_ok') : t('promo_bad')); renderCart(); } return;
#|    }
#|    if (act === 'checkout') return checkout();
#|    if (act === 'closeapp') { if (tg) tg.close(); else closeSheet(true); return; }
#|    if (act === 'savenick') {
#|      const v = $('#pnick').value.trim(); await api('/nick', { nick: v }); S.me.roblox_nick = v; toast('OK ✓'); return;
#|    }
#|    if (act === 'lang') {
#|      await api('/lang', { lang: el.dataset.v }); S.lang = el.dataset.v; applyLabels(); renderProfile(); return;
#|    }
#|    if (act === 'ocancel') { await api('/order/cancel', { id }); toast(t('order_cancelled')); loadOrders(); return; }
#|    if (act === 'revform') return openReviewForm();
#|    if (act === 'support') {
#|      const url = 'https://t.me/' + el.dataset.u;
#|      if (tg && tg.openTelegramLink) tg.openTelegramLink(url); else window.open(url, '_blank');
#|    }
#|  });
#|
#|  $$('#tabbar button').forEach(b => b.addEventListener('click', () => { hap(); go(b.dataset.tab); }));
#|  $('#langBtn').addEventListener('click', async () => {
#|    S.lang = S.lang === 'uk' ? 'ru' : 'uk'; await api('/lang', { lang: S.lang }); applyLabels(); go(S.tab);
#|  });
#|  $('#adminBtn').addEventListener('click', () => { location.href = '/admin.html'; });
#|
#|  (async () => {
#|    const boot = await api('/bootstrap');
#|    if (boot.error === 'banned') { document.body.innerHTML = '<div class="empty"><span class="big">🚫</span>Access denied</div>'; $('#splash').classList.add('gone'); return; }
#|    if (!boot.user) { $('#splash').classList.add('gone'); view.innerHTML = empty('⚠️', 'Open this app from Telegram bot'); return; }
#|    S.me = boot.user; S.settings = boot.settings; S.texts = boot.texts; S.banners = boot.banners || [];
#|    S.lang = S.me.lang || S.settings.default_lang || 'uk';
#|    S.favs = new Set(boot.favs || []); S.cart = boot.cart || S.cart; S.inventory = boot.inventory || []; S.numbers = boot.numbers || {};
#|    applyTheme(); applyLabels(); updateBadge();
#|    const firstVisible = $$('#tabbar button').find(b => !b.classList.contains('hidden'))?.dataset.tab || 'profile';
#|    go(firstVisible);
#|    setTimeout(() => $('#splash').classList.add('gone'), 220);
#|    setTimeout(checkRegistrationModal, 450);
#|  })();
#|})();
#|@@END
#|@@FILE shopbot/webapp/admin.js
#|/* Веб-адмінка: статистика, товари (геми/апгрейд), інвентар/трейди, замовлення, тексти, дизайн + вимкнення функцій /
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  if (tg) { tg.ready(); tg.expand(); }
#|
#|  const RARITIES = ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary', 'godly', 'ancient', 'vintage', 'chroma', 'unique'];
#|  const CATEGORIES = ['pet', 'potion', 'egg', 'vehicle', 'toy', 'knife', 'gun', 'set', 'bundle', 'other'];
#|  const STATUSES = ['new', 'checking', 'paid', 'done', 'rejected', 'cancelled'];
#|  const STATUS_UA = { new: 'Нове', checking: 'Чек', paid: 'Оплачено', done: 'Видано', rejected: 'Відхилено', cancelled: 'Скасовано' };
#|
#|  const TABS = [
#|    ['dash', '📊 Огляд'], ['products', '📦 Товари'], ['inv', '🎒 Інвентар/Трейди'], ['orders', '🧾 Замовлення'],
#|    ['texts', '✏️ Тексти'], ['design', '🎛 Функції / Дизайн'], ['pay', '💳 Оплата / Промо'], ['users', '👥 Юзери / Розсилка'],
#|  ];
#|
#|  const S = { tab: 'dash', settings: {}, selected: new Set(), prodFilter: { game: '', q: '' }, ordStatus: '', userRegOnly: false };
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&', '<': '<', '>': '>', '"': '"', "'": ''' }[c]));
#|  const num = v => (Math.round(Number(v || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const money = v => ⁠${num(v)} ${S.settings.currency || '₴'}⁠;
#|
#|  function toast(m) {
#|    const el = ￼
￼
#|  }
￼
#|  async function api(path, body) {
￼
￼
￼
￼
￼
￼
#|  }
￼
#|  async function uploadFile(file) {
￼
￼
￼
#|  }
￼
#|  function applyTheme(s) {
￼
￼
￼
￼
#|  }
￼
#|  function renderTabs() {
￼
#|  }
￼
#|  function go(tab) {
￼
￼
#|  }
￼
￼
￼
￼
￼
￼
￼
￼
#|  async function renderDash() {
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
#|    <div class="panel"><h3>Топ-5 за продажами</h3>${d.top.map(p => `<div class="kv"><span>${esc(p.name)} <small class="muted">[${p.game}]</small></span><b>{p.sold} продано · ${p.views} 👁</b></div>⁠).join('') || '<span class="muted">Поки порожньо</span>'}</div>⁠;
#|  }
#|
#|  // ───────────── ТОВАРИ ТА НАЛАШТУВАННЯ АПГРЕЙДУ ─────────────
#|  async function renderProducts() {
#|    S.selected.clear();
#|    main.innerHTML = ⁠<div style="display:flex;gap:8px;margin-bottom:10px"> #|      <button class="btn btn-buy" style="flex:1" data-act="pnew">+ Новий товар / пет</button> #|      <button class="btn btn-ghost btn-sm" data-act="pexp">Експорт</button> #|      <button class="btn btn-ghost btn-sm" data-act="pimp">Імпорт</button> #|    </div> #|    <div class="searchbar"><input class="input" id="pq" placeholder="Пошук…" value="${esc(S.prodFilter.q)}"> #|      <select class="select" id="pgame" style="max-width:130px"><option value="">Усі ігри</option><option value="adopt" ${S.prodFilter.game === 'adopt' ? 'selected' : ''}>Adopt Me</option><option value="mm2" ${S.prodFilter.game === 'mm2' ? 'selected' : ''}>MM2</option></select></div> #|    <div id="bulkBar" class="bulk hidden"> #|      <button data-bulk="activate">Показати</button><button data-bulk="deactivate">Сховати</button> #|      <button data-bulk="hot">Хіт</button><button data-bulk="stock">Склад…</button><button data-bulk="price_pct">Ціна %…</button><button data-bulk="delete">Видалити</button> #|    </div> #|    <div id="plist"></div>⁠;
#|    $('#pq').addEventListener('input', e => { S.prodFilter.q = e.target.value; loadProducts(); });
#|    ￼
￼
#|  }
￼
#|  async function loadProducts() {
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
#|  async function openProductForm(id) {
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
#|        <div class="field"><label>Рідкість</label><select class="select" id="f_rar">${RARITIES.map(r => `<option value="{r}" ￼{r}</option>⁠).join('')}</select></div> #|        <div class="field"><label>Версія</label><select class="select" id="f_var"><option value="normal" ${p.variant === 'normal' ? 'selected' : ''}>Normal</option><option value="neon" ${p.variant === 'neon' ? 'selected' : ''}>Neon</option><option value="mega" ${p.variant === 'mega' ? 'selected' : ''}>Mega Neon</option></select></div> #|        <div class="field"><label>Порядок</label><input class="input" type="number" id="f_sort" value="${p.sort}"></div> #|      </div> #|      <div class="inline" style="margin-bottom:10px"> #|        <label class="check"><input type="checkbox" id="f_fly" ${p.fly ? 'checked' : ''}> Fly</label> #|        <label class="check"><input type="checkbox" id="f_ride" ${p.ride ? 'checked' : ''}> Ride</label> #|        <label class="check"><input type="checkbox" id="f_hot" ${p.hot ? 'checked' : ''}> Хіт</label> #|        <label class="check"><input type="checkbox" id="f_upg" ${p.upgradable ? 'checked' : ''}> В апгрейді</label> #|        <label class="check"><input type="checkbox" id="f_act" ${p.active ? 'checked' : ''}> Активний</label> #|      </div> #|      <div class="field"><label>Фото (файл або посилання)</label><div class="upl"> #|        ${p.photo ? ⁠<img id="f_prev" src="${esc(p.photo)}">⁠ : '<img id="f_prev" style="display:none">'} #|        <input class="input" id="f_photo" value="${esc(p.photo)}" placeholder="https://… або завантажте"> #|        <label class="btn btn-sm btn-dark">📷<input type="file" accept="image/*" id="f_file" hidden></label> #|      </div></div> #|      <div class="field"><label>Опис (UK)</label><textarea class="textarea" id="f_duk">${esc(p.desc_uk)}</textarea></div> #|      <div class="field"><label>Опис (RU)</label><textarea class="textarea" id="f_dru">${esc(p.desc_ru)}</textarea></div> #|      <button class="btn btn-buy btn-block" id="f_save">Зберегти</button>⁠);
#|    $('#f_file').addEventListener('change', async e => {
#|      if (!e.target.files[0]) return;
#|      const r = await uploadFile(e.target.files[0]);
#|      if (r.ok) { $('#f_photo').value = r.url; const img = $('#f_prev'); img.src = r.url; img.style.display = 'block'; toast('Завантажено'); }
#|      else toast('Помилка файлу');
#|    });
#|    $('#f_save').onclick = async () => {
#|      const payload = {
#|        id, game: $('#f_game').value, category: $('#f_cat').value, name: $('#f_name').value,
#|        price: $('#f_price').value, old_price: $('#f_old').value, gem_value: $('#f_gems').value,
#|        real_chance: $('#f_rc').value, rarity: $('#f_rar').value,
#|        variant: $('#f_var').value, stock: $('#f_stock').value, sort: $('#f_sort').value,
#|        fly: $('#f_fly').checked ? 1 : 0, ride: $('#f_ride').checked ? 1 : 0,
#|        hot: $('#f_hot').checked ? 1 : 0, upgradable: $('#f_upg').checked ? 1 : 0, active: ￼
￼
#|      };
￼
￼
#|    };
#|  }
￼
￼
#|  async function renderInvAdmin() {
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
#|      ${data.deposits.map(d => `<div class="panel">
￼
￼
￼
#|        ${d.status === 'pending' ? `<div style="margin-top:8px">
￼
￼
￼
￼
￼
￼
#|        </div>` : `<div class="muted">${esc(d.admin_note || '')}</div>`}
#|      </div>`).join('') || '<div class="muted">Заявок поки немає</div>'}
￼
#|      <div class="panel">${data.upgrades.map(u => `<div class="log">
￼
￼
#|      </div>`).join('') || '<span class="muted">Поки немає</span>'}</div>`;
￼
#|    $('#g_send').onclick = async () => {
#|      const r = await api('/inventory/grant', {
￼
￼
￼
#|      });
￼
#|    };
#|  }
￼
￼
#|  async function renderOrders() {
￼
￼
￼
￼
￼
#|  }
￼
#|  async function loadOrders(q = '') {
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
#|        ${o.status !== 'paid' && o.status !== 'done' ? `<button class="btn btn-sm" data-ostset="${o.id}:paid">✅ Оплату</button>` : ''}
￼
#|        ${o.status !== 'rejected' && o.status !== 'done' ? `<button class="btn btn-sm btn-ghost" data-ostset="${o.id}:rejected">✖</button>` : ''}
￼
#|  }
￼
￼
#|  async function renderTexts() {
￼
￼
￼
￼
￼
￼
#|    const draw = () => {
￼
#|      const rows = all.filter(x => (!grp || x.grp === grp) && (!q || x.key.includes(q) || x.uk.toLowerCase().includes(q) || x.ru.toLowerCase().includes(q)));
￼
￼
￼
￼
￼
￼
#|    };
￼
￼
￼
#|  }
￼
￼
#|  async function renderDesign() {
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
￼
￼
￼
#|    $('#saveSet').onclick = async () => {
￼
￼
￼
￼
￼
#|    };
#|  }
￼
￼
#|  async function renderPay() {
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
#|      ${bans.map(b => `<div class="kv"><span>${esc(b.emoji)} <b>{esc(b.title_uk)}</b></span><button class="ibtn red" data-delban="${b.id}">🗑</button></div>⁠).join('')} #|      <div class="two" style="margin-top:8px"><input class="input" id="ba_e" value="🎁"><input class="input" id="ba_tuk" placeholder="Заголовок"></div> #|      <div class="two" style="margin-top:6px"><input class="input" id="ba_xuk" placeholder="Текст"><select class="select" id="ba_g"><option value="">Без переходу</option><option value="adopt">Adopt Me</option><option value="mm2">MM2</option><option value="upgrade">Апгрейд</option></select></div> #|      <button class="btn btn-sm btn-buy" style="margin-top:6px" id="ba_add">+ Додати банер</button></div>⁠;
#|
#|    $('#np_add').onclick = async () => { await api('/payment', { title: $('#np_t').value, details: $('#np_d').value }); renderPay(); };
#|    $('#pr_add').onclick = async () => { await api('/promo', { code: $('#pr_c').value, percent: $('#pr_p').value, fixed: $('#pr_f').value }); renderPay(); };
#|    $('#ba_add').onclick = async () => { await api('/banner', { emoji: $('#ba_e').value, title_uk: $('#ba_tuk').value, title_ru: $('#ba_tuk').value, text_uk: $('#ba_xuk').value, text_ru: $('#ba_xuk').value, link_game: $('#ba_g').value }); renderPay(); };
#|  }
#|
#|  // ───────────── ЮЗЕРИ (З РЕЄСТРАЦІЄЮ) ТА РОЗСИЛКА ─────────────
#|  async function renderUsers() {
#|    main.innerHTML = ⁠<div class="panel"><h3>📣 Розсилка всім</h3> #|      <textarea class="textarea" id="bc_uk" placeholder="Текст повідомлення…"></textarea> #|      <button class="btn btn-buy btn-block" style="margin-top:8px" id="bc_go">Надіслати</button></div> #|      <div class="pills"> #|        <button class="pill ${!S.userRegOnly ? 'on' : ''}" data-ureg="0">Усі юзери</button> #|        <button class="pill ${S.userRegOnly ? 'on' : ''}" data-ureg="1">✅ Тільки зареєстровані</button> #|      </div> #|      <div class="searchbar"><input class="input" id="uq" placeholder="Нік, @username, ID"></div> #|      <div id="ulist"></div>⁠;
#|    $('#uq').addEventListener('input', e => { clearTimeout(renderUsers.tm); renderUsers.tm = setTimeout(() => loadUsers(e.target.value), 300); });
#|    $('#bc_go').onclick = async () => {
#|      const text_uk = $('#bc_uk').value.trim(); if (!text_uk) return;
#|      const r = await api('/broadcast', { text_uk }); if (r.ok) { toast(⁠Запущено для ${r.total}⁠); $('#bc_uk').value = ''; }
#|    };
#|    loadUsers('');
#|  }
#|
#|  async function loadUsers(q = '') {
#|    const qs = new URLSearchParams({ q });
#|    if (S.userRegOnly) qs.set('reg', '1');
#|    const list = await api('/users?' + qs);
#|    $('#ulist').innerHTML = list.map(u => {
#|      const regDate = u.reg_date ? new Date(u.reg_date * 1000).toLocaleDateString('uk-UA') : '';
#|      return ⁠<div class="panel"><div style="display:flex;justify-content:space-between;align-items:center"> #|        <b>${esc(u.first_name || '')} ${u.username ? '(@' + esc(u.username) + ')' : ''}</b> #|        ${u.registered ? ⁠<span class="status paid">✅ Зареєстрований {regDate}</span>` : '<span class="status">Не зареєстр.</span>'}
￼
￼
￼
￼
￼
￼
￼
￼
#|    }).join('');
#|  }
￼
￼
￼
#|  document.addEventListener('change', async e => {
#|    if (e.target.dataset.q) {
￼
#|    }
#|    if (e.target.dataset.sel) {
￼
￼
#|    }
#|  });
#|  document.addEventListener('click', async e => {
￼
￼
￼
#|    if (el.dataset.act === 'pimp') {
￼
#|      $('#imp_go').onclick = async () => {
￼
￼
#|      }; return;
#|    }
￼
￼
#|    if (el.dataset.tog) {
￼
#|    }
#|    if (el.dataset.bulk) {
￼
#|      if (act === 'delete' && !confirm('Видалити?')) return;
￼
￼
#|    }
#|    if (el.dataset.depok) {
￼
￼
￼
￼
￼
#|    }
#|    if (el.dataset.deprej) {
￼
￼
#|    }
￼
#|    if (el.dataset.ostset) {
￼
￼
#|    }
#|    if (el.dataset.tsave) {
￼
￼
￼
#|    }
￼
￼
￼
￼
￼
#|    if (el.dataset.uinv) {
￼
￼
￼
￼
￼
#|    }
￼
#|    if (el.dataset.uban) {
￼('#uq')?.value || ''); return;
#|    }
#|    if (el.dataset.usay) {
#|      const txt = prompt('Повідомлення:'); if (txt) { await api('/user/msg', { id: Number(el.dataset.usay), text: txt }); toast('Надіслано'); }
#|    }
#|  });
#|
#|  (async () => {
#|    S.settings = await api('/settings');
#|    applyTheme(S.settings);
#|    go('dash');
#|  })();
#|})();
#|@@END
#|@@FILE shopbot/webapp/effects.js
#|/ Атмосферні частинки поверх інтерфейсу */
#|(() => {
#|  const canvas = document.createElement('canvas');
#|  canvas.id = 'fx';
#|  canvas.style.cssText = 'position:fixed;inset:0;z-index:25;pointer-events:none;width:100%;height:100%';
#|  document.addEventListener('DOMContentLoaded', () => document.body.appendChild(canvas));
#|  const ctx = canvas.getContext('2d');
#|  let W = 0, H = 0, dpr = 1, particles = [], raf = null, cfg = null, last = 0;
#|
#|  function resize() {
#|    dpr = Math.min(window.devicePixelRatio || 1, 2);
#|    W = window.innerWidth; H = window.innerHeight;
#|    canvas.width = W * dpr; canvas.height = H * dpr;
#|    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
#|  }
#|  window.addEventListener('resize', resize);
#|
#|  function spawn(randomY) {
#|    const size = (4 + Math.random() * 8) * cfg.size;
#|    return { x: Math.random() * W, y: randomY ? Math.random() * H : -20, r: size,
#|      vy: (0.4 + Math.random() * 0.9) * cfg.speed, vx: (Math.random() - 0.5) * 0.6 * cfg.speed,
#|      a: Math.random() * Math.PI * 2, va: (Math.random() - 0.5) * 0.04, ph: Math.random() * Math.PI * 2,
#|      op: 0.4 + Math.random() * 0.6 };
#|  }
#|
#|  function draw(p, t) {
#|    ctx.save();
#|    ctx.globalAlpha = cfg.opacity * p.op;
#|    ctx.translate(p.x, p.y);
#|    ctx.rotate(p.a);
#|    ctx.fillStyle = cfg.color;
#|    if (cfg.type === 'emoji' && cfg.emoji) {
#|      ctx.font = ⁠${Math.round(p.r * 2.2)}px serif⁠; ctx.textAlign = 'center'; ctx.fillText(cfg.emoji, 0, 0);
#|    } else {
#|      ctx.beginPath(); ctx.arc(0, 0, p.r * 0.5, 0, Math.PI * 2); ctx.fill();
#|    }
#|    ctx.restore();
#|  }
#|
#|  function tick(ts) {
#|    const dt = Math.min(40, ts - last || 16) / 16.6; last = ts;
#|    ctx.clearRect(0, 0, W, H);
#|    for (const p of particles) {
#|      p.y += p.vy * dt; p.x += p.vx * dt; p.a += p.va * dt;
#|      if (p.y > H + 30) Object.assign(p, spawn(false));
#|      draw(p, ts / 1000);
#|    }
#|    raf = requestAnimationFrame(tick);
#|  }
#|
#|  window.Effects = {
#|    apply(s) {
#|      cancelAnimationFrame(raf);
#|      if (!s || s.effect_on === '0' || !s.effect || s.effect === 'none') { ctx.clearRect(0, 0, W, H); return; }
#|      resize();
#|      cfg = { type: s.effect, speed: Number(s.effect_speed || 1), size: Number(s.effect_size || 1),
#|        opacity: Number(s.effect_opacity || 0.9), color: s.effect_color || '#FFFFFF', emoji: s.effect_emoji || '' };
#|      particles = Array.from({ length: Number(s.effect_density || 55) }, () => spawn(true));
#|      raf = requestAnimationFrame(tick);
#|    },
#|  };
#|})();
#|@@END
