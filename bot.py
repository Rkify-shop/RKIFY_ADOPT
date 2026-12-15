# -*- coding: utf-8 -*-
"""
Adopt Me & MM2 Shop — Telegram-бот + Mini App + адмінка + пети/маркет/батли/карта (весь проєкт в одному файлі).

Це самодостатній bot.py: при запуску сам розпаковує файли проєкту в папку shopbot/ (поруч із ним) і запускає бота.
Нова версія файлу автоматично оновлює код у shopbot/ (старі файли копіюються в shopbot/_backup/), а базу data/ і .env НЕ чіпає.

Змінні середовища (або shopbot/.env): BOT_TOKEN, ADMIN_ID, WEBAPP_URL (HTTPS), PORT (необов'язково)
Залежності: aiogram>=3.13,<4  aiohttp>=3.9  aiosqlite>=0.20
Запуск: python bot.py
"""
import os
import runpy
import shutil
import sys
from pathlib import Path

VERSION = "2026-12-15.2"
ROOT = Path(__file__).resolve().parent
APP = ROOT / "shopbot"
P = "#|"


def extract():
    stamp = APP / ".bundle_version"
    old = stamp.read_text(encoding="utf-8").strip() if stamp.exists() else ""
    upgrade = APP.exists() and old != VERSION
    lines = Path(__file__).read_text(encoding="utf-8").splitlines()
    cur, buf, n = None, [], 0
    for ln in lines:
        if not ln.startswith(P):
            continue
        body = ln[len(P):]
        if cur is None and body.startswith("@@FILE "):
            cur, buf = body[7:].strip(), []
        elif cur is not None and body == "@@END":
            p = ROOT / cur
            if not p.exists() or upgrade:
                p.parent.mkdir(parents=True, exist_ok=True)
                if p.exists():
                    bak = APP / "_backup" / (old or "old") / p.relative_to(APP)
                    bak.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, bak)
                p.write_text("\n".join(buf) + "\n", encoding="utf-8")
                n += 1
            cur = None
        elif cur is not None:
            buf.append(body)
    APP.mkdir(parents=True, exist_ok=True)
    stamp.write_text(VERSION, encoding="utf-8")
    return n


def main():
    stamp = APP / ".bundle_version"
    if not (APP / "bot.py").exists() or not stamp.exists() or stamp.read_text(encoding="utf-8").strip() != VERSION:
        print("Розпаковую/оновлюю файли проєкту...")
        print("Записано файлів:", extract())
    os.chdir(APP)
    sys.path.insert(0, str(APP))
    runpy.run_path(str(APP / "bot.py"), run_name="__main__")


if __name__ == "__main__":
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
#|# Adopt Me & MM2 Shop — Telegram-бот + Mini App
#|
#|## Що всередині
#|- `bot.py` — бот (aiogram 3): каталог у чаті, кошик, оформлення, чек, команди адміна (`/admin`)
#|- `server.py` — веб-сервер (aiohttp): міні-апка + API + API адмінки
#|- `db.py`, `services.py`, `seed.py`, `config.py` — база SQLite, логіка замовлень, стартові дані/тексти
#|- `webapp/` — Mini App (`index.html`, `style.css`, `app.js`, `effects.js`) та адмінка (`admin.html`, `admin.js`)
#|
#|## Запуск
#|1. Python 3.10+. `pip install -r requirements.txt`
#|2. Створи бота в @BotFather, візьми токен. Свій ID дізнайся в @userinfobot.
#|3. Скопіюй `.env.example` → `.env` і заповни:
#|   - `BOT_TOKEN` — токен бота
#|   - `ADMIN_ID` — твій Telegram ID (тільки він має доступ до /admin та адмін-API)
#|   - `WEBAPP_URL` — публічна **HTTPS**-адреса (Mini App не працює без HTTPS)
#|4. HTTPS для тестів: `cloudflared tunnel --url http://localhost:8080` або `ngrok http 8080` — встав адресу в `WEBAPP_URL`.
#|   Для постійної роботи — VPS + домен + nginx/Caddy з проксі на порт 8080.
#|5. `python bot.py`
#|
#|## Як користуватись
#|- `/start` — меню покупця (мова UA/RU, магазин, каталог у чаті, кошик, замовлення, підтримка)
#|- `/admin` — меню власника: кнопка адмін-панелі, статистика, активні замовлення, відкрити/закрити магазин, розсилка
#|- Адмін-панель також у міні-апці (кнопка ⚙ вгорі, видна лише тобі) і за адресою `WEBAPP_URL/admin.html`
#|- Швидкі команди: `/stock id n`, `/price id ціна`, `/find текст`, `/order id`, `/user id`, `/ban id`, `/say id текст`
#|
#|## Що редагується в адмінці
#|Товари (фото, ціна, стара ціна, опис UA/RU, наявність, Fly/Ride, Neon/Mega, рідкість, хіт, порядок, масові дії, дублювання, імпорт/експорт),
#|замовлення (статуси, клієнт отримує повідомлення), **усі тексти** UA/RU (міні-апка + бот), дизайн (кольори, логотип, заокруглення, секції),
#|**ефекти** (сніг, зірки, серця, монети, листя, пелюстки, конфеті, бульбашки, іскри, свої емодзі + швидкі режими свят),
#|магазин (назва, **контакт @rkefy**, валюта, мін. сума, автоскасування, оголошення), **реквізити оплати**, промокоди, банери, користувачі (бан, повідомлення), розсилка, відгуки, журнал дій.
#|
#|## Як проходить покупка
#|Міні-апка або бот → кошик → нік у Roblox → спосіб оплати → бот надсилає реквізити → клієнт тисне «Я оплатив» і шле чек →
#|тобі приходить чек з кнопками «Підтвердити / Відхилити» → після передачі в грі тисни «Видано».
#|Склад резервується при замовленні та повертається при скасуванні/відхиленні.
#|
#|## Примітки
#|- Фото краще завантажувати через адмінку (кнопка ⬆) — вони зберігаються в `data/uploads`.
#|- `DEV=1` вимикає перевірку Telegram initData — лише для локальних тестів, на сервері тримай `DEV=0`.
#|- Демо-товари та ціни в `seed.py` — приклад, зміни їх в адмінці.
#|
#|## Апгрейдер (колесо)
#|- Вкладка «Апгрейд» у міні-апці: обираєш предмети з інвентаря + дорожчу ціль → крутиться колесо.
#|- Шанс = ставка / ціна цілі × (1 − комісія). Комісія, макс. шанс, множники, ліміт на добу, 18+ — в адмінці (🎰 Апгрейдер). Чим більша комісія, тим складніше виграти; показаний шанс = реальний.
#|- Provably fair: хеш seed показується до гри, seed розкривається після — результат можна перевірити.
#|- Закрити/відкрити в будь-який момент: адмінка → 🎰 Апгрейдер, кнопка в /admin у боті, або `/upgrader off` / `/upgrader on`.
#|- Інвентар поповнюється: покупкою з галочкою «в інвентар», виграшем, або адмін видає (`/grant user_id product_id` чи адмінка). Виграні предмети можна вивести в гру — тобі приходить запит з кнопкою «Передано».
#|- Фото петів завантажуєш у адмінці (Товари → ✏️ → ⬆) — у колесі й інвентарі вони показуються автоматично.
#|
#|## Обовʼязкова підписка
#|Адмінка → ⚙️ Магазин: перемикач «Обовʼязкова підписка» + список каналів/ботів (назва, посилання, chat_id). Канали з chat_id перевіряються через Telegram
#|(бот має бути адміном каналу), боти/посилання без chat_id — кнопкою «Підтвердити». Поки умови не виконані, бот і міні-апка не пускають користувача.
#|
#|## Відгуки
#|Після статусу «Видано» клієнт отримує кнопки ⭐1–5, потім може написати текст або пропустити. На одне замовлення — один відгук.
#|
#|## 🆕 Розширення v2026-12-14.2
#|**Арена (вкладка 🎮)**: скрині, Hi-Lo, міни, краш, плінко, слоти, монетка, memory, тап-гонка, вікторина, зоопарк петів (пасивний дохід), батл-пас (30 рівнів), косметика (аватари/рамки), лотерея з призом із магазину, джекпот, PvP-дуелі, погодинний і VIP-бонуси, подарунки монет, рейтинги з тижневими нагородами, статистика.
#|**Гаманець RKIFY Pay (💳 у шапці)**: віртуальна картка (діє лише в боті, не банківська), 3D-анімація, поповнення через твої реквізити з підтвердженням, перекази між картками, виведення, заморожування, теми карток за VIP-рівнем, оплата замовлень з балансу.
#|**Маркет (🏪)**: гравці продають предмети Adopt Me/MM2 за реальні гроші (ескроу, комісія, модерація, спори, авто-завершення), **швидкий викуп** магазином за монети 🪙 або на баланс ₴.
#|**Апгрейдер ускладнено**: комісія 38%, макс. шанс 35%, «жар» (кожна перемога за добу множить шанс на 0.8), ліміт 3 перемоги/добу, штраф шансу для множників > ×10. Усе в адмінці → 🎰 Апгрейдер.
#|**Адмінка**: 💳 Vault (черга поповнень/виведень/оголошень/угод/викупів, корекція балансу, лотерея) і 🕹 Арена (всі налаштування). Команди бота: /arena /wallet /market, адмін: /vault, /addbal id сума.
#|**Важливо**: у «Арена → mk_shop_nick» вкажи свій нік у Roblox — туди гравці передають предмети на викуп. Кнопки адміну приходять у бот (✅/❌).
#|@@END
#|@@FILE shopbot/config.py
#|"""Налаштування проєкту. Значення беруться зі змінних середовища або з файлу .env"""
#|import os
#|from pathlib import Path
#|
#|BASE = Path(__file__).resolve().parent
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
#|import json
#|import time
#|import aiosqlite
#|
#|import config
#|import seed
#|import seed_extra  # noqa: F401  (підмішує додаткові налаштування й тексти в seed)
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
#|    orders_count INTEGER DEFAULT 0, spent REAL DEFAULT 0, ref_by INTEGER, roblox_nick TEXT DEFAULT '', upg_ok INTEGER DEFAULT 0, upg_banned INTEGER DEFAULT 0, sub_confirmed INTEGER DEFAULT 0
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
#|    created INTEGER, updated INTEGER, admin_note TEXT DEFAULT '', to_inv INTEGER DEFAULT 0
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
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER, name TEXT, photo TEXT DEFAULT '',
#|    game TEXT DEFAULT '', value REAL DEFAULT 0, status TEXT DEFAULT 'owned', source TEXT DEFAULT '',
#|    nick TEXT DEFAULT '', created INTEGER, updated INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS upgrades (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, stake TEXT, stake_value REAL, target_id INTEGER,
#|    target_name TEXT, target_value REAL, chance REAL, roll REAL, win INTEGER, server_seed TEXT, seed_hash TEXT,
#|    client_seed TEXT, nonce INTEGER, created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS restock_subs (user_id INTEGER, product_id INTEGER, created INTEGER, PRIMARY KEY (user_id, product_id));
#|CREATE INDEX IF NOT EXISTS idx_inv_user ON inventory(user_id, status);
#|CREATE INDEX IF NOT EXISTS idx_upg_user ON upgrades(user_id, created);
#|CREATE INDEX IF NOT EXISTS idx_products_game ON products(game, active);
#|CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
#|CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
#|"""
#|
#|
#|def now() -> int:
#|    return int(time.time())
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
#|    import engage            # ігровий шар: власні таблиці та колонки промокодів (безпечні міграції)
#|    await engage.migrate()
#|    await _seed()
#|    import vault, arcade    # розширення: гаманець/маркет та арена (власні таблиці й налаштування)
#|    await vault.migrate()
#|    await arcade.migrate()
#|    import pets             # пети, маркет, батли, реєстрація
#|    await pets.migrate()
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
#|async def _migrate():
#|    """Додає нові колонки до баз, створених старою версією."""
#|    for table, col, ddl in (("orders", "to_inv", "INTEGER DEFAULT 0"), ("users", "upg_ok", "INTEGER DEFAULT 0"),
#|                            ("users", "upg_banned", "INTEGER DEFAULT 0"),
#|                            ("users", "sub_confirmed", "INTEGER DEFAULT 0"),
#|                            ("users", "daily_ts", "INTEGER DEFAULT 0"), ("users", "ref_rewarded", "INTEGER DEFAULT 0")):
#|        cols = {r["name"] for r in await fetchall(f"PRAGMA table_info({table})")}
#|        if col not in cols:
#|            await _db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
#|    try:    # один відгук на замовлення (якщо в старій базі вже є дублі — індекс просто не створиться)
#|        await _db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_reviews_order ON reviews(order_id) WHERE order_id>0")
#|    except Exception:
#|        pass
#|    await _db.commit()
#|
#|
#|async def execute_rc(sql, params=()):
#|    """Виконує запит і повертає кількість змінених рядків."""
#|    cur = await _db.execute(sql, params)
#|    await _db.commit()
#|    return cur.rowcount
#|
#|
#|async def _seed():
#|    for k, v in seed.DEFAULT_SETTINGS.items():
#|        await _db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    for k, (grp, uk, ru) in seed.TEXTS.items():
#|        await _db.execute("INSERT OR IGNORE INTO texts(key,grp,uk,ru) VALUES(?,?,?,?)", (k, grp, uk, ru))
#|    await _db.commit()
#|    if not await fetchone("SELECT id FROM products LIMIT 1"):
#|        for i, p in enumerate(seed.DEMO_PRODUCTS):
#|            await _db.execute(
#|                "INSERT INTO products(game,category,name,desc_uk,desc_ru,price,old_price,rarity,variant,fly,ride,stock,hot,sort,created)"
#|                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (*p, i, now()))
#|        for i, b in enumerate(seed.DEMO_BANNERS):
#|            await _db.execute("INSERT INTO banners(emoji,title_uk,title_ru,text_uk,text_ru,link_game,sort) VALUES(?,?,?,?,?,?,?)", (*b, i))
#|        for i, p in enumerate(seed.DEMO_PAYMENTS):
#|            await _db.execute("INSERT INTO payments(title,details,note,sort) VALUES(?,?,?,?)", (*p, i))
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
#|# ───────────── мови (UK / RU можна вмикати й вимикати) ─────────────
#|async def enabled_langs() -> list:
#|    """Список увімкнених мов; хоча б одна завжди активна (за замовчуванням uk)."""
#|    s = await settings()
#|    out = [l for l in config.LANGS if s.get(f"lang_{l}_on", "1") == "1"]
#|    return out or ["uk"]
#|
#|
#|async def resolve_lang(lang) -> str:
#|    """Якщо мова вимкнена — default_lang (коли він увімкнений), інакше єдина/перша увімкнена."""
#|    en = await enabled_langs()
#|    if lang in en:
#|        return lang
#|    d = await setting("default_lang", "uk")
#|    return d if d in en else en[0]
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
#|async def t(key: str, lang: str = "uk", **kw) -> str:
#|    tx = await texts()
#|    lang = lang if lang in config.LANGS else "uk"
#|    s = tx[lang].get(key) or tx["uk"].get(key) or key
#|    try:
#|        return s.format(**kw) if kw else s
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
#|        fixed = await resolve_lang(u.get("lang"))
#|        if fixed != u.get("lang"):      # мову користувача вимкнено — автоматично переходимо на доступну
#|            await execute("UPDATE users SET lang=? WHERE id=?", (fixed, uid))
#|            u["lang"] = fixed
#|        return u, False
#|    lang = await resolve_lang(await setting("default_lang", "uk"))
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
#|async def set_lang(uid, lang) -> bool:
#|    if lang in await enabled_langs():
#|        await execute("UPDATE users SET lang=? WHERE id=?", (lang, uid))
#|        return True
#|    return False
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
#|async def list_users(q="", limit=100, offset=0):
#|    if q:
#|        like = f"%{q}%"
#|        return await fetchall("SELECT * FROM users WHERE username LIKE ? OR first_name LIKE ? OR CAST(id AS TEXT)=? ORDER BY last_seen DESC LIMIT ? OFFSET ?",
#|                              (like, like, q, limit, offset))
#|    return await fetchall("SELECT * FROM users ORDER BY last_seen DESC LIMIT ? OFFSET ?", (limit, offset))
#|
#|
#|async def all_user_ids(lang=None):
#|    return [r["id"] for r in await all_users_langs(lang)]
#|
#|
#|async def all_users_langs(lang=None):
#|    """Один запит: id та мова всіх не заблокованих користувачів."""
#|    if lang:
#|        return await fetchall("SELECT id, lang FROM users WHERE banned=0 AND lang=?", (lang,))
#|    return await fetchall("SELECT id, lang FROM users WHERE banned=0")
#|
#|
#|async def set_sub_confirmed(uid, v=1):
#|    await execute("UPDATE users SET sub_confirmed=? WHERE id=?", (1 if v else 0, uid))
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
#|    total = (await fetchone(f"SELECT COUNT(*) c FROM products{w}", args))["c"]
#|    rows = await fetchall(f"SELECT products.*, {RATING_COLS} FROM products{w} ORDER BY (stock=0) ASC, {order} LIMIT ? OFFSET ?", (*args, limit, offset))
#|    return rows, total
#|
#|
#|RATING_COLS = ("(SELECT ROUND(AVG(rating),1) FROM reviews r WHERE r.product_id=products.id AND r.visible=1) AS rating, "
#|               "(SELECT COUNT(*) FROM reviews r WHERE r.product_id=products.id AND r.visible=1) AS rev_n")
#|
#|
#|async def get_product(pid):
#|    return await fetchone(f"SELECT products.*, {RATING_COLS} FROM products WHERE id=?", (pid,))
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
#|        await execute(f"UPDATE products SET {sets} WHERE id=?", (*vals.values(), pid))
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
#|async def reserve_stock(pid, qty) -> bool:
#|    """Атомарно списує склад. Безліміт (stock<0) не чіпає. False, якщо не вистачає."""
#|    n = await execute_rc("UPDATE products SET stock=CASE WHEN stock<0 THEN stock ELSE stock-? END WHERE id=? AND (stock<0 OR stock>=?)",
#|                         (qty, pid, qty))
#|    return n == 1
#|
#|
#|async def release_stock(pid, qty):
#|    await execute("UPDATE products SET stock=stock+? WHERE id=? AND stock>=0", (qty, pid))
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
#|    return await fetchall("SELECT c.qty, p.* FROM cart c JOIN products p ON p.id=c.product_id WHERE c.user_id=? AND p.active=1 ORDER BY p.id", (uid,))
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
#|async def create_order_row(uid, items, subtotal, discount, total, promo, payment, nick, comment, source, to_inv=0) -> int:
#|    ts = now()
#|    return await execute(
#|        "INSERT INTO orders(user_id,items,subtotal,discount,total,promo,status,payment_id,payment_title,roblox_nick,comment,source,created,updated,to_inv)"
#|        " VALUES(?,?,?,?,?,?,'new',?,?,?,?,?,?,?,?)",
#|        (uid, json.dumps(items, ensure_ascii=False), subtotal, discount, total, promo or "",
#|         payment["id"], payment["title"], nick, comment or "", source, ts, ts, int(to_inv)))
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
#|        f"SELECT o.*, u.username, u.first_name FROM orders o LEFT JOIN users u ON u.id=o.user_id{w} ORDER BY o.id DESC LIMIT ? OFFSET ?",
#|        (*args, limit, offset))
#|    for o in rows:
#|        o["items"] = json.loads(o["items"] or "[]")
#|    return rows
#|
#|
#|async def update_order(oid, **fields):
#|    fields["updated"] = now()
#|    sets = ", ".join(f"{k}=?" for k in fields)
#|    await execute(f"UPDATE orders SET {sets} WHERE id=?", (*fields.values(), oid))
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
#|    # розширені поля (термін дії, лише перше замовлення, категорія, нагорода в ігрових ресурсах) — лише якщо передані
#|    ext = {k: d[k] for k in ("expires", "first_only", "category", "reward_kind", "reward_value") if k in d}
#|    if ext:
#|        sets = ", ".join(f"{k}=?" for k in ext)
#|        await execute(f"UPDATE promos SET {sets} WHERE code=?", (*ext.values(), code))
#|
#|
#|async def has_active_orders(uid) -> bool:
#|    return bool(await fetchone("SELECT 1 FROM orders WHERE user_id=? AND status NOT IN ('rejected','cancelled') LIMIT 1", (uid,)))
#|
#|
#|async def delete_promo(code):
#|    await execute("DELETE FROM promos WHERE code=?", (code,))
#|
#|
#|async def consume_promo(code) -> bool:
#|    """Атомарно використовує промокод (uses_left<0 = безліміт)."""
#|    n = await execute_rc(
#|        "UPDATE promos SET uses_left=CASE WHEN uses_left<0 THEN uses_left ELSE uses_left-1 END "
#|        "WHERE code=? COLLATE NOCASE AND active=1 AND (uses_left<0 OR uses_left>0)", (code,))
#|    if n == 1:
#|        await execute("UPDATE promos SET active=0 WHERE code=? COLLATE NOCASE AND uses_left=0", (code,))
#|    return n == 1
#|
#|
#|async def refund_promo(code):
#|    await execute("UPDATE promos SET uses_left=uses_left+1, active=CASE WHEN uses_left=0 THEN 1 ELSE active END "
#|                  "WHERE code=? COLLATE NOCASE AND uses_left>=0", (code,))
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
#|        await execute("UPDATE banners SET emoji=?,title_uk=?,title_ru=?,text_uk=?,text_ru=?,link_game=?,active=?,sort=? WHERE id=?", (*vals, d["id"]))
#|        return d["id"]
#|    return await execute("INSERT INTO banners(emoji,title_uk,title_ru,text_uk,text_ru,link_game,active,sort) VALUES(?,?,?,?,?,?,?,?)", vals)
#|
#|
#|async def delete_banner(bid):
#|    await execute("DELETE FROM banners WHERE id=?", (bid,))
#|
#|
#|# ───────────── відгуки, логи, статистика ─────────────
#|async def add_review(uid, pid, oid, rating, text) -> bool:
#|    """Зберігає відгук (visible=1). Один відгук на замовлення: повторний повертає False."""
#|    n = await execute_rc(
#|        "INSERT INTO reviews(user_id,product_id,order_id,rating,text,created,visible) "
#|        "SELECT ?,?,?,?,?,?,1 WHERE NOT EXISTS (SELECT 1 FROM reviews WHERE order_id=? AND ?>0)",
#|        (uid, pid, oid, max(1, min(5, int(rating))), (text or "")[:500], now(), oid, oid))
#|    return n == 1
#|
#|
#|async def user_reviews(uid, limit=20):
#|    return await fetchall(
#|        "SELECT r.id, r.rating, r.text, r.created, r.order_id, r.visible, p.name AS product FROM reviews r "
#|        "LEFT JOIN products p ON p.id=r.product_id WHERE r.user_id=? ORDER BY r.id DESC LIMIT ?", (uid, limit))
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
#|        f"SELECT r.*, u.first_name, u.username FROM reviews r LEFT JOIN users u ON u.id=r.user_id{w} ORDER BY r.id DESC LIMIT ?",
#|        (*args, limit))
#|
#|
#|async def review_exists(order_id) -> bool:
#|    return bool(await fetchone("SELECT 1 FROM reviews WHERE order_id=?", (order_id,)))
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
#|        "users": (await fetchone("SELECT COUNT(*) c FROM users"))["c"],
#|        "users_today": (await fetchone("SELECT COUNT(*) c FROM users WHERE joined>?", (day,)))["c"],
#|        "products": (await fetchone("SELECT COUNT(*) c FROM products"))["c"],
#|        "out_of_stock": (await fetchone("SELECT COUNT(*) c FROM products WHERE stock=0"))["c"],
#|        "orders": (await fetchone("SELECT COUNT(*) c FROM orders"))["c"],
#|        "revenue": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok}"))["s"],
#|        "revenue_week": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (week,)))["s"],
#|        "revenue_today": (await fetchone(f"SELECT COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>?", (day,)))["s"],
#|        "by_status": {r["status"]: r["c"] for r in await fetchall("SELECT status, COUNT(*) c FROM orders GROUP BY status")},
#|        "top": await fetchall("SELECT id,name,game,sold,views FROM products ORDER BY sold DESC, views DESC LIMIT 5"),
#|        "by_game": await fetchall("SELECT game, COUNT(*) c, COALESCE(SUM(stock),0) stock FROM products GROUP BY game"),
#|    }
#|    days = []
#|    for i in range(6, -1, -1):
#|        a = now() - (i + 1) * 86400
#|        b = now() - i * 86400
#|        r = await fetchone(f"SELECT COUNT(*) c, COALESCE(SUM(total),0) s FROM orders WHERE {ok} AND created>? AND created<=?", (a, b))
#|        days.append({"orders": r["c"], "sum": r["s"]})
#|    s["days"] = days
#|    return s
#|
#|
#|# ───────────── «повідомити про появу» ─────────────
#|async def restock_has(uid, pid) -> bool:
#|    return bool(await fetchone("SELECT 1 FROM restock_subs WHERE user_id=? AND product_id=?", (uid, pid)))
#|
#|
#|async def restock_toggle(uid, pid) -> bool:
#|    """True — підписано, False — підписку знято."""
#|    if await restock_has(uid, pid):
#|        await execute("DELETE FROM restock_subs WHERE user_id=? AND product_id=?", (uid, pid))
#|        return False
#|    await execute("INSERT OR IGNORE INTO restock_subs(user_id,product_id,created) VALUES(?,?,?)", (uid, pid, now()))
#|    return True
#|
#|
#|async def restock_due():
#|    """Підписки на товари, які знову є в наявності (stock != 0)."""
#|    return await fetchall(
#|        "SELECT s.user_id, s.product_id, p.name, p.game, u.lang FROM restock_subs s JOIN products p ON p.id=s.product_id "
#|        "LEFT JOIN users u ON u.id=s.user_id WHERE p.stock<>0 AND p.active=1 ORDER BY s.created LIMIT 200")
#|
#|
#|async def restock_done(uid, pid):
#|    await execute("DELETE FROM restock_subs WHERE user_id=? AND product_id=?", (uid, pid))
#|
#|
#|# ───────────── реферали та щоденний бонус ─────────────
#|async def ref_stats(uid) -> dict:
#|    r = await fetchone("SELECT COUNT(*) n, COALESCE(SUM(ref_rewarded),0) b FROM users WHERE ref_by=?", (uid,))
#|    return {"invited": r["n"], "buyers": int(r["b"])}
#|
#|
#|async def ref_reward_cas(invitee) -> int:
#|    """Атомарно позначає, що нагороду за першу покупку друга вже видано."""
#|    return await execute_rc("UPDATE users SET ref_rewarded=1 WHERE id=? AND ref_by IS NOT NULL AND COALESCE(ref_rewarded,0)=0", (invitee,))
#|
#|
#|async def daily_claim_cas(uid, ts) -> int:
#|    """Атомарно фіксує отримання бонусу, якщо з попереднього минуло ≥ 24 год."""
#|    return await execute_rc("UPDATE users SET daily_ts=? WHERE id=? AND COALESCE(daily_ts,0)<=?", (ts, uid, ts - 86400))
#|
#|
#|# ───────────── інвентар та апгрейдер ─────────────
#|async def inv_add(uid, p: dict, source="") -> int:
#|    ts = now()
#|    return await execute(
#|        "INSERT INTO inventory(user_id,product_id,name,photo,game,value,status,source,created,updated) VALUES(?,?,?,?,?,?,'owned',?,?,?)",
#|        (uid, p.get("id"), p.get("name"), p.get("photo", ""), p.get("game", ""), float(p.get("value", p.get("price", 0))), source, ts, ts))
#|
#|
#|async def inv_list(uid, statuses=("owned", "claim")):
#|    ph = ",".join("?" * len(statuses))
#|    return await fetchall(f"SELECT * FROM inventory WHERE user_id=? AND status IN ({ph}) ORDER BY value DESC, id DESC", (uid, *statuses))
#|
#|
#|async def inv_get(ids, uid, status="owned"):
#|    if not ids:
#|        return []
#|    ph = ",".join("?" * len(ids))
#|    return await fetchall(f"SELECT * FROM inventory WHERE id IN ({ph}) AND user_id=? AND status=?", (*ids, uid, status))
#|
#|
#|async def inv_one(iid):
#|    return await fetchone("SELECT * FROM inventory WHERE id=?", (iid,))
#|
#|
#|async def inv_move(iid, frm, to, uid=None, nick=None):
#|    sql, args = "UPDATE inventory SET status=?, updated=?", [to, now()]
#|    if nick is not None:
#|        sql += ", nick=?"; args.append(nick)
#|    sql += " WHERE id=? AND status=?"; args += [iid, frm]
#|    if uid is not None:
#|        sql += " AND user_id=?"; args.append(uid)
#|    return await execute_rc(sql, args)
#|
#|
#|async def upg_insert(d: dict) -> int:
#|    return await execute(
#|        "INSERT INTO upgrades(user_id,stake,stake_value,target_id,target_name,target_value,chance,roll,win,server_seed,seed_hash,client_seed,nonce,created)"
#|        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
#|        (d["user_id"], d["stake"], d["stake_value"], d["target_id"], d["target_name"], d["target_value"], d["chance"], d["roll"],
#|         int(d["win"]), d["server_seed"], d["seed_hash"], d["client_seed"], d["nonce"], now()))
#|
#|
#|async def upg_count(uid, since=0):
#|    return (await fetchone("SELECT COUNT(*) c FROM upgrades WHERE user_id=? AND created>=?", (uid, since)))["c"]
#|
#|
#|async def upg_history(uid, limit=30):
#|    return await fetchall("SELECT * FROM upgrades WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|
#|
#|async def upg_feed(limit=15):
#|    return await fetchall("SELECT u.*, us.first_name FROM upgrades u LEFT JOIN users us ON us.id=u.user_id ORDER BY u.id DESC LIMIT ?", (limit,))
#|
#|
#|async def upg_top(limit=10):
#|    return await fetchall(
#|        "SELECT u.*, us.first_name FROM upgrades u LEFT JOIN users us ON us.id=u.user_id WHERE u.win=1 ORDER BY u.target_value DESC LIMIT ?", (limit,))
#|
#|
#|async def upg_user_stats(uid):
#|    r = await fetchone("SELECT COUNT(*) n, COALESCE(SUM(win),0) w, COALESCE(SUM(stake_value),0) st, COALESCE(SUM(CASE WHEN win=1 THEN target_value ELSE 0 END),0) won FROM upgrades WHERE user_id=?", (uid,))
#|    return r
#|
#|
#|async def upg_admin_stats():
#|    r = await fetchone("SELECT COUNT(*) n, COALESCE(SUM(win),0) w, COALESCE(SUM(stake_value),0) staked, COALESCE(SUM(CASE WHEN win=1 THEN target_value ELSE 0 END),0) paid FROM upgrades")
#|    r["claims"] = (await fetchone("SELECT COUNT(*) c FROM inventory WHERE status='claim'"))["c"]
#|    return r
#|
#|
#|async def upg_admin_history(limit=60):
#|    return await fetchall("SELECT u.*, us.first_name, us.username FROM upgrades u LEFT JOIN users us ON us.id=u.user_id ORDER BY u.id DESC LIMIT ?", (limit,))
#|
#|
#|async def inv_claims():
#|    return await fetchall("SELECT i.*, us.first_name, us.username FROM inventory i LEFT JOIN users us ON us.id=i.user_id WHERE i.status='claim' ORDER BY i.updated")
#|
#|
#|async def inv_claim_full(iid):
#|    return await fetchone("SELECT i.*, us.first_name, us.username FROM inventory i LEFT JOIN users us ON us.id=i.user_id WHERE i.id=?", (iid,))
#|
#|
#|async def set_upg_ok(uid):
#|    await execute("UPDATE users SET upg_ok=1 WHERE id=?", (uid,))
#|
#|
#|async def set_upg_banned(uid, v):
#|    await execute("UPDATE users SET upg_banned=? WHERE id=?", (1 if v else 0, uid))
#|@@END
#|@@FILE shopbot/services.py
#|"""Бізнес-логіка, спільна для бота та веб-API: замовлення, ціни, сповіщення, розсилка."""
#|import asyncio
#|import html
#|import json
#|import logging
#|import os
#|import random
#|import re
#|import string
#|import time
#|
#|from aiogram import Bot
#|from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
#|from aiogram.types import FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup
#|
#|import config
#|import db
#|
#|log = logging.getLogger("services")
#|
#|ACTIVE_STATUSES = ("new", "checking", "paid")
#|DEAD_STATUSES = ("rejected", "cancelled")
#|# дозволені переходи статусів замовлення (захист від випадкових/дублюючих змін)
#|ALLOWED = {
#|    "new": {"checking", "paid", "rejected", "cancelled"},
#|    "checking": {"new", "paid", "rejected", "cancelled"},
#|    "paid": {"checking", "done", "rejected", "cancelled"},
#|    "done": {"rejected", "cancelled"},
#|    "rejected": {"new", "checking", "paid"},
#|    "cancelled": {"new", "checking", "paid"},
#|}
#|_user_locks: dict[int, asyncio.Lock] = {}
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
#|def _f(v, d=0.0) -> float:
#|    try:
#|        return float(v)
#|    except (TypeError, ValueError):
#|        return d
#|
#|
#|def vip_info(s: dict, user: dict | None) -> dict:
#|    """VIP / постійний покупець: за сумою витрат або кількістю виконаних замовлень (налаштовується в адмінці)."""
#|    info = {"on": s.get("vip_on") == "1", "is_vip": False, "percent": 0.0, "spent_left": 0.0, "orders_left": 0}
#|    if not info["on"] or not user:
#|        return info
#|    pct = max(0.0, min(_f(s.get("vip_percent")), 90.0))
#|    need_sp, need_n = _f(s.get("vip_spent")), int(_f(s.get("vip_orders")))
#|    spent, n = _f(user.get("spent")), int(user.get("orders_count") or 0)
#|    ok_sp = need_sp > 0 and spent >= need_sp
#|    ok_n = need_n > 0 and n >= need_n
#|    info["percent"] = pct
#|    info["is_vip"] = bool(pct and (ok_sp or ok_n))
#|    info["spent_left"] = round(max(0.0, need_sp - spent), 2) if need_sp > 0 else 0.0
#|    info["orders_left"] = max(0, need_n - n) if need_n > 0 else 0
#|    return info
#|
#|
#|async def calc_totals(rows: list[dict], promo_code: str = "", user: dict | None = None) -> dict:
#|    """rows — товари з полем qty. Повертає суми, промокод і VIP-знижку (user — для автознижки постійного покупця)."""
#|    subtotal = sum(float(r["price"]) * int(r["qty"]) for r in rows)
#|    promo_disc, promo, promo_ok = 0.0, None, False
#|    if promo_code:
#|        promo = await db.get_promo(promo_code)
#|        if promo and promo["uses_left"] != 0 and subtotal >= float(promo["min_total"] or 0) and not promo.get("reward_kind"):
#|            exp = int(promo.get("expires") or 0)
#|            cat = (promo.get("category") or "").strip()
#|            base = subtotal if not cat else sum(float(r["price"]) * int(r["qty"]) for r in rows if cat in (r.get("category"), r.get("game")))
#|            if exp and exp < db.now():
#|                promo_ok = False                                  # термін дії минув
#|            elif promo.get("first_only") and (not user or int(user.get("orders_count") or 0) > 0 or await db.has_active_orders(user["id"])):
#|                promo_ok = False                                  # лише для першого замовлення
#|            elif base > 0:
#|                promo_ok = True
#|                promo_disc = base * float(promo["percent"] or 0) / 100 + float(promo["fixed"] or 0)
#|                promo_disc = round(min(promo_disc, base), 2)
#|    vip = vip_info(await db.settings(), user)
#|    vip_pct = vip["percent"] if vip["is_vip"] else 0.0
#|    vip_disc = round(subtotal * vip_pct / 100, 2)
#|    discount = round(min(promo_disc + vip_disc, subtotal), 2)
#|    return {"subtotal": round(subtotal, 2), "discount": discount, "total": round(subtotal - discount, 2),
#|            "promo": promo["code"] if promo_ok else "", "promo_ok": promo_ok,
#|            "vip_percent": vip_pct, "vip_discount": min(vip_disc, discount)}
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
#|                       comment: str = "", source: str = "bot", to_inv: int = 0):
#|    """Створює замовлення з кошика користувача. Повертає (order, error_key).
#|    Захист від подвійного кліку: одночасний другий запит від того ж користувача відхиляється (dup_order)."""
#|    lock = _user_locks.setdefault(user["id"], asyncio.Lock())
#|    if lock.locked():
#|        return None, "dup_order"
#|    async with lock:
#|        return await _create_order(bot, user, nick, payment_id, promo_code, comment, source, to_inv)
#|
#|
#|async def _create_order(bot: Bot, user: dict, nick: str, payment_id: int, promo_code: str = "",
#|                        comment: str = "", source: str = "bot", to_inv: int = 0):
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
#|    totals = await calc_totals(rows, promo_code, user)
#|    min_order = float(s.get("min_order") or 0)
#|    if totals["total"] < min_order:
#|        return None, "min_order_err"
#|    items = [{"id": r["id"], "name": r["name"], "game": r["game"], "qty": r["qty"], "price": r["price"],
#|              "variant": r["variant"], "fly": r["fly"], "ride": r["ride"]} for r in rows]
#|    # атомарне резервування складу: два одночасні замовлення не загонять stock у мінус
#|    reserved = []
#|    for r in rows:
#|        if await db.reserve_stock(r["id"], r["qty"]):
#|            reserved.append(r)
#|        else:
#|            for x in reserved:
#|                await db.release_stock(x["id"], x["qty"])
#|            return None, "stock_err"
#|    if totals["promo"] and not await db.consume_promo(totals["promo"]):
#|        for x in reserved:
#|            await db.release_stock(x["id"], x["qty"])
#|        return None, "promo_bad"
#|    try:
#|        oid = await db.create_order_row(user["id"], items, totals["subtotal"], totals["discount"], totals["total"],
#|                                        totals["promo"], pay, nick, comment, source, 1 if (to_inv and s.get("upg_on") == "1") else 0)
#|    except Exception:
#|        for x in reserved:
#|            await db.release_stock(x["id"], x["qty"])
#|        if totals["promo"]:
#|            await db.refund_promo(totals["promo"])
#|        raise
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
#|async def order_text(order: dict, lang: str = "uk", detailed: bool = False) -> str:
#|    """Картка замовлення. detailed=True додає оплату, коментар, промокод/знижку, дату, чек і причину відхилення."""
#|    c = await cur()
#|    tx = lambda k, **kw: db.t(k, lang, **kw)
#|    status = await tx("status_" + order["status"])
#|    parts = [f"<b>№{order['id']}</b> · {status}", items_text(order)]
#|    if order["discount"]:
#|        label = await tx("discount")
#|        if order.get("promo"):
#|            label += f" ({esc(order['promo'])})"
#|        parts.append(f"{label}: -{money(order['discount'], c)}")
#|    parts.append(f"<b>{await tx('total')}: {money(order['total'], c)}</b>")
#|    parts.append(f"Roblox: <code>{esc(order['roblox_nick'])}</code>")
#|    note = (order.get("admin_note") or "").strip()
#|    if note and note != "timeout" and order["status"] in DEAD_STATUSES:
#|        parts.append(f"❗ {await tx('ord_reason')}: {esc(note)}")
#|    if detailed:
#|        parts.append(f"💳 {await tx('ord_payment')}: {esc(order['payment_title'])}")
#|        if order.get("comment"):
#|            parts.append(f"💬 {await tx('ord_comment')}: {esc(order['comment'])}")
#|        if order.get("promo"):
#|            parts.append(f"🏷 {await tx('ord_promo')}: {esc(order['promo'])}")
#|        parts.append(f"🕒 {await tx('ord_date')}: {time.strftime('%d.%m.%Y %H:%M', time.localtime(order['created']))}")
#|        if order.get("receipt"):
#|            parts.append(f"🧾 {await tx('ord_receipt')}")
#|        if order.get("to_inv"):
#|            parts.append(await tx("ord_inv"))
#|    return "\n".join(parts)
#|
#|
#|def admin_order_kb(order: dict, user: dict | None = None) -> InlineKeyboardMarkup:
#|    oid = order["id"]
#|    rows = []
#|    if order["status"] in ("new", "checking"):
#|        rows.append([InlineKeyboardButton(text="✅ Підтвердити оплату", callback_data=f"oa:ok:{oid}"),
#|                     InlineKeyboardButton(text="❌ Відхилити", callback_data=f"oa:rej:{oid}")])
#|    if order["status"] == "paid":
#|        rows.append([InlineKeyboardButton(text="📦 Видано", callback_data=f"oa:done:{oid}"),
#|                     InlineKeyboardButton(text="❌ Відхилити", callback_data=f"oa:rej:{oid}")])
#|    if order.get("receipt"):
#|        rows.append([InlineKeyboardButton(text="🧾 Показати чек", callback_data=f"oa:rc:{oid}")])
#|    contact = [InlineKeyboardButton(text="💬 Написати клієнту", url=f"tg://user?id={order['user_id']}")]
#|    uname = ((user or {}).get("username") or "").lstrip("@")
#|    if uname:
#|        contact.append(InlineKeyboardButton(text=f"@{uname}", url=f"https://t.me/{uname}"))
#|    rows.append(contact)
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
#|    text += f"\n📲 {order['source']}" + ("\n📥 В інвентар (апгрейдер)" if order.get("to_inv") else "")
#|    if order.get("receipt"):
#|        text += "\n🧾 Чек отримано"
#|    note = (order.get("admin_note") or "").strip()
#|    if note and note != "timeout" and order["status"] in DEAD_STATUSES:
#|        text += f"\n❗ Причина: {esc(note)}"
#|    if extra:
#|        text += f"\n{extra}"
#|    try:
#|        await bot.send_message(config.ADMIN_ID, text, reply_markup=admin_order_kb(order, user))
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
#|def rate_kb(oid: int) -> InlineKeyboardMarkup:
#|    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f"⭐ {i}", callback_data=f"rate:{oid}:{i}")
#|                                                  for i in range(1, 6)]])
#|
#|
#|async def send_receipt(bot: Bot, chat_id: int, order: dict) -> bool:
#|    """Пересилає збережений чек (фото / файл / текст) у чат. Підтримує старий формат без префікса."""
#|    r = (order.get("receipt") or "").strip()
#|    if not r:
#|        return False
#|    cap = f"🧾 Чек до замовлення №{order['id']}"
#|    try:
#|        if r.startswith("p:"):
#|            await bot.send_photo(chat_id, r[2:], caption=cap)
#|        elif r.startswith("d:"):
#|            await bot.send_document(chat_id, r[2:], caption=cap)
#|        elif r.startswith("t:"):
#|            await bot.send_message(chat_id, f"{cap}\n\n{esc(r[2:])}")
#|        else:
#|            try:
#|                await bot.send_photo(chat_id, r, caption=cap)
#|            except Exception:
#|                try:
#|                    await bot.send_document(chat_id, r, caption=cap)
#|                except Exception:
#|                    await bot.send_message(chat_id, f"{cap}\n\n{esc(r)}")
#|        return True
#|    except Exception as e:
#|        log.warning("send_receipt failed: %s", e)
#|        return False
#|
#|
#|async def set_status(bot: Bot, oid: int, new: str, actor: int, note: str = "") -> tuple[dict | None, str | None]:
#|    """Єдина точка зміни статусу: перевірка переходів, CAS проти подвійного кліку, повернення складу/промокоду,
#|    лічильники, сповіщення клієнту (причина відхилення, видача + кнопки оцінки), нагорода за реферала."""
#|    order = await db.get_order(oid)
#|    if not order:
#|        return None, "not_found"
#|    old = order["status"]
#|    if old == new:
#|        return order, None
#|    if new not in ALLOWED.get(old, set()):
#|        return order, "bad_transition"
#|    paid_states = ("paid", "done")
#|    dead_states = DEAD_STATUSES
#|    # повернення з відхиленого/скасованого: спершу атомарно резервуємо склад і промокод
#|    reserved = []
#|    promo_taken = False
#|    if old in dead_states and new not in dead_states:
#|        for it in order["items"]:
#|            if await db.reserve_stock(it["id"], it["qty"]):
#|                reserved.append(it)
#|            else:
#|                for x in reserved:
#|                    await db.release_stock(x["id"], x["qty"])
#|                return order, "stock_err"
#|        if order["promo"]:
#|            promo_taken = await db.consume_promo(order["promo"])
#|    # CAS: статус змінюється лише якщо його ще ніхто не змінив (захист від подвійного кліку)
#|    if await db.execute_rc("UPDATE orders SET status=?, updated=? WHERE id=? AND status=?", (new, db.now(), oid, old)) != 1:
#|        for x in reserved:
#|            await db.release_stock(x["id"], x["qty"])
#|        if promo_taken:
#|            await db.refund_promo(order["promo"])
#|        return await db.get_order(oid), "conflict"
#|    if new in dead_states and old not in dead_states:
#|        for it in order["items"]:
#|            await db.release_stock(it["id"], it["qty"])
#|        if order["promo"]:
#|            await db.refund_promo(order["promo"])
#|        if old in paid_states:
#|            try:
#|                import engage
#|                await engage.revoke_order(oid)          # зняти монети/XP, видані за це замовлення
#|            except Exception as e:
#|                log.warning("revoke_order failed: %s", e)
#|            for it in order["items"]:
#|                await db.execute("UPDATE products SET sold=MAX(0,sold-?) WHERE id=?", (it["qty"], it["id"]))
#|            await db.execute("UPDATE users SET orders_count=MAX(0,orders_count-1), spent=MAX(0,spent-?) WHERE id=?",
#|                             (order["total"], order["user_id"]))
#|    if new in paid_states and old not in paid_states:
#|        for it in order["items"]:
#|            await db.execute("UPDATE products SET sold=sold+? WHERE id=?", (it["qty"], it["id"]))
#|        await db.execute("UPDATE users SET orders_count=orders_count+1, spent=spent+? WHERE id=?",
#|                         (order["total"], order["user_id"]))
#|    if note:
#|        await db.update_order(oid, admin_note=note)
#|    elif new not in dead_states:
#|        await db.update_order(oid, admin_note="")     # стара причина відхилення більше не актуальна
#|    await db.log(actor, "order_status", f"#{oid} {old}->{new}")
#|    order = await db.get_order(oid)
#|    user = await db.get_user(order["user_id"]) or {}
#|    lang = user.get("lang", "uk")
#|    msg, markup = None, None
#|    if new == "paid" and old not in paid_states and order.get("to_inv"):
#|        for it in order["items"]:
#|            p = await db.get_product(it["id"]) or {}
#|            for _ in range(int(it["qty"])):
#|                await db.inv_add(order["user_id"], {"id": it["id"], "name": it["name"], "photo": p.get("photo", ""),
#|                                                    "game": it.get("game", ""), "value": it["price"]}, f"order#{oid}")
#|        await db.update_order(oid, status="done")
#|        order = await db.get_order(oid)
#|        msg = await db.t("bot_inv_deposited", lang, id=oid)
#|        if not await db.review_exists(oid):
#|            markup = rate_kb(oid)
#|    elif new == "paid":
#|        msg = await db.t("bot_order_confirmed", lang, id=oid, nick=esc(order["roblox_nick"]))
#|    elif new == "done":
#|        msg = await db.t("bot_order_done", lang, id=oid)
#|        if not await db.review_exists(oid):
#|            markup = rate_kb(oid)
#|    elif new == "rejected":
#|        reason = f"\n❗ {await db.t('ord_reason', lang)}: {esc(note)}" if note else ""
#|        msg = await db.t("bot_order_rejected", lang, id=oid, note=reason)
#|    elif new == "cancelled" and actor == config.ADMIN_ID and note != "timeout":
#|        reason = f"\n❗ {await db.t('ord_reason', lang)}: {esc(note)}" if note else ""
#|        msg = await db.t("bot_order_cancelled_admin", lang, id=oid, note=reason)
#|    if msg:
#|        try:
#|            await bot.send_message(order["user_id"], msg, reply_markup=markup)
#|        except Exception as e:
#|            log.warning("notify user failed: %s", e)
#|    if new in paid_states and old not in paid_states:
#|        await ref_reward(bot, order["user_id"])
#|        try:
#|            import engage
#|            await engage.on_order_paid(bot, order)      # монети + XP + прогрес квестів/ачівок
#|        except Exception as e:
#|            log.warning("engage.on_order_paid failed: %s", e)
#|    return order, None
#|
#|
#|# ───────────── реферали, щоденний бонус ─────────────
#|async def ref_reward(bot: Bot, uid: int):
#|    """Нагорода запрошувачу за першу оплачену покупку друга: одноразовий промокод (ref_percent) + лог."""
#|    s = await db.settings()
#|    if s.get("ref_on") != "1":
#|        return
#|    u = await db.get_user(uid)
#|    if not u or not u.get("ref_by"):
#|        return
#|    if await db.ref_reward_cas(uid) != 1:
#|        return
#|    ref = await db.get_user(u["ref_by"])
#|    await db.log(u["ref_by"], "ref_reward", f"друг {uid}")
#|    pct = max(0.0, min(_f(s.get("ref_percent")), 90.0))
#|    if not ref or pct <= 0:
#|        return
#|    code = "REF" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
#|    await db.save_promo({"code": code, "percent": pct, "fixed": 0, "uses_left": 1, "min_total": 0, "active": 1})
#|    try:
#|        await bot.send_message(ref["id"], await db.t("bot_ref_reward", ref.get("lang", "uk"), p=f"{pct:g}", code=code))
#|    except Exception as e:
#|        log.warning("ref reward notify failed: %s", e)
#|
#|
#|async def daily_state(uid: int) -> dict:
#|    s = await db.settings()
#|    u = await db.get_user(uid) or {}
#|    on = s.get("daily_on") == "1"
#|    left = max(0, int(u.get("daily_ts") or 0) + 86400 - db.now())
#|    return {"on": on, "left": left, "ready": on and left == 0, "name": s.get("daily_name") or "Бонус"}
#|
#|
#|async def daily_claim(user: dict):
#|    """Щоденний бонус раз на 24 години. Повертає (дані, None) або (дані, ключ_помилки)."""
#|    s = await db.settings()
#|    if s.get("daily_on") != "1":
#|        return None, "daily_off"
#|    if await db.daily_claim_cas(user["id"], db.now()) != 1:
#|        return {"left": (await daily_state(user["id"]))["left"]}, "daily_wait"
#|    value = _f(s.get("daily_value"))
#|    pid = int(_f(s.get("daily_product_id")))
#|    p = await db.get_product(pid) if pid > 0 else None
#|    if p:
#|        item = {"id": p["id"], "name": p["name"], "photo": p.get("photo", ""), "game": p.get("game", ""),
#|                "value": value if value > 0 else p["price"]}
#|    else:
#|        item = {"id": None, "name": s.get("daily_name") or "Бонус", "photo": "", "game": "", "value": value}
#|    if item["value"] <= 0:
#|        item["value"] = 1
#|    await db.inv_add(user["id"], item, "daily")
#|    await db.log(user["id"], "daily_bonus", f"{item['name']} {item['value']:g}")
#|    return {"name": item["name"], "value": f"{item['value']:g}"}, None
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
#|async def restock_loop(bot: Bot):
#|    """Автосповіщення «повідомити про появу»: щойно stock стає > 0 (з адмінки, бота, повернення замовлення) — шле підписникам."""
#|    while True:
#|        try:
#|            if await db.setting("restock_on", "1") == "1":
#|                for r in await db.restock_due():
#|                    lang = await db.resolve_lang(r.get("lang") or "uk")
#|                    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
#|                        text=await db.t("bot_open_product", lang), callback_data=f"pr:{r['product_id']}:{r['game']}:0")]])
#|                    try:
#|                        await bot.send_message(r["user_id"], await db.t("bot_restock_msg", lang, name=esc(r["name"])), reply_markup=kb)
#|                    except TelegramRetryAfter as e:
#|                        await asyncio.sleep(float(e.retry_after) + 0.5)
#|                        continue            # підписку не видаляємо — спробуємо ще раз на наступному колі
#|                    except Exception:
#|                        pass                # користувач заблокував бота — просто прибираємо підписку
#|                    await db.restock_done(r["user_id"], r["product_id"])
#|                    await asyncio.sleep(0.05)
#|        except Exception as e:
#|            log.exception("restock_loop: %s", e)
#|        await asyncio.sleep(20)
#|
#|
#|def photo_input(photo: str):
#|    """URL / file_id → як є; /uploads/... → локальний файл через FSInputFile (None, якщо файлу немає)."""
#|    photo = (photo or "").strip()
#|    if not photo:
#|        return None
#|    if photo.startswith("/uploads/"):
#|        f = config.UPLOAD_DIR / os.path.basename(photo.split("/uploads/", 1)[1])
#|        return FSInputFile(f) if f.is_file() else None
#|    return photo
#|
#|
#|async def broadcast(bot: Bot, text_uk: str, text_ru: str = "", only_lang: str | None = None, photo: str = "") -> dict:
#|    """Розсилка. Аудиторія: усі / лише uk / лише ru. Текст за мовою користувача (text_ru не підміняється text_uk-ом,
#|    якщо заданий). Фото: URL, file_id або локальний /uploads/... (після першої відправки береться file_id)."""
#|    users = await db.all_users_langs(only_lang)
#|    media = photo_input(photo)
#|    ok = fail = blocked = 0
#|    for u in users:
#|        text = text_ru if (u["lang"] == "ru" and text_ru) else text_uk
#|        for _ in range(3):
#|            try:
#|                if media is not None:
#|                    if len(text) <= 1024:
#|                        msg = await bot.send_photo(u["id"], media, caption=text)
#|                    else:
#|                        msg = await bot.send_photo(u["id"], media)
#|                        await bot.send_message(u["id"], text)
#|                    if isinstance(media, FSInputFile) and getattr(msg, "photo", None):
#|                        media = msg.photo[-1].file_id
#|                else:
#|                    await bot.send_message(u["id"], text)
#|                ok += 1
#|                break
#|            except TelegramRetryAfter as e:
#|                await asyncio.sleep(float(e.retry_after) + 0.5)
#|            except TelegramForbiddenError:          # користувач заблокував бота
#|                blocked += 1
#|                break
#|            except TelegramBadRequest:
#|                fail += 1
#|                break
#|            except Exception:
#|                fail += 1
#|                break
#|        else:
#|            fail += 1
#|        await asyncio.sleep(0.05)
#|    result = {"ok": ok, "fail": fail, "blocked": blocked, "total": len(users), "ts": db.now()}
#|    await db.set_settings({"last_broadcast": json.dumps(result)})
#|    return result
#|
#|
#|# ───────────── обовʼязкова підписка ─────────────
#|_sub_cache: dict[int, float] = {}
#|_USERNAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{3,31}$")
#|_NOT_CHANNEL = {"c", "joinchat", "addstickers", "share", "proxy", "socks", "iv", "login", "boost", "addlist", "m"}
#|
#|
#|def sub_cache_clear(uid: int):
#|    _sub_cache.pop(uid, None)
#|
#|
#|async def sub_channels() -> list[dict]:
#|    s = await db.settings()
#|    if s.get("sub_check_on") != "1":
#|        return []
#|    try:
#|        data = json.loads(s.get("sub_channels") or "[]")
#|    except ValueError:
#|        return []
#|    return [c for c in data if isinstance(c, dict) and c.get("url")] if isinstance(data, list) else []
#|
#|
#|def sub_target(c: dict):
#|    """Що передати в bot.get_chat_member: int (-100…), '@username' або None, якщо перевірити неможливо
#|    (приватний /c/ чи інвайт +…, бот, невалідне посилання) — тоді працює підтвердження кнопкою."""
#|    raw = str(c.get("chat_id") or "").strip()
#|    if raw:
#|        if re.fullmatch(r"-?\d{5,}", raw):
#|            return int(raw)
#|        name = raw.lstrip("@")
#|        return "@" + name if _USERNAME.match(name) else None
#|    url = str(c.get("url") or "").strip()
#|    name = ""
#|    if url.startswith("@"):
#|        name = url[1:]
#|    else:
#|        m = re.match(r"^(?:https?://)?(?:www\.)?(?:t|telegram)\.(?:me|dog)/([^?#]+)", url, re.I)
#|        if m:
#|            parts = [x for x in m.group(1).split("/") if x]
#|            if parts and parts[0].lower() == "s" and len(parts) > 1:      # t.me/s/channel — веб-перегляд каналу
#|                parts = parts[1:]
#|            if parts and parts[0].lower() not in _NOT_CHANNEL and not parts[0].startswith("+"):
#|                name = parts[0]
#|        else:
#|            m = re.match(r"^tg://resolve\?domain=([A-Za-z0-9_]+)", url, re.I)
#|            if m:
#|                name = m.group(1)
#|    if not _USERNAME.match(name) or name.lower().endswith("bot"):
#|        return None
#|    return "@" + name
#|
#|
#|def sub_public(chans: list[dict]) -> list[dict]:
#|    """Список для відповіді API (Mini App показує кнопки каналів/ботів)."""
#|    return [{"title": (c.get("title") or c["url"])[:60], "url": c["url"]} for c in chans]
#|
#|
#|async def sub_missing(bot: Bot, user: dict) -> list[dict]:
#|    """Канали/боти, умови яких користувач ще не виконав. Порожній список = доступ дозволено.
#|    Канали з визначеним @username/chat_id перевіряються через get_chat_member завжди (підтвердження кнопкою їх не обходить);
#|    решта (приватні, інвайти, боти, бот не адмін) — через підтвердження кнопкою «Перевірити»."""
#|    chans = await sub_channels()
#|    if not chans or (config.ADMIN_ID and user["id"] == config.ADMIN_ID):
#|        return []
#|    uid = user["id"]
#|    if _sub_cache.get(uid, 0) > time.time():
#|        return []
#|    fresh = await db.get_user(uid) or user
#|    confirmed = bool(fresh.get("sub_confirmed"))
#|    missing, hard = [], False
#|    for c in chans:
#|        target = sub_target(c)
#|        if target is not None:
#|            try:
#|                m = await bot.get_chat_member(target, uid)
#|                st = getattr(m.status, "value", m.status)
#|                if st in ("member", "administrator", "creator") or (st == "restricted" and getattr(m, "is_member", False)):
#|                    continue
#|                missing.append(c)           # left / kicked — підписки немає
#|                hard = True
#|                continue
#|            except Exception as e:          # бот не бачить цей чат — покладаємось на підтвердження кнопкою
#|                log.warning("get_chat_member %s failed: %s", target, e)
#|        if not confirmed:
#|            missing.append(c)
#|    if hard and confirmed:                  # відписався від каналу — «вічний пропуск» знімаємо
#|        await db.set_sub_confirmed(uid, 0)
#|        user["sub_confirmed"] = 0
#|    if not missing:
#|        _sub_cache[uid] = time.time() + 60
#|    return missing
#|
#|
#|async def sub_check(bot: Bot, user: dict) -> list[dict]:
#|    """Кнопка «Перевірити / Підтвердити»: скидає кеш, ставить підтвердження для неперевірюваних каналів
#|    і заново перевіряє решту (якщо хоч один перевірюваний канал показує відсутність підписки — підтвердження скасується)."""
#|    sub_cache_clear(user["id"])
#|    await db.set_sub_confirmed(user["id"], 1)
#|    user["sub_confirmed"] = 1
#|    return await sub_missing(bot, user)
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
#|    "show_banners": "1",
#|    "show_hot": "1",
#|    "show_reviews": "1",
#|    "show_faq": "1",
#|    "show_stock_left": "1",
#|    "show_sold": "1",
#|    # магазин
#|    "min_order": "0",
#|    "max_cart_items": "30",
#|    "payment_timeout_min": "60",
#|    "announcement_on": "0",
#|    "channel": "",
#|    "welcome_photo": "",
#|    "last_broadcast": "",
#|    # обовʼязкова підписка
#|    "sub_check_on": "0",
#|    "sub_channels": "[]",
#|    # апгрейдер
#|    "upg_on": "1",
#|    "upg_edge": "20",
#|    "upg_min_chance": "2",
#|    "upg_max_chance": "70",
#|    "upg_min_mult": "1.3",
#|    "upg_max_mult": "40",
#|    "upg_max_items": "8",
#|    "upg_daily_limit": "30",
#|    "upg_age_gate": "1",
#|    "upg_wd_enabled": "1",
#|    "upg_notify_value": "500",
#|}
#|
#|# ключі, які можна віддавати всім користувачам міні-апки
#|PUBLIC_SETTINGS = [
#|    "shop_name", "logo_emoji", "logo", "support_username", "currency", "shop_open", "default_lang",
#|    "accent", "accent2", "ink", "bg_from", "bg_to", "card_radius", "anim_bg",
#|    "effect", "effect_on", "effect_density", "effect_speed", "effect_size", "effect_opacity",
#|    "effect_color", "effect_emoji",
#|    "show_adopt", "show_mm2", "show_banners", "show_hot", "show_reviews", "show_faq",
#|    "show_stock_left", "show_sold", "sub_check_on", "sub_channels", "upg_on", "upg_edge", "upg_min_mult", "upg_max_mult", "upg_max_items", "upg_age_gate", "min_order", "max_cart_items", "announcement_on", "channel",
#|]
#|
#|# key: (група, укр, рос)
#|TEXTS = {
#|    # --- загальне
#|    "app_title": ("general", "RKEFY Shop", "RKEFY Shop"),
#|    "tab_home": ("general", "Головна", "Главная"),
#|    "tab_adopt": ("general", "Adopt Me", "Adopt Me"),
#|    "tab_mm2": ("general", "MM2", "MM2"),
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
#|    "bot_order_rejected": ("bot", "❌ Замовлення №{id} відхилено.{note}\nНапиши в підтримку, якщо це помилка.", "❌ Заказ №{id} отклонён.{note}\nНапиши в поддержку, если это ошибка."),
#|    "bot_order_done": ("bot", "🎉 Замовлення №{id} видано! Дякуємо за покупку. Оціни, будь ласка, як усе пройшло 👇", "🎉 Заказ №{id} выдан! Спасибо за покупку. Оцени, пожалуйста, как всё прошло 👇"),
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
#|    # --- обовʼязкова підписка
#|    "sub_title": ("sub", "Підпишись, щоб продовжити", "Подпишись, чтобы продолжить"),
#|    "sub_text": ("sub", "Щоб користуватись магазином, підпишись на наші канали/боти нижче, а потім натисни «Перевірити».", "Чтобы пользоваться магазином, подпишись на наши каналы/боты ниже, а затем нажми «Проверить»."),
#|    "sub_check_btn": ("sub", "✅ Перевірити / Підтвердити", "✅ Проверить / Подтвердить"),
#|    "sub_not_yet": ("sub", "Ти ще не підписався на всі канали. Підпишись і натисни кнопку ще раз.", "Ты ещё не подписался на все каналы. Подпишись и нажми кнопку ещё раз."),
#|    "sub_ok": ("sub", "Дякуємо! Доступ відкрито ✅", "Спасибо! Доступ открыт ✅"),
#|    # --- відгуки після видачі
#|    "rate_ask": ("rate", "Оціни замовлення №{id}:", "Оцени заказ №{id}:"),
#|    "rate_text_ask": ("rate", "Дякуємо за оцінку {stars}! Напиши короткий відгук текстом або натисни «Пропустити».", "Спасибо за оценку {stars}! Напиши короткий отзыв текстом или нажми «Пропустить»."),
#|    "rate_skip": ("rate", "Пропустити / Без тексту", "Пропустить / Без текста"),
#|    "rate_thanks": ("rate", "Дякуємо за відгук! 💛", "Спасибо за отзыв! 💛"),
#|    "rate_already": ("rate", "Відгук на це замовлення вже залишено.", "Отзыв на этот заказ уже оставлен."),
#|    # --- апгрейдер
#|    "tab_upg": ("upg", "Апгрейд", "Апгрейд"),
#|    "upg_title": ("upg", "Апгрейдер", "Апгрейдер"),
#|    "upg_closed": ("upg", "Апгрейдер тимчасово закрито. Повернемось найближчим часом!", "Апгрейдер временно закрыт. Скоро вернёмся!"),
#|    "upg_sub_play": ("upg", "Гра", "Игра"),
#|    "upg_sub_inv": ("upg", "Інвентар", "Инвентарь"),
#|    "upg_sub_hist": ("upg", "Історія", "История"),
#|    "upg_sub_top": ("upg", "Топ", "Топ"),
#|    "upg_pick_items": ("upg", "ОБЕРИ ПРЕДМЕТИ", "ВЫБЕРИ ПРЕДМЕТЫ"),
#|    "upg_pick_target": ("upg", "ОБЕРИ ЦІЛЬ", "ВЫБЕРИ ЦЕЛЬ"),
#|    "upg_your_items": ("upg", "Твої предмети", "Твои предметы"),
#|    "upg_target": ("upg", "Предмет для апгрейду", "Предмет для апгрейда"),
#|    "upg_chance": ("upg", "Шанс", "Шанс"),
#|    "upg_mult": ("upg", "Множник", "Множитель"),
#|    "upg_stake": ("upg", "Ставка", "Ставка"),
#|    "upg_go": ("upg", "АПГРЕЙД", "АПГРЕЙД"),
#|    "upg_confirm": ("upg", "Підтвердити", "Подтвердить"),
#|    "upg_win": ("upg", "Перемога! Предмет уже в інвентарі 🎉", "Победа! Предмет уже в инвентаре 🎉"),
#|    "upg_lose": ("upg", "Не пощастило. Предмети згоріли.", "Не повезло. Предметы сгорели."),
#|    "upg_roll": ("upg", "Випало: {r} (потрібно менше {c})", "Выпало: {r} (нужно меньше {c})"),
#|    "upg_inv_empty": ("upg", "Інвентар порожній. Обирай «В інвентар» при купівлі або чекай подарунок від адміна.", "Инвентарь пуст. Выбирай «В инвентарь» при покупке или жди подарок от админа."),
#|    "upg_to_inv": ("upg", "Покласти в інвентар сайту (для апгрейдера)", "Положить в инвентарь сайта (для апгрейдера)"),
#|    "upg_withdraw": ("upg", "Вивести в гру", "Вывести в игру"),
#|    "upg_withdraw_ok": ("upg", "Запит створено. Адмін передасть предмет у грі.", "Запрос создан. Админ передаст предмет в игре."),
#|    "upg_st_owned": ("upg", "В інвентарі", "В инвентаре"),
#|    "upg_st_claim": ("upg", "Очікує видачі", "Ожидает выдачи"),
#|    "upg_age_text": ("upg", "Апгрейдер — гра на удачу: предмети можна втратити. Доступно лише з 18 років. Шанс завжди показано заздалегідь і дорівнює реальному.", "Апгрейдер — игра на удачу: предметы можно потерять. Доступно только с 18 лет. Шанс всегда показан заранее и равен реальному."),
#|    "upg_age_ok": ("upg", "Мені є 18 років", "Мне есть 18 лет"),
#|    "upg_fair": ("upg", "Чесна гра", "Честная игра"),
#|    "upg_fair_info": ("upg", "Результат рахується за seed, хеш якого показано до гри: HMAC-SHA256(seed, твій_seed:nonce). Після гри seed розкривається — можна перевірити.", "Результат считается по seed, хеш которого показан до игры: HMAC-SHA256(seed, твой_seed:nonce). После игры seed раскрывается — можно проверить."),
#|    "upg_edge_note": ("upg", "Комісія гри: {p}%. Множник від x{a} до x{b}, до {n} предметів.", "Комиссия игры: {p}%. Множитель от x{a} до x{b}, до {n} предметов."),
#|    "upg_no_hist": ("upg", "Ігор ще не було", "Игр ещё не было"),
#|    "upg_feed": ("upg", "Останні апгрейди", "Последние апгрейды"),
#|    "upg_top": ("upg", "Найбільші виграші", "Крупнейшие выигрыши"),
#|    "upg_err_closed": ("upg", "Апгрейдер закрито", "Апгрейдер закрыт"),
#|    "upg_err_age": ("upg", "Підтверди, що тобі є 18 років", "Подтверди, что тебе есть 18 лет"),
#|    "upg_err_limit": ("upg", "Досягнуто добовий ліміт апгрейдів", "Достигнут суточный лимит апгрейдов"),
#|    "upg_err_items": ("upg", "Обери доступні предмети", "Выбери доступные предметы"),
#|    "upg_err_stock": ("upg", "Цього предмета зараз немає", "Этого предмета сейчас нет"),
#|    "upg_err_mult": ("upg", "Недопустимий множник для цієї пари", "Недопустимый множитель для этой пары"),
#|    "upg_err_seed": ("upg", "Оновись і спробуй ще раз", "Обновись и попробуй ещё раз"),
#|    "upg_err_banned": ("upg", "Доступ до апгрейдера обмежено", "Доступ к апгрейдеру ограничен"),
#|    "upg_err_nick": ("upg", "Вкажи нік у Roblox", "Укажи ник в Roblox"),
#|    "upg_err_wd": ("upg", "Виведення недоступне", "Вывод недоступен"),
#|    "bot_inv_deposited": ("bot", "💛 Оплату по замовленню №{id} підтверджено. Предмети додано до твого інвентаря в розділі «Апгрейд».", "💛 Оплата по заказу №{id} подтверждена. Предметы добавлены в твой инвентарь в разделе «Апгрейд»."),
#|    "bot_wd_done": ("bot", "🎉 Предмет «{name}» передано в грі. Дякуємо!", "🎉 Предмет «{name}» передан в игре. Спасибо!"),
#|}
#|
#|DEMO_PRODUCTS = [
#|    # game, category, name, desc_uk, desc_ru, price, old, rarity, variant, fly, ride, stock, hot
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
#|@@FILE shopbot/seed_extra.py
#|"""Додаткові налаштування та тексти (мови UK/RU, VIP, щоденний бонус, реферали, сповіщення про появу, чек із контактом).
#|Модуль підмішує свої значення в seed.DEFAULT_SETTINGS / PUBLIC_SETTINGS / TEXTS під час імпорту (db.py імпортує його одразу після seed)."""
#|import seed
#|
#|SETTINGS = {
#|    # мови
#|    "lang_uk_on": "1",
#|    "lang_ru_on": "1",
#|    # VIP / постійний покупець
#|    "vip_on": "0",
#|    "vip_spent": "5000",
#|    "vip_orders": "5",
#|    "vip_percent": "5",
#|    # щоденний бонус
#|    "daily_on": "0",
#|    "daily_name": "Щоденний бонус",
#|    "daily_product_id": "0",
#|    "daily_value": "10",
#|    # реферали
#|    "ref_on": "1",
#|    "ref_percent": "5",
#|    # сповіщення про появу товару
#|    "restock_on": "1",
#|}
#|
#|PUBLIC = [
#|    "lang_uk_on", "lang_ru_on", "vip_on", "vip_spent", "vip_orders", "vip_percent",
#|    "daily_on", "daily_name", "ref_on", "ref_percent", "restock_on",
#|]
#|
#|TEXTS = {
#|    # --- пошук у боті
#|    "bot_menu_search": ("bot", "🔎 Пошук", "🔎 Поиск"),
#|    "bot_search_ask": ("bot", "Напиши назву предмета, який шукаєш:", "Напиши название предмета, который ищешь:"),
#|    "bot_search_res": ("bot", "Результати за «{q}»:", "Результаты по «{q}»:"),
#|    "bot_search_none": ("bot", "За запитом «{q}» нічого не знайдено. Спробуй інакше.", "По запросу «{q}» ничего не найдено. Попробуй иначе."),
#|    # --- чек і контакт
#|    "bot_receipt_contact": ("bot", "Питання по оплаті? Пиши: {contact}", "Вопросы по оплате? Пиши: {contact}"),
#|    "bot_receipt_nocontact": ("bot", "Якщо є питання — напиши нам у цьому чаті.", "Если есть вопросы — напиши нам в этом чате."),
#|    "bot_write_contact": ("bot", "✉️ Написати {contact}", "✉️ Написать {contact}"),
#|    # --- картка замовлення
#|    "ord_payment": ("bot", "Оплата", "Оплата"),
#|    "ord_comment": ("bot", "Коментар", "Комментарий"),
#|    "ord_promo": ("bot", "Промокод", "Промокод"),
#|    "ord_reason": ("bot", "Причина", "Причина"),
#|    "ord_receipt": ("bot", "Чек надіслано ✅", "Чек отправлен ✅"),
#|    "ord_inv": ("bot", "📥 Предмети підуть в інвентар (апгрейдер)", "📥 Предметы пойдут в инвентарь (апгрейдер)"),
#|    "ord_date": ("bot", "Дата", "Дата"),
#|    "ord_vip": ("bot", "VIP-знижка", "VIP-скидка"),
#|    "bot_to_inv_on": ("bot", "📥 В інвентар: так ✅", "📥 В инвентарь: да ✅"),
#|    "bot_to_inv_off": ("bot", "📥 В інвентар: ні", "📥 В инвентарь: нет"),
#|    "dup_order": ("cart", "Замовлення вже оформлюється — зачекай кілька секунд.", "Заказ уже оформляется — подожди несколько секунд."),
#|    "bad_transition": ("cart", "Цю дію зараз виконати не можна.", "Это действие сейчас выполнить нельзя."),
#|    "bot_order_cancelled_admin": ("bot", "Замовлення №{id} скасовано.{note}", "Заказ №{id} отменён.{note}"),
#|    # --- повідомити про появу
#|    "restock_btn": ("catalog", "🔔 Повідомити про появу", "🔔 Сообщить о появлении"),
#|    "restock_cancel": ("catalog", "🔕 Не сповіщати", "🔕 Не уведомлять"),
#|    "restock_on_msg": ("catalog", "Готово! Напишемо, щойно товар зʼявиться 🔔", "Готово! Напишем, как только товар появится 🔔"),
#|    "restock_off_msg": ("catalog", "Сповіщення вимкнено", "Уведомление отключено"),
#|    "bot_restock_msg": ("bot", "🔔 «{name}» знову в наявності! Встигни замовити.", "🔔 «{name}» снова в наличии! Успей заказать."),
#|    "bot_open_product": ("bot", "🛒 Відкрити товар", "🛒 Открыть товар"),
#|    # --- реферали
#|    "bot_menu_ref": ("bot", "👥 Запроси друга", "👥 Пригласи друга"),
#|    "bot_ref_text": ("bot", "👥 <b>Запроси друга</b>\n\nТвоє посилання:\n{link}\n\nЗапрошено: <b>{n}</b>\nЗробили першу покупку: <b>{b}</b>\n\nЗа першу покупку друга ти отримаєш одноразовий промокод на знижку {p}%.",
#|                     "👥 <b>Пригласи друга</b>\n\nТвоя ссылка:\n{link}\n\nПриглашено: <b>{n}</b>\nСделали первую покупку: <b>{b}</b>\n\nЗа первую покупку друга ты получишь одноразовый промокод на скидку {p}%."),
#|    "bot_ref_reward": ("bot", "🎁 Твій друг зробив першу покупку! Тримай промокод на {p}%: <code>{code}</code> (одноразовий).",
#|                       "🎁 Твой друг сделал первую покупку! Держи промокод на {p}%: <code>{code}</code> (одноразовый)."),
#|    "ref_title": ("profile", "Запроси друга", "Пригласи друга"),
#|    "ref_stats": ("profile", "Запрошено: {n} · купили: {b}", "Приглашено: {n} · купили: {b}"),
#|    "ref_copy": ("profile", "Скопіювати посилання", "Скопировать ссылку"),
#|    "ref_copied": ("profile", "Посилання скопійовано", "Ссылка скопирована"),
#|    "ref_hint": ("profile", "За першу покупку друга — промокод {p}%", "За первую покупку друга — промокод {p}%"),
#|    # --- щоденний бонус
#|    "bot_menu_daily": ("bot", "🎁 Щоденний бонус", "🎁 Ежедневный бонус"),
#|    "daily_title": ("profile", "Щоденний бонус", "Ежедневный бонус"),
#|    "daily_btn": ("profile", "Забрати бонус", "Забрать бонус"),
#|    "daily_got": ("profile", "🎁 Бонус отримано: {name} (≈{value}). Дивись інвентар у розділі «Апгрейд».", "🎁 Бонус получен: {name} (≈{value}). Смотри инвентарь в разделе «Апгрейд»."),
#|    "daily_wait": ("profile", "Наступний бонус через {h} год {m} хв", "Следующий бонус через {h} ч {m} мин"),
#|    "daily_off": ("profile", "Щоденний бонус вимкнено", "Ежедневный бонус отключён"),
#|    "daily_text": ("profile", "Заходь щодня та отримуй подарунок в інвентар.", "Заходи каждый день и получай подарок в инвентарь."),
#|    # --- VIP
#|    "vip_badge": ("profile", "VIP", "VIP"),
#|    "vip_text": ("profile", "Ти VIP-покупець: знижка {p}% на всі замовлення", "Ты VIP-покупатель: скидка {p}% на все заказы"),
#|    "vip_progress": ("profile", "До VIP: {left}", "До VIP: {left}"),
#|    "vip_left_spent": ("profile", "ще {n} витрат", "ещё {n} трат"),
#|    "vip_left_orders": ("profile", "ще {n} замовл.", "ещё {n} заказ."),
#|    "vip_discount": ("cart", "VIP-знижка", "VIP-скидка"),
#|    # --- каталог / відгуки
#|    "only_hot": ("catalog", "Хіти", "Хиты"),
#|    "my_reviews": ("profile", "Мої відгуки", "Мои отзывы"),
#|    "no_my_reviews": ("profile", "Ти ще не залишав(-ла) відгуків", "Ты ещё не оставлял(-а) отзывов"),
#|    "rating_n": ("catalog", "{r} ★ ({n})", "{r} ★ ({n})"),
#|    "order_reason": ("profile", "Причина: {note}", "Причина: {note}"),
#|    # --- підписка (Mini App)
#|    "sub_open_bot": ("sub", "Відкрити бота", "Открыть бота"),
#|    # --- виведення з інвентаря
#|    "upg_err_claimed": ("upg", "Цей предмет уже заявлено на виведення або видано", "Этот предмет уже заявлен на вывод или выдан"),
#|    "bot_wd_back": ("bot", "↩️ Виведення предмета «{name}» не вдалося — його повернуто в інвентар.{note}", "↩️ Вывод предмета «{name}» не удался — он возвращён в инвентарь.{note}"),
#|    "bot_wd_sent": ("bot", "📤 Запит на виведення «{name}» створено. Очікуй передачу в грі.", "📤 Запрос на вывод «{name}» создан. Жди передачу в игре."),
#|}
#|
#|import seed_engage  # noqa: F401  (налаштування й тексти ігрового шару)
#|
#|seed.DEFAULT_SETTINGS.update(SETTINGS)
#|for _k in PUBLIC:
#|    if _k not in seed.PUBLIC_SETTINGS:
#|        seed.PUBLIC_SETTINGS.append(_k)
#|for _k, _v in TEXTS.items():
#|    seed.TEXTS.setdefault(_k, _v)
#|@@END
#|@@FILE shopbot/seed_engage.py
#|"""Налаштування та тексти (UA/RU) ігрового шару: лут-бокс, міні-ігри, серії, рівні, квести, ачівки, тікети.
#|Підмішується в seed через seed_extra (імпортується з db.py). Усі значення редагуються в адмінці (вкладка «🎮 Ігри» / «Тексти»)."""
#|import seed
#|
#|SETTINGS = {
#|    "eng_on": "1",
#|    "eng_tz": "2",                     # зсув доби від UTC (години): серії/квести оновлюються опівночі за цим зсувом
#|    # економіка (усе в внутрішній валюті: монети 🪙, квитки 🎟, енергія ⚡, XP)
#|    "eng_coin_mult": "1",              # множник усіх монетних нагород (швидкий важіль балансу)
#|    "eng_xp_mult": "1",                # базовий множник XP
#|    "eng_spin_cd_h": "24",             # безкоштовна крутка раз на N годин
#|    "eng_spin_ticket_cost": "1",       # ціна додаткової крутки у квитках
#|    "eng_loot_weights": '{"common":55,"rare":26,"epic":12,"legendary":6,"mythic":1}',
#|    "eng_energy_max": "5",
#|    "eng_energy_regen_min": "30",      # 1 енергія за N хвилин
#|    "eng_game_base": "15",             # базова ставка нагороди міні-ігор (монети)
#|    "eng_game_daily_cap": "300",       # денний ліміт монет, які можна отримати з міні-ігор
#|    "eng_checkin_coins": "10",
#|    "eng_shield_cost": "80",           # ціна «захисту серії» у монетах
#|    "eng_shield_max": "3",
#|    "eng_order_coin_rate": "1",        # монет за 1 одиницю валюти в оплаченому замовленні
#|    "eng_order_xp": "40",
#|    "eng_ref_xp": "30",
#|    "eng_promo_percent": "3",          # мікро-знижка з лутбокса, %
#|    "eng_promo_days": "7",
#|    "eng_coin_promo_cost": "300",      # конверсія: скільки монет коштує промокод-знижка
#|    "eng_coin_promo_percent": "5",
#|    "eng_feed_on": "1",
#|    "eng_feed_names": "mask",          # mask (І***) / show / hide
#|    "eng_feed_min_coins": "100",       # мінімальний виграш для стрічки
#|    # івент / щасливі години
#|    "eng_event_on": "0",
#|    "eng_event_name": "",
#|    "eng_event_xp": "1.5",
#|    "eng_event_luck": "0.5",           # +50% до ваги рідкісних дропів
#|    "eng_event_until": "0",            # unix-час завершення (0 = без обмеження)
#|    "eng_lucky_from": "0",             # щасливі години: від (година 0–23)
#|    "eng_lucky_to": "0",               # до (рівні значення = вимкнено)
#|}
#|PUBLIC = ["eng_on", "eng_event_on", "eng_event_name", "eng_spin_cd_h"]
#|
#|TEXTS = {
#|    # ── меню та хаб
#|    "eng_menu": ("eng", "🎮 Ігри та бонуси", "🎮 Игры и бонусы"),
#|    "eng_off": ("eng", "Ігровий розділ тимчасово вимкнено.", "Игровой раздел временно отключён."),
#|    "eng_slow": ("eng", "Не так швидко 🙂", "Не так быстро 🙂"),
#|    "eng_hub": ("eng", "🎮 <b>Ігровий центр</b>\n\n{title} · рівень <b>{lvl}</b>\n{bar} {xp}/{need} XP\n\n🪙 {coins}   🎟 {tickets}   ⚡ {energy}/{emax}\n🔥 Серія: <b>{streak}</b> дн. · 🛡 щитів: {shields}{event}",
#|                      "🎮 <b>Игровой центр</b>\n\n{title} · уровень <b>{lvl}</b>\n{bar} {xp}/{need} XP\n\n🪙 {coins}   🎟 {tickets}   ⚡ {energy}/{emax}\n🔥 Серия: <b>{streak}</b> дн. · 🛡 щитов: {shields}{event}"),
#|    "eng_event_line": ("eng", "\n\n🎉 <b>{name}</b>: XP ×{xp}, удача +{luck}%", "\n\n🎉 <b>{name}</b>: XP ×{xp}, удача +{luck}%"),
#|    "eng_btn_spin": ("eng", "🎁 Лут-бокс", "🎁 Лут-бокс"),
#|    "eng_btn_games": ("eng", "🕹 Міні-ігри", "🕹 Мини-игры"),
#|    "eng_btn_checkin": ("eng", "✅ Відмітитись", "✅ Отметиться"),
#|    "eng_btn_quests": ("eng", "📋 Квести", "📋 Квесты"),
#|    "eng_btn_ach": ("eng", "🏆 Ачівки", "🏆 Ачивки"),
#|    "eng_btn_coll": ("eng", "🗂 Колекції", "🗂 Коллекции"),
#|    "eng_btn_feed": ("eng", "📺 Стрічка дропів", "📺 Лента дропов"),
#|    "eng_btn_shop": ("eng", "🛒 Обмін монет", "🛒 Обмен монет"),
#|    "eng_btn_promo": ("eng", "🏷 Промокод", "🏷 Промокод"),
#|    "eng_btn_ticket": ("eng", "🎫 Тікет у підтримку", "🎫 Тикет в поддержку"),
#|    "eng_back": ("eng", "◀️ До ігор", "◀️ К играм"),
#|    # ── лут-бокс
#|    "eng_spin_open": ("eng", "🎁 Відкриваємо лут-бокс…", "🎁 Открываем лут-бокс…"),
#|    "eng_spin_wait": ("eng", "⏳ Безкоштовна крутка через {h} год {m} хв.\nАбо за {cost} 🎟 (у тебе {t}).", "⏳ Бесплатная крутка через {h} ч {m} мин.\nИли за {cost} 🎟 (у тебя {t})."),
#|    "eng_btn_spin_paid": ("eng", "🎟 Крутити за {cost}", "🎟 Крутить за {cost}"),
#|    "eng_btn_spin_free": ("eng", "🎁 Відкрити безкоштовно", "🎁 Открыть бесплатно"),
#|    "eng_spin_ready": ("eng", "🎁 <b>Лут-бокс</b>\nБезкоштовна крутка доступна!", "🎁 <b>Лут-бокс</b>\nБесплатная крутка доступна!"),
#|    "eng_spin_result": ("eng", "{emoji} <b>{rarity}</b>\n\n{lines}", "{emoji} <b>{rarity}</b>\n\n{lines}"),
#|    "eng_spin_again": ("eng", "🔁 Ще раз", "🔁 Ещё раз"),
#|    "eng_no_tickets": ("eng", "Недостатньо квитків 🎟", "Недостаточно билетов 🎟"),
#|    "eng_drop_coll": ("eng", "🗂 Колекційний предмет: <b>{name}</b> ({have}/{total})", "🗂 Коллекционный предмет: <b>{name}</b> ({have}/{total})"),
#|    "eng_drop_promo": ("eng", "🏷 Мікро-знижка {p}%: <code>{code}</code> (діє {d} дн., одноразовий)", "🏷 Микро-скидка {p}%: <code>{code}</code> (действует {d} дн., одноразовый)"),
#|    "eng_drop_boost": ("eng", "⚡ Буст XP ×1.5 на 1 годину", "⚡ Буст XP ×1.5 на 1 час"),
#|    # ── серія
#|    "eng_checkin_ok": ("eng", "✅ Відмічено! Серія: <b>{streak}</b> дн.\n{lines}", "✅ Отмечено! Серия: <b>{streak}</b> дн.\n{lines}"),
#|    "eng_checkin_done": ("eng", "Ти вже відмітився сьогодні. Повертайся завтра! 🔥", "Ты уже отметился сегодня. Возвращайся завтра! 🔥"),
#|    "eng_streak_saved": ("eng", "🛡 Щит врятував серію (використано: {n})", "🛡 Щит спас серию (использовано: {n})"),
#|    "eng_streak_lost": ("eng", "💔 Серію було скинуто. Починаємо спочатку!", "💔 Серия была сброшена. Начинаем сначала!"),
#|    "eng_streak_milestone": ("eng", "🏅 Серія {n} днів — бонус!", "🏅 Серия {n} дней — бонус!"),
#|    "eng_shield_buy": ("eng", "🛡 Купити щит ({cost} 🪙)", "🛡 Купить щит ({cost} 🪙)"),
#|    "eng_shield_ok": ("eng", "🛡 Щит куплено! Усього: {n}", "🛡 Щит куплен! Всего: {n}"),
#|    "eng_shield_max": ("eng", "Максимум щитів: {n}", "Максимум щитов: {n}"),
#|    "eng_no_coins": ("eng", "Недостатньо монет 🪙", "Недостаточно монет 🪙"),
#|    # ── міні-ігри
#|    "eng_games_menu": ("eng", "🕹 <b>Міні-ігри</b>\n⚡ Енергія: {energy}/{emax} (+1 за {reg} хв)\nКожен раунд коштує 1 ⚡.", "🕹 <b>Мини-игры</b>\n⚡ Энергия: {energy}/{emax} (+1 за {reg} мин)\nКаждый раунд стоит 1 ⚡."),
#|    "eng_game_chests": ("eng", "🔐 Скрині", "🔐 Сундуки"),
#|    "eng_game_hilo": ("eng", "🃏 Вище / Нижче", "🃏 Выше / Ниже"),
#|    "eng_no_energy": ("eng", "⚡ Немає енергії. Наступна через {m} хв.", "⚡ Нет энергии. Следующая через {m} мин."),
#|    "eng_chests_ask": ("eng", "🔐 <b>Скрині</b> · раунд {r}/3\nУ двох — приз, в одній — пастка. Поточний приз: <b>{prize}</b> 🪙\nОбирай скриню:", "🔐 <b>Сундуки</b> · раунд {r}/3\nВ двух — приз, в одном — ловушка. Текущий приз: <b>{prize}</b> 🪙\nВыбирай сундук:"),
#|    "eng_chests_safe": ("eng", "✅ Пусто від пастки! Приз зростає до <b>{prize}</b> 🪙", "✅ Пастки нет! Приз растёт до <b>{prize}</b> 🪙"),
#|    "eng_chests_trap": ("eng", "💥 Пастка! Приз втрачено.", "💥 Ловушка! Приз потерян."),
#|    "eng_chests_cash": ("eng", "💰 Забрати {prize} 🪙", "💰 Забрать {prize} 🪙"),
#|    "eng_chests_risk": ("eng", "🎲 Ризикнути далі", "🎲 Рискнуть дальше"),
#|    "eng_chest_btn": ("eng", "Скриня {n}", "Сундук {n}"),
#|    "eng_hilo_ask": ("eng", "🃏 <b>Вище / Нижче</b>\nКарта: <b>{card}</b> (1–13)\nСерія перемог: {s} · приз: <b>{prize}</b> 🪙\nЯка буде наступна?", "🃏 <b>Выше / Ниже</b>\nКарта: <b>{card}</b> (1–13)\nСерия побед: {s} · приз: <b>{prize}</b> 🪙\nКакая будет следующая?"),
#|    "eng_hilo_up": ("eng", "⬆️ Вище", "⬆️ Выше"),
#|    "eng_hilo_down": ("eng", "⬇️ Нижче", "⬇️ Ниже"),
#|    "eng_hilo_win": ("eng", "✅ Випала <b>{new}</b> — вгадав(-ла)!", "✅ Выпала <b>{new}</b> — угадал(-а)!"),
#|    "eng_hilo_lose": ("eng", "❌ Випала <b>{new}</b>. Не вгадав(-ла).", "❌ Выпала <b>{new}</b>. Не угадал(-а)."),
#|    "eng_hilo_same": ("eng", "🔁 Випала така ж карта <b>{new}</b> — перекидаємо.", "🔁 Выпала такая же карта <b>{new}</b> — перебрасываем."),
#|    "eng_game_cash_done": ("eng", "💰 Забрано: <b>+{coins}</b> 🪙{capnote}", "💰 Забрано: <b>+{coins}</b> 🪙{capnote}"),
#|    "eng_cap_note": ("eng", "\n(денний ліміт нагород з ігор: {cap} 🪙)", "\n(дневной лимит наград из игр: {cap} 🪙)"),
#|    "eng_game_over": ("eng", "Гру завершено.", "Игра завершена."),
#|    "eng_game_expired": ("eng", "Ця гра вже завершена.", "Эта игра уже завершена."),
#|    # ── рівні, нагороди
#|    "eng_levelup": ("eng", "⬆️ <b>Новий рівень {lvl}!</b> {title}\nБонус: +{coins} 🪙{extra}", "⬆️ <b>Новый уровень {lvl}!</b> {title}\nБонус: +{coins} 🪙{extra}"),
#|    "eng_gain": ("eng", "+{coins} 🪙", "+{coins} 🪙"),
#|    # ── квести
#|    "eng_quests_title": ("eng", "📋 <b>Квести</b>\n", "📋 <b>Квесты</b>\n"),
#|    "eng_quests_daily": ("eng", "\n<b>Щоденні</b> (оновлення о 00:00)", "\n<b>Ежедневные</b> (обновление в 00:00)"),
#|    "eng_quests_weekly": ("eng", "\n<b>Тижневі</b>", "\n<b>Недельные</b>"),
#|    "eng_quest_claim": ("eng", "🎁 Забрати: {name}", "🎁 Забрать: {name}"),
#|    "eng_quest_done": ("eng", "Нагороду отримано: {lines}", "Награда получена: {lines}"),
#|    "eng_quest_na": ("eng", "Квест ще не виконано або нагороду вже отримано", "Квест ещё не выполнен или награда уже получена"),
#|    # ── ачівки, колекції, стрічка
#|    "eng_ach_title": ("eng", "🏆 <b>Ачівки</b> ({n}/{total})\n", "🏆 <b>Ачивки</b> ({n}/{total})\n"),
#|    "eng_ach_unlocked": ("eng", "🏆 <b>Ачівка розблокована!</b>\n{name}\n{desc}\nНагорода: {lines}", "🏆 <b>Ачивка разблокирована!</b>\n{name}\n{desc}\nНаграда: {lines}"),
#|    "eng_coll_title": ("eng", "🗂 <b>Колекції</b>\nВипадають з лут-боксу. Повний сет дає бонус.\n", "🗂 <b>Коллекции</b>\nВыпадают из лут-бокса. Полный сет даёт бонус.\n"),
#|    "eng_coll_done": ("eng", "🎉 Колекцію «{name}» зібрано! Бонус: {lines}", "🎉 Коллекция «{name}» собрана! Бонус: {lines}"),
#|    "eng_feed_title": ("eng", "📺 <b>Стрічка дропів</b>\n", "📺 <b>Лента дропов</b>\n"),
#|    "eng_feed_empty": ("eng", "Поки що тихо. Стань першим!", "Пока тихо. Стань первым!"),
#|    "eng_feed_drop": ("eng", "{name} вибив(-ла) {emoji} {rarity} (+{coins} 🪙)", "{name} выбил(-а) {emoji} {rarity} (+{coins} 🪙)"),
#|    "eng_feed_game": ("eng", "{name} виграв(-ла) у міні-грі +{coins} 🪙", "{name} выиграл(-а) в мини-игре +{coins} 🪙"),
#|    "eng_feed_upg": ("eng", "{name} виграв(-ла) апгрейд: {item}", "{name} выиграл(-а) апгрейд: {item}"),
#|    "eng_feed_ago": ("eng", "{n} хв тому", "{n} мин назад"),
#|    "eng_anon": ("eng", "Гравець", "Игрок"),
#|    # ── обмін монет
#|    "eng_shop": ("eng", "🛒 <b>Обмін монет</b>\nУ тебе: {coins} 🪙\n\n• Промокод на знижку {p}% — {cost} 🪙\n• 🛡 Захист серії — {shield} 🪙", "🛒 <b>Обмен монет</b>\nУ тебя: {coins} 🪙\n\n• Промокод на скидку {p}% — {cost} 🪙\n• 🛡 Защита серии — {shield} 🪙"),
#|    "eng_shop_promo": ("eng", "🏷 Промокод {p}% за {cost} 🪙", "🏷 Промокод {p}% за {cost} 🪙"),
#|    "eng_shop_promo_ok": ("eng", "🏷 Готово! Промокод <code>{code}</code> на {p}% (діє {d} дн., одноразовий). Застосуй при оформленні.", "🏷 Готово! Промокод <code>{code}</code> на {p}% (действует {d} дн., одноразовый). Примени при оформлении."),
#|    # ── промокоди-нагороди
#|    "eng_promo_ask": ("eng", "Введи промокод:", "Введи промокод:"),
#|    "eng_promo_bad": ("eng", "Промокод недійсний, прострочений або вичерпаний", "Промокод недействителен, просрочен или исчерпан"),
#|    "eng_promo_used": ("eng", "Ти вже активував цей промокод", "Ты уже активировал этот промокод"),
#|    "eng_promo_discount": ("eng", "Це промокод на знижку — введи його під час оформлення замовлення 🛒", "Это промокод на скидку — введи его при оформлении заказа 🛒"),
#|    "eng_promo_ok": ("eng", "✅ Промокод активовано: {lines}", "✅ Промокод активирован: {lines}"),
#|    # ── повторити замовлення
#|    "eng_repeat": ("eng", "🔁 Повторити замовлення", "🔁 Повторить заказ"),
#|    "eng_repeat_res": ("eng", "🔁 Додано в кошик: {ok}.{skipped}{changed}", "🔁 Добавлено в корзину: {ok}.{skipped}{changed}"),
#|    "eng_repeat_skip": ("eng", "\n⚠️ Недоступно: {names}", "\n⚠️ Недоступно: {names}"),
#|    "eng_repeat_price": ("eng", "\n💱 Нова ціна: {names}", "\n💱 Новая цена: {names}"),
#|    "eng_copy_id": ("eng", "ID замовлення: <code>{id}</code> · Нік: <code>{nick}</code>", "ID заказа: <code>{id}</code> · Ник: <code>{nick}</code>"),
#|    # ── тікети
#|    "tk_title": ("tk", "🎫 <b>Підтримка</b>\nОбери тему звернення:", "🎫 <b>Поддержка</b>\nВыбери тему обращения:"),
#|    "tk_subj_order": ("tk", "📦 Замовлення", "📦 Заказ"),
#|    "tk_subj_pay": ("tk", "💳 Оплата", "💳 Оплата"),
#|    "tk_subj_withdraw": ("tk", "📤 Вивід предмета", "📤 Вывод предмета"),
#|    "tk_subj_other": ("tk", "💬 Інше", "💬 Другое"),
#|    "tk_ask": ("tk", "Опиши проблему одним повідомленням. Ми вже підставили дані профілю й останнього замовлення.", "Опиши проблему одним сообщением. Мы уже подставили данные профиля и последнего заказа."),
#|    "tk_created": ("tk", "✅ Тікет №{id} створено. Ми відповімо тут, у боті.", "✅ Тикет №{id} создан. Мы ответим здесь, в боте."),
#|    "tk_reply_admin": ("tk", "💬 <b>Відповідь по тікету №{id}</b>\n\n{text}", "💬 <b>Ответ по тикету №{id}</b>\n\n{text}"),
#|    "tk_btn_reply": ("tk", "✍️ Відповісти", "✍️ Ответить"),
#|    "tk_ask_reply": ("tk", "Напиши відповідь по тікету №{id}:", "Напиши ответ по тикету №{id}:"),
#|    "tk_sent": ("tk", "✅ Надіслано.", "✅ Отправлено."),
#|    "tk_closed_user": ("tk", "✅ Тікет №{id} закрито. Дякуємо!", "✅ Тикет №{id} закрыт. Спасибо!"),
#|    "tk_list": ("tk", "🎫 <b>Мої тікети</b>", "🎫 <b>Мои тикеты</b>"),
#|    "tk_none": ("tk", "Звернень поки немає.", "Обращений пока нет."),
#|    "tk_btn_list": ("tk", "📂 Мої тікети", "📂 Мои тикеты"),
#|    "tk_status_open": ("tk", "🟡 відкрито", "🟡 открыт"),
#|    "tk_status_answered": ("tk", "🟢 є відповідь", "🟢 есть ответ"),
#|    "tk_status_closed": ("tk", "⚫ закрито", "⚫ закрыт"),
#|    "tk_limit": ("tk", "Забагато відкритих тікетів. Дочекайся відповіді.", "Слишком много открытых тикетов. Дождись ответа."),
#|}
#|
#|seed.DEFAULT_SETTINGS.update(SETTINGS)
#|for _k in PUBLIC:
#|    if _k not in seed.PUBLIC_SETTINGS:
#|        seed.PUBLIC_SETTINGS.append(_k)
#|for _k, _v in TEXTS.items():
#|    seed.TEXTS.setdefault(_k, _v)
#|@@END
#|@@FILE shopbot/engage.py
#|"""Ігровий шар (retention): внутрішня валюта, лут-бокс, міні-ігри, серії, рівні/XP, квести, ачівки, колекції,
#|стрічка дропів, тікети підтримки та адмін-інструменти.
#|
#|Економіка ізольована від реальних грошей: монети 🪙, квитки 🎟, енергія ⚡ та XP. Єдина «точка виходу» в магазин —
#|контрольовані промокоди-знижки (eng_coin_promo_* / eng_promo_percent) та предмети колекцій. Усі параметри — в налаштуваннях (eng_*).
#|Мутації ресурсів — атомарні SQL-запити з умовами (CAS) + per-user asyncio.Lock проти подвійних кліків."""
#|import asyncio
#|import json
#|import logging
#|import math
#|import random
#|import string
#|import time
#|
#|from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
#|
#|import config
#|import db
#|
#|log = logging.getLogger("engage")
#|rnd = random.SystemRandom()
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS player_stats (
#|    user_id INTEGER PRIMARY KEY, coins INTEGER DEFAULT 0, tickets INTEGER DEFAULT 0, energy INTEGER DEFAULT -1, energy_ts INTEGER DEFAULT 0,
#|    xp INTEGER DEFAULT 0, level INTEGER DEFAULT 1, streak INTEGER DEFAULT 0, best_streak INTEGER DEFAULT 0, last_day INTEGER DEFAULT -1,
#|    shields INTEGER DEFAULT 0, spin_ts INTEGER DEFAULT 0, spins_total INTEGER DEFAULT 0, games_played INTEGER DEFAULT 0,
#|    rare_drops INTEGER DEFAULT 0, coins_earned INTEGER DEFAULT 0, boost_until INTEGER DEFAULT 0, gc_day INTEGER DEFAULT -1,
#|    gc_coins INTEGER DEFAULT 0, created INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS achievements (user_id INTEGER, key TEXT, ts INTEGER, PRIMARY KEY (user_id, key));
#|CREATE TABLE IF NOT EXISTS quests (user_id INTEGER, key TEXT, period INTEGER, progress INTEGER DEFAULT 0, claimed INTEGER DEFAULT 0,
#|    PRIMARY KEY (user_id, key, period));
#|CREATE TABLE IF NOT EXISTS game_sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, kind TEXT, state TEXT,
#|    status TEXT DEFAULT 'active', ts INTEGER);
#|CREATE TABLE IF NOT EXISTS feed (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, user_id INTEGER, kind TEXT, payload TEXT);
#|CREATE TABLE IF NOT EXISTS collection_items (user_id INTEGER, item TEXT, qty INTEGER DEFAULT 0, PRIMARY KEY (user_id, item));
#|CREATE TABLE IF NOT EXISTS collection_claims (user_id INTEGER, set_key TEXT, ts INTEGER, PRIMARY KEY (user_id, set_key));
#|CREATE TABLE IF NOT EXISTS promo_redeems (user_id INTEGER, code TEXT, ts INTEGER, PRIMARY KEY (user_id, code));
#|CREATE TABLE IF NOT EXISTS order_rewards (order_id INTEGER PRIMARY KEY, user_id INTEGER, coins INTEGER, xp INTEGER, revoked INTEGER DEFAULT 0);
#|CREATE TABLE IF NOT EXISTS support_tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, subject TEXT, order_id INTEGER DEFAULT 0,
#|    status TEXT DEFAULT 'open', created INTEGER, updated INTEGER);
#|CREATE TABLE IF NOT EXISTS ticket_msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER, from_admin INTEGER, text TEXT, ts INTEGER);
#|CREATE TABLE IF NOT EXISTS audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, admin_id INTEGER, action TEXT, target TEXT, details TEXT);
#|CREATE INDEX IF NOT EXISTS idx_feed_id ON feed(id);
#|CREATE INDEX IF NOT EXISTS idx_tickets_user ON support_tickets(user_id, status);
#|"""
#|
#|
#|async def migrate():
#|    """Безпечні міграції: нові таблиці — CREATE IF NOT EXISTS, нові колонки — через PRAGMA table_info + ALTER TABLE."""
#|    await db._db.executescript(SCHEMA)
#|    await db._db.commit()
#|    for table, col, ddl in (("promos", "expires", "INTEGER DEFAULT 0"), ("promos", "first_only", "INTEGER DEFAULT 0"),
#|                            ("promos", "category", "TEXT DEFAULT ''"), ("promos", "reward_kind", "TEXT DEFAULT ''"),
#|                            ("promos", "reward_value", "REAL DEFAULT 0")):
#|        cols = {r["name"] for r in await db.fetchall(f"PRAGMA table_info({table})")}
#|        if col not in cols:
#|            await db._db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
#|    await db._db.commit()
#|
#|
#|# ───────────── утиліти ─────────────
#|def L(lang, uk, ru):
#|    return ru if lang == "ru" else uk
#|
#|
#|def num(s: dict, key: str, default: float = 0.0) -> float:
#|    try:
#|        return float(s.get(key, default))
#|    except (TypeError, ValueError):
#|        return float(default)
#|
#|
#|def bar(cur, tgt, n=8) -> str:
#|    k = 0 if tgt <= 0 else max(0, min(n, int(n * cur / tgt)))
#|    return "▰" * k + "▱" * (n - k)
#|
#|
#|_locks: dict[int, asyncio.Lock] = {}
#|_rl: dict[tuple, float] = {}
#|
#|
#|def ulock(uid: int) -> asyncio.Lock:
#|    return _locks.setdefault(uid, asyncio.Lock())
#|
#|
#|def rl(uid: int, key: str, secs: float = 0.8) -> bool:
#|    """Антиспам: True, якщо дію можна виконати (з моменту попередньої минуло ≥ secs)."""
#|    t = time.monotonic()
#|    if len(_rl) > 5000:
#|        for k in [k for k, v in _rl.items() if t - v > 60]:
#|            _rl.pop(k, None)
#|    if t - _rl.get((uid, key), 0) < secs:
#|        return False
#|    _rl[(uid, key)] = t
#|    return True
#|
#|
#|async def safe_send(bot, uid: int, text: str, **kw) -> str:
#|    """Відправка з обробкою Forbidden / BadRequest / RetryAfter. Повертає ok | blocked | error."""
#|    for _ in range(2):
#|        try:
#|            await bot.send_message(uid, text, **kw)
#|            return "ok"
#|        except TelegramRetryAfter as e:
#|            await asyncio.sleep(float(e.retry_after) + 0.5)
#|        except TelegramForbiddenError:
#|            return "blocked"
#|        except TelegramBadRequest as e:
#|            log.warning("safe_send BadRequest %s: %s", uid, e)
#|            return "error"
#|        except Exception as e:
#|            log.warning("safe_send error %s: %s", uid, e)
#|            return "error"
#|    return "error"
#|
#|
#|def day_idx(tz: float, ts: float | None = None) -> int:
#|    return int(((ts if ts is not None else time.time()) + tz * 3600) // 86400)
#|
#|
#|def week_idx(d: int) -> int:
#|    return (d + 3) // 7          # тиждень починається з понеділка (1970-01-01 — четвер)
#|
#|
#|async def audit(admin_id, action, target="", details=""):
#|    await db.execute("INSERT INTO audit_log(ts,admin_id,action,target,details) VALUES(?,?,?,?,?)",
#|                     (db.now(), admin_id, action, str(target), str(details)[:400]))
#|
#|
#|# ───────────── рівні, звання, івенти ─────────────
#|TITLES = [(1, "Новачок", "Новичок"), (3, "Шукач", "Искатель"), (6, "Колекціонер", "Коллекционер"),
#|          (10, "Майстер", "Мастер"), (15, "Легенда", "Легенда")]
#|
#|
#|def level_for(xp: int) -> int:
#|    return int(math.sqrt(max(0, xp) / 50.0)) + 1
#|
#|
#|def xp_for(level: int) -> int:
#|    return 50 * (level - 1) ** 2
#|
#|
#|def title_for(level: int, lang: str) -> str:
#|    t = TITLES[0]
#|    for row in TITLES:
#|        if level >= row[0]:
#|            t = row
#|    return L(lang, t[1], t[2])
#|
#|
#|def event_info(s: dict, ts: float | None = None) -> dict | None:
#|    """Активний івент або «щасливі години»: множник XP та бонус удачі. None — немає."""
#|    ts = ts if ts is not None else time.time()
#|    until = int(num(s, "eng_event_until", 0))
#|    ev_on = s.get("eng_event_on") == "1" and (until == 0 or ts < until)
#|    f, t = int(num(s, "eng_lucky_from", 0)) % 24, int(num(s, "eng_lucky_to", 0)) % 24
#|    hour = int(((ts + num(s, "eng_tz", 2) * 3600) // 3600) % 24)
#|    lucky = f != t and ((f < t and f <= hour < t) or (f > t and (hour >= f or hour < t)))
#|    if not (ev_on or lucky):
#|        return None
#|    return {"name": (s.get("eng_event_name") or "").strip() if ev_on else "", "lucky": lucky and not ev_on,
#|            "xp": max(1.0, num(s, "eng_event_xp", 1.5)), "luck": max(0.0, num(s, "eng_event_luck", 0.5))}
#|
#|
#|def event_name(ev: dict, lang: str) -> str:
#|    return ev["name"] or ("🍀 " + L(lang, "Щасливі години", "Счастливые часы"))
#|
#|
#|# ───────────── гравець та ресурси ─────────────
#|async def player(uid: int) -> dict:
#|    p = await db.fetchone("SELECT * FROM player_stats WHERE user_id=?", (uid,))
#|    if not p:
#|        await db.execute("INSERT OR IGNORE INTO player_stats(user_id, created, energy_ts) VALUES(?,?,?)", (uid, db.now(), db.now()))
#|        p = await db.fetchone("SELECT * FROM player_stats WHERE user_id=?", (uid,))
#|    s = await db.settings()
#|    emax = max(1, int(num(s, "eng_energy_max", 5)))
#|    t = db.now()
#|    if p["energy"] < 0:
#|        await db.execute("UPDATE player_stats SET energy=?, energy_ts=? WHERE user_id=? AND energy<0", (emax, t, uid))
#|        p["energy"], p["energy_ts"] = emax, t
#|    reg = max(60, int(num(s, "eng_energy_regen_min", 30)) * 60)
#|    if p["energy"] < emax:
#|        gained = (t - p["energy_ts"]) // reg
#|        if gained > 0:
#|            ne = min(emax, p["energy"] + gained)
#|            nts = t if ne >= emax else p["energy_ts"] + gained * reg
#|            if await db.execute_rc("UPDATE player_stats SET energy=?, energy_ts=? WHERE user_id=? AND energy=?",
#|                                   (ne, nts, uid, p["energy"])) == 1:
#|                p["energy"], p["energy_ts"] = ne, nts
#|    p["emax"] = emax
#|    p["energy_next_min"] = 0 if p["energy"] >= emax else max(1, int((reg - (t - p["energy_ts"]) % reg) // 60) + 1)
#|    return p
#|
#|
#|async def add(uid: int, coins=0, tickets=0, energy=0):
#|    """Нарахування ресурсів (атомарно). Енергія не перевищує максимум."""
#|    s = await db.settings()
#|    emax = max(1, int(num(s, "eng_energy_max", 5)))
#|    await db.execute(
#|        "UPDATE player_stats SET coins=coins+?, tickets=tickets+?, energy=MIN(energy+?, MAX(energy, ?)), "
#|        "coins_earned=coins_earned+? WHERE user_id=?", (coins, tickets, energy, emax, max(0, coins), uid))
#|
#|
#|async def spend(uid: int, coins=0, tickets=0, energy=0) -> bool:
#|    """Списання лише якщо вистачає ВСІХ ресурсів — одним атомарним запитом."""
#|    s = await db.settings()
#|    emax = max(1, int(num(s, "eng_energy_max", 5)))
#|    await player(uid)
#|    n = await db.execute_rc(
#|        "UPDATE player_stats SET coins=coins-?, tickets=tickets-?, energy=energy-?, "
#|        "energy_ts=CASE WHEN energy>=? THEN ? ELSE energy_ts END "
#|        "WHERE user_id=? AND coins>=? AND tickets>=? AND energy>=?",
#|        (coins, tickets, energy, emax, db.now(), uid, coins, tickets, energy))
#|    return n == 1
#|
#|
#|def fmt_rewards(lang: str, r: dict) -> str:
#|    parts = []
#|    if r.get("coins"):
#|        parts.append(f"+{r['coins']} 🪙")
#|    if r.get("tickets"):
#|        parts.append(f"+{r['tickets']} 🎟")
#|    if r.get("energy"):
#|        parts.append(f"+{r['energy']} ⚡")
#|    if r.get("xp"):
#|        parts.append(f"+{r['xp']} XP")
#|    return " · ".join(parts) or "—"
#|
#|
#|async def give(bot, uid: int, r: dict, source: str = "") -> dict:
#|    """Видати набір нагород {coins,tickets,energy,xp}. XP множиться на бусти/івент, тому повертається фактичне значення."""
#|    out = dict(r)
#|    if r.get("coins") or r.get("tickets") or r.get("energy"):
#|        await player(uid)
#|        await add(uid, coins=int(r.get("coins", 0)), tickets=int(r.get("tickets", 0)), energy=int(r.get("energy", 0)))
#|    if r.get("xp"):
#|        out["xp"] = await grant_xp(bot, uid, int(r["xp"]))
#|    return out
#|
#|
#|async def grant_xp(bot, uid: int, amount: int) -> int:
#|    """Нараховує XP з урахуванням eng_xp_mult, івенту та буста; піднімає рівень і видає бонус за рівень."""
#|    s = await db.settings()
#|    p = await player(uid)
#|    mult = max(0.0, num(s, "eng_xp_mult", 1))
#|    ev = event_info(s)
#|    if ev:
#|        mult *= ev["xp"]
#|    if p["boost_until"] > db.now():
#|        mult *= 1.5
#|    gain = max(1, int(round(amount * mult)))
#|    await db.execute("UPDATE player_stats SET xp=xp+? WHERE user_id=?", (gain, uid))
#|    p = await db.fetchone("SELECT xp, level FROM player_stats WHERE user_id=?", (uid,))
#|    new_lvl = level_for(p["xp"])
#|    if new_lvl > p["level"] and await db.execute_rc("UPDATE player_stats SET level=? WHERE user_id=? AND level<?", (new_lvl, uid, new_lvl)) == 1:
#|        for lvl in range(p["level"] + 1, new_lvl + 1):
#|            bonus_c = 25 * lvl
#|            extra_t = 1 if lvl % 5 == 0 else 0
#|            await add(uid, coins=bonus_c, tickets=extra_t)
#|            if bot:
#|                u = await db.get_user(uid) or {}
#|                lang = u.get("lang", "uk")
#|                await safe_send(bot, uid, await db.t("eng_levelup", lang, lvl=lvl, title=title_for(lvl, lang), coins=bonus_c,
#|                                                     extra=f" · +{extra_t} 🎟" if extra_t else ""))
#|    return gain
#|
#|
#|# ───────────── лут-бокс ─────────────
#|RARITIES = ["common", "rare", "epic", "legendary", "mythic"]
#|R_EMOJI = {"common": "⚪", "rare": "🔵", "epic": "🟣", "legendary": "🟡", "mythic": "🔴"}
#|R_NAME = {"common": ("Common", "Common"), "rare": ("Rare", "Rare"), "epic": ("Epic", "Epic"),
#|          "legendary": ("Legendary", "Legendary"), "mythic": ("Mythic", "Mythic")}
#|LOOT = {
#|    "common": dict(coins=(5, 15), xp=5),
#|    "rare": dict(coins=(20, 40), xp=12, energy=1),
#|    "epic": dict(coins=(50, 90), xp=25, tickets=1),
#|    "legendary": dict(coins=(120, 200), xp=50, tickets=2, promo=0.35),
#|    "mythic": dict(coins=(300, 500), xp=100, tickets=3, promo=1.0),
#|}
#|DEFAULT_WEIGHTS = {"common": 55, "rare": 26, "epic": 12, "legendary": 6, "mythic": 1}
#|COLLECTIONS = {
#|    "adopt": {"name": ("Adopt Me", "Adopt Me"), "bonus": dict(coins=200, tickets=3),
#|              "items": [("egg", "🥚", "Яйце", "Яйцо"), ("cat", "🐱", "Кіт", "Кот"), ("dog", "🐶", "Пес", "Пёс"),
#|                        ("unicorn", "🦄", "Єдиноріг", "Единорог"), ("dragon", "🐉", "Дракон", "Дракон")]},
#|    "mm2": {"name": ("MM2", "MM2"), "bonus": dict(coins=200, tickets=3),
#|            "items": [("knife", "🔪", "Ніж", "Нож"), ("gun", "🔫", "Пістолет", "Пистолет"), ("blade", "🗡", "Клинок", "Клинок"),
#|                      ("skull", "💀", "Череп", "Череп"), ("pumpkin", "🎃", "Гарбуз", "Тыква")]},
#|}
#|_POOL = {"common": (0, 1), "rare": (1, 2), "epic": (2, 3), "legendary": (3, 4), "mythic": (4,)}
#|
#|
#|def weights(s: dict, luck: float = 0.0) -> list[float]:
#|    try:
#|        w = json.loads(s.get("eng_loot_weights") or "{}")
#|        if not isinstance(w, dict):
#|            raise ValueError
#|    except ValueError:
#|        w = {}
#|    out = []
#|    for r in RARITIES:
#|        v = max(0.0, float(w.get(r, DEFAULT_WEIGHTS[r]) or 0))
#|        if r in ("epic", "legendary", "mythic"):
#|            v *= 1 + luck
#|        out.append(v)
#|    return out if sum(out) > 0 else [DEFAULT_WEIGHTS[r] for r in RARITIES]
#|
#|
#|async def spin_status(uid: int) -> dict:
#|    s = await db.settings()
#|    p = await player(uid)
#|    cd = int(max(0.0, num(s, "eng_spin_cd_h", 24)) * 3600)
#|    left = max(0, p["spin_ts"] + cd - db.now())
#|    return {"ready": left == 0, "left": left, "cost": max(1, int(num(s, "eng_spin_ticket_cost", 1))), "tickets": p["tickets"]}
#|
#|
#|async def create_promo(percent: float, days: float, kind: str = "", value: float = 0, uses: int = 1, prefix: str = "LUCK",
#|                       first_only: int = 0, category: str = "") -> str:
#|    code = prefix + "".join(rnd.choices(string.ascii_uppercase + string.digits, k=6))
#|    await db.save_promo({"code": code, "percent": percent, "fixed": 0, "uses_left": uses, "min_total": 0, "active": 1,
#|                         "expires": int(db.now() + days * 86400) if days else 0, "reward_kind": kind, "reward_value": value,
#|                         "first_only": first_only, "category": category})
#|    return code
#|
#|
#|async def spin(bot, user: dict, paid: bool = False):
#|    """Крутка лут-боксу. Безкоштовна — раз на eng_spin_cd_h годин (CAS по spin_ts), платна — за квитки.
#|    Повертає (результат, None) або (дані, ключ_помилки): wait | tickets."""
#|    uid = user["id"]
#|    async with ulock(uid):
#|        s = await db.settings()
#|        await player(uid)
#|        t = db.now()
#|        if paid:
#|            cost = max(1, int(num(s, "eng_spin_ticket_cost", 1)))
#|            if not await spend(uid, tickets=cost):
#|                return None, "tickets"
#|        else:
#|            cd = int(max(0.0, num(s, "eng_spin_cd_h", 24)) * 3600)
#|            if await db.execute_rc("UPDATE player_stats SET spin_ts=? WHERE user_id=? AND spin_ts<=?", (t, uid, t - cd)) != 1:
#|                return await spin_status(uid), "wait"
#|        ev = event_info(s)
#|        luck = ev["luck"] if ev else 0.0
#|        rar = rnd.choices(RARITIES, weights=weights(s, luck))[0]
#|        cfg = LOOT[rar]
#|        coins = int(round(rnd.randint(*cfg["coins"]) * max(0.0, num(s, "eng_coin_mult", 1))))
#|        res = {"rarity": rar, "coins": coins, "tickets": cfg.get("tickets", 0), "energy": cfg.get("energy", 0),
#|               "xp": 0, "promo": None, "boost": False, "coll": None, "set_done": None}
#|        await add(uid, coins=coins, tickets=res["tickets"], energy=res["energy"])
#|        await db.execute("UPDATE player_stats SET spins_total=spins_total+1, rare_drops=rare_drops+? WHERE user_id=?",
#|                         (1 if rar in ("legendary", "mythic") else 0, uid))
#|        if cfg.get("promo") and rnd.random() < cfg["promo"]:
#|            pct, days = num(s, "eng_promo_percent", 3), num(s, "eng_promo_days", 7)
#|            if pct > 0:
#|                res["promo"] = {"code": await create_promo(pct, days), "percent": pct, "days": int(days)}
#|        if rar in ("epic", "legendary", "mythic") and rnd.random() < 0.3:
#|            await db.execute("UPDATE player_stats SET boost_until=MAX(boost_until, ?)+3600 WHERE user_id=?", (t, uid))
#|            res["boost"] = True
#|        if rnd.random() < 0.3:
#|            res["coll"], res["set_done"] = await _collect(bot, uid, rar)
#|        res["xp"] = await grant_xp(bot, uid, cfg["xp"])
#|    await progress(uid, "spin")
#|    if rar in ("epic", "legendary", "mythic"):
#|        await feed_add(uid, "drop", {"rarity": rar, "coins": coins})
#|    await check_achievements(bot, uid)
#|    return res, None
#|
#|
#|async def _collect(bot, uid: int, rar: str):
#|    set_key = rnd.choice(list(COLLECTIONS))
#|    items = COLLECTIONS[set_key]["items"]
#|    idx = rnd.choice(_POOL[rar])
#|    item = items[idx]
#|    key = f"{set_key}:{item[0]}"
#|    await db.execute("INSERT INTO collection_items(user_id,item,qty) VALUES(?,?,1) ON CONFLICT(user_id,item) DO UPDATE SET qty=qty+1", (uid, key))
#|    have = await db.fetchone("SELECT COUNT(*) n FROM collection_items WHERE user_id=? AND item LIKE ? AND qty>0", (uid, set_key + ":%"))
#|    info = {"set": set_key, "emoji": item[1], "name_uk": item[2], "name_ru": item[3], "have": have["n"], "total": len(items)}
#|    done = None
#|    if have["n"] >= len(items) and await db.execute_rc("INSERT OR IGNORE INTO collection_claims(user_id,set_key,ts) VALUES(?,?,?)",
#|                                                       (uid, set_key, db.now())) == 1:
#|        bonus = COLLECTIONS[set_key]["bonus"]
#|        await add(uid, coins=bonus.get("coins", 0), tickets=bonus.get("tickets", 0))
#|        done = {"set": set_key, "bonus": bonus}
#|    return info, done
#|
#|
#|async def collections(uid: int) -> list[dict]:
#|    rows = {r["item"]: r["qty"] for r in await db.fetchall("SELECT item, qty FROM collection_items WHERE user_id=?", (uid,))}
#|    claimed = {r["set_key"] for r in await db.fetchall("SELECT set_key FROM collection_claims WHERE user_id=?", (uid,))}
#|    out = []
#|    for key, c in COLLECTIONS.items():
#|        items = [{"emoji": i[1], "name_uk": i[2], "name_ru": i[3], "qty": rows.get(f"{key}:{i[0]}", 0)} for i in c["items"]]
#|        out.append({"key": key, "name": c["name"], "items": items, "have": sum(1 for i in items if i["qty"] > 0),
#|                    "total": len(items), "claimed": key in claimed, "bonus": c["bonus"]})
#|    return out
#|
#|
#|# ───────────── серія візитів ─────────────
#|MILESTONES = {7: dict(coins=100, tickets=2), 14: dict(coins=250, tickets=3, energy=5), 30: dict(coins=600, tickets=5)}
#|
#|
#|async def checkin(bot, user: dict):
#|    """Щоденна відмітка: серія, автозахист щитами, великі нагороди на 7/14/30-й день. Повертає (результат, помилка)."""
#|    uid = user["id"]
#|    async with ulock(uid):
#|        s = await db.settings()
#|        tz = num(s, "eng_tz", 2)
#|        today = day_idx(tz)
#|        p = await player(uid)
#|        last = p["last_day"]
#|        if last == today:
#|            return None, "done"
#|        saved = 0
#|        lost = False
#|        if last < 0 or last == today - 1:
#|            streak = p["streak"] + 1 if last >= 0 else 1
#|        else:
#|            gap = today - last - 1
#|            if gap <= p["shields"]:
#|                saved, streak = gap, p["streak"] + 1
#|            else:
#|                streak, lost = 1, p["streak"] > 1
#|        if await db.execute_rc(
#|                "UPDATE player_stats SET last_day=?, streak=?, best_streak=MAX(best_streak,?), shields=shields-? "
#|                "WHERE user_id=? AND last_day<?", (today, streak, streak, saved, uid, today)) != 1:
#|            return None, "done"
#|        base = int(round((num(s, "eng_checkin_coins", 10) + min(streak, 10) * 2) * max(0.0, num(s, "eng_coin_mult", 1))))
#|        reward = {"coins": base, "xp": 10}
#|        key = streak if streak in MILESTONES else (30 if streak > 30 and streak % 30 == 0 else None)
#|        milestone = None
#|        if key:
#|            milestone = key
#|            for k, v in MILESTONES[key].items():
#|                reward[k] = reward.get(k, 0) + v
#|        reward = await give(bot, uid, reward)
#|    await progress(uid, "checkin")
#|    await check_achievements(bot, uid)
#|    return {"streak": streak, "reward": reward, "saved": saved, "lost": lost, "milestone": milestone}, None
#|
#|
#|async def buy_shield(uid: int):
#|    s = await db.settings()
#|    cost, mx = int(num(s, "eng_shield_cost", 80)), int(num(s, "eng_shield_max", 3))
#|    await player(uid)
#|    n = await db.execute_rc("UPDATE player_stats SET coins=coins-?, shields=shields+1 WHERE user_id=? AND coins>=? AND shields<?",
#|                            (cost, uid, cost, mx))
#|    if n == 1:
#|        p = await db.fetchone("SELECT shields FROM player_stats WHERE user_id=?", (uid,))
#|        return {"shields": p["shields"], "cost": cost}, None
#|    p = await db.fetchone("SELECT shields FROM player_stats WHERE user_id=?", (uid,))
#|    return {"max": mx, "cost": cost}, ("max" if p["shields"] >= mx else "coins")
#|
#|
#|async def buy_promo(uid: int):
#|    """Конверсія монет у реальну знижку (контрольований вихід: вартість і % задає власник)."""
#|    s = await db.settings()
#|    cost, pct, days = int(num(s, "eng_coin_promo_cost", 300)), num(s, "eng_coin_promo_percent", 5), num(s, "eng_promo_days", 7)
#|    if pct <= 0 or not await spend(uid, coins=cost):
#|        return None, "coins"
#|    code = await create_promo(pct, days, prefix="CN")
#|    return {"code": code, "percent": pct, "days": int(days), "cost": cost}, None
#|
#|
#|# ───────────── квести ─────────────
#|QUESTS = [
#|    dict(key="d_visit", period="d", kind="visit", target=1, r=dict(coins=5, xp=5), uk="Зайти в ігровий центр", ru="Зайти в игровой центр"),
#|    dict(key="d_checkin", period="d", kind="checkin", target=1, r=dict(coins=8, xp=5), uk="Відмітитися сьогодні", ru="Отметиться сегодня"),
#|    dict(key="d_spin", period="d", kind="spin", target=1, r=dict(coins=10, xp=10), uk="Відкрити лут-бокс", ru="Открыть лут-бокс"),
#|    dict(key="d_games", period="d", kind="game", target=2, r=dict(coins=15, energy=1, xp=10), uk="Зіграти 2 раунди міні-ігор", ru="Сыграть 2 раунда мини-игр"),
#|    dict(key="w_checkin", period="w", kind="checkin", target=5, r=dict(coins=60, tickets=1, xp=30), uk="Відмітитися 5 днів цього тижня", ru="Отметиться 5 дней на этой неделе"),
#|    dict(key="w_games", period="w", kind="game", target=10, r=dict(coins=80, tickets=1, xp=40), uk="Зіграти 10 раундів за тиждень", ru="Сыграть 10 раундов за неделю"),
#|    dict(key="w_spin", period="w", kind="spin", target=5, r=dict(coins=60, tickets=1, xp=30), uk="Відкрити 5 лут-боксів", ru="Открыть 5 лут-боксов"),
#|    dict(key="w_promo", period="w", kind="promo", target=1, r=dict(coins=40, xp=20), uk="Активувати промокод", ru="Активировать промокод"),
#|    dict(key="w_order", period="w", kind="order", target=1, r=dict(coins=120, tickets=2, xp=60), uk="Оформити замовлення", ru="Оформить заказ"),
#|    dict(key="w_upgrade", period="w", kind="upgrade", target=1, r=dict(coins=100, tickets=1, xp=50), uk="Зробити апгрейд", ru="Сделать апгрейд"),
#|    dict(key="w_invite", period="w", kind="invite", target=1, r=dict(coins=100, tickets=1, xp=40), uk="Запросити друга", ru="Пригласить друга"),
#|]
#|QUEST_BY_KEY = {q["key"]: q for q in QUESTS}
#|
#|
#|async def _period(q: dict) -> int:
#|    tz = num(await db.settings(), "eng_tz", 2)
#|    d = day_idx(tz)
#|    return d if q["period"] == "d" else week_idx(d)
#|
#|
#|async def progress(uid: int, kind: str, n: int = 1):
#|    """Прогрес квестів за подією (visit/checkin/spin/game/promo/order/upgrade/invite). Не перевищує target."""
#|    try:
#|        for q in QUESTS:
#|            if q["kind"] != kind:
#|                continue
#|            per = await _period(q)
#|            await db.execute(
#|                "INSERT INTO quests(user_id,key,period,progress) VALUES(?,?,?,?) "
#|                "ON CONFLICT(user_id,key,period) DO UPDATE SET progress=MIN(?, progress+?) WHERE claimed=0",
#|                (uid, q["key"], per, min(n, q["target"]), q["target"], n))
#|    except Exception as e:
#|        log.warning("progress failed: %s", e)
#|
#|
#|async def quests_state(uid: int, lang: str) -> list[dict]:
#|    out = []
#|    for q in QUESTS:
#|        per = await _period(q)
#|        r = await db.fetchone("SELECT progress, claimed FROM quests WHERE user_id=? AND key=? AND period=?", (uid, q["key"], per))
#|        out.append({"key": q["key"], "period": q["period"], "name": L(lang, q["uk"], q["ru"]), "target": q["target"],
#|                    "progress": min(q["target"], (r or {}).get("progress", 0)), "claimed": bool((r or {}).get("claimed", 0)),
#|                    "reward": fmt_rewards(lang, q["r"])})
#|    return out
#|
#|
#|async def claim_quest(bot, uid: int, key: str):
#|    q = QUEST_BY_KEY.get(key)
#|    if not q:
#|        return None, "na"
#|    per = await _period(q)
#|    async with ulock(uid):
#|        n = await db.execute_rc("UPDATE quests SET claimed=1 WHERE user_id=? AND key=? AND period=? AND claimed=0 AND progress>=?",
#|                                (uid, key, per, q["target"]))
#|        if n != 1:
#|            return None, "na"
#|        rew = dict(q["r"])
#|        rew["coins"] = int(round(rew.get("coins", 0) * max(0.0, num(await db.settings(), "eng_coin_mult", 1))))
#|        rew = await give(bot, uid, rew)
#|    await check_achievements(bot, uid)
#|    return rew, None
#|
#|
#|# ───────────── ачівки ─────────────
#|ACHS = [
#|    dict(key="first_spin", m="spins", t=1, r=dict(coins=20), uk=("Перший крок", "Відкрий перший лут-бокс"), ru=("Первый шаг", "Открой первый лут-бокс")),
#|    dict(key="buyer", m="orders", t=1, r=dict(coins=50, tickets=1), uk=("Перша покупка", "Оформи першу покупку"), ru=("Первая покупка", "Оформи первую покупку")),
#|    dict(key="streak7", m="best_streak", t=7, r=dict(coins=50, tickets=2), uk=("7 днів у грі", "Серія візитів 7 днів"), ru=("7 дней в игре", "Серия визитов 7 дней")),
#|    dict(key="streak30", m="best_streak", t=30, r=dict(coins=300, tickets=5), uk=("Незламний", "Серія візитів 30 днів"), ru=("Несокрушимый", "Серия визитов 30 дней")),
#|    dict(key="rare_hunter", m="rare_drops", t=3, r=dict(coins=100, tickets=2), uk=("Мисливець за рідкістю", "Вибий 3 Legendary/Mythic"), ru=("Охотник за редкостью", "Выбей 3 Legendary/Mythic")),
#|    dict(key="gamer", m="games", t=25, r=dict(coins=80, energy=2), uk=("Ігроман", "Зіграй 25 раундів міні-ігор"), ru=("Игроман", "Сыграй 25 раундов мини-игр")),
#|    dict(key="upg_master", m="upgrades", t=5, r=dict(coins=120, tickets=2), uk=("Майстер апгрейдів", "Зроби 5 апгрейдів"), ru=("Мастер апгрейдов", "Сделай 5 апгрейдов")),
#|    dict(key="upg_win", m="upg_wins", t=1, r=dict(coins=60, tickets=1), uk=("Щасливчик", "Виграй апгрейд"), ru=("Счастливчик", "Выиграй апгрейд")),
#|    dict(key="ambassador", m="ref_buyers", t=3, r=dict(coins=200, tickets=3), uk=("Амбасадор", "3 друзі зробили покупку"), ru=("Амбассадор", "3 друга сделали покупку")),
#|    dict(key="collector", m="coll", t=5, r=dict(coins=100, tickets=2), uk=("Колекціонер", "Збери 5 різних предметів колекцій"), ru=("Коллекционер", "Собери 5 разных предметов коллекций")),
#|    dict(key="tycoon", m="coins_earned", t=2000, r=dict(coins=150, tickets=2), uk=("Багатій", "Заробіть 2000 монет"), ru=("Богач", "Заработай 2000 монет")),
#|    dict(key="level5", m="level", t=5, r=dict(coins=100, tickets=2), uk=("Рівень 5", "Досягни 5 рівня"), ru=("Уровень 5", "Достигни 5 уровня")),
#|]
#|
#|
#|async def metrics(uid: int) -> dict:
#|    p = await player(uid)
#|    u = await db.get_user(uid) or {}
#|    up = await db.fetchone("SELECT COUNT(*) n, COALESCE(SUM(win),0) w FROM upgrades WHERE user_id=?", (uid,)) or {"n": 0, "w": 0}
#|    rb = await db.fetchone("SELECT COUNT(*) n FROM users WHERE ref_by=? AND COALESCE(ref_rewarded,0)=1", (uid,))
#|    cl = await db.fetchone("SELECT COUNT(*) n FROM collection_items WHERE user_id=? AND qty>0", (uid,))
#|    return {"spins": p["spins_total"], "orders": int(u.get("orders_count") or 0), "best_streak": p["best_streak"], "rare_drops": p["rare_drops"],
#|            "games": p["games_played"], "upgrades": up["n"], "upg_wins": int(up["w"]), "ref_buyers": rb["n"], "coll": cl["n"],
#|            "coins_earned": p["coins_earned"], "level": p["level"]}
#|
#|
#|async def check_achievements(bot, uid: int) -> list[str]:
#|    """Розблоковує виконані ачівки (атомарно, один раз), видає нагороду й надсилає сповіщення."""
#|    got = []
#|    try:
#|        m = await metrics(uid)
#|        have = {r["key"] for r in await db.fetchall("SELECT key FROM achievements WHERE user_id=?", (uid,))}
#|        for a in ACHS:
#|            if a["key"] in have or m.get(a["m"], 0) < a["t"]:
#|                continue
#|            if await db.execute_rc("INSERT OR IGNORE INTO achievements(user_id,key,ts) VALUES(?,?,?)", (uid, a["key"], db.now())) != 1:
#|                continue
#|            got.append(a["key"])
#|            await add(uid, coins=a["r"].get("coins", 0), tickets=a["r"].get("tickets", 0), energy=a["r"].get("energy", 0))
#|            if bot:
#|                u = await db.get_user(uid) or {}
#|                lang = u.get("lang", "uk")
#|                nm, ds = a[lang if lang == "ru" else "uk"]
#|                await safe_send(bot, uid, await db.t("eng_ach_unlocked", lang, name=f"<b>{nm}</b>", desc=ds, lines=fmt_rewards(lang, a["r"])))
#|    except Exception as e:
#|        log.warning("check_achievements failed: %s", e)
#|    return got
#|
#|
#|async def achievements_state(uid: int, lang: str) -> list[dict]:
#|    m = await metrics(uid)
#|    have = {r["key"] for r in await db.fetchall("SELECT key FROM achievements WHERE user_id=?", (uid,))}
#|    out = []
#|    for a in ACHS:
#|        nm, ds = a["ru"] if lang == "ru" else a["uk"]
#|        out.append({"key": a["key"], "name": nm, "desc": ds, "progress": min(a["t"], m.get(a["m"], 0)), "target": a["t"],
#|                    "done": a["key"] in have, "reward": fmt_rewards(lang, a["r"])})
#|    return out
#|
#|
#|# ───────────── стрічка дропів ─────────────
#|async def feed_add(uid: int, kind: str, payload: dict):
#|    s = await db.settings()
#|    if s.get("eng_feed_on") != "1":
#|        return
#|    await db.execute("INSERT INTO feed(ts,user_id,kind,payload) VALUES(?,?,?,?)", (db.now(), uid, kind, json.dumps(payload, ensure_ascii=False)))
#|    await db.execute("DELETE FROM feed WHERE id < (SELECT MAX(id) FROM feed) - 300")
#|
#|
#|async def feed_list(lang: str, limit: int = 8) -> list[str]:
#|    s = await db.settings()
#|    if s.get("eng_feed_on") != "1":
#|        return []
#|    mode = s.get("eng_feed_names", "mask")
#|    rows = await db.fetchall("SELECT f.ts, f.kind, f.payload, u.first_name FROM feed f LEFT JOIN users u ON u.id=f.user_id ORDER BY f.id DESC LIMIT ?", (limit,))
#|    out = []
#|    for r in rows:
#|        try:
#|            pl = json.loads(r["payload"] or "{}")
#|        except ValueError:
#|            pl = {}
#|        nm = (r["first_name"] or "").strip()
#|        name = await db.t("eng_anon", lang) if (mode == "hide" or not nm) else (nm if mode == "show" else nm[:1] + "***")
#|        ago = max(1, (db.now() - r["ts"]) // 60)
#|        if r["kind"] == "drop":
#|            rr = pl.get("rarity", "epic")
#|            line = await db.t("eng_feed_drop", lang, name=name, emoji=R_EMOJI.get(rr, "🟣"), rarity=R_NAME.get(rr, ("", ""))[0], coins=pl.get("coins", 0))
#|        elif r["kind"] == "game":
#|            line = await db.t("eng_feed_game", lang, name=name, coins=pl.get("coins", 0))
#|        else:
#|            line = await db.t("eng_feed_upg", lang, name=name, item=pl.get("item", "?"))
#|        out.append(f"{line} · {await db.t('eng_feed_ago', lang, n=ago)}")
#|    return out
#|
#|
#|# ───────────── міні-ігри ─────────────
#|CHEST_LADDER = [2, 4, 8]
#|HILO_LADDER = [1.6, 2.8, 4.5, 7, 11]
#|
#|
#|async def _base(s: dict) -> int:
#|    return max(1, int(round(num(s, "eng_game_base", 15) * max(0.0, num(s, "eng_coin_mult", 1)))))
#|
#|
#|async def game_start(bot, user: dict, kind: str):
#|    """Старт раунду: списує 1 енергію (атомарно) і створює серверну сесію з чесним результатом, який гравцю не видно."""
#|    uid = user["id"]
#|    async with ulock(uid):
#|        if await db.fetchone("SELECT id FROM game_sessions WHERE user_id=? AND status='active' AND ts>?", (uid, db.now() - 600)):
#|            await db.execute("UPDATE game_sessions SET status='abandoned' WHERE user_id=? AND status='active'", (uid,))
#|        if not await spend(uid, energy=1):
#|            p = await player(uid)
#|            return None, {"minutes": p["energy_next_min"]}, "energy"
#|        if kind == "chests":
#|            state = {"round": 0, "traps": [rnd.randrange(3) for _ in range(3)], "prize": 0}
#|        else:
#|            state = {"cur": rnd.randint(1, 13), "streak": 0, "prize": 0}
#|        sid = await db.execute("INSERT INTO game_sessions(user_id,kind,state,ts) VALUES(?,?,?,?)", (uid, kind, json.dumps(state), db.now()))
#|    return sid, state, None
#|
#|
#|async def _load(uid: int, sid: int):
#|    r = await db.fetchone("SELECT * FROM game_sessions WHERE id=? AND user_id=? AND status='active'", (sid, uid))
#|    if not r:
#|        return None
#|    r["state"] = json.loads(r["state"])
#|    return r
#|
#|
#|async def _finish(bot, uid: int, sess: dict, prize: int, rounds_won: int):
#|    """Фіксує завершення раунду (CAS по статусу) і видає нагороду з урахуванням денного ліміту."""
#|    if await db.execute_rc("UPDATE game_sessions SET status='done' WHERE id=? AND status='active'", (sess["id"],)) != 1:
#|        return None
#|    s = await db.settings()
#|    paid, capped = 0, False
#|    if prize > 0:
#|        tz = num(s, "eng_tz", 2)
#|        today = day_idx(tz)
#|        p = await db.fetchone("SELECT gc_day, gc_coins FROM player_stats WHERE user_id=?", (uid,))
#|        used = p["gc_coins"] if p["gc_day"] == today else 0
#|        cap = int(num(s, "eng_game_daily_cap", 300))
#|        paid = max(0, min(prize, cap - used))
#|        capped = paid < prize
#|        await db.execute("UPDATE player_stats SET gc_day=?, gc_coins=? WHERE user_id=?", (today, used + paid, uid))
#|        if paid:
#|            await add(uid, coins=paid)
#|    await db.execute("UPDATE player_stats SET games_played=games_played+1 WHERE user_id=?", (uid,))
#|    xp = await grant_xp(bot, uid, 5 + 4 * rounds_won)
#|    await progress(uid, "game")
#|    if paid >= int(num(s, "eng_feed_min_coins", 100)):
#|        await feed_add(uid, "game", {"coins": paid})
#|    await check_achievements(bot, uid)
#|    return {"paid": paid, "capped": capped, "cap": int(num(s, "eng_game_daily_cap", 300)), "xp": xp}
#|
#|
#|async def chests_pick(bot, user: dict, sid: int, idx: int):
#|    uid = user["id"]
#|    async with ulock(uid):
#|        sess = await _load(uid, sid)
#|        if not sess or sess["kind"] != "chests" or not 0 <= idx <= 2:
#|            return None, "gone"
#|        st = sess["state"]
#|        r = st["round"]
#|        base = await _base(await db.settings())
#|        if idx == st["traps"][r]:
#|            fin = await _finish(bot, uid, sess, 0, r)
#|            return {"trap": True, "round": r + 1, "prize": 0, "fin": fin, "traps": st["traps"]}, None
#|        st["round"] = r + 1
#|        st["prize"] = base * CHEST_LADDER[r]
#|        if st["round"] >= 3:
#|            fin = await _finish(bot, uid, sess, st["prize"], 3)
#|            return {"trap": False, "round": 3, "prize": st["prize"], "done": True, "fin": fin}, None
#|        await db.execute("UPDATE game_sessions SET state=? WHERE id=?", (json.dumps(st), sid))
#|        return {"trap": False, "round": st["round"], "prize": st["prize"], "done": False}, None
#|
#|
#|async def hilo_guess(bot, user: dict, sid: int, up: bool):
#|    uid = user["id"]
#|    async with ulock(uid):
#|        sess = await _load(uid, sid)
#|        if not sess or sess["kind"] != "hilo":
#|            return None, "gone"
#|        st = sess["state"]
#|        new = rnd.randint(1, 13)
#|        cur = st["cur"]
#|        if new == cur:                                   # нічия: картка змінюється, нічого не втрачаємо
#|            st["cur"] = new
#|            await db.execute("UPDATE game_sessions SET state=? WHERE id=?", (json.dumps(st), sid))
#|            return {"same": True, "new": new, "cur": new, "streak": st["streak"], "prize": st["prize"]}, None
#|        ok = new > cur if up else new < cur
#|        if not ok:
#|            fin = await _finish(bot, uid, sess, 0, st["streak"])
#|            return {"win": False, "new": new, "fin": fin}, None
#|        base = await _base(await db.settings())
#|        st["streak"] += 1
#|        st["prize"] = int(round(base * HILO_LADDER[st["streak"] - 1]))
#|        st["cur"] = new
#|        if st["streak"] >= len(HILO_LADDER):
#|            fin = await _finish(bot, uid, sess, st["prize"], st["streak"])
#|            return {"win": True, "new": new, "done": True, "prize": st["prize"], "fin": fin}, None
#|        await db.execute("UPDATE game_sessions SET state=? WHERE id=?", (json.dumps(st), sid))
#|        return {"win": True, "new": new, "done": False, "cur": new, "streak": st["streak"], "prize": st["prize"]}, None
#|
#|
#|async def game_cash(bot, user: dict, sid: int):
#|    uid = user["id"]
#|    async with ulock(uid):
#|        sess = await _load(uid, sid)
#|        if not sess:
#|            return None, "gone"
#|        st = sess["state"]
#|        if st.get("prize", 0) <= 0:
#|            return None, "gone"
#|        fin = await _finish(bot, uid, sess, st["prize"], st.get("round", st.get("streak", 0)))
#|        return {"prize": st["prize"], "fin": fin}, None
#|
#|
#|# ───────────── замовлення, апгрейди, запрошення ─────────────
#|async def on_order_paid(bot, order: dict):
#|    """Нагорода за оплачене замовлення (монети + XP). Повторна оплата після скасування відновлює скасовану нагороду."""
#|    s = await db.settings()
#|    if s.get("eng_on") != "1":
#|        return
#|    uid = order["user_id"]
#|    coins = int(order["total"] * max(0.0, num(s, "eng_order_coin_rate", 1)))
#|    xp = int(num(s, "eng_order_xp", 40))
#|    async with ulock(uid):
#|        await player(uid)
#|        fresh = await db.execute_rc("INSERT OR IGNORE INTO order_rewards(order_id,user_id,coins,xp) VALUES(?,?,?,?)", (order["id"], uid, coins, xp))
#|        if fresh != 1 and await db.execute_rc("UPDATE order_rewards SET revoked=0 WHERE order_id=? AND revoked=1", (order["id"],)) != 1:
#|            return
#|        await add(uid, coins=coins)
#|        await grant_xp(bot, uid, xp)
#|    await progress(uid, "order")
#|    await check_achievements(bot, uid)
#|
#|
#|async def revoke_order(order_id: int):
#|    """Скасування/відхилення оплаченого замовлення: повертає (знімає) видані за нього монети та XP."""
#|    r = await db.fetchone("SELECT * FROM order_rewards WHERE order_id=?", (order_id,))
#|    if not r or await db.execute_rc("UPDATE order_rewards SET revoked=1 WHERE order_id=? AND revoked=0", (order_id,)) != 1:
#|        return
#|    await db.execute("UPDATE player_stats SET coins=MAX(0, coins-?), xp=MAX(0, xp-?) WHERE user_id=?", (r["coins"], r["xp"], r["user_id"]))
#|    p = await db.fetchone("SELECT xp FROM player_stats WHERE user_id=?", (r["user_id"],))
#|    if p:
#|        await db.execute("UPDATE player_stats SET level=? WHERE user_id=?", (level_for(p["xp"]), r["user_id"]))
#|    await audit(0, "order_reward_revoked", r["user_id"], f"#{order_id} -{r['coins']}🪙 -{r['xp']}XP")
#|
#|
#|async def on_upgrade(bot, user: dict, win: bool, target_name: str):
#|    s = await db.settings()
#|    if s.get("eng_on") != "1":
#|        return
#|    uid = user["id"]
#|    await player(uid)
#|    await grant_xp(bot, uid, 30 if win else 12)
#|    await progress(uid, "upgrade")
#|    if win:
#|        await feed_add(uid, "upg", {"item": target_name})
#|    await check_achievements(bot, uid)
#|
#|
#|async def on_invite(bot, ref_id: int):
#|    s = await db.settings()
#|    if s.get("eng_on") != "1":
#|        return
#|    await player(ref_id)
#|    await grant_xp(bot, ref_id, int(num(s, "eng_ref_xp", 30)))
#|    await progress(ref_id, "invite")
#|
#|
#|# ───────────── промокоди-нагороди ─────────────
#|async def redeem_promo(bot, user: dict, code: str):
#|    """Активація промокоду з нагородою (coins/tickets/energy/xp). Один користувач — один раз; ліміт активацій — атомарно."""
#|    code = (code or "").strip()[:40]
#|    if not code:
#|        return None, "bad"
#|    p = await db.fetchone("SELECT * FROM promos WHERE code=? COLLATE NOCASE", (code,))
#|    if not p or not p["active"] or p["uses_left"] == 0 or (p.get("expires") and p["expires"] < db.now()):
#|        return None, "bad"
#|    if not p.get("reward_kind"):
#|        return None, "discount"
#|    uid = user["id"]
#|    if p.get("first_only") and (int(user.get("orders_count") or 0) > 0 or await db.has_active_orders(uid)):
#|        return None, "bad"
#|    if await db.execute_rc("INSERT OR IGNORE INTO promo_redeems(user_id,code,ts) VALUES(?,?,?)", (uid, p["code"].upper(), db.now())) != 1:
#|        return None, "used"
#|    if not await db.consume_promo(p["code"]):
#|        await db.execute("DELETE FROM promo_redeems WHERE user_id=? AND code=?", (uid, p["code"].upper()))
#|        return None, "bad"
#|    val = int(p.get("reward_value") or 0)
#|    rew = {p["reward_kind"]: val} if p["reward_kind"] in ("coins", "tickets", "energy", "xp") else {}
#|    await player(uid)
#|    rew = await give(bot, uid, rew)
#|    await progress(uid, "promo")
#|    await check_achievements(bot, uid)
#|    return rew, None
#|
#|
#|# ───────────── стан для хабу / Mini App ─────────────
#|async def state(user: dict, touch: bool = False) -> dict:
#|    """Повний стан гравця для бота й Mini App. touch=True зараховує візит (квест «зайти в ігровий центр»)."""
#|    uid, lang = user["id"], user.get("lang", "uk")
#|    s = await db.settings()
#|    if touch:
#|        await progress(uid, "visit")
#|    p = await player(uid)
#|    today = day_idx(num(s, "eng_tz", 2))
#|    lvl = level_for(p["xp"])
#|    ev = event_info(s)
#|    sp = await spin_status(uid)
#|    return {
#|        "enabled": s.get("eng_on") == "1", "level": lvl, "title": title_for(lvl, lang), "xp": p["xp"], "xp_base": xp_for(lvl), "xp_need": xp_for(lvl + 1),
#|        "coins": p["coins"], "tickets": p["tickets"], "energy": p["energy"], "energy_max": p["emax"], "energy_next_min": p["energy_next_min"],
#|        "streak": p["streak"] if p["last_day"] >= today - 1 else 0, "best_streak": p["best_streak"], "shields": p["shields"],
#|        "checkin_ready": p["last_day"] != today, "spin": sp, "boost": p["boost_until"] > db.now(),
#|        "event": ({"name": event_name(ev, lang), "xp": ev["xp"], "luck": int(ev["luck"] * 100)} if ev else None),
#|        "shield_cost": int(num(s, "eng_shield_cost", 80)), "coin_promo": {"cost": int(num(s, "eng_coin_promo_cost", 300)), "percent": num(s, "eng_coin_promo_percent", 5)},
#|    }
#|
#|
#|async def hub_text(user: dict, st: dict | None = None) -> str:
#|    lang = user.get("lang", "uk")
#|    st = st or await state(user)
#|    ev = ""
#|    if st["event"]:
#|        ev = await db.t("eng_event_line", lang, name=st["event"]["name"], xp=f"{st['event']['xp']:g}", luck=st["event"]["luck"])
#|    return await db.t("eng_hub", lang, title=st["title"], lvl=st["level"], bar=bar(st["xp"] - st["xp_base"], st["xp_need"] - st["xp_base"], 10),
#|                      xp=st["xp"], need=st["xp_need"], coins=st["coins"], tickets=st["tickets"], energy=st["energy"], emax=st["energy_max"],
#|                      streak=st["streak"], shields=st["shields"], event=ev)
#|
#|
#|# ───────────── тікети підтримки ─────────────
#|SUBJECTS = {"order": "tk_subj_order", "pay": "tk_subj_pay", "withdraw": "tk_subj_withdraw", "other": "tk_subj_other"}
#|
#|
#|async def ticket_create(user: dict, subject: str, text: str):
#|    uid = user["id"]
#|    n = await db.fetchone("SELECT COUNT(*) n FROM support_tickets WHERE user_id=? AND status!='closed'", (uid,))
#|    if n["n"] >= 3:
#|        return None, "limit"
#|    last = await db.fetchone("SELECT id FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,))
#|    tid = await db.execute("INSERT INTO support_tickets(user_id,subject,order_id,created,updated) VALUES(?,?,?,?,?)",
#|                           (uid, subject if subject in SUBJECTS else "other", (last or {}).get("id", 0), db.now(), db.now()))
#|    await db.execute("INSERT INTO ticket_msgs(ticket_id,from_admin,text,ts) VALUES(?,?,?,?)", (tid, 0, text[:1500], db.now()))
#|    return tid, None
#|
#|
#|async def ticket_add_msg(tid: int, from_admin: bool, text: str):
#|    await db.execute("INSERT INTO ticket_msgs(ticket_id,from_admin,text,ts) VALUES(?,?,?,?)", (tid, 1 if from_admin else 0, text[:1500], db.now()))
#|    await db.execute("UPDATE support_tickets SET status=?, updated=? WHERE id=? AND status!='closed'",
#|                     ("answered" if from_admin else "open", db.now(), tid))
#|
#|
#|async def ticket_get(tid: int):
#|    return await db.fetchone("SELECT * FROM support_tickets WHERE id=?", (tid,))
#|
#|
#|async def ticket_close(tid: int) -> bool:
#|    return await db.execute_rc("UPDATE support_tickets SET status='closed', updated=? WHERE id=? AND status!='closed'", (db.now(), tid)) == 1
#|
#|
#|async def tickets_of(uid: int, limit=10):
#|    return await db.fetchall("SELECT * FROM support_tickets WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|
#|
#|async def tickets_open(limit=20):
#|    return await db.fetchall("SELECT t.*, u.first_name, u.username FROM support_tickets t LEFT JOIN users u ON u.id=t.user_id "
#|                             "WHERE t.status!='closed' ORDER BY t.updated DESC LIMIT ?", (limit,))
#|
#|
#|# ───────────── адмін-інструменти ─────────────
#|async def find_users(q: str, limit=8) -> list[dict]:
#|    q = (q or "").strip().lstrip("@")
#|    if not q:
#|        return []
#|    if q.isdigit():
#|        r = await db.fetchall("SELECT * FROM users WHERE id=? OR id IN (SELECT user_id FROM orders WHERE id=?) LIMIT ?", (int(q), int(q), limit))
#|        if r:
#|            return r
#|    like = f"%{q}%"
#|    return await db.fetchall("SELECT * FROM users WHERE username LIKE ? OR roblox_nick LIKE ? OR first_name LIKE ? ORDER BY last_seen DESC LIMIT ?",
#|                             (like, like, like, limit))
#|
#|
#|async def find_orders(q: str, limit=8) -> list[dict]:
#|    q = (q or "").strip().lstrip("@")
#|    if q.isdigit():
#|        r = await db.fetchall("SELECT * FROM orders WHERE id=? OR user_id=? ORDER BY id DESC LIMIT ?", (int(q), int(q), limit))
#|        if r:
#|            return r
#|    return await db.fetchall("SELECT * FROM orders WHERE roblox_nick LIKE ? ORDER BY id DESC LIMIT ?", (f"%{q}%", limit))
#|
#|
#|async def adjust(admin_id: int, uid: int, kind: str, amount: int, reason: str = "") -> dict | None:
#|    """Нарахування/списання coins|tickets|energy|xp з причиною та записом в audit_log. Баланс не йде нижче нуля."""
#|    if kind not in ("coins", "tickets", "energy", "xp") or not await db.get_user(uid):
#|        return None
#|    await player(uid)
#|    if kind == "xp":
#|        await db.execute("UPDATE player_stats SET xp=MAX(0, xp+?) WHERE user_id=?", (amount, uid))
#|        p = await db.fetchone("SELECT xp FROM player_stats WHERE user_id=?", (uid,))
#|        await db.execute("UPDATE player_stats SET level=? WHERE user_id=?", (level_for(p["xp"]), uid))
#|    else:
#|        await db.execute(f"UPDATE player_stats SET {kind}=MAX(0, {kind}+?) WHERE user_id=?", (amount, uid))
#|    await audit(admin_id, f"adjust_{kind}", uid, f"{amount:+d} · {reason}")
#|    return await db.fetchone("SELECT coins, tickets, energy, xp, level FROM player_stats WHERE user_id=?", (uid,))
#|
#|
#|async def analytics() -> dict:
#|    t = db.now()
#|    day0 = t - 86400
#|    q = db.fetchone
#|    out = {
#|        "users": (await q("SELECT COUNT(*) n FROM users"))["n"],
#|        "dau": (await q("SELECT COUNT(*) n FROM users WHERE last_seen>=?", (day0,)))["n"],
#|        "spins_today": (await q("SELECT COUNT(*) n FROM player_stats WHERE spin_ts>=?", (day0,)))["n"],
#|        "games_total": (await q("SELECT COALESCE(SUM(games_played),0) n FROM player_stats"))["n"],
#|        "games_today": (await q("SELECT COUNT(*) n FROM game_sessions WHERE ts>=? AND status='done'", (day0,)))["n"],
#|        "tickets_open": (await q("SELECT COUNT(*) n FROM support_tickets WHERE status!='closed'"))["n"],
#|        "orders": {r["status"]: r["n"] for r in await db.fetchall("SELECT status, COUNT(*) n FROM orders GROUP BY status")},
#|        "restock": await db.fetchall("SELECT p.name, COUNT(*) n FROM restock_subs s JOIN products p ON p.id=s.product_id GROUP BY s.product_id ORDER BY n DESC LIMIT 5"),
#|        "coins_in_circ": (await q("SELECT COALESCE(SUM(coins),0) n FROM player_stats"))["n"],
#|    }
#|    return out
#|@@END
#|@@FILE shopbot/engage_bot.py
#|"""Хендлери ігрового шару для бота: хаб, лут-бокс, міні-ігри, квести, ачівки, колекції, стрічка, обмін монет,
#|промокоди-нагороди, повтор замовлення, тікети підтримки та адмін-інструменти (пошук, баланс, івент, промокоди, аналітика).
#|Callback-префікси: eg: (гравець), tk: (тікети гравця), ea: (адмін). Існуючі колбеки бота не змінюються."""
#|import asyncio
#|import logging
#|
#|from aiogram import F, Router
#|from aiogram.exceptions import TelegramBadRequest
#|from aiogram.filters import Command, CommandObject
#|from aiogram.fsm.context import FSMContext
#|from aiogram.fsm.state import State, StatesGroup
#|from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
#|
#|import config
#|import db
#|import engage
#|import services
#|from engage import L, R_EMOJI, R_NAME, rl
#|from services import esc
#|
#|log = logging.getLogger("engage_bot")
#|router = Router()
#|admin = Router()
#|admin.message.filter(F.from_user.id == config.ADMIN_ID)
#|admin.callback_query.filter(F.from_user.id == config.ADMIN_ID)
#|
#|
#|class PromoEntry(StatesGroup):
#|    code = State()
#|
#|
#|class Ticket(StatesGroup):
#|    text = State()
#|    reply = State()
#|
#|
#|class AdminEng(StatesGroup):
#|    search = State()
#|    adjust = State()
#|    ticket_reply = State()
#|
#|
#|def btn(text, cb=None, url=None):
#|    return InlineKeyboardButton(text=text, url=url) if url else InlineKeyboardButton(text=text, callback_data=cb)
#|
#|
#|def kb(rows):
#|    return InlineKeyboardMarkup(inline_keyboard=rows)
#|
#|
#|async def show(ev, text, markup=None):
#|    """Редагує повідомлення (callback) або надсилає нове; не падає на «message is not modified»."""
#|    if isinstance(ev, CallbackQuery):
#|        try:
#|            if ev.message.photo or ev.message.document:
#|                await ev.message.delete()
#|                await ev.message.answer(text, reply_markup=markup)
#|            else:
#|                await ev.message.edit_text(text, reply_markup=markup)
#|        except TelegramBadRequest as e:
#|            if "not modified" not in str(e):
#|                await ev.message.answer(text, reply_markup=markup)
#|        await ev.answer()
#|    else:
#|        await ev.answer(text, reply_markup=markup)
#|
#|
#|async def gate(c, user) -> bool:
#|    """Ігровий розділ вимкнено? Антиспам 0.6 c на кнопку."""
#|    if (await db.setting("eng_on", "1")) != "1":
#|        await (c.answer(await db.t("eng_off", user["lang"]), show_alert=True) if isinstance(c, CallbackQuery) else c.answer(await db.t("eng_off", user["lang"])))
#|        return False
#|    if isinstance(c, CallbackQuery) and not rl(user["id"], "cb", 0.6):
#|        await c.answer(await db.t("eng_slow", user["lang"]))
#|        return False
#|    return True
#|
#|
#|# ───────────── хаб ─────────────
#|async def hub_kb(lang):
#|    t = lambda k: db.t(k, lang)
#|    return kb([
#|        [btn(await t("eng_btn_spin"), "eg:spin"), btn(await t("eng_btn_games"), "eg:games")],
#|        [btn(await t("eng_btn_checkin"), "eg:ci"), btn(await t("eng_btn_quests"), "eg:quests")],
#|        [btn(await t("eng_btn_ach"), "eg:ach"), btn(await t("eng_btn_coll"), "eg:coll")],
#|        [btn(await t("eng_btn_feed"), "eg:feed"), btn(await t("eng_btn_shop"), "eg:shop")],
#|        [btn(await t("eng_btn_promo"), "eg:promo"), btn(await t("eng_btn_ticket"), "tk:new")],
#|        [btn(await t("bot_menu"), "menu")],
#|    ])
#|
#|
#|async def back_kb(lang, *extra):
#|    return kb([*extra, [btn(await db.t("eng_back", lang), "eg:hub")]])
#|
#|
#|@router.callback_query(F.data == "eg:hub")
#|async def cb_hub(c: CallbackQuery, user: dict, state: FSMContext):
#|    if not await gate(c, user):
#|        return
#|    await state.clear()
#|    st = await engage.state(user, touch=True)
#|    await show(c, await engage.hub_text(user, st), await hub_kb(user["lang"]))
#|
#|
#|@router.message(Command("games"))
#|async def cmd_games(m: Message, user: dict, state: FSMContext):
#|    if not await gate(m, user):
#|        return
#|    await state.clear()
#|    st = await engage.state(user, touch=True)
#|    await m.answer(await engage.hub_text(user, st), reply_markup=await hub_kb(user["lang"]))
#|
#|
#|# ───────────── лут-бокс ─────────────
#|async def spin_screen(c, user):
#|    lang = user["lang"]
#|    sp = await engage.spin_status(user["id"])
#|    rows = []
#|    if sp["ready"]:
#|        text = await db.t("eng_spin_ready", lang)
#|        rows.append([btn(await db.t("eng_btn_spin_free", lang), "eg:sp:free")])
#|    else:
#|        text = await db.t("eng_spin_wait", lang, h=sp["left"] // 3600, m=(sp["left"] % 3600) // 60, cost=sp["cost"], t=sp["tickets"])
#|    if sp["tickets"] >= sp["cost"]:
#|        rows.append([btn(await db.t("eng_btn_spin_paid", lang, cost=sp["cost"]), "eg:sp:paid")])
#|    await show(c, text, await back_kb(lang, *rows))
#|
#|
#|@router.callback_query(F.data == "eg:spin")
#|async def cb_spin(c: CallbackQuery, user: dict):
#|    if await gate(c, user):
#|        await spin_screen(c, user)
#|
#|
#|async def spin_text(lang: str, res: dict) -> str:
#|    lines = [engage.fmt_rewards(lang, {k: res.get(k, 0) for k in ("coins", "tickets", "energy", "xp")})]
#|    if res.get("promo"):
#|        lines.append(await db.t("eng_drop_promo", lang, p=f"{res['promo']['percent']:g}", code=res["promo"]["code"], d=res["promo"]["days"]))
#|    if res.get("boost"):
#|        lines.append(await db.t("eng_drop_boost", lang))
#|    co = res.get("coll")
#|    if co:
#|        lines.append(await db.t("eng_drop_coll", lang, name=f"{co['emoji']} {co['name_ru' if lang == 'ru' else 'name_uk']}", have=co["have"], total=co["total"]))
#|    sd = res.get("set_done")
#|    if sd:
#|        nm = engage.COLLECTIONS[sd["set"]]["name"][0]
#|        lines.append(await db.t("eng_coll_done", lang, name=nm, lines=engage.fmt_rewards(lang, sd["bonus"])))
#|    r = res["rarity"]
#|    return await db.t("eng_spin_result", lang, emoji=R_EMOJI[r], rarity=R_NAME[r][0], lines="\n".join(lines))
#|
#|
#|@router.callback_query(F.data.in_({"eg:sp:free", "eg:sp:paid"}))
#|async def cb_spin_go(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    if not rl(user["id"], "spin", 2.0):
#|        await c.answer(await db.t("eng_slow", lang))
#|        return
#|    paid = c.data.endswith("paid")
#|    res, err = await engage.spin(c.bot, user, paid=paid)
#|    if err == "tickets":
#|        await c.answer(await db.t("eng_no_tickets", lang), show_alert=True)
#|        return
#|    if err == "wait":
#|        await c.answer()
#|        await spin_screen(c, user)
#|        return
#|    await c.answer()
#|    for frame in ("🎁 ⬜⬜⬜", "🎁 ⬜🟦⬜", "🎁 🟦🟪🟨"):       # покрокове «розкриття»
#|        try:
#|            await c.message.edit_text(f"{await db.t('eng_spin_open', lang)}\n\n{frame}")
#|        except TelegramBadRequest:
#|            pass
#|        await asyncio.sleep(0.55)
#|    sp = await engage.spin_status(user["id"])
#|    again = []
#|    if sp["tickets"] >= sp["cost"]:
#|        again.append([btn(await db.t("eng_spin_again", lang) + f" ({sp['cost']} 🎟)", "eg:sp:paid")])
#|    await show(c, await spin_text(lang, res), await back_kb(lang, *again))
#|
#|
#|# ───────────── серія ─────────────
#|@router.callback_query(F.data == "eg:ci")
#|async def cb_checkin(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    res, err = await engage.checkin(c.bot, user)
#|    st = await engage.state(user)
#|    shield = [[btn(await db.t("eng_shield_buy", lang, cost=st["shield_cost"]), "eg:shield")]]
#|    if err:
#|        await show(c, f"{await db.t('eng_checkin_done', lang)}\n\n🔥 {st['streak']} · 🛡 {st['shields']}", await back_kb(lang, *shield))
#|        return
#|    lines = [engage.fmt_rewards(lang, res["reward"])]
#|    if res["saved"]:
#|        lines.append(await db.t("eng_streak_saved", lang, n=res["saved"]))
#|    if res["lost"]:
#|        lines.append(await db.t("eng_streak_lost", lang))
#|    if res["milestone"]:
#|        lines.append(await db.t("eng_streak_milestone", lang, n=res["milestone"]))
#|    await show(c, await db.t("eng_checkin_ok", lang, streak=res["streak"], lines="\n".join(lines)), await back_kb(lang, *shield))
#|
#|
#|@router.callback_query(F.data == "eg:shield")
#|async def cb_shield(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    res, err = await engage.buy_shield(user["id"])
#|    if err == "max":
#|        await c.answer(await db.t("eng_shield_max", lang, n=res["max"]), show_alert=True)
#|    elif err:
#|        await c.answer(await db.t("eng_no_coins", lang), show_alert=True)
#|    else:
#|        await c.answer(await db.t("eng_shield_ok", lang, n=res["shields"]), show_alert=True)
#|
#|
#|# ───────────── міні-ігри ─────────────
#|async def games_menu(c, user):
#|    lang = user["lang"]
#|    p = await engage.player(user["id"])
#|    s = await db.settings()
#|    text = await db.t("eng_games_menu", lang, energy=p["energy"], emax=p["emax"], reg=int(engage.num(s, "eng_energy_regen_min", 30)))
#|    await show(c, text, await back_kb(lang, [btn(await db.t("eng_game_chests", lang), "eg:g:chests")],
#|                                        [btn(await db.t("eng_game_hilo", lang), "eg:g:hilo")]))
#|
#|
#|@router.callback_query(F.data == "eg:games")
#|async def cb_games(c: CallbackQuery, user: dict):
#|    if await gate(c, user):
#|        await games_menu(c, user)
#|
#|
#|def chests_kb(lang_texts: dict, sid: int, prize: int):
#|    rows = []
#|    if prize > 0:
#|        rows.append([btn(lang_texts["cash"].format(prize=prize), f"eg:cash:{sid}")])
#|    rows.append([btn(lang_texts["chest"].format(n=i + 1), f"eg:cp:{sid}:{i}") for i in range(3)])
#|    return rows
#|
#|
#|async def chest_texts(lang):
#|    return {"cash": await db.t("eng_chests_cash", lang, prize="{prize}"), "chest": await db.t("eng_chest_btn", lang, n="{n}")}
#|
#|
#|async def end_kb(lang, kind):
#|    return await back_kb(lang, [btn("🔁", f"eg:g:{kind}"), btn(await db.t("eng_btn_games", lang), "eg:games")])
#|
#|
#|async def fin_text(lang, fin):
#|    if not fin:
#|        return ""
#|    note = await db.t("eng_cap_note", lang, cap=fin["cap"]) if fin["capped"] else ""
#|    return await db.t("eng_game_cash_done", lang, coins=fin["paid"], capnote=note) + f" · +{fin['xp']} XP"
#|
#|
#|@router.callback_query(F.data.in_({"eg:g:chests", "eg:g:hilo"}))
#|async def cb_game_start(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang, kind = user["lang"], c.data.split(":")[2]
#|    sid, st, err = await engage.game_start(c.bot, user, kind)
#|    if err:
#|        await c.answer(await db.t("eng_no_energy", lang, m=st["minutes"]), show_alert=True)
#|        return
#|    if kind == "chests":
#|        base = await engage._base(await db.settings())
#|        text = await db.t("eng_chests_ask", lang, r=1, prize=base * engage.CHEST_LADDER[0])
#|        await show(c, text, kb(chests_kb(await chest_texts(lang), sid, 0)))
#|    else:
#|        base = await engage._base(await db.settings())
#|        text = await db.t("eng_hilo_ask", lang, card=st["cur"], s=0, prize=int(round(base * engage.HILO_LADDER[0])))
#|        await show(c, text, kb([[btn(await db.t("eng_hilo_up", lang), f"eg:hl:{sid}:u"), btn(await db.t("eng_hilo_down", lang), f"eg:hl:{sid}:d")]]))
#|
#|
#|@router.callback_query(F.data.startswith("eg:cp:"))
#|async def cb_chest(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    _, _, sid, idx = c.data.split(":")
#|    res, err = await engage.chests_pick(c.bot, user, int(sid), int(idx))
#|    if err:
#|        await c.answer(await db.t("eng_game_expired", lang), show_alert=True)
#|        return
#|    if res["trap"]:
#|        await show(c, f"{await db.t('eng_chests_trap', lang)}\n\n{await db.t('eng_game_over', lang)}", await end_kb(lang, "chests"))
#|        return
#|    if res.get("done"):
#|        await show(c, f"{await db.t('eng_chests_safe', lang, prize=res['prize'])}\n\n{await fin_text(lang, res['fin'])}", await end_kb(lang, "chests"))
#|        return
#|    nxt = f"{await db.t('eng_chests_safe', lang, prize=res['prize'])}\n\n{await db.t('eng_chests_ask', lang, r=res['round'] + 1, prize=res['prize'])}"
#|    await show(c, nxt, kb(chests_kb(await chest_texts(lang), int(sid), res["prize"])))
#|
#|
#|@router.callback_query(F.data.startswith("eg:hl:"))
#|async def cb_hilo(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    _, _, sid, d = c.data.split(":")
#|    res, err = await engage.hilo_guess(c.bot, user, int(sid), d == "u")
#|    if err:
#|        await c.answer(await db.t("eng_game_expired", lang), show_alert=True)
#|        return
#|    sid = int(sid)
#|    up_dn = [btn(await db.t("eng_hilo_up", lang), f"eg:hl:{sid}:u"), btn(await db.t("eng_hilo_down", lang), f"eg:hl:{sid}:d")]
#|    if res.get("same"):
#|        txt = f"{await db.t('eng_hilo_same', lang, new=res['new'])}\n\n{await db.t('eng_hilo_ask', lang, card=res['cur'], s=res['streak'], prize=res['prize'])}"
#|        rows = [up_dn] + ([[btn(await db.t("eng_chests_cash", lang, prize=res["prize"]), f"eg:cash:{sid}")]] if res["prize"] else [])
#|        await show(c, txt, kb(rows))
#|    elif not res["win"]:
#|        await show(c, f"{await db.t('eng_hilo_lose', lang, new=res['new'])}\n\n{await db.t('eng_game_over', lang)}", await end_kb(lang, "hilo"))
#|    elif res.get("done"):
#|        await show(c, f"{await db.t('eng_hilo_win', lang, new=res['new'])}\n\n{await fin_text(lang, res['fin'])}", await end_kb(lang, "hilo"))
#|    else:
#|        txt = f"{await db.t('eng_hilo_win', lang, new=res['new'])}\n\n{await db.t('eng_hilo_ask', lang, card=res['cur'], s=res['streak'], prize=res['prize'])}"
#|        await show(c, txt, kb([up_dn, [btn(await db.t("eng_chests_cash", lang, prize=res["prize"]), f"eg:cash:{sid}")]]))
#|
#|
#|@router.callback_query(F.data.startswith("eg:cash:"))
#|async def cb_cash(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    sid = int(c.data.split(":")[2])
#|    sess = await db.fetchone("SELECT kind FROM game_sessions WHERE id=? AND user_id=?", (sid, user["id"]))
#|    res, err = await engage.game_cash(c.bot, user, sid)
#|    if err:
#|        await c.answer(await db.t("eng_game_expired", lang), show_alert=True)
#|        return
#|    await show(c, await fin_text(lang, res["fin"]), await end_kb(lang, (sess or {}).get("kind", "chests")))
#|
#|
#|# ───────────── квести, ачівки, колекції, стрічка ─────────────
#|@router.callback_query(F.data == "eg:quests")
#|async def cb_quests(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    qs = await engage.quests_state(user["id"], lang)
#|    lines, rows = [await db.t("eng_quests_title", lang)], []
#|    for per, head in (("d", "eng_quests_daily"), ("w", "eng_quests_weekly")):
#|        lines.append(await db.t(head, lang))
#|        for q in (x for x in qs if x["period"] == per):
#|            mark = "✅" if q["claimed"] else ("🎁" if q["progress"] >= q["target"] else "▫️")
#|            lines.append(f"{mark} {q['name']} {engage.bar(q['progress'], q['target'], 6)} {q['progress']}/{q['target']} · {q['reward']}")
#|            if not q["claimed"] and q["progress"] >= q["target"]:
#|                rows.append([btn(await db.t("eng_quest_claim", lang, name=q["name"][:28]), f"eg:qc:{q['key']}")])
#|    await show(c, "\n".join(lines), await back_kb(lang, *rows))
#|
#|
#|@router.callback_query(F.data.startswith("eg:qc:"))
#|async def cb_quest_claim(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    rew, err = await engage.claim_quest(c.bot, user["id"], c.data.split(":")[2])
#|    if err:
#|        await c.answer(await db.t("eng_quest_na", lang), show_alert=True)
#|    else:
#|        await c.answer(await db.t("eng_quest_done", lang, lines=engage.fmt_rewards(lang, rew)), show_alert=True)
#|    await cb_quests(c, user)
#|
#|
#|@router.callback_query(F.data == "eg:ach")
#|async def cb_ach(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    items = await engage.achievements_state(user["id"], lang)
#|    lines = [await db.t("eng_ach_title", lang, n=sum(1 for a in items if a["done"]), total=len(items))]
#|    for a in items:
#|        lines.append(f"{'🏆' if a['done'] else '🔒'} <b>{esc(a['name'])}</b> — {esc(a['desc'])}\n   {engage.bar(a['progress'], a['target'])} {a['progress']}/{a['target']} · {a['reward']}")
#|    await show(c, "\n".join(lines), await back_kb(lang))
#|
#|
#|@router.callback_query(F.data == "eg:coll")
#|async def cb_coll(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    lines = [await db.t("eng_coll_title", lang)]
#|    for col in await engage.collections(user["id"]):
#|        cells = " ".join(f"{i['emoji']}×{i['qty']}" if i["qty"] else "▫️" for i in col["items"])
#|        lines.append(f"<b>{col['name'][1 if lang == 'ru' else 0]}</b> {col['have']}/{col['total']} {'✅' if col['claimed'] else ''}\n{cells}")
#|    await show(c, "\n\n".join(lines), await back_kb(lang))
#|
#|
#|@router.callback_query(F.data == "eg:feed")
#|async def cb_feed(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    rows = await engage.feed_list(lang, 10)
#|    await show(c, await db.t("eng_feed_title", lang) + ("\n".join(f"• {r}" for r in rows) if rows else await db.t("eng_feed_empty", lang)), await back_kb(lang))
#|
#|
#|# ───────────── обмін монет, промокоди ─────────────
#|@router.callback_query(F.data == "eg:shop")
#|async def cb_shop(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    st = await engage.state(user)
#|    cp = st["coin_promo"]
#|    text = await db.t("eng_shop", lang, coins=st["coins"], p=f"{cp['percent']:g}", cost=cp["cost"], shield=st["shield_cost"])
#|    await show(c, text, await back_kb(lang, [btn(await db.t("eng_shop_promo", lang, p=f"{cp['percent']:g}", cost=cp["cost"]), "eg:buypromo")],
#|                                       [btn(await db.t("eng_shield_buy", lang, cost=st["shield_cost"]), "eg:shield")]))
#|
#|
#|@router.callback_query(F.data == "eg:buypromo")
#|async def cb_buy_promo(c: CallbackQuery, user: dict):
#|    if not await gate(c, user):
#|        return
#|    lang = user["lang"]
#|    res, err = await engage.buy_promo(user["id"])
#|    if err:
#|        await c.answer(await db.t("eng_no_coins", lang), show_alert=True)
#|        return
#|    await c.answer()
#|    await c.message.answer(await db.t("eng_shop_promo_ok", lang, code=res["code"], p=f"{res['percent']:g}", d=res["days"]))
#|
#|
#|async def do_redeem(ev, user, code):
#|    lang = user["lang"]
#|    rew, err = await engage.redeem_promo(ev.bot if isinstance(ev, Message) else ev.bot, user, code)
#|    if err == "discount":
#|        return await db.t("eng_promo_discount", lang)
#|    if err == "used":
#|        return await db.t("eng_promo_used", lang)
#|    if err:
#|        return await db.t("eng_promo_bad", lang)
#|    return await db.t("eng_promo_ok", lang, lines=engage.fmt_rewards(lang, rew))
#|
#|
#|@router.callback_query(F.data == "eg:promo")
#|async def cb_promo(c: CallbackQuery, user: dict, state: FSMContext):
#|    if not await gate(c, user):
#|        return
#|    await state.set_state(PromoEntry.code)
#|    await show(c, await db.t("eng_promo_ask", user["lang"]), kb([[btn(await db.t("bot_cancel", user["lang"]), "fsm_cancel")]]))
#|
#|
#|@router.message(PromoEntry.code, F.text)
#|async def msg_promo_code(m: Message, user: dict, state: FSMContext):
#|    await state.clear()
#|    if not rl(user["id"], "promo", 1.5):
#|        return await m.answer(await db.t("eng_slow", user["lang"]))
#|    await m.answer(await do_redeem(m, user, m.text), reply_markup=await back_kb(user["lang"]))
#|
#|
#|@router.message(Command("promo"))
#|async def cmd_promo(m: Message, command: CommandObject, user: dict):
#|    if not rl(user["id"], "promo", 1.5):
#|        return await m.answer(await db.t("eng_slow", user["lang"]))
#|    if not command.args:
#|        return await m.answer(await db.t("eng_promo_ask", user["lang"]))
#|    await m.answer(await do_redeem(m, user, command.args))
#|
#|
#|# ───────────── повтор замовлення ─────────────
#|@router.callback_query(F.data.startswith("eg:rep:"))
#|async def cb_repeat(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    order = await db.get_order(int(c.data.split(":")[2]))
#|    if not order or order["user_id"] != user["id"]:
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    if not rl(user["id"], "repeat", 1.0):
#|        await c.answer(await db.t("eng_slow", lang))
#|        return
#|    ok, skipped, changed = [], [], []
#|    for it in order["items"]:
#|        p = await db.get_product(it["id"])
#|        if not p or not p["active"] or p["stock"] == 0:
#|            skipped.append(it["name"])
#|            continue
#|        have = await db.cart_qty(user["id"], p["id"])
#|        limit = p["stock"] if p["stock"] > 0 else 99
#|        qty = min(have + int(it["qty"]), limit)
#|        await db.cart_set(user["id"], p["id"], qty)
#|        ok.append(f"{p['name']} ×{qty - have}")
#|        if abs(float(p["price"]) - float(it["price"])) > 0.001:
#|            changed.append(f"{p['name']} ({it['price']:g} → {p['price']:g})")
#|    text = await db.t("eng_repeat_res", lang, ok=", ".join(ok) or "—",
#|                      skipped=await db.t("eng_repeat_skip", lang, names=esc(", ".join(skipped))) if skipped else "",
#|                      changed=await db.t("eng_repeat_price", lang, names=esc(", ".join(changed))) if changed else "")
#|    await c.answer()
#|    await c.message.answer(text, reply_markup=kb([[btn(await db.t("bot_menu_cart", lang), "cart")]]))
#|
#|
#|# ───────────── тікети (гравець) ─────────────
#|@router.callback_query(F.data == "tk:new")
#|async def cb_tk_new(c: CallbackQuery, user: dict, state: FSMContext):
#|    lang = user["lang"]
#|    await state.clear()
#|    rows = [[btn(await db.t(key, lang), f"tk:s:{sub}")] for sub, key in engage.SUBJECTS.items()]
#|    rows.append([btn(await db.t("tk_btn_list", lang), "tk:list"), btn(await db.t("bot_menu", lang), "menu")])
#|    await show(c, await db.t("tk_title", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("tk:s:"))
#|async def cb_tk_subject(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.set_state(Ticket.text)
#|    await state.update_data(subject=c.data.split(":")[2])
#|    await show(c, await db.t("tk_ask", user["lang"]), kb([[btn(await db.t("bot_cancel", user["lang"]), "fsm_cancel")]]))
#|
#|
#|@router.message(Ticket.text, F.text)
#|async def msg_tk_text(m: Message, user: dict, state: FSMContext):
#|    lang = user["lang"]
#|    data = await state.get_data()
#|    await state.clear()
#|    if not rl(user["id"], "ticket", 3.0):
#|        return await m.answer(await db.t("eng_slow", lang))
#|    tid, err = await engage.ticket_create(user, data.get("subject", "other"), m.text.strip())
#|    if err:
#|        return await m.answer(await db.t("tk_limit", lang))
#|    await m.answer(await db.t("tk_created", lang, id=tid))
#|    await notify_admin_ticket(m.bot, tid, user, m.text.strip(), new=True)
#|
#|
#|async def notify_admin_ticket(bot, tid: int, user: dict, text: str, new: bool):
#|    t = await engage.ticket_get(tid)
#|    last = await db.get_order(t["order_id"]) if t and t["order_id"] else None
#|    info = f"\n📦 Останнє замовлення: №{last['id']} · {last['status']} · нік {esc(last['roblox_nick'])}" if last else ""
#|    head = "🎫 <b>Новий тікет" if new else "💬 <b>Відповідь у тікеті"
#|    body = (f"{head} №{tid}</b> · {esc(t['subject'])}\n👤 {services.user_link(user)} · ID <code>{user['id']}</code>"
#|            f"\n🎮 Roblox: <code>{esc(user.get('roblox_nick'))}</code>{info}\n\n{esc(text)}")
#|    await engage.safe_send(bot, config.ADMIN_ID, body, reply_markup=kb([[btn("✍️ Відповісти", f"ea:tr:{tid}"), btn("✅ Закрити", f"ea:tc:{tid}")]]))
#|
#|
#|@router.callback_query(F.data == "tk:list")
#|async def cb_tk_list(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    rows_db = await engage.tickets_of(user["id"])
#|    if not rows_db:
#|        return await show(c, await db.t("tk_none", lang), kb([[btn(await db.t("bot_menu", lang), "menu")]]))
#|    rows = [[btn(f"№{t['id']} · {await db.t('tk_status_' + t['status'], lang)}", f"tk:v:{t['id']}")] for t in rows_db]
#|    rows.append([btn(await db.t("bot_menu", lang), "menu")])
#|    await show(c, await db.t("tk_list", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("tk:v:"))
#|async def cb_tk_view(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    t = await engage.ticket_get(int(c.data.split(":")[2]))
#|    if not t or t["user_id"] != user["id"]:
#|        return await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|    msgs = await db.fetchall("SELECT * FROM ticket_msgs WHERE ticket_id=? ORDER BY id DESC LIMIT 6", (t["id"],))
#|    body = "\n\n".join(f"{'🛠' if m['from_admin'] else '👤'} {esc(m['text'])}" for m in reversed(msgs))
#|    rows = []
#|    if t["status"] != "closed":
#|        rows.append([btn(await db.t("tk_btn_reply", lang), f"tk:r:{t['id']}")])
#|    rows.append([btn(await db.t("bot_back", lang), "tk:list")])
#|    await show(c, f"<b>№{t['id']}</b> · {await db.t('tk_status_' + t['status'], lang)}\n\n{body}", kb(rows))
#|
#|
#|@router.callback_query(F.data.startswith("tk:r:"))
#|async def cb_tk_reply(c: CallbackQuery, user: dict, state: FSMContext):
#|    t = await engage.ticket_get(int(c.data.split(":")[2]))
#|    if not t or t["user_id"] != user["id"] or t["status"] == "closed":
#|        return await c.answer(await db.t("bot_not_found", user["lang"]), show_alert=True)
#|    await state.set_state(Ticket.reply)
#|    await state.update_data(tid=t["id"])
#|    await show(c, await db.t("tk_ask_reply", user["lang"], id=t["id"]), kb([[btn(await db.t("bot_cancel", user["lang"]), "fsm_cancel")]]))
#|
#|
#|@router.message(Ticket.reply, F.text)
#|async def msg_tk_user_reply(m: Message, user: dict, state: FSMContext):
#|    data = await state.get_data()
#|    await state.clear()
#|    t = await engage.ticket_get(data.get("tid", 0))
#|    if not t or t["user_id"] != user["id"] or t["status"] == "closed" or not rl(user["id"], "ticket", 2.0):
#|        return await m.answer(await db.t("bot_not_found", user["lang"]))
#|    await engage.ticket_add_msg(t["id"], False, m.text.strip())
#|    await m.answer(await db.t("tk_sent", user["lang"]))
#|    await notify_admin_ticket(m.bot, t["id"], user, m.text.strip(), new=False)
#|
#|
#|# ═════════════ АДМІН: гравці, баланс, тікети, івент, промокоди, аналітика ═════════════
#|def eng_admin_kb():
#|    return kb([
#|        [btn("🔍 Пошук гравця/замовлення", "ea:find"), btn("📊 Аналітика", "ea:stats")],
#|        [btn("🎫 Тікети", "ea:tickets"), btn("🎉 Івент", "ea:event")],
#|        [btn("🏷 Промокоди", "ea:promos"), btn("🧾 Аудит", "ea:audit")],
#|    ])
#|
#|
#|@admin.callback_query(F.data == "ea:menu")
#|async def ea_menu(c: CallbackQuery, state: FSMContext):
#|    await state.clear()
#|    await c.message.answer("🎮 <b>Ігри · гравці · підтримка</b>", reply_markup=eng_admin_kb())
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "ea:find")
#|async def ea_find(c: CallbackQuery, state: FSMContext):
#|    await state.set_state(AdminEng.search)
#|    await c.message.answer("Введи ID, @username, нік Roblox або номер замовлення:")
#|    await c.answer()
#|
#|
#|@admin.message(AdminEng.search, F.text)
#|async def ea_search(m: Message, state: FSMContext):
#|    await state.clear()
#|    users = await engage.find_users(m.text)
#|    orders = await engage.find_orders(m.text)
#|    rows = [[btn(f"👤 {u['first_name'] or ''} @{u['username'] or '—'} · {u['id']}", f"ea:u:{u['id']}")] for u in users]
#|    rows += [[btn(f"🧾 №{o['id']} · {o['status']} · {o['roblox_nick']}", f"adm:o:{o['id']}")] for o in orders]
#|    await m.answer("Результати:" if rows else "Нічого не знайдено", reply_markup=kb(rows) if rows else None)
#|
#|
#|async def user_card(uid: int):
#|    u = await db.get_user(uid)
#|    if not u:
#|        return None, None
#|    p = await engage.player(uid)
#|    cur = await services.cur()
#|    text = (f"{services.user_link(u)}\nID: <code>{u['id']}</code> · @{esc(u['username'] or '—')}\nNік: <code>{esc(u['roblox_nick'])}</code> · мова: {u['lang']}\n"
#|            f"Замовлень: {u['orders_count']} · витратив: {services.money(u['spent'], cur)} · бан: {'так' if u['banned'] else 'ні'}\n\n"
#|            f"🪙 {p['coins']}  🎟 {p['tickets']}  ⚡ {p['energy']}/{p['emax']}  XP {p['xp']} (рівень {p['level']})\n"
#|            f"🔥 серія {p['streak']} (рекорд {p['best_streak']}) · 🛡 {p['shields']} · ігор {p['games_played']} · круток {p['spins_total']}")
#|    rows = [[btn("🪙 ±", f"ea:adj:{uid}:coins"), btn("🎟 ±", f"ea:adj:{uid}:tickets"), btn("⚡ ±", f"ea:adj:{uid}:energy"), btn("XP ±", f"ea:adj:{uid}:xp")],
#|            [btn("🧾 Замовлення", f"ea:uo:{uid}")]]
#|    return text, kb(rows)
#|
#|
#|@admin.callback_query(F.data.startswith("ea:u:"))
#|async def ea_user(c: CallbackQuery):
#|    text, markup = await user_card(int(c.data.split(":")[2]))
#|    await c.message.answer(text or "Не знайдено", reply_markup=markup)
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data.startswith("ea:uo:"))
#|async def ea_user_orders(c: CallbackQuery):
#|    rows = await db.user_orders(int(c.data.split(":")[2]), 10)
#|    cur = await services.cur()
#|    await c.message.answer("Замовлення:" if rows else "Немає замовлень",
#|                           reply_markup=kb([[btn(f"№{o['id']} · {o['status']} · {services.money(o['total'], cur)}", f"adm:o:{o['id']}")] for o in rows]) if rows else None)
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data.startswith("ea:adj:"))
#|async def ea_adj(c: CallbackQuery, state: FSMContext):
#|    _, _, uid, kind = c.data.split(":")
#|    await state.set_state(AdminEng.adjust)
#|    await state.update_data(uid=int(uid), kind=kind)
#|    await c.message.answer(f"Введи зміну для <b>{kind}</b> (напр. <code>+50 бонус</code> або <code>-20 штраф</code>). Причина — після числа.")
#|    await c.answer()
#|
#|
#|async def apply_adjust(bot, admin_id: int, uid: int, kind: str, raw: str):
#|    parts = raw.strip().split(maxsplit=1)
#|    try:
#|        amount = int(parts[0])
#|    except (ValueError, IndexError):
#|        return None, "Формат: <code>+50 причина</code>"
#|    reason = parts[1] if len(parts) > 1 else ""
#|    res = await engage.adjust(admin_id, uid, kind, amount, reason)
#|    if not res:
#|        return None, "Гравця не знайдено або невірний ресурс"
#|    u = await db.get_user(uid) or {}
#|    lang = u.get("lang", "uk")
#|    names = {"coins": "🪙", "tickets": "🎟", "energy": "⚡", "xp": "XP"}
#|    note = L(lang, f"🛠 Адмін змінив баланс: {amount:+d} {names[kind]}", f"🛠 Админ изменил баланс: {amount:+d} {names[kind]}")
#|    if reason:
#|        note += f"\n{esc(reason)}"
#|    await engage.safe_send(bot, uid, note)
#|    return res, f"Готово ✅ 🪙 {res['coins']} · 🎟 {res['tickets']} · ⚡ {res['energy']} · XP {res['xp']} (рівень {res['level']})"
#|
#|
#|@admin.message(AdminEng.adjust, F.text)
#|async def ea_adj_text(m: Message, state: FSMContext):
#|    d = await state.get_data()
#|    await state.clear()
#|    _, msg = await apply_adjust(m.bot, m.from_user.id, d["uid"], d["kind"], m.text)
#|    await m.answer(msg)
#|
#|
#|@admin.message(Command("give"))
#|async def cmd_give(m: Message, command: CommandObject):
#|    a = (command.args or "").split(maxsplit=2)
#|    if len(a) < 3 or not a[0].isdigit() or a[1] not in ("coins", "tickets", "energy", "xp"):
#|        return await m.answer("/give <i>user_id coins|tickets|energy|xp ±число причина</i>")
#|    _, msg = await apply_adjust(m.bot, m.from_user.id, int(a[0]), a[1], a[2])
#|    await m.answer(msg)
#|
#|
#|@admin.callback_query(F.data == "ea:stats")
#|async def ea_stats(c: CallbackQuery):
#|    a = await engage.analytics()
#|    st = a["orders"]
#|    rs = "\n".join(f"• {esc(r['name'])} — {r['n']} 🔔" for r in a["restock"]) or "—"
#|    await c.message.answer(
#|        f"📊 <b>Залучення</b>\n👥 Користувачів: {a['users']} · DAU (24 год): {a['dau']}\n🎁 Круток за добу: {a['spins_today']}\n"
#|        f"🕹 Ігор: {a['games_today']} за добу · {a['games_total']} усього\n🪙 Монет в обігу: {a['coins_in_circ']}\n"
#|        f"🧾 Замовлення: нові {st.get('new', 0)} · перевірка {st.get('checking', 0)} · до видачі {st.get('paid', 0)} · виконано {st.get('done', 0)}\n"
#|        f"🎫 Відкритих тікетів: {a['tickets_open']}\n\n🔔 <b>Найбажаніші restock-товари</b>\n{rs}")
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "ea:tickets")
#|async def ea_tickets(c: CallbackQuery):
#|    rows = await engage.tickets_open()
#|    if not rows:
#|        return await c.answer("Відкритих тікетів немає", show_alert=True)
#|    await c.message.answer("🎫 <b>Відкриті тікети</b>", reply_markup=kb(
#|        [[btn(f"№{t['id']} · {t['status']} · {t['first_name'] or t['user_id']} · {t['subject']}", f"ea:t:{t['id']}")] for t in rows]))
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data.startswith("ea:t:"))
#|async def ea_ticket_view(c: CallbackQuery):
#|    tid = int(c.data.split(":")[2])
#|    t = await engage.ticket_get(tid)
#|    if not t:
#|        return await c.answer("Не знайдено", show_alert=True)
#|    msgs = await db.fetchall("SELECT * FROM ticket_msgs WHERE ticket_id=? ORDER BY id DESC LIMIT 8", (tid,))
#|    body = "\n\n".join(f"{'🛠' if m['from_admin'] else '👤'} {esc(m['text'])}" for m in reversed(msgs))
#|    await c.message.answer(f"🎫 <b>№{tid}</b> · {t['status']} · user <code>{t['user_id']}</code>\n\n{body}",
#|                           reply_markup=kb([[btn("✍️ Відповісти", f"ea:tr:{tid}"), btn("✅ Закрити", f"ea:tc:{tid}")]]))
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data.startswith("ea:tr:"))
#|async def ea_ticket_reply(c: CallbackQuery, state: FSMContext):
#|    await state.set_state(AdminEng.ticket_reply)
#|    await state.update_data(tid=int(c.data.split(":")[2]))
#|    await c.message.answer("Напиши відповідь користувачу (/cancel — скасувати):")
#|    await c.answer()
#|
#|
#|@admin.message(AdminEng.ticket_reply, F.text)
#|async def ea_ticket_reply_text(m: Message, state: FSMContext):
#|    d = await state.get_data()
#|    await state.clear()
#|    t = await engage.ticket_get(d["tid"])
#|    if not t or t["status"] == "closed":
#|        return await m.answer("Тікет закрито або не існує")
#|    await engage.ticket_add_msg(t["id"], True, m.text)
#|    u = await db.get_user(t["user_id"]) or {}
#|    lang = u.get("lang", "uk")
#|    r = await engage.safe_send(m.bot, t["user_id"], await db.t("tk_reply_admin", lang, id=t["id"], text=esc(m.text)),
#|                               reply_markup=kb([[btn(await db.t("tk_btn_reply", lang), f"tk:r:{t['id']}")]]))
#|    await engage.audit(m.from_user.id, "ticket_reply", t["id"], r)
#|    await m.answer("Надіслано ✅" if r == "ok" else f"Не доставлено ({r}) — користувач міг заблокувати бота")
#|
#|
#|@admin.callback_query(F.data.startswith("ea:tc:"))
#|async def ea_ticket_close(c: CallbackQuery):
#|    tid = int(c.data.split(":")[2])
#|    t = await engage.ticket_get(tid)
#|    if t and await engage.ticket_close(tid):
#|        u = await db.get_user(t["user_id"]) or {}
#|        await engage.safe_send(c.bot, t["user_id"], await db.t("tk_closed_user", u.get("lang", "uk"), id=tid))
#|        await engage.audit(c.from_user.id, "ticket_close", tid)
#|        await c.answer("Закрито ✅")
#|    else:
#|        await c.answer("Вже закрито", show_alert=True)
#|
#|
#|# ── івент ──
#|async def event_text() -> str:
#|    s = await db.settings()
#|    ev = engage.event_info(s)
#|    on = s.get("eng_event_on") == "1"
#|    return (f"🎉 <b>Івент / щасливі години</b>\nСтатус: {'🟢 активний' if ev else '⚫ вимкнено'} (перемикач: {'ON' if on else 'OFF'})\n"
#|            f"Назва: {esc(s.get('eng_event_name') or '—')}\nXP ×{s.get('eng_event_xp')} · удача +{int(engage.num(s, 'eng_event_luck', 0) * 100)}%\n"
#|            f"До: {s.get('eng_event_until') or '∞'} (unix) · щасливі години: {s.get('eng_lucky_from')}–{s.get('eng_lucky_to')}\n\n"
#|            "<code>/event name Назва</code> · <code>/event xp 1.5</code> · <code>/event luck 0.5</code>\n"
#|            "<code>/event hours 3</code> (на 3 год від зараз) · <code>/event lucky 18 21</code> · <code>/event on|off</code>")
#|
#|
#|@admin.callback_query(F.data == "ea:event")
#|async def ea_event(c: CallbackQuery):
#|    on = (await db.setting("eng_event_on")) == "1"
#|    await c.message.answer(await event_text(), reply_markup=kb([[btn("🔴 Вимкнути" if on else "🟢 Увімкнути", "ea:evt")]]))
#|    await c.answer()
#|
#|
#|@admin.callback_query(F.data == "ea:evt")
#|async def ea_event_toggle(c: CallbackQuery):
#|    new = "0" if (await db.setting("eng_event_on")) == "1" else "1"
#|    await db.set_settings({"eng_event_on": new})
#|    await engage.audit(c.from_user.id, "event_toggle", "", new)
#|    await c.answer("Готово")
#|    await c.message.edit_text(await event_text(), reply_markup=kb([[btn("🔴 Вимкнути" if new == "1" else "🟢 Увімкнути", "ea:evt")]]))
#|
#|
#|@admin.message(Command("event"))
#|async def cmd_event(m: Message, command: CommandObject):
#|    a = (command.args or "").split(maxsplit=2)
#|    if not a:
#|        return await m.answer(await event_text())
#|    k = a[0].lower()
#|    try:
#|        if k in ("on", "off"):
#|            vals = {"eng_event_on": "1" if k == "on" else "0"}
#|        elif k == "name":
#|            vals = {"eng_event_name": " ".join(a[1:])[:60]}
#|        elif k == "xp":
#|            vals = {"eng_event_xp": str(max(1.0, float(a[1])))}
#|        elif k == "luck":
#|            vals = {"eng_event_luck": str(max(0.0, float(a[1])))}
#|        elif k == "hours":
#|            vals = {"eng_event_until": str(int(engage.time.time() + float(a[1]) * 3600)), "eng_event_on": "1"}
#|        elif k == "lucky":
#|            f, t = int(a[1]), int(a[2])
#|            vals = {"eng_lucky_from": str(f % 24), "eng_lucky_to": str(t % 24)}
#|        else:
#|            raise ValueError
#|    except (ValueError, IndexError):
#|        return await m.answer("Невірна команда. " + await event_text())
#|    await db.set_settings(vals)
#|    await engage.audit(m.from_user.id, "event_set", k, vals)
#|    await m.answer("Збережено ✅\n\n" + await event_text())
#|
#|
#|# ── промокоди ──
#|PROMO_HELP = ("<b>Створення промокоду</b>\n<code>/promo_add CODE percent=10 uses=50 days=7 min=100 first=1 cat=adopt</code>\n"
#|              "Нагорода ресурсами: <code>/promo_add GIFT coins=100 uses=20 days=3</code> (coins|tickets|energy|xp)\n"
#|              "Видалити: <code>/promo_del CODE</code>")
#|
#|
#|@admin.callback_query(F.data == "ea:promos")
#|async def ea_promos(c: CallbackQuery):
#|    rows = (await db.promos())[:15]
#|    lines = []
#|    for p in rows:
#|        kind = f"{p['reward_kind']}={p['reward_value']:g}" if p.get("reward_kind") else f"{p['percent']:g}%/{p['fixed']:g}"
#|        exp = time_str(p.get("expires"))
#|        lines.append(f"<code>{p['code']}</code> · {kind} · лишилось {p['uses_left']} · до {exp}{' · 1-е замовл.' if p.get('first_only') else ''}"
#|                     f"{' · ' + p['category'] if p.get('category') else ''}{'' if p['active'] else ' · ⛔'}")
#|    await c.message.answer("🏷 <b>Промокоди</b>\n" + ("\n".join(lines) or "—") + "\n\n" + PROMO_HELP)
#|    await c.answer()
#|
#|
#|def time_str(ts):
#|    return engage.time.strftime("%d.%m.%Y", engage.time.localtime(ts)) if ts else "∞"
#|
#|
#|@admin.message(Command("promo_add"))
#|async def cmd_promo_add(m: Message, command: CommandObject):
#|    a = (command.args or "").split()
#|    if not a:
#|        return await m.answer(PROMO_HELP)
#|    code, kv = a[0].upper(), {}
#|    for tok in a[1:]:
#|        if "=" in tok:
#|            k, v = tok.split("=", 1)
#|            kv[k.lower()] = v
#|    try:
#|        d = {"code": code, "percent": float(kv.get("percent", 0)), "fixed": float(kv.get("fixed", 0)), "uses_left": int(kv.get("uses", -1)),
#|             "min_total": float(kv.get("min", 0)), "active": 1, "first_only": int(kv.get("first", 0)), "category": kv.get("cat", ""),
#|             "expires": int(engage.time.time() + float(kv["days"]) * 86400) if kv.get("days") else 0, "reward_kind": "", "reward_value": 0}
#|        for rk in ("coins", "tickets", "energy", "xp"):
#|            if rk in kv:
#|                d["reward_kind"], d["reward_value"] = rk, float(kv[rk])
#|        if not (d["percent"] or d["fixed"] or d["reward_kind"]) or not code.isalnum():
#|            raise ValueError
#|    except (ValueError, KeyError):
#|        return await m.answer("Невірні параметри.\n\n" + PROMO_HELP)
#|    await db.save_promo(d)
#|    await engage.audit(m.from_user.id, "promo_add", code, kv)
#|    await m.answer(f"Промокод <code>{code}</code> збережено ✅")
#|
#|
#|@admin.message(Command("promo_del"))
#|async def cmd_promo_del(m: Message, command: CommandObject):
#|    code = (command.args or "").strip().upper()
#|    if not code:
#|        return await m.answer("/promo_del <i>CODE</i>")
#|    await db.delete_promo(code)
#|    await engage.audit(m.from_user.id, "promo_del", code)
#|    await m.answer("Видалено ✅")
#|
#|
#|@admin.callback_query(F.data == "ea:audit")
#|async def ea_audit(c: CallbackQuery):
#|    rows = await db.fetchall("SELECT * FROM audit_log ORDER BY id DESC LIMIT 15")
#|    await c.message.answer("🧾 <b>Журнал аудиту</b>\n" + ("\n".join(
#|        f"{engage.time.strftime('%d.%m %H:%M', engage.time.localtime(r['ts']))} · {r['action']} · {esc(r['target'])} · {esc(r['details'])}" for r in rows) or "—"))
#|    await c.answer()
#|
#|
#|@admin.message(Command("audit"))
#|async def cmd_audit(m: Message):
#|    rows = await db.fetchall("SELECT * FROM audit_log ORDER BY id DESC LIMIT 15")
#|    await m.answer("🧾 <b>Журнал аудиту</b>\n" + ("\n".join(
#|        f"{engage.time.strftime('%d.%m %H:%M', engage.time.localtime(r['ts']))} · {r['action']} · {esc(r['target'])} · {esc(r['details'])}" for r in rows) or "—"))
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
#|
#|import config
#|import db
#|import engage
#|import seed
#|import pets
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
#|        raw_user = pairs.get("user")
#|        if not got or not raw_user:
#|            return None
#|        check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
#|        secret = hmac.new(b"WebAppData", config.BOT_TOKEN.encode(), hashlib.sha256).digest()
#|        calc = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
#|        if not hmac.compare_digest(calc, got):
#|            return None
#|        if time.time() - int(pairs.get("auth_date", 0)) > 86400:
#|            return None
#|        user = json.loads(raw_user)
#|        return user if isinstance(user, dict) and isinstance(user.get("id"), int) else None
#|    except Exception:
#|        return None
#|
#|
#|REG_FREE = {"/api/reg/state", "/api/reg/do", "/api/sub/check", "/api/lang", "/api/bootstrap"}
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
#|        if not is_admin and path != "/api/sub/check":
#|            missing = await services.sub_missing(request.app["bot"], user)
#|            if missing:
#|                # Mini App показує список каналів/ботів (назва + посилання) і кнопку «Перевірити»
#|                lang = user.get("lang", "uk")
#|                return j({"error": "sub", "channels": services.sub_public(await services.sub_channels()),
#|                          "missing": services.sub_public(missing), "lang": lang,
#|                          "texts": {k: await db.t(k, lang) for k in ("sub_title", "sub_text", "sub_check_btn", "sub_not_yet", "sub_ok")}}, 403)
#|        if not is_admin and path not in REG_FREE and not pets.registered(user) and (await db.setting("reg_required", "1")) == "1":
#|            return j({"error": "reg_required", "lang": user.get("lang", "uk")}, 403)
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
#|    out = {k: p[k] for k in ("id", "game", "category", "name", "desc_uk", "desc_ru", "price", "old_price", "photo",
#|                             "rarity", "variant", "fly", "ride", "stock", "hot", "sold", "views")}
#|    out["rating"] = p.get("rating") or 0
#|    out["rev_n"] = p.get("rev_n") or 0
#|    return out
#|
#|
#|async def cart_payload(uid: int, promo: str = "") -> dict:
#|    rows = await db.cart_get(uid)
#|    totals = await services.calc_totals(rows, promo, await db.get_user(uid))
#|    return {"items": [{**product_public(r), "qty": r["qty"]} for r in rows], **totals}
#|
#|
#|async def ref_link(request) -> str:
#|    try:
#|        me = await request.app["bot"].me()
#|        return f"https://t.me/{me.username}?start=ref_{request['user']['id']}"
#|    except Exception:
#|        return ""
#|
#|
#|async def profile_payload(request) -> dict:
#|    u = await db.get_user(request["user"]["id"])
#|    s = await db.settings()
#|    ref = await db.ref_stats(u["id"])
#|    vip = services.vip_info(s, u)
#|    return {
#|        "vip": vip, "spent": u["spent"], "orders_count": u["orders_count"],
#|        "daily": await services.daily_state(u["id"]),
#|        "ref": {"on": s.get("ref_on") == "1", "link": await ref_link(request), "percent": s.get("ref_percent"), **ref},
#|        "reviews": [{"rating": r["rating"], "text": r["text"], "product": r["product"], "created": r["created"], "visible": r["visible"]}
#|                    for r in await db.user_reviews(u["id"])],
#|    }
#|
#|
#|async def api_bootstrap(request):
#|    u = request["user"]
#|    s = await db.public_settings()
#|    numbers = await db.fetchone("SELECT COALESCE(SUM(sold),0) sold, COUNT(*) items FROM products WHERE active=1")
#|    rating = await db.fetchone("SELECT COALESCE(AVG(rating),0) r, COUNT(*) c FROM reviews WHERE visible=1")
#|    try:
#|        import vault
#|        _w = await vault.wallet(u["id"])
#|        wallet_info = {"balance": vault.U(_w["bal"]), "cur": s.get("currency", "₴"), "frozen": bool(_w["frozen"])}
#|    except Exception as e:                               # баланс не повинен ламати запуск апки
#|        log.warning("bootstrap wallet: %s", e)
#|        wallet_info = None
#|    return j({
#|        "wallet": wallet_info,
#|        "user": {"id": u["id"], "first_name": u["first_name"], "username": u["username"], "lang": u["lang"],
#|                 "roblox_nick": u["roblox_nick"], "is_admin": request["is_admin"]},
#|        "settings": s,
#|        "texts": await db.texts(),
#|        "banners": await db.banners() if s.get("show_banners") == "1" else [],
#|        "favs": await db.fav_ids(u["id"]),
#|        "cart": await cart_payload(u["id"]),
#|        "numbers": {"sold": numbers["sold"], "items": numbers["items"], "rating": round(rating["r"], 1), "reviews": rating["c"]},
#|        "langs": await db.enabled_langs(),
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
#|    return j({"product": product_public(p), "restock": await db.restock_has(request["user"]["id"], p["id"]),
#|              "reviews": [{"rating": r["rating"], "text": r["text"], "name": r["first_name"], "created": r["created"]} for r in revs]})
#|
#|
#|async def api_restock(request):
#|    """Підписка/відписка «повідомити про появу» для товару без залишку."""
#|    u, b = request["user"], await body(request)
#|    p = await db.get_product(to_int(b.get("product_id")))
#|    if not p or not p["active"]:
#|        return j({"ok": False}, 404)
#|    if p["stock"] != 0:
#|        return j({"ok": False, "in_stock": True})
#|    state = await db.restock_toggle(u["id"], p["id"])
#|    return j({"ok": True, "on": state})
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
#|        (b.get("comment") or "")[:300], source="miniapp", to_inv=to_int(b.get("to_inv")))
#|    if err:
#|        s = await db.settings()
#|        msg = await db.t(err, u["lang"], n=services.money(s.get("min_order", 0), s.get("currency", "₴")))
#|        return j({"ok": False, "error": err, "message": msg}, 400)
#|    return j({"ok": True, "order": order})
#|
#|
#|async def api_order_balance(request):
#|    """Створити замовлення з кошика й одразу оплатити з балансу RKIFY Pay (одним запитом)."""
#|    import vault
#|    u, b = request["user"], await body(request)
#|    promo = (b.get("promo") or "").strip()
#|    nick = (b.get("nick") or "").strip()
#|    if not nick:
#|        return j({"ok": False, "error": "nick_required", "message": await db.t("nick_required", u["lang"])}, 400)
#|    cart = await cart_payload(u["id"], promo)
#|    if not cart["items"]:
#|        return j({"ok": False, "error": "empty", "message": "Кошик порожній"}, 400)
#|    w = await vault.wallet(u["id"])
#|    need = vault.K(cart["total"])
#|    if w["frozen"]:
#|        return j({"ok": False, "error": "frozen"}, 400)
#|    if w["bal"] < need:
#|        return j({"ok": False, "error": "no_funds", "need": cart["total"], "have": vault.U(w["bal"])}, 400)
#|    pays = await db.payments(True) or await db.payments(False)
#|    if not pays:
#|        return j({"ok": False, "error": "no_payments"}, 400)
#|    pid = to_int(b.get("payment_id"))
#|    if not any(p["id"] == pid for p in pays):
#|        pid = pays[0]["id"]
#|    order, err = await services.create_order(request.app["bot"], u, nick, pid, promo, (b.get("comment") or "")[:300],
#|                                             source="miniapp", to_inv=to_int(b.get("to_inv")))
#|    if err:
#|        s = await db.settings()
#|        msg = await db.t(err, u["lang"], n=services.money(s.get("min_order", 0), s.get("currency", "₴")))
#|        return j({"ok": False, "error": err, "message": msg}, 400)
#|    ok, perr = await vault.pay_order(request.app["bot"], u, order["id"])
#|    if not ok:
#|        try:
#|            await services.set_status(request.app["bot"], order["id"], "cancelled", u["id"])
#|        except Exception as e:
#|            log.warning("cancel after failed balance pay: %s", e)
#|        return j({"ok": False, "error": perr or "no_funds"}, 400)
#|    w2 = await vault.wallet(u["id"])
#|    return j({"ok": True, "order": order, "balance": vault.U(w2["bal"])})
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
#|    ok = await db.set_lang(request["user"]["id"], b.get("lang", "uk"))
#|    # якщо мову вимкнено — повертаємо ту, що доступна (Mini App переключиться на неї)
#|    return j({"ok": ok, "lang": await db.resolve_lang(b.get("lang", "uk")), "langs": await db.enabled_langs()})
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
#|    done = await db.fetchone("SELECT o.id FROM orders o WHERE o.user_id=? AND o.status='done' "
#|                             "AND NOT EXISTS (SELECT 1 FROM reviews r WHERE r.order_id=o.id) ORDER BY o.id DESC LIMIT 1", (u["id"],))
#|    if not done:
#|        return j({"ok": False, "error": "no_done_order"}, 400)
#|    text = (b.get("text") or "").strip()
#|    if len(text) < 2:
#|        return j({"ok": False}, 400)
#|    order = await db.get_order(done["id"])
#|    pid = to_int(b.get("product_id")) or (order["items"][0]["id"] if order and order["items"] else 0)
#|    if not await db.add_review(u["id"], pid, done["id"], to_int(b.get("rating"), 5), text):
#|        return j({"ok": False, "error": "rate_already"}, 400)
#|    return j({"ok": True})
#|
#|
#|async def api_profile(request):
#|    return j(await profile_payload(request))
#|
#|
#|# ───────────── ігровий центр (Mini App) ─────────────
#|async def eng_enabled() -> bool:
#|    return (await db.setting("eng_on", "1")) == "1"
#|
#|
#|async def api_eng_state(request):
#|    u = request["user"]
#|    if not await eng_enabled():
#|        return j({"enabled": False})
#|    lang = u["lang"]
#|    st = await engage.state(u, touch=True)
#|    cols = [{"name": c["name"][1 if lang == "ru" else 0], "have": c["have"], "total": c["total"], "claimed": c["claimed"],
#|             "items": [{"emoji": i["emoji"], "name": i["name_ru" if lang == "ru" else "name_uk"], "qty": i["qty"]} for i in c["items"]]}
#|            for c in await engage.collections(u["id"])]
#|    return j({**st, "quests": await engage.quests_state(u["id"], lang), "achievements": await engage.achievements_state(u["id"], lang),
#|              "feed": await engage.feed_list(lang, 8), "collections": cols})
#|
#|
#|async def eng_guard(request, key="eng", secs=1.0):
#|    """Вимкнений розділ / антиспам. Повертає відповідь-помилку або None."""
#|    u = request["user"]
#|    if not await eng_enabled():
#|        return j({"ok": False, "error": "off", "message": await db.t("eng_off", u["lang"])}, 403)
#|    if not engage.rl(u["id"], "api:" + key, secs):
#|        return j({"ok": False, "error": "slow", "message": await db.t("eng_slow", u["lang"])}, 429)
#|    return None
#|
#|
#|async def api_eng_spin(request):
#|    bad = await eng_guard(request, "spin", 2.0)
#|    if bad:
#|        return bad
#|    u, b = request["user"], await body(request)
#|    res, err = await engage.spin(request.app["bot"], u, paid=bool(b.get("paid")))
#|    if err == "tickets":
#|        return j({"ok": False, "error": err, "message": await db.t("eng_no_tickets", u["lang"])}, 400)
#|    if err == "wait":
#|        return j({"ok": False, "error": err, "left": res["left"]}, 400)
#|    co = res.get("coll")
#|    if co:
#|        co = {**co, "name": co["name_ru" if u["lang"] == "ru" else "name_uk"]}
#|    sd = res.get("set_done")
#|    return j({"ok": True, "rarity": res["rarity"], "coins": res["coins"], "tickets": res["tickets"], "energy": res["energy"], "xp": res["xp"],
#|              "promo": res["promo"], "boost": res["boost"], "coll": co, "set_done": bool(sd)})
#|
#|
#|async def api_eng_checkin(request):
#|    bad = await eng_guard(request, "checkin", 1.5)
#|    if bad:
#|        return bad
#|    u = request["user"]
#|    res, err = await engage.checkin(request.app["bot"], u)
#|    if err:
#|        return j({"ok": False, "error": err, "message": await db.t("eng_checkin_done", u["lang"])}, 400)
#|    return j({"ok": True, "streak": res["streak"], "reward": res["reward"], "saved": res["saved"], "lost": res["lost"], "milestone": res["milestone"]})
#|
#|
#|async def api_eng_quest(request):
#|    bad = await eng_guard(request, "quest", 0.8)
#|    if bad:
#|        return bad
#|    u, b = request["user"], await body(request)
#|    rew, err = await engage.claim_quest(request.app["bot"], u["id"], str(b.get("key") or ""))
#|    if err:
#|        return j({"ok": False, "error": err, "message": await db.t("eng_quest_na", u["lang"])}, 400)
#|    return j({"ok": True, "reward": rew, "text": engage.fmt_rewards(u["lang"], rew)})
#|
#|
#|async def api_eng_promo(request):
#|    bad = await eng_guard(request, "promo", 1.5)
#|    if bad:
#|        return bad
#|    u, b = request["user"], await body(request)
#|    rew, err = await engage.redeem_promo(request.app["bot"], u, str(b.get("code") or ""))
#|    keys = {"discount": "eng_promo_discount", "used": "eng_promo_used", "bad": "eng_promo_bad"}
#|    if err:
#|        return j({"ok": False, "error": err, "message": await db.t(keys.get(err, "eng_promo_bad"), u["lang"])}, 400)
#|    return j({"ok": True, "text": await db.t("eng_promo_ok", u["lang"], lines=engage.fmt_rewards(u["lang"], rew))})
#|
#|
#|async def api_eng_shop(request):
#|    bad = await eng_guard(request, "shop", 1.0)
#|    if bad:
#|        return bad
#|    u, b = request["user"], await body(request)
#|    if b.get("what") == "shield":
#|        res, err = await engage.buy_shield(u["id"])
#|        if err:
#|            return j({"ok": False, "error": err, "message": await db.t("eng_shield_max" if err == "max" else "eng_no_coins", u["lang"], n=res.get("max", 0))}, 400)
#|        return j({"ok": True, "message": await db.t("eng_shield_ok", u["lang"], n=res["shields"])})
#|    res, err = await engage.buy_promo(u["id"])
#|    if err:
#|        return j({"ok": False, "error": err, "message": await db.t("eng_no_coins", u["lang"])}, 400)
#|    return j({"ok": True, "message": await db.t("eng_shop_promo_ok", u["lang"], code=res["code"], p=f"{res['percent']:g}", d=res["days"])})
#|
#|
#|async def api_daily_claim(request):
#|    res, err = await services.daily_claim(request["user"])
#|    lang = request["user"]["lang"]
#|    if err == "daily_wait":
#|        left = res["left"]
#|        return j({"ok": False, "error": err, "left": left,
#|                  "message": await db.t("daily_wait", lang, h=left // 3600, m=(left % 3600) // 60)}, 400)
#|    if err:
#|        return j({"ok": False, "error": err, "message": await db.t(err, lang)}, 400)
#|    return j({"ok": True, "message": await db.t("daily_got", lang, name=res["name"], value=res["value"]),
#|              "daily": await services.daily_state(request["user"]["id"])})
#|
#|
#|async def api_sub_check(request):
#|    """Кнопка «Перевірити» у Mini App (працює навіть коли решта API закрита підпискою)."""
#|    u = request["user"]
#|    missing = await services.sub_check(request.app["bot"], u)
#|    lang = u.get("lang", "uk")
#|    if missing:
#|        return j({"ok": False, "missing": services.sub_public(missing), "message": await db.t("sub_not_yet", lang)})
#|    return j({"ok": True, "message": await db.t("sub_ok", lang)})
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
#|    """Швидка зміна одного поля: stock / price / active / hot (явні SQL без динамічних імен колонок)."""
#|    b = await body(request)
#|    queries = {
#|        "stock": "UPDATE products SET stock=? WHERE id=?",
#|        "price": "UPDATE products SET price=? WHERE id=?",
#|        "old_price": "UPDATE products SET old_price=? WHERE id=?",
#|        "active": "UPDATE products SET active=? WHERE id=?",
#|        "hot": "UPDATE products SET hot=? WHERE id=?",
#|        "sort": "UPDATE products SET sort=? WHERE id=?",
#|    }
#|    field = b.get("field")
#|    if field not in queries:
#|        return j({"ok": False}, 400)
#|    val = float(b.get("value") or 0) if field in ("price", "old_price") else to_int(b.get("value"))
#|    await db.execute(queries[field], (val, to_int(b.get("id"))))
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
#|        await db.execute(f"UPDATE products SET stock=? WHERE id IN ({ph})", [to_int(val), *ids])
#|    elif action == "price_pct":
#|        await db.execute(f"UPDATE products SET price=ROUND(price*(1+?/100.0),2) WHERE id IN ({ph})", [float(val or 0), *ids])
#|    elif action == "delete":
#|        for i in ids:
#|            await db.delete_product(i)
#|    else:
#|        return j({"ok": False}, 400)
#|    await db.log(request["user"]["id"], "bulk_" + str(action), f"{len(ids)} шт.")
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
#|    return j({"ok": bool(order) and not err, "error": err, "order": order})
#|
#|
#|async def adm_order_receipt(request):
#|    """Надсилає адміну в чат з ботом збережений чек замовлення (щоб переглянути з вебпанелі)."""
#|    order = await db.get_order(to_int((await body(request)).get("id")))
#|    if not order or not order.get("receipt"):
#|        return j({"ok": False, "message": "Чека немає"}, 404)
#|    ok = await services.send_receipt(request.app["bot"], config.ADMIN_ID, order)
#|    return j({"ok": ok, "message": "Чек надіслано в чат з ботом" if ok else "Не вдалося надіслати чек"})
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
#|def sanitize_sub_channels(raw):
#|    """Чистить список каналів; якщо chat_id порожній — автоматично бере @username з посилання (крім приватних /c/ та +інвайтів)."""
#|    data = json.loads(raw) if isinstance(raw, str) else raw
#|    clean = []
#|    for c in (data if isinstance(data, list) else [])[:10]:
#|        if not isinstance(c, dict):
#|            continue
#|        url = str(c.get("url") or "").strip()
#|        if url.startswith("@"):
#|            url = "https://t.me/" + url[1:]
#|        if not url.startswith(("https://", "http://", "tg://")):
#|            if url.startswith(("t.me/", "telegram.me/")):
#|                url = "https://" + url
#|            else:
#|                continue
#|        chat_id = str(c.get("chat_id") or "").strip()[:80]
#|        if not chat_id:
#|            target = services.sub_target({"url": url})
#|            chat_id = str(target) if isinstance(target, str) else ""
#|        clean.append({"title": str(c.get("title") or "")[:60], "url": url[:300], "chat_id": chat_id})
#|    return json.dumps(clean, ensure_ascii=False)
#|
#|
#|async def sanitize_settings(values: dict) -> dict:
#|    """Нормалізація перед збереженням: список каналів, і головне — UK та RU не можуть бути вимкнені одночасно."""
#|    import arcade, vault
#|    values = {k: v for k, v in values.items() if (k in seed.DEFAULT_SETTINGS or k in vault.VDEF or k in arcade.ADEF or k in vault.UPG_EXTRA or k in pets.PDEF) and k != "last_broadcast"}
#|    if "sub_channels" in values:
#|        values["sub_channels"] = sanitize_sub_channels(values["sub_channels"])
#|    cur = await db.settings()
#|    for k in ("lang_uk_on", "lang_ru_on"):
#|        if k in values:
#|            values[k] = "1" if str(values[k]) in ("1", "true", "True") else "0"
#|    uk = values.get("lang_uk_on", cur.get("lang_uk_on", "1"))
#|    ru = values.get("lang_ru_on", cur.get("lang_ru_on", "1"))
#|    if uk != "1" and ru != "1":
#|        if "lang_uk_on" in values or "lang_ru_on" not in values:
#|            values["lang_uk_on"] = "1"; uk = "1"
#|        else:
#|            values["lang_ru_on"] = "1"; ru = "1"
#|    # мова за замовчуванням має бути серед увімкнених
#|    dl = values.get("default_lang", cur.get("default_lang", "uk"))
#|    if (dl == "uk" and uk != "1") or (dl == "ru" and ru != "1") or dl not in config.LANGS:
#|        values["default_lang"] = "uk" if uk == "1" else "ru"
#|    return values
#|
#|
#|async def adm_settings_save(request):
#|    b = await body(request)
#|    try:
#|        values = await sanitize_settings(dict(b.get("values") or {}))
#|    except (ValueError, AttributeError):
#|        return j({"ok": False, "error": "sub_channels"}, 400)
#|    await db.set_settings(values)
#|    await db.log(request["user"]["id"], "settings", ", ".join(values.keys())[:200])
#|    return j({"ok": True, "values": values})
#|
#|
#|async def adm_export_settings(request):
#|    """Бекап: усі налаштування + змінені тексти в одному JSON."""
#|    s = await db.settings(refresh=True)
#|    data = {"version": 1, "ts": db.now(), "settings": {k: s.get(k, v) for k, v in seed.DEFAULT_SETTINGS.items() if k != "last_broadcast"},
#|            "texts": {r["key"]: {"uk": r["uk"], "ru": r["ru"]} for r in await db.all_texts()}}
#|    return web.Response(text=json.dumps(data, ensure_ascii=False, indent=1), content_type="application/json", charset="utf-8")
#|
#|
#|async def adm_import_settings(request):
#|    b = await body(request)
#|    data = b.get("data") if isinstance(b.get("data"), dict) else b
#|    st = data.get("settings") if isinstance(data.get("settings"), dict) else None
#|    if st is None:
#|        return j({"ok": False, "error": "format"}, 400)
#|    try:
#|        values = await sanitize_settings({k: str(v) for k, v in st.items()})
#|    except (ValueError, AttributeError):
#|        return j({"ok": False, "error": "sub_channels"}, 400)
#|    await db.set_settings(values)
#|    n_texts = 0
#|    known = {r["key"] for r in await db.all_texts()}
#|    for key, tv in (data.get("texts") or {}).items():
#|        if isinstance(tv, dict) and key in known:
#|            await db.set_text(key, str(tv.get("uk", "")), str(tv.get("ru", "")))
#|            n_texts += 1
#|    await db.log(request["user"]["id"], "settings_import", f"{len(values)} налашт., {n_texts} текстів")
#|    return j({"ok": True, "settings": len(values), "texts": n_texts})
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
#|    b = dict(b)
#|    try:
#|        if str(b.get("days") if b.get("days") is not None else "").strip():   # «діє N днів» → абсолютний час (0 = зняти термін)
#|            d = float(b["days"])
#|            b["expires"] = int(time.time() + d * 86400) if d > 0 else 0
#|    except ValueError:
#|        return j({"ok": False, "error": "days"}, 400)
#|    b.pop("days", None)                                                      # порожнє поле не чіпає поточний термін
#|    if b.get("reward_kind") not in (None, "", "coins", "tickets", "energy", "xp"):
#|        return j({"ok": False, "error": "reward_kind"}, 400)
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
#|    photo = (b.get("photo") or "").strip()
#|    if photo.startswith("/uploads/") and services.photo_input(photo) is None:
#|        return j({"ok": False, "error": "photo_missing", "message": "Файл фото не знайдено"}, 400)
#|    total = len(await db.all_user_ids(lang))
#|    asyncio.create_task(services.broadcast(request.app["bot"], text_uk, (b.get("text_ru") or "").strip(), lang, photo))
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
#|
#|# ───────────── апгрейдер (публічне) ─────────────
#|def inv_public(r: dict) -> dict:
#|    return {k: r[k] for k in ("id", "name", "photo", "game", "value", "status")}
#|
#|
#|def mask(name) -> str:
#|    name = (name or "***").strip() or "***"
#|    return name[0] + "***"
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
#|    elif request.path.startswith("/api/"):
#|        resp.headers["Cache-Control"] = "no-store"      # баланс та стан гри мають бути завжди свіжими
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
#|    r.add_post("/api/order/balance", api_order_balance)
#|    r.add_get("/api/orders", api_orders)
#|    r.add_post("/api/order/cancel", api_order_cancel)
#|    r.add_post("/api/lang", api_lang)
#|    r.add_post("/api/nick", api_nick)
#|    r.add_post("/api/review", api_review)
#|    r.add_get("/api/profile", api_profile)
#|    r.add_get("/api/engage/state", api_eng_state)
#|    r.add_post("/api/engage/spin", api_eng_spin)
#|    r.add_post("/api/engage/checkin", api_eng_checkin)
#|    r.add_post("/api/engage/quest", api_eng_quest)
#|    r.add_post("/api/engage/promo", api_eng_promo)
#|    r.add_post("/api/engage/shop", api_eng_shop)
#|    r.add_post("/api/daily", api_daily_claim)
#|    r.add_post("/api/restock", api_restock)
#|    r.add_post("/api/sub/check", api_sub_check)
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
#|    r.add_get(a + "export/settings", adm_export_settings)
#|    r.add_post(a + "import/settings", adm_import_settings)
#|    r.add_post(a + "order/receipt", adm_order_receipt)
#|    import arcade_api
#|    arcade_api.register(r)
#|    import pets_api
#|    pets_api.register(r)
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
#|import engage
#|import arcade
#|import arcade_bot
#|import engage_bot
#|import server
#|import services
#|import pets
#|import pets_bot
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
#|class Review(StatesGroup):
#|    text = State()
#|
#|
#|class Search(StatesGroup):
#|    query = State()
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
#|    async def __call__(self, handler, event, data):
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
#|            if tg.id != config.ADMIN_ID:
#|                cb = event.data or "" if isinstance(event, CallbackQuery) else ""
#|                skip = (isinstance(event, CallbackQuery) and (cb in ("check_sub", "langmenu") or cb.startswith("setlang:"))) \
#|                    or (isinstance(event, Message) and is_new)
#|                if not skip:
#|                    missing = await services.sub_missing(data["bot"], user)
#|                    if missing:
#|                        await sub_screen(event, user)
#|                        return
#|                if not pets.registered(user) and (await db.setting("reg_required", "1")) == "1":
#|                    rs = data.get("raw_state") or ""
#|                    ok_cb = isinstance(event, CallbackQuery) and (cb in ("check_sub", "langmenu") or cb.startswith(("setlang:", "reg:")))
#|                    ok_msg = isinstance(event, Message) and (rs == "Reg:nick" or (event.text or "").startswith("/start"))
#|                    if not (ok_cb or ok_msg):
#|                        await pets_bot.reg_screen(event, user)
#|                        return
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
#|LANG_BTNS = {"uk": "🇺🇦 Українська", "ru": "🇷🇺 Русский"}
#|
#|
#|async def lang_kb():
#|    """Кнопки лише увімкнених мов."""
#|    return kb([[btn(LANG_BTNS[l], f"setlang:{l}") for l in await db.enabled_langs()]])
#|
#|
#|async def main_menu(lang):
#|    t = lambda k: db.t(k, lang)
#|    s = await db.settings()
#|    rows = []
#|    if config.WEBAPP_URL:
#|        rows.append([btn(await t("bot_menu_shop"), web=config.WEBAPP_URL + "/")])
#|    rows.append([btn(await t("bot_menu_catalog"), "catalog"), btn(await t("bot_menu_search"), "search")])
#|    rows.append([btn(await t("bot_menu_cart"), "cart"), btn(await t("bot_menu_orders"), "orders")])
#|    if s.get("eng_on", "1") == "1":
#|        rows.append([btn(await t("eng_menu"), "eg:hub")])          # ігровий центр: лут-бокс, міні-ігри, квести, ачівки
#|    extra = []
#|    if s.get("daily_on") == "1":
#|        extra.append(btn(await t("bot_menu_daily"), "daily"))
#|    if s.get("ref_on") == "1":
#|        extra.append(btn(await t("bot_menu_ref"), "ref"))
#|    if extra:
#|        rows.append(extra)
#|    last = []
#|    if (s.get("support_username") or "").strip().lstrip("@"):      # порожню кнопку підтримки не показуємо
#|        last.append(btn(await t("bot_menu_support"), "support"))
#|    if len(await db.enabled_langs()) > 1:                            # одна мова — перемикач мови не потрібен
#|        last.append(btn(await t("bot_menu_lang"), "langmenu"))
#|    if last:
#|        rows.append(last)
#|    return kb(rows)
#|
#|
#|async def send_menu(ev, user, greeting=False):
#|    lang = user["lang"]
#|    user = await db.get_user(user["id"]) or user
#|    if not pets.registered(user) and (await db.setting("reg_required", "1")) == "1":
#|        return await pets_bot.reg_screen(ev, user)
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
#|async def sub_screen(ev, user):
#|    """Екран обовʼязкової підписки: кнопки зі списком каналів/ботів + кнопка перевірки."""
#|    lang = user["lang"]
#|    rows = [[btn("🔗 " + (c.get("title") or c["url"]), url=c["url"])] for c in await services.sub_channels()]
#|    rows.append([btn(await db.t("sub_check_btn", lang), "check_sub")])
#|    await show(ev, f"<b>{esc(await db.t('sub_title', lang))}</b>\n\n{esc(await db.t('sub_text', lang))}", kb(rows))
#|
#|
#|def contact_url(username: str) -> str:
#|    return "https://t.me/" + username.lstrip("@")
#|
#|
#|# ───────────── /start, мова ─────────────
#|async def enter(ev, user):
#|    """Після вибору мови: спершу обовʼязкова підписка, потім привітання з меню."""
#|    if await services.sub_missing(ev.bot, user):
#|        await sub_screen(ev, user)
#|        return
#|    await send_menu(ev, user, greeting=True)
#|
#|
#|@router.message(CommandStart())
#|async def cmd_start(m: Message, command: CommandObject, user: dict, is_new: bool, state: FSMContext):
#|    await state.clear()
#|    if is_new and command.args and command.args.startswith("ref_"):
#|        try:
#|            ref = int(command.args[4:])
#|            if ref != user["id"] and await db.get_user(ref):
#|                if await db.execute_rc("UPDATE users SET ref_by=? WHERE id=? AND ref_by IS NULL", (ref, user["id"])) == 1:
#|                    await engage.on_invite(m.bot, ref)          # XP + прогрес квесту «запросити друга»
#|        except ValueError:
#|            pass
#|    if is_new:
#|        langs = await db.enabled_langs()
#|        if len(langs) == 1:        # лишилась одна мова — вибір мови на старті не потрібен
#|            await db.set_lang(user["id"], langs[0])
#|            user["lang"] = langs[0]
#|            await enter(m, user)
#|            return
#|        await m.answer(await db.t("bot_choose_lang", "uk"), reply_markup=await lang_kb())
#|        return
#|    await send_menu(m, user, greeting=True)
#|
#|
#|@router.callback_query(F.data == "langmenu")
#|async def cb_langmenu(c: CallbackQuery, user: dict):
#|    if len(await db.enabled_langs()) < 2:
#|        await c.answer()
#|        await send_menu(c, user)
#|        return
#|    await show(c, await db.t("bot_choose_lang", user["lang"]), await lang_kb())
#|
#|
#|@router.callback_query(F.data.startswith("setlang:"))
#|async def cb_setlang(c: CallbackQuery, user: dict):
#|    lang = c.data.split(":")[1]
#|    if not await db.set_lang(user["id"], lang):      # вимкнену мову обрати не можна — підбираємо доступну
#|        lang = await db.resolve_lang(lang)
#|        await db.set_lang(user["id"], lang)
#|    user["lang"] = lang
#|    await enter(c, user)
#|
#|
#|@router.callback_query(F.data == "check_sub")
#|async def cb_check_sub(c: CallbackQuery, user: dict):
#|    if await services.sub_check(c.bot, user):
#|        await c.answer(await db.t("sub_not_yet", user["lang"]), show_alert=True)
#|        return
#|    await c.answer(await db.t("sub_ok", user["lang"]))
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
#|    _, game, page = c.data.split(":")
#|    page = int(page)
#|    lang = user["lang"]
#|    cur = await services.cur()
#|    items, total = await db.list_products(game=game, sort="manual", limit=PAGE_SIZE, offset=page * PAGE_SIZE)
#|    pages = max(1, -(-total // PAGE_SIZE))
#|    intro = await db.t(f"{'adopt' if game == 'adopt' else 'mm2'}_intro", lang)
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
#|    tags = [await tx(f"r_{p['rarity']}")]
#|    if p["variant"] != "normal":
#|        tags.append(await tx(f"v_{p['variant']}"))
#|    if p["fly"]:
#|        tags.append("Fly")
#|    if p["ride"]:
#|        tags.append("Ride")
#|    lines.append(" · ".join(tags))
#|    if p.get("rev_n"):
#|        lines.append(f"⭐ {p['rating']:g} ({p['rev_n']})")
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
#|async def product_kb(p: dict, lang: str, game: str, page, uid: int):
#|    rows = []
#|    if p["stock"] != 0:
#|        rows.append([btn(await db.t("bot_buy", lang), f"ad:{p['id']}:{game}:{page}")])
#|    elif (await db.setting("restock_on", "1")) == "1":        # «повідомити про появу» на товарі з нульовим залишком
#|        on = await db.restock_has(uid, p["id"])
#|        rows.append([btn(await db.t("restock_cancel" if on else "restock_btn", lang), f"rs:{p['id']}:{game}:{page}")])
#|    rows.append([btn(await db.t("bot_menu_cart", lang), "cart"), btn(await db.t("bot_back", lang), f"pl:{game}:{page}")])
#|    return kb(rows)
#|
#|
#|@router.callback_query(F.data.startswith("rs:"))
#|async def cb_restock(c: CallbackQuery, user: dict):
#|    _, pid, game, page = c.data.split(":")
#|    p = await db.get_product(int(pid))
#|    lang = user["lang"]
#|    if not p or not p["active"]:
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    if p["stock"] != 0:
#|        await c.answer(await db.t("in_stock", lang))
#|        return
#|    on = await db.restock_toggle(user["id"], p["id"])
#|    await c.answer(await db.t("restock_on_msg" if on else "restock_off_msg", lang))
#|    try:
#|        await c.message.edit_reply_markup(reply_markup=await product_kb(p, lang, game, page, user["id"]))
#|    except TelegramBadRequest:
#|        pass
#|
#|
#|# ───────────── пошук у чаті ─────────────
#|async def do_search(ev, user: dict, q: str):
#|    lang, cur = user["lang"], await services.cur()
#|    items, _ = await db.list_products(q=q, sort="popular", limit=10)
#|    rows = [[btn(f"{'🔥 ' if p['hot'] else ''}{p['name']} — {money(p['price'], cur)}{'' if p['stock'] != 0 else ' ✖'}",
#|                 f"pr:{p['id']}:{p['game']}:0")] for p in items]
#|    rows.append([btn(await db.t("bot_menu_search", lang), "search"), btn(await db.t("bot_menu", lang), "menu")])
#|    text = await db.t("bot_search_res" if items else "bot_search_none", lang, q=esc(q))
#|    await show(ev, text, kb(rows))
#|
#|
#|@router.callback_query(F.data == "search")
#|async def cb_search(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.set_state(Search.query)
#|    await show(c, await db.t("bot_search_ask", user["lang"]), kb([cancel_row(await db.t("bot_cancel", user["lang"]))]))
#|
#|
#|@router.message(Command("search"))
#|async def cmd_search(m: Message, command: CommandObject, user: dict, state: FSMContext):
#|    if command.args and command.args.strip():
#|        await state.clear()
#|        await do_search(m, user, command.args.strip()[:60])
#|        return
#|    await state.set_state(Search.query)
#|    await m.answer(await db.t("bot_search_ask", user["lang"]), reply_markup=kb([cancel_row(await db.t("bot_cancel", user["lang"]))]))
#|
#|
#|@router.message(Search.query, F.text)
#|async def msg_search(m: Message, user: dict, state: FSMContext):
#|    await state.clear()
#|    await do_search(m, user, m.text.strip()[:60])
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
#|    markup = await product_kb(p, lang, game, page, user["id"])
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
#|    _, pid, *_ = c.data.split(":")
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
#|    totals = await services.calc_totals(rows_db, user=user)
#|    lines = [f"🛒 <b>{await db.t('cart_title', lang)}</b>\n"]
#|    rows = []
#|    for r in rows_db:
#|        lines.append(f"• {esc(r['name'])} × {r['qty']} — {money(r['price'] * r['qty'], cur)}")
#|        rows.append([btn("➖", f"cq:{r['id']}:-1"), btn(f"{r['name'][:18]} ×{r['qty']}", f"pr:{r['id']}:{r['game']}:0"),
#|                     btn("➕", f"cq:{r['id']}:1")])
#|    if totals["vip_discount"]:
#|        lines.append(f"\n💎 {await db.t('vip_discount', lang)} {totals['vip_percent']:g}%: -{money(totals['vip_discount'], cur)}")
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
#|    _, pid, delta = c.data.split(":")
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
#|    totals = await services.calc_totals(rows_db, user=user)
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
#|    data = await state.get_data()
#|    rows = []
#|    rows += [[btn(p["title"], f"pay:{p['id']}")] for p in pays]
#|    rows.append(cancel_row(await db.t("bot_cancel", lang)))
#|    await show(ev, await db.t("bot_choose_pay", lang), kb(rows))
#|
#|
#|@router.callback_query(F.data == "toinv", Checkout.pay)
#|async def cb_toinv(c: CallbackQuery, user: dict, state: FSMContext):
#|    data = await state.get_data()
#|    await state.update_data(toinv=not data.get("toinv"))
#|    await ask_payment(c, user, state)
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
#|    totals = await services.calc_totals(rows_db, m.text.strip(), user)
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
#|    order, err = await services.create_order(c.bot, user, data.get("nick", ""), int(c.data.split(":")[1]),
#|                                              data.get("promo", ""), source="bot", to_inv=1 if data.get("toinv") else 0)
#|    if err == "dup_order":          # подвійний клік: перший запит ще виконується — стан не чіпаємо
#|        await c.answer(await db.t("dup_order", user["lang"]))
#|        return
#|    await state.clear()
#|    if err:
#|        cfg_s = await db.settings()
#|        n = money(cfg_s.get("min_order") or 0, cfg_s.get("currency", "₴"))
#|        await c.answer(await db.t(err, user["lang"], n=n), show_alert=True)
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
#|    """Чек: замовлення → checking, чек зберігається (фото/файл/текст), клієнт отримує підтвердження з контактом підтримки,
#|    адміну йде копія чека й картка з кнопками."""
#|    lang = user["lang"]
#|    data = await state.get_data()
#|    order = await db.get_order(data.get("order_id", 0))
#|    if not order or order["user_id"] != user["id"] or order["status"] not in ("new", "checking"):
#|        await state.clear()
#|        await m.answer(await db.t("bot_not_found", lang))
#|        return
#|    if not (m.photo or m.document or m.text):
#|        await m.answer(await db.t("bot_send_receipt", lang))
#|        return
#|    if m.photo:
#|        receipt = "p:" + m.photo[-1].file_id
#|    elif m.document:
#|        receipt = "d:" + m.document.file_id
#|    else:
#|        receipt = "t:" + (m.text or "")[:200]
#|    order, err = await services.set_status(m.bot, order["id"], "checking", user["id"])
#|    if err and err != "conflict":
#|        await state.clear()
#|        await m.answer(await db.t("bot_not_found", lang))
#|        return
#|    await db.update_order(order["id"], receipt=receipt)
#|    await state.clear()
#|    contact = ((await db.setting("support_username", "")) or "").strip()
#|    uname = contact.lstrip("@")
#|    text = await db.t("bot_receipt_ok", lang, contact=esc(contact))
#|    if not (uname and contact in text):       # якщо в тексті немає {contact} — додаємо рядок із контактом (або запасний текст)
#|        text += "\n\n" + (await db.t("bot_receipt_contact", lang, contact=esc(contact)) if uname
#|                           else await db.t("bot_receipt_nocontact", lang))
#|    rows = []
#|    if uname:
#|        rows.append([btn(await db.t("bot_write_contact", lang, contact=contact), url=contact_url(contact))])
#|    rows.append([btn(await db.t("bot_menu", lang), "menu")])
#|    await m.answer(text, reply_markup=kb(rows))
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
#|        st = await db.t(f"status_{o['status']}", lang)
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
#|    rows.append([btn(await db.t("eng_repeat", lang), f"eg:rep:{order['id']}")])
#|    rows.append([btn(await db.t("bot_back", lang), "orders")])
#|    text = await services.order_text(order, lang, detailed=True)
#|    text += "\n\n" + await db.t("eng_copy_id", lang, id=order["id"], nick=esc(order["roblox_nick"]))      # моноширинні ID/нік — копіюються тапом
#|    await show(c, text, kb(rows))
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
#|@router.callback_query(F.data.startswith("rate:"))
#|async def cb_rate(c: CallbackQuery, user: dict, state: FSMContext):
#|    _, oid, stars = c.data.split(":")
#|    oid, stars, lang = int(oid), max(1, min(5, int(stars))), user["lang"]
#|    order = await db.get_order(oid)
#|    if not order or order["user_id"] != user["id"] or order["status"] != "done":
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    try:
#|        await c.message.edit_reply_markup(reply_markup=None)
#|    except TelegramBadRequest:
#|        pass
#|    if await db.review_exists(oid):
#|        await c.answer(await db.t("rate_already", lang), show_alert=True)
#|        return
#|    await state.set_state(Review.text)
#|    await state.update_data(order_id=oid, stars=stars)
#|    await c.message.answer(await db.t("rate_text_ask", lang, stars="⭐" * stars),
#|                           reply_markup=kb([[btn(await db.t("rate_skip", lang), "rate_skip")]]))
#|    await c.answer()
#|
#|
#|async def save_review(user: dict, state: FSMContext, text: str) -> str:
#|    data = await state.get_data()
#|    await state.clear()
#|    order = await db.get_order(data.get("order_id") or 0)
#|    if not order or order["user_id"] != user["id"] or order["status"] != "done":
#|        return "bot_not_found"
#|    if await db.review_exists(order["id"]):
#|        return "rate_already"
#|    pid = order["items"][0]["id"] if order["items"] else 0
#|    if not await db.add_review(user["id"], pid, order["id"], data.get("stars", 5), text):
#|        return "rate_already"
#|    return "rate_thanks"
#|
#|
#|@router.callback_query(F.data == "rate_skip", Review.text)
#|async def cb_rate_skip(c: CallbackQuery, user: dict, state: FSMContext):
#|    key = await save_review(user, state, "")
#|    await c.answer()
#|    await c.message.answer(await db.t(key, user["lang"]), reply_markup=await main_menu(user["lang"]))
#|
#|
#|@router.message(Review.text, F.text)
#|async def msg_review(m: Message, user: dict, state: FSMContext):
#|    key = await save_review(user, state, m.text.strip())
#|    await m.answer(await db.t(key, user["lang"]), reply_markup=await main_menu(user["lang"]))
#|
#|
#|@router.callback_query(F.data == "support")
#|async def cb_support(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    contact = ((await db.setting("support_username", "")) or "").strip()
#|    ticket = [btn(await db.t("eng_btn_ticket", lang), "tk:new")]
#|    if not contact.lstrip("@"):          # контакт не задано — лишаємо тікети
#|        await show(c, await db.t("support_text", lang), kb([ticket, [btn(await db.t("bot_menu", lang), "menu")]]))
#|        return
#|    await show(c, await db.t("bot_support", lang, contact=esc(contact)), kb([
#|        [btn(await db.t("write_support", lang), url=contact_url(contact))], ticket,
#|        [btn(await db.t("bot_menu", lang), "menu")]]))
#|
#|
#|@router.callback_query(F.data == "daily")
#|async def cb_daily(c: CallbackQuery, user: dict):
#|    lang = user["lang"]
#|    res, err = await services.daily_claim(user)
#|    if err == "daily_wait":
#|        left = res["left"]
#|        await c.answer(await db.t("daily_wait", lang, h=left // 3600, m=(left % 3600) // 60), show_alert=True)
#|        return
#|    if err:
#|        await c.answer(await db.t(err, lang), show_alert=True)
#|        return
#|    await c.answer()
#|    await c.message.answer(await db.t("daily_got", lang, name=esc(res["name"]), value=res["value"]),
#|                           reply_markup=kb([[btn(await db.t("bot_menu", lang), "menu")]]))
#|
#|
#|@router.callback_query(F.data == "ref")
#|async def cb_ref(c: CallbackQuery, user: dict):
#|    lang, s = user["lang"], await db.settings()
#|    if s.get("ref_on") != "1":
#|        await c.answer(await db.t("bot_not_found", lang), show_alert=True)
#|        return
#|    me = await c.bot.me()
#|    st = await db.ref_stats(user["id"])
#|    link = f"https://t.me/{me.username}?start=ref_{user['id']}"
#|    await show(c, await db.t("bot_ref_text", lang, link=link, n=st["invited"], b=st["buyers"], p=s.get("ref_percent") or 0),
#|               kb([[btn(await db.t("bot_menu", lang), "menu")]]))
#|
#|
#|# ═════════════ АДМІН ═════════════
#|def admin_menu_kb(shop_open: bool, upg_on: bool = True):
#|    rows = []
#|    if config.WEBAPP_URL:
#|        rows.append([btn("🛠 Відкрити адмін-панель", web=config.WEBAPP_URL + "/admin.html")])
#|    rows.append([btn("📊 Статистика", "adm:stats"), btn("🧾 Очікують", "adm:pending")])
#|    rows.append([btn("🔴 Закрити магазин" if shop_open else "🟢 Відкрити магазин", "adm:toggle")])
#|    rows.append([btn("🎮 Ігри · гравці · тікети", "ea:menu")])
#|    rows.append([btn("📣 Розсилка", "adm:bc"), btn("❓ Команди", "adm:help")])
#|    return kb(rows)
#|
#|
#|HELP_TEXT = (
#|    "<b>Команди адміна</b>\n"
#|    "/admin — меню\n/order <i>id</i> — картка замовлення\n/find <i>текст</i> — пошук товару\n"
#|    "/stock <i>id кількість</i> — змінити залишок (-1 = безліміт)\n/price <i>id ціна</i> — змінити ціну\n"
#|    "/give <i>id coins|tickets|energy|xp ±N причина</i> — баланс\n/event · /promo_add · /promo_del · /audit\n"
#|    "/grant <i>user_id product_id</i> — видати предмет в інвентар\n/user <i>id</i> — інфо про користувача\n/ban <i>id</i> · /unban <i>id</i>\n/say <i>id текст</i> — написати користувачу"
#|)
#|
#|
#|@admin.message(Command("admin"))
#|async def cmd_admin(m: Message, state: FSMContext):
#|    await state.clear()
#|    is_open = (await db.setting("shop_open")) == "1"
#|    await m.answer("🛠 <b>Адмін-панель</b>", reply_markup=admin_menu_kb(is_open, (await db.setting("upg_on")) == "1"))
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
#|    text = (f"📊 <b>Статистика</b>\n👥 Користувачі: {s['users']} (+{s['users_today']} за добу)\n"
#|            f"📦 Товарів: {s['products']} (немає в наявності: {s['out_of_stock']})\n"
#|            f"🧾 Замовлень: {s['orders']}\n"
#|            f"💰 Дохід: {money(s['revenue'], cur)}\n   тиждень: {money(s['revenue_week'], cur)} · доба: {money(s['revenue_today'], cur)}\n"
#|            f"⏳ Очікують оплати: {st.get('new', 0)} · перевірка: {st.get('checking', 0)} · до видачі: {st.get('paid', 0)}\n\n"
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
#|    await c.message.edit_reply_markup(reply_markup=admin_menu_kb(new == "1", (await db.setting("upg_on")) == "1"))
#|    await c.answer("Магазин відкрито" if new == "1" else "Магазин закрито")
#|
#|
#|async def refresh_admin_card(c: CallbackQuery, order):
#|    user = await db.get_user(order["user_id"]) or {"id": order["user_id"]}
#|    text = f"🧾 <b>Замовлення</b>\n\n{await services.order_text(order, 'uk', detailed=True)}\n\n👤 {services.user_link(user)}"
#|    try:
#|        await c.message.edit_text(text, reply_markup=services.admin_order_kb(order, user))
#|    except TelegramBadRequest:
#|        pass
#|
#|
#|@admin.callback_query(F.data.startswith("oa:"))
#|async def adm_order_action(c: CallbackQuery, state: FSMContext):
#|    _, act, oid = c.data.split(":")
#|    oid = int(oid)
#|    if act == "rej":
#|        await state.set_state(AdminFlow.reject_note)
#|        await state.update_data(oid=oid)
#|        await c.message.answer(f"Напиши причину відхилення для №{oid} (або /skip):")
#|        await c.answer()
#|        return
#|    if act == "rc":            # показати чек, який надіслав клієнт
#|        order = await db.get_order(oid)
#|        ok = bool(order) and await services.send_receipt(c.bot, c.from_user.id, order)
#|        await c.answer("Чек надіслано" if ok else "Чека немає", show_alert=not ok)
#|        return
#|    new = {"ok": "paid", "done": "done"}.get(act)
#|    if not new:
#|        await c.answer()
#|        return
#|    order, err = await services.set_status(c.bot, oid, new, c.from_user.id)
#|    if err:
#|        msgs = {"not_found": "Не знайдено", "conflict": "Статус уже змінено", "stock_err": "Недостатньо товару на складі",
#|                "promo_bad": "Промокод вичерпано", "bad_transition": "Цей перехід статусу недоступний"}
#|        await c.answer(msgs.get(err, err), show_alert=True)
#|        if order:
#|            await refresh_admin_card(c, order)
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
#|    await m.answer("Відхилено ❌" if order and not err else f"Не вдалося: {err}")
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
#|@admin.message(AdminFlow.broadcast, F.text | F.photo)
#|async def adm_bc_text(m: Message, state: FSMContext):
#|    """Текст (HTML) або фото з підписом. Далі — вибір аудиторії: усі / лише UK / лише RU."""
#|    text = m.html_text if (m.text or m.caption) else ""
#|    if not text:
#|        return await m.answer("Додай текст або підпис до фото.")
#|    photo = m.photo[-1].file_id if m.photo else ""
#|    await state.update_data(text=text, photo=photo)
#|    await state.set_state(AdminFlow.broadcast_confirm)
#|    langs = await db.enabled_langs()
#|    rows = [[btn(f"✅ Усім ({len(await db.all_user_ids())})", "bc:go:all")]]
#|    aud = [btn(f"{LANG_BTNS[l]} ({len(await db.all_user_ids(l))})", f"bc:go:{l}") for l in langs]
#|    if len(aud) > 1:
#|        rows.append(aud)
#|    rows.append([btn("✖️ Скасувати", "bc:no")])
#|    preview = f"{'🖼 Фото + ' if photo else ''}Кому надіслати?\n\n{text}"
#|    await m.answer(preview, reply_markup=kb(rows))
#|
#|
#|@admin.callback_query(F.data.startswith("bc:"), AdminFlow.broadcast_confirm)
#|async def adm_bc_confirm(c: CallbackQuery, state: FSMContext):
#|    data = await state.get_data()
#|    await state.clear()
#|    parts = c.data.split(":")
#|    if parts[1] == "no":
#|        await c.message.answer("Скасовано.")
#|    else:
#|        aud = parts[2] if len(parts) > 2 and parts[2] in config.LANGS else None
#|        asyncio.create_task(_run_broadcast(c.bot, data["text"], "", aud, data.get("photo", "")))
#|        await c.message.answer("Розсилку запущено у фоні.")
#|    await c.answer()
#|
#|
#|async def _run_broadcast(bot: Bot, text_uk: str, text_ru: str = "", only_lang: str | None = None, photo: str = ""):
#|    """text_ru порожній -> усім йде text_uk; якщо задано обидва, мова підбирається за користувачем."""
#|    res = await services.broadcast(bot, text_uk, text_ru, only_lang, photo)
#|    await bot.send_message(config.ADMIN_ID, f"📣 Розсилку завершено\n✅ Відправлено: {res['ok']}/{res['total']}\n🚫 Заблокували бота: {res['blocked']}\n⚠️ Помилки: {res['fail']}")
#|
#|
#|@admin.message(Command("grant"))
#|async def cmd_grant(m: Message, command: CommandObject):
#|    try:
#|        uid, pid = (int(x) for x in (command.args or "").split())
#|        p, u = await db.get_product(pid), await db.get_user(uid)
#|        assert p and u
#|        await db.inv_add(uid, {**p, "value": p["price"]}, "admin")
#|        await m.answer("Предмет додано в інвентар ✅")
#|    except (ValueError, AssertionError):
#|        await m.answer("/grant <i>user_id product_id</i>")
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
#|                   f"Витратив: {money(u['spent'], cur)}\nНік: {esc(u['roblox_nick'])}\nБан: {'так' if u['banned'] else 'ні'}")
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
#|    await bot.set_my_commands([BotCommand(command="start", description="Меню / Menu"), BotCommand(command="arena", description="🎮 Арена / Arena"),
#|                               BotCommand(command="wallet", description="💳 Гаманець / Wallet"), BotCommand(command="market", description="🏪 Маркет / Market")])
#|    if config.ADMIN_ID:
#|        from aiogram.types import BotCommandScopeChat
#|        await bot.set_my_commands(
#|            [BotCommand(command="start", description="Меню"), BotCommand(command="admin", description="Адмін-меню"), BotCommand(command="arena", description="Арена"),
#|             BotCommand(command="wallet", description="Гаманець"), BotCommand(command="market", description="Маркет"), BotCommand(command="vault", description="Vault: черга")],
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
#|    dp.include_router(pets_bot.admin)
#|    dp.include_router(pets_bot.router)
#|    dp.include_router(admin)
#|    dp.include_router(engage_bot.admin)
#|    dp.include_router(arcade_bot.admin)
#|    dp.include_router(arcade_bot.router)
#|    dp.include_router(engage_bot.router)
#|    dp.include_router(router)
#|    runner = await server.start(bot)
#|    bg = [asyncio.create_task(c) for c in (services.expire_loop(bot), services.restock_loop(bot), arcade.tick(bot), pets.loop(bot))]   # тримаємо посилання, інакше GC може зупинити задачі
#|    await setup_bot(bot)
#|    await bot.delete_webhook(drop_pending_updates=True)
#|    log.info("Бот запущено. Веб-сервер: http://%s:%s", config.HOST, config.PORT)
#|    try:
#|        await dp.start_polling(bot)
#|    finally:
#|        for t_ in bg:
#|            t_.cancel()
#|        await runner.cleanup()
#|        await bot.session.close()
#|        await db.close()
#|
#|
#|if __name__ == "__main__":
#|    asyncio.run(main())
#|@@END
#|@@FILE shopbot/webapp/index.html
#|<!doctype html>
#|<html lang="uk">
#|<head>
#|<meta charset="utf-8">
#|<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">
#|<meta name="theme-color" content="#0b0712">
#|<meta name="color-scheme" content="dark">
#|<title>RKEFY Shop</title>
#|<link rel="preconnect" href="https://fonts.googleapis.com">
#|<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
#|<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;800&family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
#|<link rel="stylesheet" href="/tma.css">
#|<link rel="stylesheet" href="/arcade.css">
#|<link rel="stylesheet" href="/pets.css">
#|<link rel="stylesheet" href="/polish.css">
#|<script src="https://telegram.org/js/telegram-web-app.js"></script>
#|<script>window.__petsReady=new Promise(function(r){window.__petsResolve=r;});</script>
#|</head>
#|<body class="tma anim">
#|<div class="bg" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
#|<div id="splash"><div class="splash-star">⭐</div></div>
#|
#|<header class="top">
#|  <div class="brand"><span id="logo" class="logo">⭐</span><b id="shopName">RKEFY Shop</b></div>
#|  <div class="top-actions">
#|    <button id="walletBtn" class="chip chip-wal" data-go="wallet" aria-label="Wallet">💳 <b id="walBal">0</b></button>
#|    <button id="cartTop" class="chip" data-go="cart" aria-label="Cart">🛒<b id="cartTopN" class="hidden"></b></button>
#|    <button id="langBtn" class="chip" aria-label="Language">UK</button>
#|    <button id="adminBtn" class="chip chip-dark hidden" aria-label="Admin">⚙</button>
#|  </div>
#|</header>
#|
#|<div id="announce" class="announce hidden"></div>
#|<main id="view" class="view"></main>
#|
#|<button id="cartBar" class="cartbar" data-go="cart" aria-live="polite"><span id="cartBarN" class="num"></span><b id="cartBarSum" class="num"></b></button>
#|
#|<nav class="tabbar" id="tabbar">
#|  <i class="tab-ind" id="tabInd" aria-hidden="true"></i>
#|  <button data-tab="home"><span>🏠</span><em id="t_home"></em></button>
#|  <button data-tab="adopt"><span>🐾</span><em id="t_adopt"></em></button>
#|  <button data-tab="mm2"><span>🔪</span><em id="t_mm2"></em></button>
#|  <button data-tab="arena"><span>🎮</span><em id="t_arena">Арена</em></button>
#|  <button data-tab="market"><span>🏪</span><em id="t_market">Маркет</em></button>
#|  <button data-tab="upg"><span>⚔️</span><em id="t_upg"></em></button>
#|  <button data-tab="cart" class="hidden"><span>🛒<b id="cartBadge" class="badge hidden">0</b></span><em id="t_cart"></em></button>
#|  <button data-tab="profile"><span>👤</span><em id="t_profile"></em></button>
#|</nav>
#|
#|<div id="sheet" class="sheet hidden"><div class="sheet-bg"></div><div class="sheet-body" id="sheetBody"></div></div>
#|<div id="toast" class="toast" role="status" aria-live="polite"></div>
#|
#|<script src="/effects.js"></script>
#|<script src="/app.js"></script>
#|<script src="/arcade.js"></script>
#|<script src="/pets.js"></script>
#|<script src="/polish.js"></script>
#|<script src="/arena2.js"></script>
#|<script src="/market2.js"></script>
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
#|<link rel="stylesheet" href="/admin2.css">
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
#|<script src="/admin_p.js"></script>
#|</body>
#|</html>
#|@@END
#|@@FILE shopbot/webapp/style.css
#|/* RKEFY Shop — жовта анімована тема. Кольори беруться зі змінних (їх міняє адмін у налаштуваннях). */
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
#|* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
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
#|/* плаваючі «сонячні» плями на фоні */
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
#|/* шапка */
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
#|/* типографіка */
#|h1, h2, h3 { font-family: var(--display); margin: 0; letter-spacing: -.02em; }
#|.section-title { display: flex; align-items: center; justify-content: space-between; margin: 22px 2px 10px; font-family: var(--display); font-size: 16px; font-weight: 700; }
#|.muted { color: var(--muted); font-size: 13px; }
#|
#|/* hero */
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
#|/* вибір гри */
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
#|/* банери */
#|.banners { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 2px 2px 8px; margin: 0 -16px; padding-inline: 16px; scrollbar-width: none; }
#|.banners::-webkit-scrollbar { display: none; }
#|.banner { flex: 0 0 82%; scroll-snap-align: start; display: flex; gap: 12px; align-items: center; padding: 14px; border-radius: var(--radius); background: linear-gradient(120deg, #fff, var(--card)); border: 1px solid var(--line); text-align: left; }
#|.banner .e { font-size: 34px; }
#|.banner b { font-family: var(--display); font-size: 14px; display: block; }
#|.banner span { font-size: 12px; color: var(--muted); }
#|
#|/* пошук і фільтри */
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
#|/* картки товарів */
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
#|/* skeleton */
#|.skel { border-radius: var(--radius); min-height: 220px; background: linear-gradient(90deg, #fff6, #fffc, #fff6); background-size: 200% 100%; animation: sk 1.2s infinite; }
#|@keyframes sk { to { background-position: -200% 0; } }
#|.empty { text-align: center; padding: 44px 16px; color: var(--muted); font-weight: 700; }
#|.empty .big { font-size: 54px; display: block; margin-bottom: 8px; animation: bob 3s ease-in-out infinite; }
#|
#|/* нижня навігація */
#|.tabbar { position: fixed; left: 12px; right: 12px; bottom: calc(10px + var(--safe-bottom)); z-index: 40; display: grid; grid-template-columns: repeat(5, 1fr); padding: 6px; border-radius: 26px; background: var(--ink); box-shadow: 0 14px 30px -10px #000a; max-width: 560px; margin: 0 auto; }
#|.tabbar button { position: relative; display: flex; flex-direction: column; align-items: center; gap: 1px; padding: 6px 0; border-radius: 20px; color: #FFE88A; transition: .25s; }
#|.tabbar button span { position: relative; font-size: 20px; transition: transform .25s; }
#|.tabbar button em { font-style: normal; font-size: 10.5px; font-weight: 800; }
#|.tabbar button.on { background: var(--accent); color: var(--ink); }
#|.tabbar button.on span { transform: translateY(-2px) scale(1.15); }
#|.badge { position: absolute; top: -6px; right: -10px; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #D93A2B; color: #fff; font-size: 11px; font-weight: 800; display: grid; place-items: center; font-style: normal; }
#|.badge.bump { animation: heart .4s; }
#|
#|/* нижній шторка */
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
#|/* кошик та замовлення */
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
#|@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
#|
#|/* ───── апгрейдер ───── */
#|.upg-card { padding: 16px; margin-bottom: 12px; border-radius: 26px; background: radial-gradient(circle at 50% 0%, #3A2608, #140D04 70%); color: #FFE88A; box-shadow: var(--shadow); border: 1px solid #FF9F0A55; }
#|.upg-card.center { text-align: center; padding: 34px 20px; }
#|.upg-card h2 { color: var(--accent); }
#|.upg-card .big { font-size: 56px; }
#|.upg-top { display: flex; gap: 8px; justify-content: space-between; margin-bottom: 8px; }
#|.upg-chip { padding: 7px 12px; border-radius: 14px; background: #ffffff12; border: 1px solid #FF9F0A44; font-weight: 800; font-size: 13px; }
#|.wheel-wrap { position: relative; max-width: 300px; margin: 0 auto; }
#|.wheel { width: 100%; display: block; }
#|.w-bg, .w-win { fill: none; stroke-width: 22; }
#|.w-bg { stroke: #3A2A12; }
#|.w-win { stroke: url(#wg); stroke: #FFB000; stroke-linecap: butt; transition: stroke-dasharray .4s; filter: drop-shadow(0 0 6px #FF9F0A99); }
#|.w-in { fill: #1A1106; stroke: #6A4A10; stroke-width: 2; }
#|.w-ptr { fill: #FFD60A; filter: drop-shadow(0 2px 4px #000a); }
#|.wheel-c { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; pointer-events: none; }
#|.wheel-c b { font-family: var(--display); font-size: 34px; color: var(--accent); }
#|.wheel-c span { font-size: 12px; color: #FFE88A99; font-weight: 800; }
#|.upg-info { display: flex; justify-content: space-around; margin: 10px 0; font-weight: 800; }
#|.upg-info small { display: block; font-size: 11px; color: #FFE88A99; }
#|.upg-two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
#|.upg-box { padding: 12px 10px; border-radius: 20px; background: #ffffff10; border: 1.5px dashed #FF9F0A66; color: #FFE88A; text-align: center; min-height: 150px; }
#|.upg-box h4 { margin: 0 0 8px; font-size: 12px; letter-spacing: .02em; }
#|.upg-ph { height: 74px; display: flex; align-items: center; justify-content: center; gap: 4px; font-size: 40px; opacity: .9; flex-wrap: wrap; overflow: hidden; }
#|.upg-ph img { width: 46px; height: 46px; border-radius: 12px; object-fit: cover; }
#|.upg-box span { font-size: 12px; font-weight: 800; }
#|.upg-card .btn { margin-top: 12px; }
#|.fair { margin-top: 10px; font-size: 12px; color: #FFE88A99; }
#|.fair summary { cursor: pointer; font-weight: 800; color: #FFE88A; }
#|.pick { position: relative; cursor: pointer; }
#|.pick.sel { outline: 3px solid var(--ink); outline-offset: -3px; }
#|.pick.sel::after { content: '✓'; position: absolute; right: 8px; bottom: 8px; width: 26px; height: 26px; border-radius: 50%; background: var(--ink); color: var(--accent); display: grid; place-items: center; font-weight: 800; }
#|.pick.dis { opacity: .35; pointer-events: none; }
#|.chance-tag { position: absolute; left: 8px; bottom: 8px; padding: 3px 8px; border-radius: 8px; background: #1E9E57; color: #fff; font-size: 11px; font-weight: 800; }
#|.res { text-align: center; }
#|.res .big { font-size: 64px; animation: bob 2s ease-in-out infinite; }
#|.mono { font-family: ui-monospace, Menlo, monospace; font-size: 11px; word-break: break-all; color: var(--muted); }
#|.switch-row { display: flex; gap: 10px; align-items: center; font-weight: 700; margin: 8px 0; }
#|.switch-row input { width: 22px; height: 22px; accent-color: var(--ink); }
#|.hrow { padding: 10px 0; border-bottom: 1px solid var(--line); }
#|@@END
#|@@FILE shopbot/webapp/tma.css
#|/* ═══════════════════════════════════════════════════════════════════════════
#|   RKEFY Shop — Mini App design system «Neon Glass».
#|   Підключається лише з index.html (style.css залишено для admin.html, щоб адмінка не змінилась).
#|   Усі кольори беруться зі змінних --accent / --accent2 / --ink / --bg-from / --bg-to, які бекенд виставляє з налаштувань теми.
#|
#|   ШВИДКА НАСТРОЙКА (блок :root нижче):
#|   --glass-blur   сила розмиття скла           --glass-a   прозорість скла (0.03–0.14)
#|   --glow         сила неонових підсвіток 0–1.5 --dur       базова тривалість анімацій
#|   ═══════════════════════════════════════════════════════════════════════════ */
#|:root {
#|  --accent: #FFD60A; --accent2: #FF9F0A; --ink: #2B1B00; --bg-from: #FFF6BF; --bg-to: #FFD60A;
#|  --radius: 22px;
#|  --glass-blur: 18px; --glass-a: .06; --glow: 1; --dur: .28s;
#|  --ease: cubic-bezier(.22, 1, .36, 1); --spring: cubic-bezier(.34, 1.56, .64, 1);
#|  --sa-top: env(safe-area-inset-top, 0px); --sa-bottom: env(safe-area-inset-bottom, 0px);
#|  --display: 'Unbounded', 'Manrope', system-ui, sans-serif;
#|  --body: 'Manrope', system-ui, -apple-system, 'Segoe UI', sans-serif;
#|  --good: #3DDC84; --bad: #FF5A4F; --warn: #FFB84D;
#|  --r-common: #A7B0C0; --r-uncommon: #4ADE80; --r-rare: #38BDF8; --r-ultra_rare: #A78BFA; --r-legendary: #FBBF24;
#|  --r-godly: #F472B6; --r-ancient: #FB7185; --r-vintage: #D6A25B; --r-chroma: #22D3EE; --r-unique: #E879F9;
#|}
#|body.tma {
#|  /* шари сцени */
#|  --scene-0: color-mix(in srgb, var(--scene-base, var(--ink)) 30%, #06050c);
#|  --scene-1: color-mix(in srgb, var(--scene-base, var(--ink)) 62%, #0e0a1a);
#|  --text: color-mix(in srgb, var(--text-base, var(--bg-from)) 88%, #fff);
#|  --text-2: color-mix(in srgb, var(--text) 64%, transparent);
#|  --glass: rgba(255, 255, 255, var(--glass-a));
#|  --glass-2: rgba(255, 255, 255, calc(var(--glass-a) + .05));
#|  --glass-3: rgba(255, 255, 255, calc(var(--glass-a) + .1));
#|  --stroke: rgba(255, 255, 255, .11); --stroke-hi: rgba(255, 255, 255, .24);
#|  --neon: color-mix(in srgb, var(--accent) 70%, #fff);
#|  --muted: var(--text-2); --line: var(--stroke); --card: var(--glass-2);
#|  --safe-top: var(--sa-top); --safe-bottom: var(--sa-bottom);
#|  --shadow: 0 18px 40px -24px rgba(0, 0, 0, .8);
#|  margin: 0; min-height: 100vh; min-height: var(--tg-vh, 100vh);
#|  font-family: var(--body); font-size: 15px; line-height: 1.42; color: var(--text);
#|  background: var(--scene-0); overflow-x: clip; -webkit-font-smoothing: antialiased;
#|  -webkit-tap-highlight-color: transparent; text-size-adjust: 100%;
#|}
#|html { overflow-x: clip; background: #06050c; }
#|body.tma *, body.tma *::before, body.tma *::after { box-sizing: border-box; }
#|body.tma button { font-family: inherit; color: inherit; border: 0; background: none; cursor: pointer; touch-action: manipulation; }
#|body.tma input, body.tma select, body.tma textarea { font-family: inherit; font-size: 16px; color: var(--text); }
#|body.tma a { color: inherit; }
#|body.tma .hidden { display: none !important; }
#|body.tma .price, body.tma .stat b, body.tma .qty b, body.tma .summary, body.tma .badge, body.tma .chance-tag, body.tma .wheel-c b,
#|body.tma .upg-info, body.tma .upg-chip, body.tma .status, body.tma .cartbar, body.tma .num, body.tma .rating { font-variant-numeric: tabular-nums; }
#|
#|/* ── сцена ── */
#|.tma .bg { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none;
#|  background:
#|    radial-gradient(90% 55% at 50% -8%, color-mix(in srgb, var(--accent) 24%, transparent), transparent 65%),
#|    radial-gradient(70% 50% at 105% 105%, color-mix(in srgb, var(--accent2) 20%, transparent), transparent 60%),
#|    linear-gradient(180deg, var(--scene-1), var(--scene-0)); }
#|.tma .bg::after { content: ''; position: absolute; inset: 0; opacity: .5;
#|  background-image: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
#|  background-size: 38px 38px; -webkit-mask-image: radial-gradient(70% 50% at 50% 0%, #000, transparent); mask-image: radial-gradient(70% 50% at 50% 0%, #000, transparent); }
#|.tma .bg i { position: absolute; border-radius: 50%; filter: blur(46px); opacity: calc(.5 * var(--glow)); will-change: transform; }
#|.tma .bg i:nth-child(1) { width: 300px; height: 300px; left: -100px; top: 8%; background: color-mix(in srgb, var(--accent) 55%, transparent); }
#|.tma .bg i:nth-child(2) { width: 240px; height: 240px; right: -80px; top: 36%; background: color-mix(in srgb, var(--accent2) 50%, transparent); }
#|.tma .bg i:nth-child(3) { width: 320px; height: 320px; left: 10%; bottom: -150px; background: color-mix(in srgb, #7B61FF 40%, transparent); }
#|.tma .bg i:nth-child(4) { width: 150px; height: 150px; right: 14%; top: 2%; background: color-mix(in srgb, #2EC4B6 34%, transparent); }
#|body.tma.anim .bg i { animation: orb 16s ease-in-out infinite alternate; }
#|body.tma.anim .bg i:nth-child(2) { animation-delay: -5s; } body.tma.anim .bg i:nth-child(3) { animation-delay: -9s; } body.tma.anim .bg i:nth-child(4) { animation-delay: -3s; }
#|@keyframes orb { to { transform: translate3d(46px, -54px, 0) scale(1.18); } }
#|
#|/* ── splash ── */
#|.tma #splash { position: fixed; inset: 0; z-index: 300; display: grid; place-items: center; background: var(--scene-0); transition: opacity .5s var(--ease), visibility .5s; }
#|.tma #splash.gone { opacity: 0; visibility: hidden; }
#|.tma .splash-star { font-size: 68px; filter: drop-shadow(0 0 calc(24px * var(--glow)) var(--accent)); animation: splash 1.6s var(--ease) infinite; }
#|@keyframes splash { 0% { transform: scale(.8) rotate(0); } 50% { transform: scale(1.2) rotate(180deg); } 100% { transform: scale(.8) rotate(360deg); } }
#|
#|/* ── шапка ── */
#|.tma .top { position: sticky; top: 0; z-index: 30; display: flex; align-items: center; justify-content: space-between;
#|  padding: calc(10px + var(--sa-top)) 16px 10px; background: color-mix(in srgb, var(--scene-0) 72%, transparent);
#|  -webkit-backdrop-filter: blur(var(--glass-blur)) saturate(1.4); backdrop-filter: blur(var(--glass-blur)) saturate(1.4); border-bottom: 1px solid var(--stroke); }
#|.tma .brand { display: flex; align-items: center; gap: 10px; min-width: 0; font-family: var(--display); font-size: 15px; font-weight: 700; }
#|.tma .brand b { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#|.tma .logo { flex: none; display: grid; place-items: center; width: 36px; height: 36px; border-radius: 12px; overflow: hidden; font-size: 18px; color: var(--ink);
#|  background: linear-gradient(135deg, var(--accent), var(--accent2)); box-shadow: 0 0 calc(18px * var(--glow)) color-mix(in srgb, var(--accent) 55%, transparent); }
#|.tma .logo img { width: 100%; height: 100%; object-fit: cover; }
#|.tma .top-actions { display: flex; gap: 8px; }
#|.tma .chip { min-width: 44px; height: 40px; padding: 0 14px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; transition: transform var(--dur) var(--ease), background var(--dur); }
#|.tma .chip:active { transform: scale(.92); }
#|.tma .chip-dark { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); border-color: transparent; }
#|.tma .announce { margin: 10px 16px 0; padding: 10px 14px; border-radius: 14px; font-weight: 700; font-size: 13px; text-align: center; color: var(--ink);
#|  background: linear-gradient(110deg, var(--accent), var(--accent2), var(--accent)); background-size: 200% 100%; animation: marquee 6s linear infinite; }
#|@keyframes marquee { to { background-position: -200% 0; } }
#|
#|.tma .view { padding: 14px 16px calc(120px + var(--sa-bottom)); max-width: 720px; margin: 0 auto; min-width: 0; }
#|.tma .page { animation: pagein .42s var(--ease) both; }
#|.tma .page.still { animation: none; }
#|@keyframes pagein { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
#|
#|/* ── типографіка ── */
#|.tma h1, .tma h2, .tma h3 { font-family: var(--display); margin: 0; letter-spacing: -.02em; }
#|.tma .section-title { display: flex; align-items: center; justify-content: space-between; margin: 26px 2px 12px; font-family: var(--display); font-size: 15px; font-weight: 700; letter-spacing: -.01em; }
#|.tma .section-title::after { content: ''; flex: 1; height: 1px; margin-left: 14px; background: linear-gradient(90deg, var(--stroke-hi), transparent); }
#|.tma .muted { color: var(--text-2); font-size: 13px; }
#|.tma .desc { margin: 10px 0; white-space: pre-wrap; color: var(--text-2); }
#|
#|/* ── hero ── */
#|.tma .hero { position: relative; overflow: hidden; padding: 24px 20px 22px; border-radius: calc(var(--radius) + 8px); isolation: isolate;
#|  background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 22%, var(--scene-1)), var(--scene-1) 55%, color-mix(in srgb, var(--accent2) 18%, var(--scene-0)));
#|  border: 1px solid var(--stroke-hi); box-shadow: var(--shadow), inset 0 1px 0 rgba(255,255,255,.18); }
#|.tma .hero::before { content: ''; position: absolute; z-index: -1; right: -60px; top: -60px; width: 240px; height: 240px; border-radius: 50%; background: radial-gradient(circle, color-mix(in srgb, var(--accent) 60%, transparent), transparent 70%); opacity: calc(.7 * var(--glow)); }
#|.tma .hero::after { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(110deg, transparent 38%, rgba(255,255,255,.12) 50%, transparent 62%); transform: translateX(-100%); animation: sheen 6s var(--ease) infinite; }
#|@keyframes sheen { 45%, 100% { transform: translateX(100%); } }
#|.tma .hero h1 { font-size: 24px; line-height: 1.14; font-weight: 800; max-width: 82%; }
#|.tma .hero p { margin: 10px 0 18px; color: var(--text-2); max-width: 78%; }
#|.tma .hero .emoji { position: absolute; right: 16px; top: 14px; font-size: 62px; filter: drop-shadow(0 8px 18px rgba(0,0,0,.45)); animation: bob 4s ease-in-out infinite; }
#|@keyframes bob { 50% { transform: translateY(-9px) rotate(7deg); } }
#|
#|/* ── кнопки ── */
#|.tma .btn { position: relative; overflow: hidden; display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 48px; padding: 0 22px; border-radius: 16px;
#|  font-weight: 800; font-size: 15px; color: var(--ink); background: linear-gradient(135deg, var(--accent), var(--accent2));
#|  box-shadow: 0 10px 24px -12px color-mix(in srgb, var(--accent) calc(80% * var(--glow)), transparent), inset 0 1px 0 rgba(255,255,255,.55), inset 0 -3px 0 rgba(0,0,0,.14);
#|  transition: transform var(--dur) var(--spring), filter var(--dur), box-shadow var(--dur); user-select: none; }
#|.tma .btn::after { content: ''; position: absolute; inset: 0; background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,.4) 50%, transparent 65%); transform: translateX(-120%); }
#|.tma .btn:active { transform: scale(.95); filter: brightness(.95); }
#|.tma .btn-dark { background: var(--glass-3); color: var(--neon); border: 1px solid var(--stroke-hi); box-shadow: none; }
#|.tma .btn-ghost { background: var(--glass-2); color: var(--text); border: 1px solid var(--stroke); box-shadow: none; }
#|.tma .btn-block { width: 100%; }
#|.tma .btn-sm { min-height: 44px; padding: 0 14px; font-size: 13px; border-radius: 13px; }
#|.tma .btn[disabled] { opacity: .45; pointer-events: none; filter: saturate(.5); }
#|.tma .btn-buy { animation: neon 3s ease-in-out infinite; }
#|@keyframes neon { 50% { box-shadow: 0 0 calc(26px * var(--glow)) color-mix(in srgb, var(--accent2) 70%, transparent), inset 0 1px 0 rgba(255,255,255,.55), inset 0 -3px 0 rgba(0,0,0,.14); } }
#|.tma .btn.added { animation: addedpop .6s var(--spring); }
#|.tma .btn.added::after { animation: btnsheen .7s var(--ease); }
#|@keyframes addedpop { 40% { transform: scale(1.07); } }
#|@keyframes btnsheen { to { transform: translateX(120%); } }
#|@media (hover: hover) and (pointer: fine) { .tma .btn:hover { filter: brightness(1.08); } .tma .btn:hover::after { animation: btnsheen .8s var(--ease); } }
#|
#|/* ── головна: ігри, статистика, банери ── */
#|.tma .games { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 14px; }
#|.tma .game { position: relative; overflow: hidden; text-align: left; padding: 16px 14px; min-height: 130px; border-radius: var(--radius); background: var(--glass-2); border: 1px solid var(--stroke);
#|  box-shadow: var(--shadow); transition: transform var(--dur) var(--spring), border-color var(--dur); }
#|.tma .game::before { content: ''; position: absolute; right: -34px; bottom: -34px; width: 120px; height: 120px; border-radius: 50%; background: radial-gradient(circle, color-mix(in srgb, var(--accent) 55%, transparent), transparent 70%); opacity: calc(.8 * var(--glow)); transition: transform .5s var(--ease); }
#|.tma .game:nth-child(2)::before { background: radial-gradient(circle, color-mix(in srgb, #7B61FF 60%, transparent), transparent 70%); }
#|.tma .game:active { transform: scale(.96); }
#|.tma .game .ico { font-size: 42px; display: block; filter: drop-shadow(0 6px 10px rgba(0,0,0,.4)); transition: transform .4s var(--spring); }
#|.tma .game b { display: block; margin-top: 8px; font-family: var(--display); font-size: 16px; }
#|.tma .game span.sub { font-size: 12px; color: var(--text-2); }
#|@media (hover: hover) and (pointer: fine) { .tma .game:hover { border-color: var(--stroke-hi); } .tma .game:hover .ico { transform: rotate(-8deg) scale(1.12); } .tma .game:hover::before { transform: scale(1.25); } }
#|.tma .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
#|.tma .stat { padding: 14px 8px; text-align: center; border-radius: 18px; background: var(--glass); border: 1px solid var(--stroke); }
#|.tma .stat b { display: block; font-family: var(--display); font-size: 18px; color: var(--neon); }
#|.tma .stat span { font-size: 11px; color: var(--text-2); }
#|.tma .banners { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; margin: 0 -16px; padding: 2px 16px 10px; scrollbar-width: none; overscroll-behavior-x: contain; }
#|.tma .banners::-webkit-scrollbar { display: none; }
#|.tma .banner { flex: 0 0 82%; scroll-snap-align: start; display: flex; gap: 14px; align-items: center; padding: 14px; border-radius: var(--radius); text-align: left;
#|  background: linear-gradient(120deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke); transition: transform var(--dur) var(--spring); }
#|.tma .banner:active { transform: scale(.97); }
#|.tma .banner .e { font-size: 34px; filter: drop-shadow(0 4px 8px rgba(0,0,0,.4)); }
#|.tma .banner b { font-family: var(--display); font-size: 14px; display: block; }
#|.tma .banner span { font-size: 12px; color: var(--text-2); }
#|
#|/* ── пошук, фільтри ── */
#|.tma .searchbar { position: relative; display: flex; gap: 8px; margin-bottom: 10px; }
#|.tma .searchbar::before { content: '🔍'; position: absolute; left: 14px; top: 50%; transform: translateY(-50%); font-size: 15px; opacity: .7; pointer-events: none; }
#|.tma .searchbar .input { padding-left: 42px; padding-right: 44px; }
#|.tma .searchbar .clear { position: absolute; right: 4px; top: 50%; width: 44px; height: 44px; margin-top: -22px; border-radius: 50%; font-size: 14px; color: var(--text-2);
#|  opacity: 0; transform: scale(.6); pointer-events: none; transition: opacity var(--dur), transform var(--dur) var(--spring); }
#|.tma .searchbar.has .clear { opacity: 1; transform: none; pointer-events: auto; }
#|.tma .input, .tma .textarea, .tma .select { width: 100%; min-height: 48px; padding: 0 14px; border-radius: 15px; border: 1px solid var(--stroke); background: var(--glass-2); color: var(--text); outline: none;
#|  transition: border-color var(--dur), box-shadow var(--dur), background var(--dur); }
#|.tma .textarea { padding: 12px 14px; min-height: 84px; resize: vertical; }
#|.tma .select { appearance: none; -webkit-appearance: none; padding-right: 30px; background-image: linear-gradient(45deg, transparent 50%, var(--text-2) 50%), linear-gradient(135deg, var(--text-2) 50%, transparent 50%); background-position: calc(100% - 16px) 52%, calc(100% - 11px) 52%; background-size: 5px 5px; background-repeat: no-repeat; }
#|.tma .select option { color: #111; }
#|.tma .input::placeholder, .tma .textarea::placeholder { color: var(--text-2); }
#|.tma .input:focus, .tma .textarea:focus, .tma .select:focus { border-color: var(--accent); background: var(--glass-3); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent) 22%, transparent), 0 0 calc(22px * var(--glow)) color-mix(in srgb, var(--accent) 28%, transparent); }
#|.tma .pills { display: flex; gap: 8px; overflow-x: auto; padding: 2px 0 10px; scrollbar-width: none; overscroll-behavior-x: contain; }
#|.tma .pills::-webkit-scrollbar { display: none; }
#|.tma .pill { flex: none; min-height: 40px; padding: 0 15px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 700; font-size: 13px; color: var(--text);
#|  transition: background var(--dur), color var(--dur), border-color var(--dur), transform var(--dur) var(--spring), box-shadow var(--dur); }
#|.tma .pill:active { transform: scale(.94); }
#|.tma .pill.on { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); border-color: transparent; box-shadow: 0 6px 18px -8px color-mix(in srgb, var(--accent) 80%, transparent); }
#|.tma .toolbar { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 12px; }
#|.tma .toolbar .select { flex: 1; min-width: 140px; min-height: 44px; font-size: 14px; }
#|.tma .check { display: inline-flex; align-items: center; gap: 8px; min-height: 44px; font-size: 13px; font-weight: 700; white-space: nowrap; }
#|.tma .check input { appearance: none; -webkit-appearance: none; width: 22px; height: 22px; border-radius: 7px; border: 1.5px solid var(--stroke-hi); background: var(--glass); display: grid; place-items: center; transition: .2s; margin: 0; }
#|.tma .check input::after { content: '✓'; font-size: 13px; font-weight: 800; color: var(--ink); transform: scale(0); transition: transform .2s var(--spring); }
#|.tma .check input:checked { background: linear-gradient(135deg, var(--accent), var(--accent2)); border-color: transparent; }
#|.tma .check input:checked::after { transform: scale(1); }
#|.tma .intro { padding: 13px 14px; margin-bottom: 12px; border-radius: 16px; background: var(--glass); border: 1px dashed var(--stroke-hi); font-size: 13px; color: var(--text-2); }
#|
#|/* ── картки товарів ── */
#|.tma .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
#|.tma .card { --rar: var(--r-common); position: relative; display: flex; flex-direction: column; min-width: 0; overflow: hidden; border-radius: var(--radius);
#|  background: linear-gradient(180deg, var(--glass-3), var(--glass)); border: 1px solid color-mix(in srgb, var(--rar) 32%, var(--stroke));
#|  box-shadow: 0 18px 36px -26px color-mix(in srgb, var(--rar) calc(90% * var(--glow)), #000), inset 0 1px 0 rgba(255,255,255,.12);
#|  animation: cardin .5s var(--ease) both; animation-delay: calc(var(--i, 0) * 35ms); transition: transform var(--dur) var(--spring), border-color var(--dur); }
#|.tma .grid.soft .card { animation: none; }
#|.tma .card[data-rar=uncommon] { --rar: var(--r-uncommon); } .tma .card[data-rar=rare] { --rar: var(--r-rare); } .tma .card[data-rar=ultra_rare] { --rar: var(--r-ultra_rare); }
#|.tma .card[data-rar=legendary] { --rar: var(--r-legendary); } .tma .card[data-rar=godly] { --rar: var(--r-godly); } .tma .card[data-rar=ancient] { --rar: var(--r-ancient); }
#|.tma .card[data-rar=vintage] { --rar: var(--r-vintage); } .tma .card[data-rar=chroma] { --rar: var(--r-chroma); } .tma .card[data-rar=unique] { --rar: var(--r-unique); }
#|.tma .card[data-rar=legendary], .tma .card[data-rar=godly], .tma .card[data-rar=ancient], .tma .card[data-rar=unique] { border-color: color-mix(in srgb, var(--rar) 55%, transparent); }
#|.tma .card[data-rar=chroma] .ph::after { content: ''; position: absolute; inset: 0; background: linear-gradient(115deg, #22D3EE55, #E879F955, #FBBF2455, #4ADE8055); background-size: 300% 100%; mix-blend-mode: soft-light; animation: chroma 5s linear infinite; }
#|@keyframes chroma { to { background-position: -300% 0; } }
#|@keyframes cardin { from { opacity: 0; transform: translateY(18px) scale(.96); } to { opacity: 1; transform: none; } }
#|.tma .card:active { transform: scale(.975); }
#|.tma .card.out { opacity: .62; }
#|.tma .card.out .ph { filter: grayscale(.85); }
#|.tma .ph { position: relative; aspect-ratio: 1 / 1; display: grid; place-items: center; overflow: hidden;
#|  background: radial-gradient(75% 75% at 50% 35%, color-mix(in srgb, var(--rar, var(--accent)) 38%, transparent), transparent 75%), var(--glass); }
#|.tma .ph::before { content: ''; position: absolute; inset: 0; z-index: 1; pointer-events: none; background: linear-gradient(115deg, transparent 40%, rgba(255,255,255,.2) 50%, transparent 60%); transform: translateX(-130%); }
#|.tma .ph img { position: relative; width: 100%; height: 100%; object-fit: cover; transition: transform .6s var(--ease); }
#|.tma .ph .noimg { font-size: 54px; filter: drop-shadow(0 8px 14px rgba(0,0,0,.45)); animation: bob 4.5s ease-in-out infinite; }
#|@media (hover: hover) and (pointer: fine) { .tma .card:hover { transform: translateY(-4px); } .tma .card:hover .ph::before { animation: btnsheen .9s var(--ease); } .tma .card:hover .ph img { transform: scale(1.07); } }
#|.tma .badges { position: absolute; z-index: 2; left: 8px; top: 8px; display: flex; flex-wrap: wrap; gap: 4px; max-width: calc(100% - 56px); }
#|.tma .tag { padding: 4px 8px; border-radius: 8px; font-size: 11px; font-weight: 800; line-height: 1.1; background: rgba(8, 6, 14, .72); color: var(--neon); border: 1px solid var(--stroke); -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); }
#|.tma .tag.hot { background: linear-gradient(135deg, #FF5A4F, #FF8A3D); color: #fff; border-color: transparent; }
#|.tma .tag.fly { background: #2EC4B6; color: #04302b; border-color: transparent; }
#|.tma .tag.ride { background: #7B61FF; color: #fff; border-color: transparent; }
#|.tma .tag.sale { background: #fff; color: #D93A2B; border-color: transparent; }
#|.tma .tag.rar { color: var(--rar, var(--neon)); border-color: color-mix(in srgb, var(--rar, var(--neon)) 50%, transparent); }
#|.tma .fav { position: absolute; z-index: 3; right: 6px; top: 6px; width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center; font-size: 18px; transition: transform var(--dur) var(--spring); }
#|.tma .fav::before { content: ''; position: absolute; inset: 6px; border-radius: 50%; background: rgba(8, 6, 14, .6); -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); z-index: -1; }
#|.tma .fav:active { transform: scale(.85); }
#|.tma .fav.on { animation: heart .5s var(--spring); }
#|@keyframes heart { 40% { transform: scale(1.4); } }
#|.tma .info { padding: 11px 12px 12px; display: flex; flex-direction: column; gap: 5px; flex: 1; min-width: 0; }
#|.tma .info h3 { font-family: var(--body); font-weight: 800; font-size: 14px; letter-spacing: 0; line-height: 1.25; min-height: 2.5em; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; word-break: break-word; }
#|.tma .price { display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 8px; font-family: var(--display); font-weight: 700; font-size: 15px; color: var(--neon); }
#|.tma .price s { font-family: var(--body); font-size: 12px; color: var(--text-2); font-weight: 600; }
#|.tma .stock { font-size: 12px; font-weight: 700; color: var(--good); }
#|.tma .stock.no { color: var(--bad); }
#|.tma .rating { font-size: 12px; font-weight: 700; color: var(--warn); }
#|.tma .info .btn { margin-top: auto; }
#|
#|/* ── skeleton ── */
#|.tma .skel-card { border-radius: var(--radius); background: var(--glass); border: 1px solid var(--stroke); overflow: hidden; }
#|.tma .skel-card .sk-ph { aspect-ratio: 1; }
#|.tma .skel-card .sk-b { padding: 12px; display: grid; gap: 8px; }
#|.tma .sk-ph, .tma .sk-line, .tma .skel, .tma .sk-row { background: linear-gradient(100deg, rgba(255,255,255,.04) 30%, rgba(255,255,255,.13) 50%, rgba(255,255,255,.04) 70%); background-size: 250% 100%; animation: shimmer 1.3s linear infinite; }
#|.tma .sk-line { height: 12px; border-radius: 6px; } .tma .sk-line.s { width: 55%; } .tma .sk-line.b { height: 38px; border-radius: 12px; margin-top: 4px; }
#|.tma .sk-row { height: 78px; border-radius: 18px; margin-bottom: 10px; border: 1px solid var(--stroke); }
#|.tma .skel { border-radius: var(--radius); min-height: 220px; }
#|@keyframes shimmer { to { background-position: -250% 0; } }
#|.tma .empty { text-align: center; padding: 48px 20px; color: var(--text-2); font-weight: 700; }
#|.tma .empty .big { font-size: 58px; display: block; margin-bottom: 10px; filter: drop-shadow(0 8px 16px rgba(0,0,0,.4)); animation: bob 3.4s ease-in-out infinite; }
#|
#|/* ── нижня навігація та панель кошика ── */
#|.tma .tabbar { position: fixed; left: 12px; right: 12px; bottom: calc(10px + var(--sa-bottom)); z-index: 40; display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; padding: 6px; max-width: 560px; margin: 0 auto;
#|  border-radius: 28px; background: color-mix(in srgb, var(--scene-0) 78%, transparent); border: 1px solid var(--stroke-hi);
#|  -webkit-backdrop-filter: blur(calc(var(--glass-blur) + 6px)) saturate(1.5); backdrop-filter: blur(calc(var(--glass-blur) + 6px)) saturate(1.5);
#|  box-shadow: 0 20px 40px -14px rgba(0,0,0,.85), inset 0 1px 0 rgba(255,255,255,.12); }
#|.tma .tab-ind { position: absolute; z-index: 0; top: 6px; bottom: 6px; left: 0; width: var(--iw, 0px); transform: translateX(var(--ix, 0px)); border-radius: 22px; opacity: var(--io, 0);
#|  background: linear-gradient(135deg, var(--accent), var(--accent2)); box-shadow: 0 8px 22px -8px color-mix(in srgb, var(--accent) calc(90% * var(--glow)), transparent); transition: transform .42s var(--spring), width .42s var(--ease), opacity .2s; }
#|.tma .tabbar button { position: relative; z-index: 1; min-height: 52px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px; padding: 5px 0; border-radius: 22px; color: var(--text-2); transition: color var(--dur); }
#|.tma .tabbar button span { position: relative; font-size: 21px; line-height: 1.1; transition: transform .35s var(--spring); }
#|.tma .tabbar button em { font-style: normal; font-size: 10.5px; font-weight: 800; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; padding: 0 2px; }
#|.tma .tabbar button.on { color: var(--ink); }
#|.tma .tabbar button.on span { transform: translateY(-2px) scale(1.15); }
#|.tma .tabbar button:active span { transform: scale(.86); }
#|.tma .badge { position: absolute; top: -6px; right: -11px; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #FF3B30; color: #fff; font-size: 11px; font-weight: 800; display: grid; place-items: center; font-style: normal; box-shadow: 0 0 0 2px var(--scene-0); }
#|.tma .badge.bump { animation: heart .5s var(--spring); }
#|.tma .cartbar { position: fixed; z-index: 39; left: 20px; right: 20px; bottom: calc(86px + var(--sa-bottom)); max-width: 540px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 52px; padding: 0 16px 0 18px; border-radius: 20px;
#|  background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 88%, #fff), var(--accent2)); color: var(--ink); font-weight: 800;
#|  box-shadow: 0 16px 34px -12px color-mix(in srgb, var(--accent) 70%, #000); transform: translateY(24px) scale(.96); opacity: 0; pointer-events: none; transition: transform .45s var(--spring), opacity .25s; }
#|.tma .cartbar.show { transform: none; opacity: 1; pointer-events: auto; }
#|.tma .cartbar b { font-family: var(--display); font-size: 15px; }
#|.tma .cartbar:active { transform: scale(.97); }
#|.tma .fly { position: fixed; z-index: 150; left: 0; top: 0; width: 18px; height: 18px; margin: -9px 0 0 -9px; border-radius: 50%; pointer-events: none; background: radial-gradient(circle, #fff, var(--accent) 55%, var(--accent2)); box-shadow: 0 0 calc(16px * var(--glow)) var(--accent); }
#|
#|/* ── шторка (bottom sheet) ── */
#|.tma .sheet { position: fixed; inset: 0; z-index: 90; display: flex; align-items: flex-end; justify-content: center; }
#|.tma .sheet-bg { position: absolute; inset: 0; background: rgba(4, 3, 10, .66); -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); opacity: 0; transition: opacity .32s var(--ease); }
#|.tma .sheet.open .sheet-bg { opacity: 1; }
#|.tma .sheet-body { position: relative; width: 100%; max-width: 720px; max-height: 92vh; max-height: calc(var(--tg-vh, 100vh) * .92); overflow-y: auto; overscroll-behavior: contain; padding: 18px 16px calc(24px + var(--sa-bottom));
#|  border-radius: 30px 30px 0 0; background: linear-gradient(180deg, color-mix(in srgb, var(--scene-1) 94%, #fff), var(--scene-0)); border: 1px solid var(--stroke-hi); border-bottom: 0;
#|  box-shadow: 0 -30px 60px -20px rgba(0,0,0,.8); transform: translateY(104%); transition: transform .46s var(--ease); will-change: transform; }
#|.tma .sheet.open .sheet-body { transform: none; }
#|.tma .sheet.drag .sheet-body { transition: none; }
#|.tma .sheet-body .grab { position: sticky; top: -6px; width: 46px; height: 5px; border-radius: 3px; background: var(--stroke-hi); margin: -6px auto 14px; touch-action: none; }
#|.tma .sheet .ph { --rar: var(--accent); border-radius: 22px; max-height: 320px; margin-bottom: 14px; border: 1px solid var(--stroke); }
#|.tma .sheet h2 { font-size: 20px; margin-bottom: 6px; }
#|.tma .qty { display: inline-flex; align-items: center; gap: 4px; border-radius: 15px; background: var(--glass-2); border: 1px solid var(--stroke); padding: 3px; }
#|.tma .qty button { width: 44px; height: 40px; border-radius: 12px; background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); font-weight: 800; font-size: 18px; transition: transform var(--dur) var(--spring); }
#|.tma .qty button:active { transform: scale(.88); }
#|.tma .qty b { min-width: 28px; text-align: center; }
#|
#|/* ── кошик, замовлення, профіль ── */
#|.tma .row { display: flex; align-items: center; gap: 12px; padding: 10px; margin-bottom: 10px; border-radius: 20px; background: var(--glass-2); border: 1px solid var(--stroke); animation: cardin .4s var(--ease) both; }
#|.tma .row .th { width: 62px; height: 62px; flex: none; border-radius: 15px; overflow: hidden; display: grid; place-items: center; background: radial-gradient(circle at 50% 30%, color-mix(in srgb, var(--accent) 35%, transparent), var(--glass)); font-size: 28px; }
#|.tma .row .th img { width: 100%; height: 100%; object-fit: cover; }
#|.tma .row .mid { flex: 1; min-width: 0; }
#|.tma .row .mid b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#|.tma .summary { padding: 16px; border-radius: 22px; margin-top: 14px; color: var(--text-2); background: linear-gradient(160deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke-hi); }
#|.tma .summary .line { display: flex; justify-content: space-between; gap: 12px; padding: 4px 0; }
#|.tma .summary .line.big { font-family: var(--display); font-size: 19px; color: var(--neon); padding-top: 10px; border-top: 1px dashed var(--stroke-hi); margin-top: 6px; }
#|.tma .promo-row { display: flex; gap: 8px; margin-top: 12px; }
#|.tma .promo-row .btn { min-height: 48px; }
#|.tma .field { margin-bottom: 12px; }
#|.tma .field label { display: block; margin-bottom: 6px; font-weight: 800; font-size: 13px; color: var(--text-2); }
#|.tma .pay-opt { display: flex; align-items: center; gap: 12px; min-height: 52px; padding: 12px 14px; margin-bottom: 8px; border-radius: 16px; border: 1.5px solid var(--stroke); background: var(--glass); font-weight: 700; width: 100%; text-align: left; transition: border-color var(--dur), background var(--dur), transform var(--dur) var(--spring); }
#|.tma .pay-opt:active { transform: scale(.98); }
#|.tma .pay-opt.on { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 14%, transparent); box-shadow: 0 0 calc(20px * var(--glow)) color-mix(in srgb, var(--accent) 22%, transparent); }
#|.tma .pay-opt small { display: block; color: var(--text-2); font-weight: 600; }
#|.tma .panel { padding: 15px; margin-bottom: 12px; border-radius: 22px; background: linear-gradient(180deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke); box-shadow: inset 0 1px 0 rgba(255,255,255,.08); }
#|.tma .panel h3 { font-size: 14px; margin-bottom: 10px; }
#|.tma .profile-head { display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }
#|.tma .avatar { width: 60px; height: 60px; flex: none; border-radius: 21px; color: var(--ink); display: grid; place-items: center; font-family: var(--display); font-size: 24px; background: linear-gradient(135deg, var(--accent), var(--accent2)); box-shadow: 0 0 calc(24px * var(--glow)) color-mix(in srgb, var(--accent) 45%, transparent); }
#|.tma .status { display: inline-block; padding: 4px 11px; border-radius: 999px; font-size: 12px; font-weight: 800; background: var(--glass-2); border: 1px solid var(--stroke); }
#|.tma .status.new, .tma .status.checking { background: color-mix(in srgb, var(--warn) 18%, transparent); color: var(--warn); border-color: color-mix(in srgb, var(--warn) 40%, transparent); }
#|.tma .status.paid { background: color-mix(in srgb, #38BDF8 18%, transparent); color: #7DD3FC; border-color: #38BDF855; }
#|.tma .status.done { background: color-mix(in srgb, var(--good) 20%, transparent); color: var(--good); border-color: color-mix(in srgb, var(--good) 45%, transparent); }
#|.tma .status.rejected, .tma .status.cancelled { background: color-mix(in srgb, var(--bad) 18%, transparent); color: var(--bad); border-color: color-mix(in srgb, var(--bad) 40%, transparent); }
#|.tma .seg { display: flex; padding: 4px; border-radius: 17px; background: var(--glass); border: 1px solid var(--stroke); gap: 2px; overflow-x: auto; scrollbar-width: none; }
#|.tma .seg button { flex: 1; min-height: 44px; padding: 0 10px; border-radius: 13px; font-weight: 800; white-space: nowrap; color: var(--text-2); transition: background var(--dur), color var(--dur); }
#|.tma .seg button.on { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); }
#|.tma .faq details { padding: 4px 0; border-bottom: 1px solid var(--stroke); }
#|.tma .faq summary { min-height: 44px; display: flex; align-items: center; font-weight: 800; cursor: pointer; list-style: none; }
#|.tma .faq summary::-webkit-details-marker { display: none; }
#|.tma .faq summary::after { content: '＋'; margin-left: auto; color: var(--neon); transition: transform var(--dur) var(--spring); }
#|.tma .faq details[open] summary::after { transform: rotate(45deg); }
#|.tma .faq p { margin: 0 0 10px; color: var(--text-2); animation: pagein .3s var(--ease); }
#|.tma .review { padding: 11px 0; border-bottom: 1px solid var(--stroke); }
#|.tma .review:last-child { border-bottom: 0; }
#|.tma .stars { color: var(--warn); letter-spacing: 2px; }
#|.tma .stars-input { display: flex; gap: 2px; margin-bottom: 8px; }
#|.tma .stars-input button { width: 48px; height: 48px; font-size: 30px; filter: grayscale(1); opacity: .4; transition: transform var(--dur) var(--spring), opacity var(--dur), filter var(--dur); }
#|.tma .stars-input button.on { filter: none; opacity: 1; }
#|.tma .stars-input button:active { transform: scale(1.25); }
#|
#|/* ── toast ── */
#|.tma .toast { position: fixed; left: 50%; bottom: calc(96px + var(--sa-bottom)); z-index: 160; display: flex; align-items: center; gap: 10px; max-width: min(92vw, 440px); padding: 12px 18px; border-radius: 18px; text-align: left; font-weight: 700; font-size: 14px; pointer-events: none;
#|  color: var(--text); background: color-mix(in srgb, var(--scene-1) 88%, #fff); border: 1px solid var(--stroke-hi); -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); box-shadow: 0 20px 40px -14px rgba(0,0,0,.85);
#|  opacity: 0; transform: translate(-50%, 24px) scale(.94); transition: opacity .28s, transform .44s var(--spring); }
#|.tma .toast::before { content: 'ℹ️'; flex: none; font-size: 17px; }
#|.tma .toast.t-success::before { content: '✅'; } .tma .toast.t-error::before { content: '⛔'; } .tma .toast.t-warn::before { content: '⚠️'; }
#|.tma .toast.t-success { border-color: color-mix(in srgb, var(--good) 55%, transparent); } .tma .toast.t-error { border-color: color-mix(in srgb, var(--bad) 60%, transparent); } .tma .toast.t-warn { border-color: color-mix(in srgb, var(--warn) 55%, transparent); }
#|.tma .toast.show { opacity: 1; transform: translate(-50%, 0) scale(1); }
#|
#|/* ── апгрейдер ── */
#|.tma .upg-card { position: relative; overflow: hidden; padding: 16px; margin-bottom: 12px; border-radius: 28px; color: var(--text); isolation: isolate;
#|  background: radial-gradient(120% 70% at 50% -10%, color-mix(in srgb, var(--accent2) 26%, transparent), transparent 65%), linear-gradient(180deg, #170f06, #0b0712);
#|  border: 1px solid color-mix(in srgb, var(--accent2) 40%, transparent); box-shadow: 0 24px 50px -26px rgba(0,0,0,.9), 0 0 calc(30px * var(--glow)) color-mix(in srgb, var(--accent2) 14%, transparent); }
#|.tma .upg-card.center { text-align: center; padding: 38px 20px; }
#|.tma .upg-card h2 { color: var(--neon); }
#|.tma .upg-card .big { font-size: 58px; }
#|.tma .upg-top { display: flex; gap: 8px; justify-content: space-between; margin-bottom: 8px; }
#|.tma .upg-chip { padding: 8px 12px; border-radius: 14px; background: rgba(255,255,255,.07); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; }
#|.tma .wheel-wrap { position: relative; max-width: 300px; margin: 4px auto; }
#|.tma .wheel-wrap::before { content: ''; position: absolute; inset: 8%; border-radius: 50%; z-index: -1; background: radial-gradient(circle, color-mix(in srgb, var(--accent2) 34%, transparent), transparent 68%); opacity: calc(.7 * var(--glow)); }
#|.tma .upg-card.busy .wheel-wrap::before { animation: ringpulse .9s ease-in-out infinite; }
#|@keyframes ringpulse { 50% { transform: scale(1.12); opacity: 1; } }
#|.tma .wheel { width: 100%; display: block; overflow: visible; }
#|.tma .w-bg, .tma .w-win { fill: none; stroke-width: 22; }
#|.tma .w-bg { stroke: rgba(255,255,255,.08); }
#|.tma .w-win { stroke: url(#wg); stroke-linecap: butt; transition: stroke-dasharray .55s var(--ease); filter: drop-shadow(0 0 calc(7px * var(--glow)) color-mix(in srgb, var(--accent2) 80%, transparent)); }
#|.tma .w-tick { fill: none; stroke: rgba(255,255,255,.16); stroke-width: 2; stroke-dasharray: 2 13.6; }
#|.tma .w-in { fill: #120b06; stroke: rgba(255,255,255,.14); stroke-width: 2; }
#|.tma .w-ptr { fill: var(--accent); filter: drop-shadow(0 2px 5px rgba(0,0,0,.8)); }
#|.tma .wheel-c { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; pointer-events: none; }
#|.tma .wheel-c b { font-family: var(--display); font-size: 34px; color: var(--neon); text-shadow: 0 0 calc(18px * var(--glow)) color-mix(in srgb, var(--accent) 60%, transparent); }
#|.tma .wheel-c span { font-size: 12px; color: var(--text-2); font-weight: 800; }
#|.tma .upg-info { display: flex; justify-content: space-around; margin: 12px 0; font-weight: 800; }
#|.tma .upg-info small { display: block; font-size: 11px; color: var(--text-2); font-weight: 700; }
#|.tma .upg-two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
#|.tma .upg-box { min-width: 0; padding: 12px 10px; border-radius: 20px; background: rgba(255,255,255,.05); border: 1.5px dashed color-mix(in srgb, var(--accent2) 50%, transparent); color: var(--text); text-align: center; min-height: 150px; transition: transform var(--dur) var(--spring), border-color var(--dur), background var(--dur); }
#|.tma .upg-box:active { transform: scale(.96); background: rgba(255,255,255,.09); }
#|.tma .upg-box h4 { margin: 0 0 8px; font-size: 12px; letter-spacing: .03em; color: var(--text-2); }
#|.tma .upg-ph { height: 76px; display: flex; align-items: center; justify-content: center; gap: 4px; font-size: 40px; flex-wrap: wrap; overflow: hidden; }
#|.tma .upg-ph img { width: 46px; height: 46px; border-radius: 12px; object-fit: cover; }
#|.tma .upg-box span { display: block; font-size: 12px; font-weight: 800; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#|.tma .upg-card .btn { margin-top: 12px; }
#|.tma .fair { margin-top: 12px; font-size: 12px; color: var(--text-2); }
#|.tma .fair summary { min-height: 40px; display: flex; align-items: center; cursor: pointer; font-weight: 800; color: var(--text); }
#|.tma .pick { position: relative; cursor: pointer; }
#|.tma .pick.sel { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent), 0 0 calc(24px * var(--glow)) color-mix(in srgb, var(--accent) 35%, transparent); }
#|.tma .pick.sel::after { content: '✓'; position: absolute; z-index: 3; right: 8px; bottom: 8px; width: 28px; height: 28px; border-radius: 50%; background: var(--accent); color: var(--ink); display: grid; place-items: center; font-weight: 800; animation: heart .4s var(--spring); }
#|.tma .pick.dis { opacity: .32; pointer-events: none; }
#|.tma .chance-tag { position: absolute; z-index: 2; left: 8px; bottom: 8px; padding: 4px 8px; border-radius: 8px; background: var(--good); color: #04210f; font-size: 11px; font-weight: 800; }
#|.tma .res { text-align: center; padding-top: 4px; }
#|.tma .res .big { font-size: 68px; display: inline-block; animation: resin .8s var(--spring) both; }
#|.tma .res.win h2 { color: var(--neon); text-shadow: 0 0 calc(24px * var(--glow)) color-mix(in srgb, var(--accent) 60%, transparent); }
#|.tma .res.lose .big { animation: shake .6s ease both; }
#|@keyframes resin { from { transform: scale(.2) rotate(-40deg); opacity: 0; } to { transform: none; opacity: 1; } }
#|@keyframes shake { 20% { transform: translateX(-10px) rotate(-8deg); } 40% { transform: translateX(9px) rotate(7deg); } 60% { transform: translateX(-6px); } 80% { transform: translateX(4px); } }
#|.tma .mono { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 11px; word-break: break-all; color: var(--text-2); }
#|.tma .switch-row { display: flex; gap: 12px; align-items: center; min-height: 44px; font-weight: 700; margin: 6px 0; }
#|.tma .switch-row input { width: 22px; height: 22px; accent-color: var(--accent); }
#|.tma .hrow { padding: 11px 0; border-bottom: 1px solid var(--stroke); }
#|
#|/* ── адаптація ── */
#|@media (min-width: 640px) { .tma .grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
#|@media (max-width: 350px) { .tma .tabbar button em { font-size: 9.5px; } .tma .hero h1 { font-size: 21px; } .tma .grid { gap: 9px; } }
#|/* економний режим (слабкі пристрої / низький FPS): без blur і важких анімацій. Вмикається класом body.lite з effects.js */
#|body.tma.lite { --glass-blur: 0px; --glow: .35; }
#|body.tma.lite .top, body.tma.lite .tabbar, body.tma.lite .sheet-bg, body.tma.lite .toast, body.tma.lite .tag, body.tma.lite .fav::before { -webkit-backdrop-filter: none; backdrop-filter: none; }
#|body.tma.lite .top, body.tma.lite .tabbar { background: var(--scene-0); }
#|body.tma.lite .sheet-bg { background: rgba(4, 3, 10, .82); }
#|body.tma.lite .bg i, body.tma.lite .hero::after, body.tma.lite .btn-buy, body.tma.lite .announce { animation: none !important; }
#|body.tma.lite .bg i { filter: blur(24px); }
#|@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
#|  .tma .top, .tma .tabbar { background: var(--scene-0); } .tma .toast { background: var(--scene-1); } .tma .sheet-bg { background: rgba(4, 3, 10, .85); }
#|}
#|@media (prefers-reduced-motion: reduce) {
#|  body.tma *, body.tma *::before, body.tma *::after { animation-duration: .001ms !important; animation-iteration-count: 1 !important; transition-duration: .001ms !important; scroll-behavior: auto !important; }
#|}
#|
#|/* ── доповнення ── */
#|.tma .page > .banner { width: 100%; margin-top: 12px; }
#|.tma .page.still .row, .tma .page.still .card { animation: none; }
#|.tma .panel .btn + .btn { margin-top: 8px; }
#|.tma .view button:focus-visible, .tma .tabbar button:focus-visible, .tma .chip:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
#|
#|/* ── ігровий центр ── */
#|.tma .xpbar { height: 12px; border-radius: 8px; background: var(--glass-2); border: 1px solid var(--stroke); overflow: hidden; }
#|.tma .xpbar.sm { height: 6px; margin-top: 6px; }
#|.tma .xpbar i { display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--accent), var(--accent2)); box-shadow: 0 0 calc(12px * var(--glow)) color-mix(in srgb, var(--accent) 60%, transparent); transition: width .7s var(--ease); }
#|.tma .gc-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
#|.tma .gc-chips span { padding: 7px 12px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; font-variant-numeric: tabular-nums; }
#|.tma .eg-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
#|.tma .eg-stage { min-height: 0; margin-bottom: 10px; text-align: center; }
#|.tma .eg-stage:empty { display: none; }
#|.tma .gift { font-size: 84px; display: inline-block; filter: drop-shadow(0 10px 20px rgba(0,0,0,.5)); }
#|.tma .gift.shake { animation: gshake .5s ease-in-out infinite; }
#|@keyframes gshake { 0%, 100% { transform: rotate(0) scale(1); } 20% { transform: rotate(-12deg) scale(1.08); } 40% { transform: rotate(10deg) scale(1.12); } 60% { transform: rotate(-8deg) scale(1.08); } 80% { transform: rotate(6deg); } }
#|.tma .rv { --rc: var(--r-common); padding: 18px 14px; border-radius: 24px; border: 1px solid color-mix(in srgb, var(--rc) 60%, transparent); animation: resin .7s var(--spring) both;
#|  background: radial-gradient(90% 90% at 50% 0%, color-mix(in srgb, var(--rc) 32%, transparent), var(--glass)); box-shadow: 0 0 calc(34px * var(--glow)) color-mix(in srgb, var(--rc) 35%, transparent); }
#|.tma .rv.rare { --rc: var(--r-rare); } .tma .rv.epic { --rc: var(--r-ultra_rare); } .tma .rv.legendary { --rc: var(--r-legendary); } .tma .rv.mythic { --rc: #FF4D6D; }
#|.tma .rv-e { font-size: 54px; } .tma .rv-t { display: block; font-family: var(--display); letter-spacing: .08em; color: var(--rc); margin: 4px 0 8px; font-size: 18px; }
#|.tma .qrow { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px; margin-bottom: 8px; border-radius: 16px; background: var(--glass); border: 1px solid var(--stroke); }
#|.tma .qrow > div { min-width: 0; flex: 1; } .tma .qrow.lock { opacity: .72; }
#|.tma .coll { display: flex; gap: 8px; flex-wrap: wrap; }
#|.tma .coll span { display: grid; place-items: center; width: 52px; height: 52px; border-radius: 14px; background: var(--glass); border: 1px dashed var(--stroke-hi); font-size: 26px; position: relative; }
#|.tma .coll span.on { border-style: solid; border-color: var(--accent); background: color-mix(in srgb, var(--accent) 14%, transparent); }
#|.tma .coll small { position: absolute; right: 3px; bottom: 1px; font-size: 10px; font-weight: 800; }
#|@@END
#|@@FILE shopbot/webapp/app.js
#|/* Міні-апка магазину Adopt Me / MM2 */
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  if (tg) { try { tg.ready(); tg.expand(); } catch (e) {} }
#|  const root = document.documentElement;
#|  const reduceMotion = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
#|
#|  // Висота вікна та безпечні відступи Telegram (safeAreaInset / contentSafeAreaInset), з фолбеком на env() у браузері
#|  function applyViewport() {
#|    if (!tg) return;
#|    const px = v => (Number(v) || 0) + 'px';
#|    const vh = tg.viewportStableHeight || tg.viewportHeight;
#|    if (vh) root.style.setProperty('--tg-vh', vh + 'px');
#|    const sa = tg.safeAreaInset || {}, ca = tg.contentSafeAreaInset || {};
#|    root.style.setProperty('--sa-top', `calc(env(safe-area-inset-top, 0px) + ${px((sa.top || 0) + (ca.top || 0))})`);
#|    root.style.setProperty('--sa-bottom', `calc(env(safe-area-inset-bottom, 0px) + ${px((sa.bottom || 0) + (ca.bottom || 0))})`);
#|    document.body.dataset.scheme = tg.colorScheme || 'dark';
#|  }
#|  if (tg && tg.onEvent) ['viewportChanged', 'safeAreaChanged', 'contentSafeAreaChanged', 'themeChanged'].forEach(ev => { try { tg.onEvent(ev, applyViewport); } catch (e) {} });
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
#|    tab: 'home', filters: { adopt: {}, mm2: {} }, payments: [], payId: null, promo: '', nick: '', comment: '',
#|  };
#|
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const t = (k, vars) => {
#|    let s = (S.texts[S.lang] && S.texts[S.lang][k]) || (S.texts.uk && S.texts.uk[k]) || k;
#|    if (vars) for (const [a, b] of Object.entries(vars)) s = s.replaceAll('{' + a + '}', b);
#|    return s;
#|  };
#|  const num = v => { const n = Number(v || 0); return (Math.round(n * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.'); };
#|  const money = v => `${num(v)} ${S.settings.currency || '₴'}`;
#|  const enabledLangs = () => ['uk', 'ru'].filter(l => S.settings['lang_' + l + '_on'] !== '0');
#|  // тактильний відгук: impact (light/medium/heavy/rigid/soft), notification (success/warning/error), selection
#|  const hap = (k = 'light') => { try { tg && tg.HapticFeedback.impactOccurred(k); } catch (e) {} };
#|  const hapN = k => { try { tg && tg.HapticFeedback.notificationOccurred(k); } catch (e) {} };
#|  const hapS = () => { try { tg && tg.HapticFeedback.selectionChanged(); } catch (e) {} };
#|
#|  // toast(msg, type): type = info | success | warn | error (тип визначає іконку, колір рамки та haptic)
#|  function toast(msg, type = 'info') {
#|    if (!msg) return;
#|    const el = $('#toast');
#|    el.textContent = msg; el.className = 'toast t-' + type;
#|    void el.offsetWidth; el.classList.add('show');
#|    if (type === 'success') hapN('success'); else if (type === 'error') hapN('error'); else if (type === 'warn') hapN('warning');
#|    clearTimeout(toast.tm); toast.tm = setTimeout(() => el.classList.remove('show'), 2600);
#|  }
#|
#|  async function api(path, body) {
#|    const opts = { headers: { 'X-Init-Data': tg ? tg.initData : '' } };
#|    if (body !== undefined) { opts.method = 'POST'; opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
#|    const r = await fetch('/api' + path, opts);
#|    const data = await r.json().catch(() => ({}));
#|    if (!r.ok && !data.error) data.error = 'http_' + r.status;
#|    data._status = r.status;
#|    if (data.error === 'reg_required' && window.PETS && window.PETS.regLater) window.PETS.regLater();
#|    return data;
#|  }
#|
#|  // ───────────── тема та ефекти ─────────────
#|  function applyTheme() {
#|    const s = S.settings, r = document.documentElement.style;
#|    r.setProperty('--accent', s.accent); r.setProperty('--accent2', s.accent2); r.setProperty('--ink', s.ink);
#|    r.setProperty('--bg-from', s.bg_from); r.setProperty('--bg-to', s.bg_to);
#|    r.setProperty('--radius', (s.card_radius || 22) + 'px');
#|    document.body.classList.toggle('anim', s.anim_bg === '1' && !reduceMotion());
#|    // захист читабельності: світлий текст на темній сцені навіть якщо адмін задав темні/світлі кольори теми
#|    const lum = c => { const m = /^#?([0-9a-f]{6})$/i.exec((c || '').trim()); if (!m) return .5; const n = parseInt(m[1], 16); return (0.2126 * (n >> 16) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255; };
#|    r.setProperty('--text-base', lum(s.bg_from) > .6 ? s.bg_from : '#FFF6E0');
#|    r.setProperty('--scene-base', lum(s.ink) < .3 ? s.ink : '#1a1208');
#|    const probe = document.createElement('i'); probe.style.cssText = 'position:absolute;visibility:hidden;color:var(--scene-0)'; document.body.appendChild(probe);
#|    const rgb = (getComputedStyle(probe).color.match(/\d+/g) || [11, 7, 18]).slice(0, 3).map(x => (+x).toString(16).padStart(2, '0')).join('');
#|    probe.remove();
#|    const scene = '#' + rgb;
#|    const meta = $('meta[name=theme-color]'); if (meta) meta.content = scene;
#|    try { tg && tg.setHeaderColor(scene); tg && tg.setBackgroundColor(scene); tg && tg.setBottomBarColor && tg.setBottomBarColor(scene); } catch (e) {}
#|    $('#shopName').textContent = s.shop_name;
#|    const logo = $('#logo');
#|    logo.innerHTML = s.logo ? `<img src="${esc(s.logo)}" alt="">` : esc(s.logo_emoji || '⭐');
#|    document.title = s.shop_name;
#|    window.Effects.apply(s);
#|  }
#|
#|  function applyLabels() {
#|    document.documentElement.lang = S.lang;
#|    $('#t_home').textContent = t('tab_home'); $('#t_adopt').textContent = t('tab_adopt');
#|    $('#t_mm2').textContent = t('tab_mm2'); $('#t_upg').textContent = t('tab_upg'); $('#t_cart').textContent = t('tab_cart');
#|    $('#t_profile').textContent = t('tab_profile');
#|    const ls = enabledLangs();
#|    if (!ls.includes(S.lang)) S.lang = ls.includes(S.settings.default_lang) ? S.settings.default_lang : ls[0];
#|    $('#langBtn').textContent = S.lang.toUpperCase();
#|    $('#langBtn').classList.toggle('hidden', ls.length < 2);      // одна мова — перемикач у шапці не потрібен
#|    $('#tabbar [data-tab=adopt]').classList.toggle('hidden', S.settings.show_adopt !== '1');
#|    $('#tabbar [data-tab=mm2]').classList.toggle('hidden', S.settings.show_mm2 !== '1');
#|    const vis = $$('#tabbar button').filter(b => !b.classList.contains('hidden')).length;
#|    $('#tabbar').style.gridTemplateColumns = `repeat(${vis}, 1fr)`;
#|    const an = $('#announce');
#|    if (S.settings.announcement_on === '1') { an.textContent = t('announcement'); an.classList.remove('hidden'); } else an.classList.add('hidden');
#|    $('#adminBtn').classList.toggle('hidden', !S.me.is_admin);
#|  }
#|
#|  function updateBadge() {
#|    const n = S.cart.items.reduce((a, i) => a + i.qty, 0);
#|    const b = $('#cartBadge');
#|    b.textContent = n; b.classList.toggle('hidden', n === 0);
#|    const ct = $('#cartTopN'); if (ct) { ct.textContent = n; ct.classList.toggle('hidden', n === 0); }
#|    b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump');
#|    updateCartBar(n);
#|  }
#|
#|  // плаваюча панель кошика над навігацією (на головній і в каталозі)
#|  function updateCartBar(n = S.cart.items.reduce((a, i) => a + i.qty, 0)) {
#|    const bar = $('#cartBar'); if (!bar) return;
#|    const show = n > 0 && ['home', 'adopt', 'mm2'].includes(S.tab);
#|    $('#cartBarN').textContent = '🛒 ' + n; $('#cartBarSum').textContent = money(S.cart.total);
#|    bar.classList.toggle('show', show);
#|  }
#|
#|  // індикатор активної вкладки: ковзна «пігулка» під активною кнопкою
#|  function moveInd() {
#|    const bar = $('#tabbar'), on = $('#tabbar button.on'), ind = $('#tabInd');
#|    if (!bar || !ind) return;
#|    if (!on) { bar.style.setProperty('--io', 0); return; }
#|    bar.style.setProperty('--ix', (on.offsetLeft) + 'px'); bar.style.setProperty('--iw', on.offsetWidth + 'px'); bar.style.setProperty('--io', 1);
#|  }
#|  window.addEventListener('resize', moveInd);
#|
#|  // «політ» точки з картки до кошика + імпульс кнопки
#|  function flyToCart(from) {
#|    if (!from || reduceMotion() || !from.animate) return;
#|    const target = $('#cartBadge').closest('button') || $('#tabbar'), a = from.getBoundingClientRect(), b = target.getBoundingClientRect();
#|    const dot = document.createElement('i'); dot.className = 'fly'; document.body.appendChild(dot);
#|    const x0 = a.left + a.width / 2, y0 = a.top + a.height / 2, x1 = b.left + b.width / 2, y1 = b.top + b.height / 2;
#|    const anim = dot.animate([
#|      { transform: `translate(${x0}px, ${y0}px) scale(1)`, opacity: 1 },
#|      { transform: `translate(${(x0 + x1) / 2}px, ${Math.min(y0, y1) - 90}px) scale(1.25)`, opacity: 1, offset: .5 },
#|      { transform: `translate(${x1}px, ${y1}px) scale(.3)`, opacity: .2 }], { duration: 620, easing: 'cubic-bezier(.4,0,.2,1)' });
#|    anim.onfinish = () => dot.remove();
#|    from.classList.remove('added'); void from.offsetWidth; from.classList.add('added');
#|    if (window.Effects && Effects.burst) Effects.burst(x0, y0, { count: 10, spread: .8 });
#|  }
#|
#|
#|  // ───────────── допоміжні шаблони ─────────────
#|  const desc = p => (S.lang === 'ru' && p.desc_ru) ? p.desc_ru : p.desc_uk;
#|  const photoUrl = p => (p.photo && (p.photo.startsWith('/') || p.photo.startsWith('http'))) ? p.photo : '';
#|  const inCart = id => (S.cart.items.find(i => i.id === id) || {}).qty || 0;
#|  const rarLabel = r => t('r_' + r);
#|
#|  function tagsHTML(p, full) {
#|    const out = [];
#|    if (p.hot) out.push(`<span class="tag hot">🔥 ${esc(t('badge_hot'))}</span>`);
#|    if (p.old_price > p.price) out.push(`<span class="tag sale">${esc(t('discount_badge', { p: Math.round((1 - p.price / p.old_price) * 100) }))}</span>`);
#|    if (full || p.rarity !== 'common') out.push(`<span class="tag rar">${esc(rarLabel(p.rarity))}</span>`);
#|    if (p.variant && p.variant !== 'normal') out.push(`<span class="tag">${esc(t('v_' + p.variant))}</span>`);
#|    if (p.fly) out.push('<span class="tag fly">Fly</span>');
#|    if (p.ride) out.push('<span class="tag ride">Ride</span>');
#|    return out.join('');
#|  }
#|
#|  function stockHTML(p) {
#|    if (p.stock === 0) return `<div class="stock no">${esc(t('out_of_stock'))}</div>`;
#|    if (p.stock > 0 && S.settings.show_stock_left === '1') return `<div class="stock">${esc(t('stock_left', { n: p.stock }))}</div>`;
#|    return `<div class="stock">${esc(t('in_stock'))}</div>`;
#|  }
#|
#|  const ratingHTML = p => p.rev_n ? `<div class="rating">${esc(t('rating_n', { r: p.rating, n: p.rev_n }))}</div>` : '';
#|
#|  function priceHTML(p) {
#|    return `<div class="price">${money(p.price)}${p.old_price > p.price ? `<s>${money(p.old_price)}</s>` : ''}</div>`;
#|  }
#|
#|  function phHTML(p) {
#|    const u = photoUrl(p);
#|    return u ? `<img src="${esc(u)}" alt="${esc(p.name)}" loading="lazy">` : `<div class="noimg">${CAT_ICON[p.category] || '✨'}</div>`;
#|  }
#|
#|  function cardHTML(p, i = 0) {
#|    const out = p.stock === 0;
#|    const q = inCart(p.id);
#|    return `<article class="card ${out ? 'out' : ''}" data-rar="${esc(p.rarity)}" data-game="${esc(p.game)}" style="--i:${Math.min(i, 12)}">
#|      <div class="ph" data-act="open" data-id="${p.id}">${phHTML(p)}<div class="badges">${tagsHTML(p)}</div></div>
#|      <button class="fav ${S.favs.has(p.id) ? 'on' : ''}" data-act="fav" data-id="${p.id}" aria-label="fav">${S.favs.has(p.id) ? '💛' : '🤍'}</button>
#|      <div class="info">
#|        <h3 data-act="open" data-id="${p.id}">${esc(p.name)}</h3>
#|        ${ratingHTML(p)}${priceHTML(p)}${stockHTML(p)}
#|        ${out ? (S.settings.restock_on !== '0' ? `<button class="btn btn-sm btn-ghost" data-act="restock" data-id="${p.id}">${esc(t('restock_btn'))}</button>` : '')
#|          : `<button class="btn btn-sm ${q ? 'btn-dark' : ''}" data-act="add" data-id="${p.id}">${esc(q ? t('in_cart') : t('add_to_cart'))}</button>`}
#|      </div></article>`;
#|  }
#|
#|  // скелетони повторюють структуру карток каталогу (shimmer), skelRows — рядків кошика/замовлень
#|  const skeletons = n => `<div class="grid">${'<div class="skel-card"><div class="sk-ph"></div><div class="sk-b"><div class="sk-line"></div><div class="sk-line s"></div><div class="sk-line b"></div></div></div>'.repeat(n)}</div>`;
#|  const skelRows = n => '<div class="sk-row"></div>'.repeat(n);
#|  const empty = (icon, text) => `<div class="empty"><span class="big">${icon}</span>${esc(text)}</div>`;
#|
#|  // ───────────── екрани ─────────────
#|  const view = $('#view');
#|  // keep=true — оновлення «на місці» (зміна кількості в кошику): без анімації появи й без стрибка скролу
#|  function setView(html, keep) {
#|    const y = window.scrollY;
#|    view.innerHTML = `<div class="page${keep ? ' still' : ''}">${html}</div>`;
#|    window.scrollTo({ top: keep ? y : 0 });
#|  }
#|
#|  function go(tab) {
#|    S.tab = tab;
#|    $$('#tabbar button').forEach(b => b.classList.toggle('on', b.dataset.tab === tab));
#|    moveInd(); updateCartBar();
#|    const ext = (window.RKX && window.RKX.tabs) || {};
#|    ({ upg: renderUpg, home: renderHome, adopt: () => renderCatalog('adopt'), mm2: () => renderCatalog('mm2'), cart: renderCart, profile: renderProfile, ...ext }[tab] || renderHome)();
#|  }
#|
#|  async function renderHome() {
#|    const s = S.settings;
#|    let html = `<section class="hero"><span class="emoji">🐾</span><h1>${esc(t('hero_title'))}</h1><p>${esc(t('hero_sub'))}</p>
#|      <button class="btn" data-go="${s.show_adopt === '1' ? 'adopt' : 'mm2'}">${esc(t('hero_btn'))}</button></section>`;
#|    if (s.shop_open !== '1') html += `<div class="intro">🔒 ${esc(t('shop_closed'))}</div>`;
#|    if (s.daily_on === '1') html += `<button class="banner" data-go="profile"><span class="e">🎁</span><div><b>${esc(t('daily_title'))}</b><span>${esc(t('daily_text'))}</span></div></button>`;
#|    if (s.show_banners === '1' && S.banners.length) {
#|      html += `<div class="section-title">${esc(t('new_title'))}</div><div class="banners">` + S.banners.map(b => `
#|        <button class="banner" data-go="${esc(b.link_game || '')}"><span class="e">${esc(b.emoji)}</span>
#|        <div><b>${esc(S.lang === 'ru' ? b.title_ru : b.title_uk)}</b><span>${esc(S.lang === 'ru' ? b.text_ru : b.text_uk)}</span></div></button>`).join('') + '</div>';
#|    }
#|    html += `<div class="section-title">${esc(t('games_title'))}</div><div class="games">`;
#|    if (s.show_adopt === '1') html += `<button class="game" data-go="adopt"><span class="ico">🐾</span><b>Adopt Me</b><span class="sub">${esc(t('game_adopt_sub'))}</span></button>`;
#|    if (s.show_mm2 === '1') html += `<button class="game" data-go="mm2"><span class="ico">🔪</span><b>MM2</b><span class="sub">${esc(t('game_mm2_sub'))}</span></button>`;
#|    html += '</div>';
#|    const n = S.numbers;
#|    html += `<div class="stats"><div class="stat"><b>${num(n.sold)}</b><span>${esc(t('stat_sold'))}</span></div>
#|      <div class="stat"><b>${num(n.items)}</b><span>${esc(t('stat_items'))}</span></div>
#|      <div class="stat"><b>${n.rating ? n.rating + ' ★' : '—'}</b><span>${esc(t('stat_rating'))}</span></div></div>`;
#|    if (s.show_hot === '1') html += `<div class="section-title">🔥 ${esc(t('hot_title'))}</div><div id="hotBox">${skeletons(2)}</div>`;
#|    if (s.show_reviews === '1') html += `<div class="section-title">${esc(t('reviews_title'))}</div><div id="revBox"></div>`;
#|    if (s.show_faq === '1') html += faqHTML();
#|    html += supportCard();
#|    setView(html);
#|    if (s.show_hot === '1') {
#|      const r = await api('/products?hot=1&in_stock=1&limit=6&sort=popular');
#|      const box = $('#hotBox'); if (!box) return;
#|      box.innerHTML = r.items && r.items.length ? `<div class="grid">${r.items.map(cardHTML).join('')}</div>` : empty('🔥', t('nothing_found'));
#|    }
#|    if (s.show_reviews === '1') {
#|      const r = await api('/reviews');
#|      const box = $('#revBox'); if (!box) return;
#|      box.innerHTML = Array.isArray(r) && r.length ? `<div class="panel">${r.slice(0, 5).map(reviewHTML).join('')}</div>` : `<div class="muted">${esc(t('no_reviews'))}</div>`;
#|    }
#|  }
#|
#|  const reviewHTML = r => `<div class="review"><div class="stars">${'★'.repeat(r.rating)}${'☆'.repeat(5 - r.rating)}</div>
#|    <div>${esc(r.text)}</div><div class="muted">${esc(r.name || '')}</div></div>`;
#|
#|  function faqHTML() {
#|    let items = '';
#|    for (let i = 1; i <= 8; i++) {
#|      const q = S.texts[S.lang]['faq_' + i + '_q'], a = S.texts[S.lang]['faq_' + i + '_a'];
#|      if (q && a) items += `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`;
#|    }
#|    return `<div class="section-title">${esc(t('faq_title'))}</div><div class="panel faq">${items}</div>`;
#|  }
#|
#|  function supportCard() {
#|    const u = (S.settings.support_username || '').replace('@', '').trim();
#|    if (!u) return '';
#|    return `<div class="panel" style="margin-top:16px"><h3>💬 ${esc(t('support'))}</h3><p class="muted" style="margin:0 0 10px">${esc(t('support_text'))}</p>
#|      <button class="btn btn-dark btn-block" data-act="support" data-u="${esc(u)}">${esc(t('write_support'))} @${esc(u)}</button></div>`;
#|  }
#|
#|  // каталог
#|  async function renderCatalog(game) {
#|    const f = S.filters[game];
#|    f.sort = f.sort || 'new';
#|    const rar = RARITIES[game], cats = CATEGORIES[game];
#|    const pill = (key, val, label) => `<button class="pill ${(f[key] || '') === val ? 'on' : ''}" data-act="filter" data-game="${game}" data-key="${key}" data-val="${val}">${esc(label)}</button>`;
#|    let html = `<div class="intro">${esc(t(game === 'adopt' ? 'adopt_intro' : 'mm2_intro'))}</div>
#|      <div class="searchbar ${f.q ? 'has' : ''}" id="sbar"><input class="input" id="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(t('search_ph'))}" value="${esc(f.q || '')}"><button class="clear" data-act="clearq" aria-label="clear">✕</button></div>
#|      <div class="pills">${pill('category', '', t('all'))}${cats.map(c => pill('category', c, (CAT_ICON[c] || '') + ' ' + t('c_' + c))).join('')}</div>
#|      <div class="pills">${pill('rarity', '', t('all'))}${rar.map(r => pill('rarity', r, rarLabel(r))).join('')}</div>`;
#|    if (game === 'adopt') html += `<div class="pills">${pill('variant', '', t('all'))}${['normal', 'neon', 'mega'].map(v => pill('variant', v, t('v_' + v))).join('')}</div>`;
#|    html += `<div class="toolbar"><select class="select" id="sort">${['new', 'price_asc', 'price_desc', 'popular'].map(k => `<option value="${k}" ${f.sort === k ? 'selected' : ''}>${esc(t('sort_' + k))}</option>`).join('')}</select>
#|      <label class="check"><input type="checkbox" id="instock" ${f.in_stock ? 'checked' : ''}> ${esc(t('only_stock'))}</label>
#|      <label class="check"><input type="checkbox" id="onlyhot" ${f.hot ? 'checked' : ''}> 🔥 ${esc(t('only_hot'))}</label></div>
#|      <div id="list">${skeletons(4)}</div>`;
#|    setView(html);
#|    $('#q').addEventListener('input', e => { f.q = e.target.value; $('#sbar').classList.toggle('has', !!f.q); clearTimeout(renderCatalog.tm); renderCatalog.tm = setTimeout(() => loadList(game), 300); });
#|    $('#sort').addEventListener('change', e => { f.sort = e.target.value; hapS(); loadList(game); });
#|    $('#instock').addEventListener('change', e => { f.in_stock = e.target.checked; hapS(); loadList(game); });
#|    $('#onlyhot').addEventListener('change', e => { f.hot = e.target.checked; hapS(); loadList(game); });
#|    loadList(game);
#|  }
#|
#|  async function loadList(game, soft) {
#|    const f = S.filters[game];
#|    const qs = new URLSearchParams({ game, sort: f.sort || 'new', limit: 100 });
#|    ['q', 'rarity', 'category', 'variant'].forEach(k => f[k] && qs.set(k, f[k]));
#|    if (f.in_stock) qs.set('in_stock', '1');
#|    if (f.hot) qs.set('hot', '1');
#|    const r = await api('/products?' + qs);
#|    const box = $('#list'); if (!box) return;
#|    box.innerHTML = r.items && r.items.length ? `<div class="grid ${soft ? 'soft' : ''}">${r.items.map(cardHTML).join('')}</div>` : empty('🔍', t('nothing_found'));
#|  }
#|
#|  // кошик і оформлення
#|  async function renderCart(keep) {
#|    const c = S.cart;
#|    if (!c.items.length) { setView(`<h2 class="section-title" style="margin-top:4px">${esc(t('cart_title'))}</h2>${empty('🛒', t('cart_empty'))}`, keep); return; }
#|    if (!S.payments.length) S.payments = await api('/payments');
#|    if (S.payId === null && S.payments.length) S.payId = S.payments[0].id;
#|    if (!S.nick) S.nick = S.me.roblox_nick || '';
#|    const rows = c.items.map(i => `<div class="row"><div class="th" data-act="open" data-id="${i.id}">${photoUrl(i) ? `<img src="${esc(photoUrl(i))}" alt="">` : (CAT_ICON[i.category] || '✨')}</div>
#|      <div class="mid"><b>${esc(i.name)}</b><span class="muted">${money(i.price)}</span></div>
#|      <div class="qty"><button data-act="qty" data-id="${i.id}" data-d="-1">−</button><b>${i.qty}</b><button data-act="qty" data-id="${i.id}" data-d="1">+</button></div></div>`).join('');
#|    const pays = S.payments.length ? S.payments.map(p => `<button class="pay-opt ${p.id === S.payId ? 'on' : ''}" data-act="pay" data-id="${p.id}">💳 <span>${esc(p.title)}${p.note ? `<small>${esc(p.note)}</small>` : ''}</span></button>`).join('')
#|      : `<div class="muted">${esc(t('no_payments'))}</div>`;
#|    setView(`<h2 class="section-title" style="margin-top:4px">${esc(t('cart_title'))}</h2>${rows}
#|      <div class="promo-row"><input class="input" id="promo" placeholder="${esc(t('promo_ph'))}" value="${esc(S.promo)}"><button class="btn btn-dark" data-act="promo">${esc(t('promo_apply'))}</button></div>
#|      <div class="summary"><div class="line"><span>${esc(t('subtotal'))}</span><span>${money(c.subtotal)}</span></div>
#|      ${c.vip_discount ? `<div class="line"><span>💎 ${esc(t('vip_discount'))} ${c.vip_percent}%</span><span>−${money(c.vip_discount)}</span></div>` : ''}
#|      ${c.discount - (c.vip_discount || 0) > 0.001 ? `<div class="line"><span>${esc(t('discount'))} ${esc(c.promo)}</span><span>−${money(c.discount - (c.vip_discount || 0))}</span></div>` : ''}
#|      <div class="line big"><span>${esc(t('total'))}</span><span>${money(c.total)}</span></div></div>
#|      <div class="panel" style="margin-top:14px">
#|        <div class="field"><label>${esc(t('nick_ph'))}</label><input class="input" id="nick" value="${esc(S.nick)}" maxlength="40" autocomplete="off"></div>
#|        <div class="field"><label>${esc(t('comment_ph'))}</label><textarea class="textarea" id="comment" maxlength="300">${esc(S.comment)}</textarea></div>
#|        <div class="field"><label>${esc(t('choose_payment'))}</label>${pays}</div>
#|        <p class="muted">${esc(t('pay_note'))}</p>
#|        <button class="btn btn-buy btn-block" data-act="checkout" ${S.payments.length ? '' : 'disabled'}>${esc(t('place_order'))} · ${money(c.total)}</button>
#|        <button class="btn btn-bal btn-block" style="margin-top:10px" data-act="balconfirm">💳 ${esc(S.lang === 'ru' ? 'Оплатить с баланса' : 'Оплатити з балансу')} · ${money(c.total)}</button>
#|      </div>`);
#|    $('#nick').addEventListener('input', e => S.nick = e.target.value);
#|    $('#comment').addEventListener('input', e => S.comment = e.target.value);
#|    $('#promo').addEventListener('input', e => S.promo = e.target.value);
#|    const ti = $('#toinv'); if (ti) ti.addEventListener('change', e => S.toInv = e.target.checked);
#|  }
#|
#|  async function checkout() {
#|    S.nick = ($('#nick') || {}).value || S.nick;
#|    if (!S.nick.trim()) { toast(t('nick_required'), 'warn'); $('#nick').focus(); return; }
#|    if (S.settings.shop_open !== '1') { toast(t('shop_closed'), 'warn'); return; }
#|    const btn = $('[data-act=checkout]'); btn.disabled = true;
#|    const r = await api('/order', { nick: S.nick.trim(), payment_id: S.payId, promo: S.cart.promo || '', comment: S.comment, to_inv: S.toInv ? 1 : 0 });
#|    btn.disabled = false;
#|    if (!r.ok) { toast(r.message || t('error'), 'error'); return; }
#|    hapN('success'); if (window.Effects && Effects.burst) Effects.burst(window.innerWidth / 2, window.innerHeight * .4, { count: 60, spread: 1.5 });
#|    S.cart = { items: [], subtotal: 0, discount: 0, total: 0, promo: '' }; S.promo = ''; S.comment = '';
#|    S.me.roblox_nick = S.nick; updateBadge();
#|    openSheet(`<div class="empty"><span class="big">🎉</span><h2>${esc(t('order_created', { id: r.order.id }))}</h2></div>
#|      <button class="btn btn-buy btn-block" data-act="closeapp">${esc(t('open_bot'))}</button>`);
#|    go('cart');
#|  }
#|
#|  // ───────────── оплата з балансу RKIFY Pay (в один тап) ─────────────
#|  function balConfirm() {
#|    const c = S.cart, b = window.RKBAL && window.RKBAL.get(), bal = b ? b.balance : 0, total = c.total, enough = bal >= total, ru = S.lang === 'ru';
#|    if (!S.nick) S.nick = S.me.roblox_nick || '';
#|    openSheet(`<div class="balpay"><div class="bp-ico">💳</div><h2>${ru ? 'Оплата с баланса' : 'Оплата з балансу'}</h2>
#|      <div class="bp-sum"><span>${ru ? 'К оплате' : 'До сплати'}</span><b>${money(total)}</b></div>
#|      <div class="bp-line"><span>${ru ? 'Твой баланс' : 'Твій баланс'}</span><b class="${enough ? 'ok' : 'bad'}">${money(bal)}</b></div>
#|      <div class="bp-line"><span>${ru ? 'После оплаты' : 'Після оплати'}</span><b>${money(Math.max(0, bal - total))}</b></div>
#|      <div class="field" style="margin-top:12px"><label>${esc(t('nick_ph'))}</label><input class="input" id="balNick" value="${esc(S.nick)}" maxlength="40" autocomplete="off"></div>
#|      ${enough ? `<button class="btn btn-buy btn-block" data-act="balgo">⚡ ${ru ? 'Оплатить' : 'Оплатити'} ${money(total)}</button>`
#|        : `<div class="bp-need">${ru ? 'Не хватает' : 'Не вистачає'} <b>${money(total - bal)}</b></div><button class="btn btn-buy btn-block" data-go="wallet">➕ ${ru ? 'Пополнить баланс' : 'Поповнити баланс'}</button>`}
#|      <p class="muted" style="text-align:center;margin-top:10px">🛡 ${ru ? 'Деньги списываются сразу, заказ уходит админу.' : 'Гроші списуються одразу, замовлення йде адміну.'}</p></div>`);
#|  }
#|  async function balGo(el) {
#|    const ru = S.lang === 'ru', nick = (($('#balNick') || {}).value || '').trim();
#|    if (!nick) { toast(t('nick_required'), 'warn'); return; }
#|    if (S.settings.shop_open !== '1') { toast(t('shop_closed'), 'warn'); return; }
#|    el.disabled = true; S.nick = nick;
#|    const r = await api('/order/balance', { nick, promo: S.cart.promo || '', comment: S.comment || '', to_inv: S.toInv ? 1 : 0 });
#|    el.disabled = false;
#|    if (!r.ok) {
#|      if (r.error === 'no_funds') { toast(ru ? 'Недостаточно средств на балансе' : 'Недостатньо коштів на балансі', 'error'); if (window.RKBAL) window.RKBAL.refresh(); balConfirm(); return; }
#|      if (r.error === 'frozen') { toast(ru ? 'Карта заморожена' : 'Картку заморожено', 'error'); return; }
#|      toast(r.message || t('error'), 'error'); return;
#|    }
#|    hapN('success'); if (window.Effects && Effects.burst) Effects.burst(window.innerWidth / 2, window.innerHeight * .4, { count: 70, spread: 1.6 });
#|    if (window.RKBAL) window.RKBAL.set({ balance: r.balance }, true);
#|    S.cart = { items: [], subtotal: 0, discount: 0, total: 0, promo: '' }; S.promo = ''; S.comment = ''; S.me.roblox_nick = nick; updateBadge();
#|    openSheet(`<div class="empty"><span class="big">🎉</span><h2>${ru ? `Заказ #${r.order.id} оплачен!` : `Замовлення #${r.order.id} оплачено!`}</h2>
#|      <p class="muted">${ru ? 'Админ уже получил заказ и скоро передаст предметы в Roblox.' : 'Адмін уже отримав замовлення й скоро передасть предмети в Roblox.'}</p></div>
#|      <button class="btn btn-buy btn-block" data-act="closeapp">${esc(t('open_bot'))}</button>`);
#|    go('cart');
#|  }
#|
#|  // ───────────── ігровий центр (лут-бокс, відмітка, квести, ачівки, колекції, стрічка, обмін) ─────────────
#|  const Lg = (uk, ru) => S.lang === 'ru' ? ru : uk;
#|  const RAR = { common: '⚪', rare: '🔵', epic: '🟣', legendary: '🟡', mythic: '🔴' };
#|  let EG = null, egTab = 'quests';
#|
#|  async function openGame() {
#|    const r = await api('/engage/state');
#|    if (!r || !r.enabled) { toast(t('eng_off'), 'warn'); return; }
#|    EG = r; drawGame(); hap('soft');
#|  }
#|  const egRewards = r => [r.coins && `+${r.coins} 🪙`, r.tickets && `+${r.tickets} 🎟`, r.energy && `+${r.energy} ⚡`, r.xp && `+${r.xp} XP`].filter(Boolean).join(' · ') || '—';
#|  const egLeft = s => t('eng_spin_wait', { h: Math.floor(s / 3600), m: Math.floor((s % 3600) / 60), cost: EG.spin.cost, t: EG.spin.tickets }).split('\n')[0];
#|
#|  function drawGame() {
#|    const g = EG, span = Math.max(1, g.xp_need - g.xp_base), pct = Math.min(100, Math.round((g.xp - g.xp_base) / span * 100));
#|    const tabs = [['quests', t('eng_btn_quests')], ['ach', t('eng_btn_ach')], ['coll', t('eng_btn_coll')], ['feed', t('eng_btn_feed')], ['shop', t('eng_btn_shop')]];
#|    let body = '';
#|    if (egTab === 'quests') {
#|      body = g.quests.map(q => {
#|        const can = !q.claimed && q.progress >= q.target;
#|        return `<div class="qrow"><div><b>${esc(q.name)}</b><div class="muted">${q.period === 'd' ? '☀️' : '📅'} ${q.progress}/${q.target} · ${esc(q.reward)}</div><div class="xpbar sm"><i style="width:${Math.round(q.progress / q.target * 100)}%"></i></div></div>
#|          ${q.claimed ? '<span class="status done">✓</span>' : `<button class="btn btn-sm" data-act="eg_q" data-key="${q.key}" ${can ? '' : 'disabled'}>🎁</button>`}</div>`;
#|      }).join('');
#|    } else if (egTab === 'ach') {
#|      body = g.achievements.map(a => `<div class="qrow ${a.done ? '' : 'lock'}"><div><b>${a.done ? '🏆' : '🔒'} ${esc(a.name)}</b><div class="muted">${esc(a.desc)} · ${esc(a.reward)}</div>
#|        <div class="xpbar sm"><i style="width:${Math.round(a.progress / a.target * 100)}%"></i></div></div><span class="muted num">${a.progress}/${a.target}</span></div>`).join('');
#|    } else if (egTab === 'coll') {
#|      body = g.collections.map(c => `<div class="panel"><h3>${esc(c.name)} · ${c.have}/${c.total} ${c.claimed ? '✅' : ''}</h3><div class="coll">${c.items.map(i => `<span class="${i.qty ? 'on' : ''}" title="${esc(i.name)}">${i.qty ? i.emoji : '▫️'}<small>${i.qty ? '×' + i.qty : ''}</small></span>`).join('')}</div></div>`).join('');
#|    } else if (egTab === 'feed') {
#|      body = g.feed.length ? g.feed.map(f => `<div class="hrow">${esc(f)}</div>`).join('') : `<div class="empty">${esc(t('eng_feed_empty'))}</div>`;
#|    } else {
#|      body = `<div class="panel"><h3>🛒 ${esc(t('eng_btn_shop'))}</h3>
#|        <button class="btn btn-block btn-dark" data-act="eg_shop" data-what="promo">${esc(t('eng_shop_promo', { p: g.coin_promo.percent, cost: g.coin_promo.cost }))}</button>
#|        <button class="btn btn-block btn-ghost" data-act="eg_shop" data-what="shield" style="margin-top:8px">${esc(t('eng_shield_buy', { cost: g.shield_cost }))}</button></div>
#|        <div class="panel"><h3>🏷 ${esc(t('eng_btn_promo'))}</h3><div class="promo-row"><input class="input" id="egCode" placeholder="CODE" autocapitalize="characters"><button class="btn" data-act="eg_promo">OK</button></div></div>`;
#|    }
#|    openSheet(`<h2>${esc(g.title)} · ${esc(Lg('рівень', 'уровень'))} ${g.level}</h2>
#|      <div class="xpbar"><i style="width:${pct}%"></i></div><div class="muted num" style="margin:4px 0 10px">${g.xp}/${g.xp_need} XP${g.boost ? ' · ⚡×1.5' : ''}</div>
#|      <div class="gc-chips"><span>🪙 ${g.coins}</span><span>🎟 ${g.tickets}</span><span>⚡ ${g.energy}/${g.energy_max}</span><span>🔥 ${g.streak}</span><span>🛡 ${g.shields}</span></div>
#|      ${g.event ? `<div class="intro">🎉 ${esc(g.event.name)} · XP ×${g.event.xp} · ${Lg('удача', 'удача')} +${g.event.luck}%</div>` : ''}
#|      <div id="egStage" class="eg-stage"></div>
#|      <div class="eg-actions">
#|        <button class="btn btn-dark" data-act="eg_ci" ${g.checkin_ready ? '' : 'disabled'}>${esc(t('eng_btn_checkin'))}</button>
#|        ${g.spin.ready ? `<button class="btn btn-buy" data-act="eg_spin">${esc(t('eng_btn_spin_free'))}</button>`
#|          : (g.spin.tickets >= g.spin.cost ? `<button class="btn" data-act="eg_spin" data-paid="1">${esc(t('eng_btn_spin_paid', { cost: g.spin.cost }))}</button>`
#|            : `<button class="btn btn-ghost" disabled>⏳ ${esc(egLeft(g.spin.left))}</button>`)}
#|      </div>
#|      <div class="seg" style="margin:12px 0">${tabs.map(x => `<button data-act="eg_tab" data-tab="${x[0]}" class="${egTab === x[0] ? 'on' : ''}">${esc(x[1].replace(/^\S+\s/, ''))}</button>`).join('')}</div>
#|      <div id="egBody">${body}</div>
#|      <div class="muted" style="margin-top:10px">🕹 ${esc(Lg('Міні-ігри доступні в боті: /games', 'Мини-игры доступны в боте: /games'))}</div>`);
#|  }
#|
#|  async function egRefresh() { const r = await api('/engage/state'); if (r && r.enabled) { EG = r; drawGame(); } }
#|
#|  async function egSpin(paid) {
#|    const stage = $('#egStage');
#|    if (stage) stage.innerHTML = '<div class="gift shake">🎁</div>';
#|    hap('medium');
#|    const [r] = await Promise.all([api('/engage/spin', { paid: paid ? 1 : 0 }), new Promise(res => setTimeout(res, reduceMotion() ? 0 : 1100))]);
#|    if (!r.ok) { toast(r.message || t('error'), 'error'); if (stage) stage.innerHTML = ''; return; }
#|    hapN('success'); if (r.rarity === 'legendary' || r.rarity === 'mythic') hap('heavy');
#|    const extra = [];
#|    if (r.promo) extra.push(`🏷 <b>${esc(r.promo.code)}</b> · ${r.promo.percent}% · ${r.promo.days} ${Lg('дн.', 'дн.')}`);
#|    if (r.boost) extra.push(Lg('⚡ Буст XP ×1.5 на 1 год', '⚡ Буст XP ×1.5 на 1 час'));
#|    if (r.coll) extra.push(`🗂 ${esc(r.coll.emoji)} ${esc(r.coll.name)} (${r.coll.have}/${r.coll.total})`);
#|    if (r.set_done) extra.push(Lg('🎉 Колекцію зібрано — бонус!', '🎉 Коллекция собрана — бонус!'));
#|    if (stage) stage.innerHTML = `<div class="rv ${r.rarity}"><div class="rv-e">${RAR[r.rarity]}</div><b class="rv-t">${r.rarity.toUpperCase()}</b><div class="num">${esc(egRewards(r))}</div>${extra.map(x => `<div class="muted">${x}</div>`).join('')}</div>`;
#|    if (window.Effects && Effects.burst && r.rarity !== 'common') Effects.burst(window.innerWidth / 2, window.innerHeight * .5, { count: r.rarity === 'mythic' ? 90 : 40, spread: 1.5 });
#|    const keep = $('#egStage').innerHTML;
#|    const s2 = await api('/engage/state');
#|    if (s2 && s2.enabled) { EG = s2; drawGame(); const st = $('#egStage'); if (st) st.innerHTML = keep; }
#|  }
#|
#|  async function renderProfile() {
#|    const me = S.me;
#|    setView(`<div class="profile-head"><div class="avatar">${esc((me.first_name || '?').charAt(0).toUpperCase())}</div>
#|      <div><h2 style="font-size:18px">${esc(me.first_name || '')}</h2><span class="muted">${me.username ? '@' + esc(me.username) : 'ID ' + me.id}</span></div></div>
#|      ${enabledLangs().length > 1 ? `<div class="panel"><h3>${esc(t('language'))}</h3><div class="seg">${enabledLangs().map(l => `<button data-act="lang" data-l="${l}" class="${S.lang === l ? 'on' : ''}">${l === 'uk' ? '🇺🇦 Українська' : '🇷🇺 Русский'}</button>`).join('')}</div></div>` : ''}
#|      <button class="btn btn-block" data-act="game" style="margin-bottom:12px">${esc(t('eng_menu'))}</button>
#|      <div id="bonusBox"></div>
#|      <div class="panel"><h3>${esc(t('nick_ph'))}</h3><div class="promo-row" style="margin:0"><input class="input" id="pnick" value="${esc(me.roblox_nick || '')}" maxlength="40"><button class="btn btn-dark" data-act="savenick">OK</button></div></div>
#|      <button class="btn btn-ghost btn-block" style="margin-bottom:12px" data-act="favs">💛 ${esc(t('favorites'))} (${S.favs.size})</button>
#|      <div class="section-title" style="margin-top:6px">${esc(t('my_orders'))}</div><div id="ordBox">${skelRows(2)}</div>
#|      <div id="reviewBox"></div>${supportCard()}`);
#|    api('/profile').then(pr => {
#|      const bb = $('#bonusBox'); if (!bb || pr.error) return;
#|      let h = '';
#|      if (pr.vip && pr.vip.on) {
#|        const v = pr.vip, left = [];
#|        if (v.spent_left > 0) left.push(t('vip_left_spent', { n: money(v.spent_left) }));
#|        if (v.orders_left > 0) left.push(t('vip_left_orders', { n: v.orders_left }));
#|        h += `<div class="panel"><h3>💎 ${esc(t('vip_badge'))}</h3><div class="muted">${v.is_vip ? esc(t('vip_text', { p: v.percent })) : esc(t('vip_progress', { left: left.join(' / ') || '—' }))}</div></div>`;
#|      }
#|      if (pr.daily && pr.daily.on) {
#|        const d = pr.daily;
#|        h += `<div class="panel"><h3>🎁 ${esc(t('daily_title'))}</h3><p class="muted" style="margin:0 0 10px">${esc(d.ready ? t('daily_text') : t('daily_wait', { h: Math.floor(d.left / 3600), m: Math.floor((d.left % 3600) / 60) }))}</p>
#|          <button class="btn btn-block" data-act="daily" ${d.ready ? '' : 'disabled'}>${esc(t('daily_btn'))}</button></div>`;
#|      }
#|      if (pr.ref && pr.ref.on && pr.ref.link) {
#|        h += `<div class="panel"><h3>👥 ${esc(t('ref_title'))}</h3><p class="muted" style="margin:0 0 6px">${esc(t('ref_stats', { n: pr.ref.invited, b: pr.ref.buyers }))}<br>${esc(t('ref_hint', { p: pr.ref.percent }))}</p>
#|          <button class="btn btn-dark btn-block" data-act="copyref" data-link="${esc(pr.ref.link)}">${esc(t('ref_copy'))}</button></div>`;
#|      }
#|      if (pr.reviews && pr.reviews.length) {
#|        h += `<div class="panel"><h3>⭐ ${esc(t('my_reviews'))}</h3>${pr.reviews.map(x => `<div class="review"><div class="stars">${'★'.repeat(x.rating)}${'☆'.repeat(5 - x.rating)}</div>${esc(x.text)}<div class="muted">${esc(x.product || '')}</div></div>`).join('')}</div>`;
#|      }
#|      bb.innerHTML = h;
#|    });
#|    const r = await api('/orders');
#|    const box = $('#ordBox'); if (!box) return;
#|    if (!Array.isArray(r) || !r.length) { box.innerHTML = empty('📦', t('no_orders')); return; }
#|    box.innerHTML = r.map(o => `<div class="panel"><div style="display:flex;justify-content:space-between;align-items:center"><b>${esc(t('order_n', { id: o.id }))}</b><span class="status ${o.status}">${esc(t('status_' + o.status))}</span></div>
#|      <div class="muted" style="margin:6px 0">${o.items.map(i => esc(i.name) + ' ×' + i.qty).join(', ')}</div>
#|      ${o.admin_note && o.admin_note !== 'timeout' && ['rejected', 'cancelled'].includes(o.status) ? `<div class="muted" style="color:var(--bad)">❗ ${esc(t('order_reason', { note: o.admin_note }))}</div>` : ''}
#|      <div style="display:flex;justify-content:space-between;align-items:center"><b>${money(o.total)}</b>
#|      <div style="display:flex;gap:6px">${['new', 'checking'].includes(o.status) ? `<button class="btn btn-sm" data-ar="payorder" data-id="${o.id}">💳 ${esc(Lg('З балансу', 'С баланса'))}</button>` : ''}${o.status === 'new' ? `<button class="btn btn-sm btn-ghost" data-act="cancelorder" data-id="${o.id}">${esc(t('cancel_order'))}</button>` : ''}</div></div></div>`).join('');
#|    if (r.some(o => o.status === 'done')) {
#|      $('#reviewBox').innerHTML = `<button class="btn btn-block" data-act="reviewform">⭐ ${esc(t('write_review'))}</button>`;
#|    }
#|  }
#|
#|
#|  // ───────────── апгрейдер ─────────────
#|  const U = { sub: 'play', d: null, sel: new Set(), target: null, q: null, busy: false, targets: [] };
#|  const sleep = ms => new Promise(r => setTimeout(r, ms));
#|  const CIRC = 2 * Math.PI * 120;
#|  const invThumb = i => photoUrl(i) ? `<img src="${esc(photoUrl(i))}" alt="">` : (i.game === 'mm2' ? '🔪' : '🐾');
#|  const stakeSum = () => (U.d ? U.d.inventory : []).filter(i => U.sel.has(i.id)).reduce((a, i) => a + i.value, 0);
#|
#|  function wheelSVG(chance, deg) {
#|    const arc = Math.max(0, Math.min(100, chance || 0)) / 100 * CIRC;
#|    return `<svg viewBox="0 0 300 300" class="wheel"><defs><linearGradient id="wg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE45C"/><stop offset="1" stop-color="#FF8A00"/></linearGradient></defs>
#|      <circle cx="150" cy="150" r="140" class="w-tick"/><circle cx="150" cy="150" r="120" class="w-bg"/>
#|      <circle cx="150" cy="150" r="120" class="w-win" transform="rotate(-90 150 150)" stroke-dasharray="${arc} ${CIRC}"/>
#|      <circle cx="150" cy="150" r="92" class="w-in"/>
#|      <g id="ptr" style="transform-origin:150px 150px;transform:rotate(${deg || 0}deg)"><path d="M150 36 L138 6 L162 6 Z" class="w-ptr"/></g></svg>`;
#|  }
#|
#|  async function renderUpg() {
#|    setView(skeletons(2));
#|    const d = await api('/upg/state'); U.d = d;
#|    if (d.error) { setView(empty('⚠️', t('error'))); return; }
#|    if (!d.enabled) { setView(`<div class="upg-card center"><div class="big">🔒</div><h2>${esc(t('upg_title'))}</h2><p>${esc(t('upg_closed'))}</p></div>`); return; }
#|    if (d.banned) { setView(empty('⛔', t('upg_err_banned'))); return; }
#|    if (d.age_gate && !d.age_ok) {
#|      setView(`<div class="upg-card center"><div class="big">🔞</div><h2>${esc(t('upg_title'))}</h2><p>${esc(t('upg_age_text'))}</p>
#|        <button class="btn btn-buy btn-block" data-act="upgage">${esc(t('upg_age_ok'))}</button></div>`); return;
#|    }
#|    const own = new Set(d.inventory.filter(i => i.status === 'owned').map(i => i.id));
#|    U.sel = new Set([...U.sel].filter(x => own.has(x)));
#|    drawUpg();
#|  }
#|
#|  function drawUpg() {
#|    const d = U.d, c = d.cfg;
#|    const seg = ['play', 'inv', 'hist', 'top'].map(k => `<button data-act="upgsub" data-k="${k}" class="${U.sub === k ? 'on' : ''}">${esc(t('upg_sub_' + k))}</button>`).join('');
#|    let body = '';
#|    if (U.sub === 'play') {
#|      const sel = d.inventory.filter(i => U.sel.has(i.id)), tg2 = U.target;
#|      body = `<div class="upg-card ${U.busy ? 'busy' : ''}"><div class="upg-top"><span class="upg-chip">🎒 ${d.inventory.filter(i => i.status === 'owned').length}</span>
#|        <span class="upg-chip">🛡 ${esc(t('upg_fair'))}</span><span class="upg-chip">🏆 ${d.stats.w}/${d.stats.n}</span></div>
#|        <div class="wheel-wrap">${wheelSVG(U.q ? U.q.chance : 0)}<div class="wheel-c"><b>${U.q ? U.q.chance + '%' : '—'}</b><span>${esc(t('upg_chance'))}</span></div></div>
#|        <div class="upg-info"><div>${U.q ? 'x' + U.q.mult : '—'}<small>${esc(t('upg_mult'))}</small></div><div>${sel.length ? money(stakeSum()) : '—'}<small>${esc(t('upg_stake'))}</small></div></div>
#|        <div class="upg-two">
#|          <button class="upg-box" data-act="pickitems"><h4>${esc(t('upg_pick_items'))}</h4><div class="upg-ph">${sel.length ? sel.slice(0, 4).map(invThumb).join('') : '🎁'}</div><span>${sel.length ? sel.length + ' · ' + money(stakeSum()) : esc(t('upg_your_items'))}</span></button>
#|          <button class="upg-box" data-act="picktarget"><h4>${esc(t('upg_pick_target'))}</h4><div class="upg-ph">${tg2 ? invThumb(tg2) : '⭐'}</div><span>${tg2 ? esc(tg2.name) + ' · ' + money(tg2.price) : esc(t('upg_target'))}</span></button></div>
#|        <button class="btn btn-buy btn-block" data-act="upggo" ${U.q && !U.busy ? '' : 'disabled'}>${esc(t('upg_go'))}</button>
#|        <details class="fair"><summary>🛡 ${esc(t('upg_fair'))}</summary><p>${esc(t('upg_fair_info'))}</p><div class="mono">hash: ${esc(d.seed.hash)}<br>nonce: ${d.seed.nonce}</div>
#|        <p>${esc(t('upg_edge_note', { p: c.edge, a: c.min_mult, b: c.max_mult, n: c.max_items }))}</p></details></div>`;
#|    } else body = `<div id="upgBody">${skelRows(3)}</div>`;
#|    setView(`<div class="seg" style="margin-bottom:12px">${seg}</div>${body}`);
#|    if (U.sub !== 'play') loadUpgSub();
#|  }
#|
#|  async function loadUpgSub() {
#|    const box = $('#upgBody'); if (!box) return;
#|    if (U.sub === 'inv') {
#|      const inv = U.d.inventory;
#|      box.innerHTML = inv.length ? inv.map(i => `<div class="row"><div class="th">${invThumb(i)}</div><div class="mid"><b>${esc(i.name)}</b><span class="muted">${money(i.value)} · ${esc(t('upg_st_' + i.status))}</span></div>
#|        ${i.status === 'owned' && U.d.withdraw ? `<button class="btn btn-sm btn-ghost" data-act="upgwd" data-id="${i.id}">${esc(t('upg_withdraw'))}</button>` : ''}</div>`).join('') : empty('🎒', t('upg_inv_empty'));
#|    } else if (U.sub === 'hist') {
#|      const h = await api('/upg/history');
#|      box.innerHTML = Array.isArray(h) && h.length ? h.map(r => `<div class="hrow"><b>${r.win ? '✅' : '❌'} ${money(r.stake)} → ${esc(r.target)} (${money(r.value)})</b>
#|        <div class="muted">${esc(t('upg_chance'))} ${r.chance}% · ${esc(t('upg_roll', { r: r.roll, c: r.chance }))}</div>
#|        <details class="faq"><summary class="muted">${esc(t('upg_fair'))}</summary><div class="mono">seed: ${esc(r.seed)}<br>hash: ${esc(r.hash)}<br>client: ${esc(r.client_seed)} · nonce: ${r.nonce}</div></details></div>`).join('') : empty('📜', t('upg_no_hist'));
#|    } else {
#|      const f = await api('/upg/feed');
#|      const row = r => `<div class="hrow">${r.win ? '🏆' : '💨'} <b>${esc(r.name)}</b> ${money(r.stake)} → ${esc(r.target)} <span class="muted">(${r.chance}%)</span></div>`;
#|      box.innerHTML = `<div class="panel"><h3>${esc(t('upg_top'))}</h3>${(f.top || []).map(row).join('') || esc(t('upg_no_hist'))}</div>
#|        <div class="panel"><h3>${esc(t('upg_feed'))}</h3>${(f.feed || []).map(row).join('') || esc(t('upg_no_hist'))}</div>`;
#|    }
#|  }
#|
#|  async function refreshQuote() {
#|    U.q = null;
#|    if (U.sel.size && U.target) {
#|      const r = await api(`/upg/quote?ids=${[...U.sel].join(',')}&target=${U.target.id}`);
#|      if (r.ok) U.q = r; else toast(r.message || t('error'), 'error');
#|    }
#|    drawUpg();
#|  }
#|
#|  function pickItems() {
#|    const own = U.d.inventory.filter(i => i.status === 'owned');
#|    if (!own.length) { toast(t('upg_inv_empty')); return; }
#|    openSheet(`<h2>${esc(t('upg_your_items'))}</h2><div class="grid">${own.map(i => `<div class="card pick ${U.sel.has(i.id) ? 'sel' : ''}" data-act="toggleinv" data-id="${i.id}">
#|      <div class="ph">${photoUrl(i) ? `<img src="${esc(photoUrl(i))}" alt="">` : `<div class="noimg">${i.game === 'mm2' ? '🔪' : '🐾'}</div>`}</div>
#|      <div class="info"><h3>${esc(i.name)}</h3><div class="price">${money(i.value)}</div></div></div>`).join('')}</div>
#|      <button class="btn btn-buy btn-block" style="margin-top:14px" data-act="pickdone">${esc(t('upg_confirm'))}</button>`);
#|  }
#|
#|  async function pickTarget() {
#|    const stake = stakeSum();
#|    if (!stake) { toast(t('upg_pick_items')); return; }
#|    openSheet(`<h2>${esc(t('upg_target'))}</h2><div id="tgBox">${skeletons(2)}</div>`);
#|    const r = await api('/products?in_stock=1&limit=200&sort=price_asc');
#|    const c = U.d.cfg;
#|    U.targets = r.items || [];
#|    $('#tgBox').innerHTML = `<div class="grid">${U.targets.map(p => {
#|      const mult = p.price / stake, ch = stake / p.price * 100 * (1 - c.edge / 100);
#|      const ok = mult >= c.min_mult && mult <= c.max_mult && ch >= c.min_chance;
#|      return `<div class="card pick ${ok ? '' : 'dis'} ${U.target && U.target.id === p.id ? 'sel' : ''}" data-act="settarget" data-id="${p.id}">
#|        <div class="ph">${phHTML(p)}${ok ? `<span class="chance-tag">${Math.min(ch, c.max_chance).toFixed(1)}%</span>` : ''}</div>
#|        <div class="info"><h3>${esc(p.name)}</h3><div class="price">${money(p.price)}</div></div></div>`;
#|    }).join('')}</div>`;
#|  }
#|
#|  async function upgGo() {
#|    if (U.busy || !U.q) return;
#|    U.busy = true; drawUpg();
#|    const r = await api('/upg/go', { ids: [...U.sel], target: U.target.id, client_seed: Math.random().toString(36).slice(2, 10) });
#|    if (!r.ok) { U.busy = false; toast(r.message || t('error'), 'error'); renderUpg(); return; }
#|    const g = $('#ptr');
#|    if (g) {
#|      g.style.transition = 'none'; g.style.transform = 'rotate(0deg)'; void g.getBoundingClientRect();
#|      g.style.transition = 'transform 4.8s cubic-bezier(.12,.72,.12,1)';
#|      g.style.transform = `rotate(${360 * 6 + r.roll * 3.6}deg)`;
#|      // «клацання» колеса: частота тактильного відгуку падає разом із уповільненням стрілки
#|      const ticks = [90, 100, 115, 135, 160, 190, 230, 280, 340, 420, 520, 640, 780, 950];
#|      for (const d of ticks) { hapS(); await sleep(reduceMotion() ? 20 : d * 1.15); }
#|    } else await sleep(1500);
#|    hapN(r.win ? 'success' : 'error'); hap(r.win ? 'heavy' : 'rigid');
#|    if (r.win && window.Effects && Effects.burst) Effects.burst(window.innerWidth / 2, window.innerHeight * .42, { count: 70, spread: 1.6, power: 1.4 });
#|    openSheet(`<div class="res ${r.win ? 'win' : 'lose'}"><div class="big">${r.win ? '🎉' : '💨'}</div><h2>${esc(r.win ? t('upg_win') : t('upg_lose'))}</h2>
#|      <p>${esc(r.target)} · ${esc(t('upg_chance'))} ${r.chance}% · x${r.mult}</p><p class="muted">${esc(t('upg_roll', { r: r.roll, c: r.chance }))}</p>
#|      <details class="faq"><summary>🛡 ${esc(t('upg_fair'))}</summary><div class="mono">seed: ${esc(r.server_seed)}<br>hash: ${esc(r.seed_hash)}<br>client: ${esc(r.client_seed)} · nonce: ${r.nonce}</div></details>
#|      <button class="btn btn-buy btn-block" style="margin-top:14px" data-act="upgclose">OK</button></div>`);
#|    U.sel.clear(); U.target = null; U.q = null; U.busy = false;
#|  }
#|
#|  function upgWithdraw(id) {
#|    openSheet(`<h2>${esc(t('upg_withdraw'))}</h2><div class="field"><label>${esc(t('nick_ph'))}</label><input class="input" id="wdnick" value="${esc(S.me.roblox_nick || '')}" maxlength="40"></div>
#|      <button class="btn btn-buy btn-block" data-act="wdgo" data-id="${id}">${esc(t('upg_withdraw'))}</button>`);
#|  }
#|
#|  async function upgClick(el, id) {
#|    switch (el.dataset.act) {
#|      case 'upgsub': U.sub = el.dataset.k; drawUpg(); return true;
#|      case 'upgage': await api('/upg/age', {}); renderUpg(); return true;
#|      case 'pickitems': pickItems(); return true;
#|      case 'picktarget': pickTarget(); return true;
#|      case 'toggleinv': {
#|        if (U.sel.has(id)) U.sel.delete(id); else if (U.sel.size < U.d.cfg.max_items) U.sel.add(id); else toast(t('upg_err_items'), 'warn');
#|        el.classList.toggle('sel', U.sel.has(id)); return true;
#|      }
#|      case 'pickdone': closeSheet(); U.target = null; refreshQuote(); return true;
#|      case 'settarget': U.target = U.targets.find(p => p.id === id); closeSheet(); refreshQuote(); return true;
#|      case 'upggo': upgGo(); return true;
#|      case 'upgclose': closeSheet(); renderUpg(); return true;
#|      case 'upgwd': upgWithdraw(id); return true;
#|      case 'wdgo': {
#|        const r = await api('/upg/withdraw', { id, nick: ($('#wdnick') || {}).value });
#|        closeSheet(); toast(r.ok ? t('upg_withdraw_ok') : (r.message || t('error')), r.ok ? 'success' : 'error'); renderUpg(); return true;
#|      }
#|    }
#|    return false;
#|  }
#|
#|  // ───────────── шторка (деталі товару) ─────────────
#|  // шторка: fade оверлею + виїзд знизу; закриття — зворотна анімація, потім hidden. Свайп униз по «ручці» закриває.
#|  let sheetTm = 0;
#|  function openSheet(html) {
#|    const sh = $('#sheet'), body = $('#sheetBody');
#|    clearTimeout(sheetTm);
#|    body.innerHTML = `<div class="grab"></div>${html}`;
#|    body.style.transform = ''; sh.classList.remove('drag');
#|    const was = sh.classList.contains('hidden');
#|    sh.classList.remove('hidden');
#|    if (was) { sh.classList.remove('open'); void sh.offsetWidth; }
#|    requestAnimationFrame(() => sh.classList.add('open'));
#|    body.scrollTop = 0;
#|    if (was) hap('soft');
#|  }
#|  function closeSheet() {
#|    const sh = $('#sheet'); if (sh.classList.contains('hidden')) return;
#|    sh.classList.remove('open', 'drag'); $('#sheetBody').style.transform = '';
#|    clearTimeout(sheetTm);
#|    sheetTm = setTimeout(() => { if (!sh.classList.contains('open')) sh.classList.add('hidden'); }, reduceMotion() ? 0 : 420);
#|  }
#|  const sheetOpen = () => { const sh = $('#sheet'); return !sh.classList.contains('hidden') && sh.classList.contains('open'); };
#|  (function sheetDrag() {
#|    let y0 = 0, dy = 0, on = false;
#|    const body = $('#sheetBody'), sh = $('#sheet');
#|    body.addEventListener('pointerdown', e => { if (!e.target.closest('.grab')) return; on = true; y0 = e.clientY; dy = 0; sh.classList.add('drag'); try { body.setPointerCapture(e.pointerId); } catch (x) {} });
#|    body.addEventListener('pointermove', e => { if (!on) return; dy = Math.max(0, e.clientY - y0); body.style.transform = `translateY(${dy}px)`; });
#|    const end = () => { if (!on) return; on = false; sh.classList.remove('drag'); if (dy > 110) { hap('light'); closeSheet(); } else body.style.transform = ''; };
#|    body.addEventListener('pointerup', end); body.addEventListener('pointercancel', end);
#|  })();
#|
#|  async function openProduct(id) {
#|    const r = await api('/product/' + id);
#|    if (!r.product) return;
#|    const p = r.product, q = inCart(p.id);
#|    openSheet(`<div class="ph">${phHTML(p)}<div class="badges">${tagsHTML(p, true)}</div></div>
#|      <h2>${esc(p.name)}</h2>${ratingHTML(p)}${priceHTML(p)}${stockHTML(p)}
#|      ${p.stock === 0 && S.settings.restock_on !== '0' ? `<button class="btn btn-ghost btn-block" style="margin-top:10px" data-act="restock" data-id="${p.id}">${esc(r.restock ? t('restock_cancel') : t('restock_btn'))}</button>` : ''}
#|      <p class="desc">${esc(desc(p))}</p>
#|      ${S.settings.show_sold === '1' && p.sold ? `<div class="muted">${esc(t('sold_n', { n: p.sold }))}</div>` : ''}
#|      ${p.stock === 0 ? '' : `<div style="display:flex;gap:10px;margin-top:14px"><button class="btn btn-ghost" style="flex:1" data-act="add" data-id="${p.id}">${esc(q ? t('in_cart') : t('add_to_cart'))}</button>
#|      <button class="btn btn-buy" style="flex:1" data-act="buynow" data-id="${p.id}">${esc(t('buy_now'))}</button></div>
#|      <button class="btn btn-bal btn-block" style="margin-top:10px" data-act="balbuy" data-id="${p.id}">💳 ${esc(S.lang === 'ru' ? 'Купить с баланса' : 'Купити за баланс')} · ${money(p.price)}</button>`}
#|      ${r.reviews && r.reviews.length ? `<div class="section-title">${esc(t('reviews_title'))}</div>${r.reviews.map(reviewHTML).join('')}` : ''}`);
#|  }
#|
#|  async function reviewForm() {
#|    let rating = 5;
#|    openSheet(`<h2>${esc(t('write_review'))}</h2><div class="stars-input" id="starsIn">${[1, 2, 3, 4, 5].map(i => `<button data-star="${i}" class="on">★</button>`).join('')}</div>
#|      <div class="field"><textarea class="textarea" id="revText" placeholder="${esc(t('review_ph'))}" maxlength="500"></textarea></div>
#|      <button class="btn btn-buy btn-block" id="revSend">${esc(t('write_review'))}</button>`);
#|    $('#starsIn').addEventListener('click', e => {
#|      const b = e.target.closest('[data-star]'); if (!b) return;
#|      rating = +b.dataset.star; $$('#starsIn button').forEach(x => x.classList.toggle('on', +x.dataset.star <= rating));
#|    });
#|    $('#revSend').addEventListener('click', async () => {
#|      const r = await api('/review', { rating, text: $('#revText').value });
#|      if (r.ok) { closeSheet(); toast(t('review_thanks'), 'success'); } else toast(t('error'), 'error');
#|    });
#|  }
#|
#|  async function showFavs() {
#|    openSheet(`<h2>💛 ${esc(t('favorites'))}</h2><div id="favBox">${skeletons(2)}</div>`);
#|    const r = await api('/products?fav=1&limit=100');
#|    $('#favBox').innerHTML = r.items && r.items.length ? `<div class="grid">${r.items.map(cardHTML).join('')}</div>` : empty('🤍', t('no_favs'));
#|  }
#|
#|  // ───────────── дії ─────────────
#|  async function setQty(id, qty) {
#|    const r = await api('/cart', { product_id: id, qty, promo: S.cart.promo || S.promo });
#|    if (r.items) { S.cart = r; updateBadge(); }
#|    return r;
#|  }
#|
#|  document.addEventListener('click', async e => {
#|    const goBtn = e.target.closest('[data-go]');
#|    if (goBtn) { if (goBtn.dataset.go) { closeSheet(); go(goBtn.dataset.go); } return; }
#|    const tab = e.target.closest('#tabbar [data-tab]');
#|    if (tab) { if (tab.dataset.tab !== S.tab) hapS(); closeSheet(); go(tab.dataset.tab); return; }
#|    if (e.target.classList.contains('sheet-bg')) { closeSheet(); return; }
#|    const el = e.target.closest('[data-act]'); if (!el) return;
#|    const id = +el.dataset.id;
#|    if (await upgClick(el, id)) return;
#|    switch (el.dataset.act) {
#|      case 'open': openProduct(id); break;
#|      case 'add': {
#|        hap('light'); el.disabled = true;
#|        const r = await setQty(id, inCart(id) + 1);
#|        el.disabled = false;
#|        if (r.items) {
#|          toast(t('added'), 'success');
#|          flyToCart(el);
#|          // оновлюємо кнопки «на місці» — без перемальовування списку й повторної каскадної анімації
#|          $$(`[data-act=add][data-id="${id}"]`).forEach(b => { b.classList.add('btn-dark'); if (!b.closest('.sheet-body')) b.textContent = t('in_cart'); });
#|          if (sheetOpen()) closeSheet();
#|        } else toast(t('stock_err'), 'error');
#|        break;
#|      }
#|      case 'game': { openGame(); break; }
#|      case 'eg_tab': { egTab = el.dataset.tab; hapS(); drawGame(); break; }
#|      case 'eg_ci': {
#|        const r = await api('/engage/checkin', {});
#|        if (!r.ok) { toast(r.message || t('error'), 'warn'); break; }
#|        toast(`${t('eng_btn_checkin').replace(/^\S+\s/, '')}: 🔥 ${r.streak} · ${egRewards(r.reward)}`, 'success');
#|        if (r.saved) toast(Lg('🛡 Щит врятував серію', '🛡 Щит спас серию'), 'info');
#|        if (r.milestone && window.Effects && Effects.burst) Effects.burst(window.innerWidth / 2, window.innerHeight * .4, { count: 70, spread: 1.6 });
#|        egRefresh(); break;
#|      }
#|      case 'eg_spin': { await egSpin(!!el.dataset.paid); break; }
#|      case 'eg_q': {
#|        const r = await api('/engage/quest', { key: el.dataset.key });
#|        toast(r.ok ? t('eng_quest_done', { lines: r.text }) : (r.message || t('error')), r.ok ? 'success' : 'warn'); egRefresh(); break;
#|      }
#|      case 'eg_promo': {
#|        const code = ($('#egCode') || {}).value || '';
#|        if (!code.trim()) break;
#|        const r = await api('/engage/promo', { code });
#|        toast(r.ok ? r.text : (r.message || t('error')), r.ok ? 'success' : 'warn'); if (r.ok) egRefresh(); break;
#|      }
#|      case 'eg_shop': {
#|        const r = await api('/engage/shop', { what: el.dataset.what });
#|        toast(r.message || t('error'), r.ok ? 'success' : 'warn'); egRefresh(); break;
#|      }
#|      case 'clearq': {
#|        const f = S.filters[S.tab]; if (f) { f.q = ''; const q = $('#q'); if (q) { q.value = ''; q.focus(); } $('#sbar') && $('#sbar').classList.remove('has'); hapS(); loadList(S.tab); }
#|        break;
#|      }
#|      case 'restock': {
#|        const r = await api('/restock', { product_id: id });
#|        if (r.ok) { toast(t(r.on ? 'restock_on_msg' : 'restock_off_msg')); if (sheetOpen()) openProduct(id); }
#|        else toast(t('error'), 'error');
#|        break;
#|      }
#|      case 'daily': {
#|        const r = await api('/daily', {});
#|        toast(r.message || t('error'), 'error'); if (r.ok) renderProfile();
#|        break;
#|      }
#|      case 'copyref': {
#|        try { await navigator.clipboard.writeText(el.dataset.link); toast(t('ref_copied'), 'success'); } catch (e) { toast(el.dataset.link); }
#|        break;
#|      }
#|      case 'buynow': { if (!inCart(id)) await setQty(id, 1); closeSheet(); go('cart'); break; }
#|      case 'balbuy': { if (!inCart(id)) { const rr = await setQty(id, 1); if (!rr.items) { toast(t('stock_err'), 'error'); break; } } updateBadge(); balConfirm(); break; }
#|      case 'balconfirm': { balConfirm(); break; }
#|      case 'balgo': { await balGo(el); break; }
#|      case 'fav': {
#|        hap(); const r = await api('/fav', { product_id: id });
#|        r.fav ? S.favs.add(id) : S.favs.delete(id);
#|        el.textContent = r.fav ? '💛' : '🤍'; el.classList.toggle('on', r.fav);
#|        toast(r.fav ? t('fav_added') : t('fav_removed')); break;
#|      }
#|      case 'filter': {
#|        hapS();
#|        const f = S.filters[el.dataset.game]; f[el.dataset.key] = el.dataset.val;
#|        $$(`[data-act=filter][data-key=${el.dataset.key}][data-game=${el.dataset.game}]`).forEach(b => b.classList.toggle('on', b === el));
#|        loadList(el.dataset.game); break;
#|      }
#|      case 'qty': { hap('light'); await setQty(id, inCart(id) + (+el.dataset.d)); renderCart(true); break; }
#|      case 'pay': S.payId = id; $$('.pay-opt').forEach(b => b.classList.toggle('on', +b.dataset.id === id)); break;
#|      case 'promo': {
#|        const code = ($('#promo').value || '').trim(); S.promo = code;
#|        const r = await api('/promo', { code });
#|        if (r.items) {
#|          S.cart = r; updateCartBar();
#|          if (r.promo_ok) { toast(t('promo_ok'), 'success'); if (window.Effects && Effects.burst) { const b = el.getBoundingClientRect(); Effects.burst(b.left + b.width / 2, b.top, { count: 18 }); } }
#|          else if (code) toast(t('promo_bad'), 'warn');
#|          renderCart(true);
#|        }
#|        break;
#|      }
#|      case 'checkout': checkout(); break;
#|      case 'closeapp': tg ? tg.close() : closeSheet(); break;
#|      case 'lang': await setLang(el.dataset.l); break;
#|      case 'savenick': { const v = $('#pnick').value.trim(); await api('/nick', { nick: v }); S.me.roblox_nick = v; S.nick = v; toast('✓'); break; }
#|      case 'favs': showFavs(); break;
#|      case 'cancelorder': { const r = await api('/order/cancel', { id }); toast(r.ok ? t('order_cancelled') : t('error')); renderProfile(); break; }
#|      case 'reviewform': reviewForm(); break;
#|      case 'support': { const url = 'https://t.me/' + el.dataset.u; tg ? tg.openTelegramLink(url) : window.open(url, '_blank'); break; }
#|    }
#|  });
#|
#|  async function setLang(l) {
#|    if (!enabledLangs().includes(l)) return;           // вимкнену мову обрати не можна
#|    S.lang = l; S.me.lang = l; api('/lang', { lang: l });
#|    applyLabels(); go(S.tab);
#|  }
#|
#|  $('#langBtn').addEventListener('click', () => { const ls = enabledLangs(); if (ls.length > 1) setLang(ls.find(x => x !== S.lang) || ls[0]); });
#|  $('#adminBtn').addEventListener('click', () => { location.href = '/admin.html'; });
#|
#|  // обовʼязкова підписка: список каналів/ботів + кнопка «Перевірити»
#|  function subScreen(r) {
#|    const tx = r.texts || {};
#|    $('#splash').classList.remove('gone');
#|    $('#splash').innerHTML = `<div style="padding:24px;text-align:center;font-weight:800;width:100%;max-width:420px">
#|      <div style="font-size:42px">📢</div><h2>${esc(tx.sub_title || '')}</h2><p style="font-weight:600">${esc(tx.sub_text || '')}</p>
#|      ${(r.channels || []).map(c => `<button class="btn btn-ghost btn-block" style="margin:6px 0" data-sub="${esc(c.url)}">🔗 ${esc(c.title)}</button>`).join('')}
#|      <button class="btn btn-buy btn-block" style="margin-top:12px" id="subCheck">${esc(tx.sub_check_btn || 'OK')}</button></div>`;
#|    $$('[data-sub]', $('#splash')).forEach(b => b.onclick = () => { const u = b.dataset.sub; (tg && u.includes('t.me')) ? tg.openTelegramLink(u) : window.open(u, '_blank'); });
#|    $('#subCheck').onclick = async () => {
#|      const c = await api('/sub/check', {});
#|      if (c.ok) { location.reload(); } else toast(c.message || tx.sub_not_yet || '…');
#|    };
#|  }
#|
#|  // ───────────── старт ─────────────
#|  async function boot() {
#|    applyViewport();
#|    const r = await api('/bootstrap');
#|    if (r.error === 'sub') { subScreen(r); return; }
#|    if (r.error) {
#|      $('#splash').innerHTML = `<div style="padding:30px;text-align:center;font-weight:800">⚠️<br>Open this page from Telegram</div>`;
#|      return;
#|    }
#|    S.me = r.user; S.settings = r.settings; S.texts = r.texts; S.lang = r.user.lang || 'uk';
#|    S.banners = r.banners; S.favs = new Set(r.favs); S.cart = r.cart; S.numbers = r.numbers;
#|    try { if (window.RKBAL && r.wallet) window.RKBAL.set(r.wallet, false); } catch (e) {}   // баланс угорі видно одразу, без відкриття картки
#|    applyViewport(); applyTheme(); applyLabels(); updateBadge();
#|    try { await Promise.race([window.__petsReady || Promise.resolve(), new Promise(r => setTimeout(r, 3500))]); if (window.PETS && window.PETS.ensureReg) await window.PETS.ensureReg(); } catch (e) { console.warn(e); }
#|    if (window.RKX) { try { window.RKX.init(window.RK); } catch (e) { console.warn(e); } }
#|    const h0 = (location.hash || '').replace('#', '');
#|    go(window.RKX && window.RKX.tabs && window.RKX.tabs[h0] ? h0 : 'home');
#|    if (document.fonts && document.fonts.ready) document.fonts.ready.then(moveInd);
#|    setTimeout(() => { $('#splash').classList.add('gone'); moveInd(); }, 350);
#|  }
#|  window.RK = { S, api, toast, esc, num, t, Lg, hap, hapN, hapS, openSheet, closeSheet, setView, go, empty, photoUrl, money, $, $$, sleep, tg, renderUpg, renderProfile, reduceMotion };
#|  boot();
#|})();
#|@@END
#|@@FILE shopbot/webapp/effects.js
#|/* Ефекти: сніг, зірки, серця, монети, конфеті, листя, бульбашки, іскри, пелюстки, свій емодзі + Effects.burst() для святкових сплесків.
#|   Розумне використання ресурсів: пауза при document.hidden, адаптація до DPR/розміру (ResizeObserver),
#|   автоматичне зменшення кількості частинок і режим body.lite при низькому FPS / слабкому пристрої / reduced-motion.
#|   Публічне API (використовують app.js і admin.js): Effects.apply(settings), Effects.stop(), Effects.presets, Effects.burst(x, y, opts). */
#|(function () {
#|  // ───── НАЛАШТУВАННЯ (змінюй тут) ─────
#|  const CFG = {
#|    maxParticles: 160,      // жорстка межа кількості частинок фону
#|    dprCap: 2,              // макс. devicePixelRatio для canvas (менше = швидше)
#|    layerZ: 5,              // z-index шару ефектів: нижче шапки (30), навігації (40), шторок (90) і toast, але над контентом
#|    fpsFloor: 40,           // середній FPS нижче цього значення → автоматично «полегшуємо» ефекти
#|    burstCount: 36,         // кількість частинок у святковому сплеску за замовчуванням
#|    burstMax: 160,          // межа частинок сплеску одночасно
#|    fadeUnderText: 0.8,     // множник прозорості фонових частинок (читабельність тексту)
#|  };
#|
#|  const PRESETS = {
#|    snow:     { kind: 'dot' },
#|    stars:    { kind: 'emoji', list: ['⭐', '✨', '🌟'] },
#|    hearts:   { kind: 'emoji', list: ['💛', '🧡', '❤️', '💖'] },
#|    coins:    { kind: 'emoji', list: ['🪙', '💰', '💎'] },
#|    leaves:   { kind: 'emoji', list: ['🍂', '🍁', '🍃'] },
#|    petals:   { kind: 'emoji', list: ['🌸', '🌼', '🌺'] },
#|    candy:    { kind: 'emoji', list: ['🍬', '🍭', '🍪'] },
#|    halloween:{ kind: 'emoji', list: ['🎃', '🦇', '👻'] },
#|    gifts:    { kind: 'emoji', list: ['🎁', '🎄', '❄️'] },
#|    confetti: { kind: 'confetti' },
#|    bubbles:  { kind: 'bubble' },
#|    sparkles: { kind: 'spark' },
#|  };
#|  const COLORS = ['#FF9F0A', '#FFD60A', '#FF5E5B', '#2EC4B6', '#7B61FF', '#FFFFFF'];
#|  const mq = q => (window.matchMedia ? window.matchMedia(q) : { matches: false, addEventListener() {} });
#|  const reduceMq = mq('(prefers-reduced-motion: reduce)');
#|
#|  // ── фонові частинки ──
#|  let canvas, ctx, parts = [], raf = 0, cfg = null, w = 0, h = 0, dpr = 1, last = 0, ro = null, quality = 1, lastSettings = null;
#|  // ── сплески (окремий легкий шар, працює навіть коли фон вимкнено) ──
#|  let bCanvas, bCtx, bParts = [], bRaf = 0, bLast = 0;
#|  // ── моніторинг FPS ──
#|  let fpsAcc = 0, fpsN = 0, lowStreak = 0, lite = false;
#|
#|  const lowPower = () => (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 3) || (navigator.deviceMemory && navigator.deviceMemory <= 2);
#|  function setLite(on) {
#|    if (lite === on) return;
#|    lite = on; document.body.classList.toggle('lite', on);
#|    quality = on ? 0.5 : 1;
#|  }
#|
#|  function makeCanvas(id, z) {
#|    const c = document.createElement('canvas');
#|    c.id = id; c.setAttribute('aria-hidden', 'true');
#|    c.style.cssText = `position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:${z}`;
#|    document.body.appendChild(c);
#|    return c;
#|  }
#|  function fit(c, cx) {
#|    dpr = Math.min(window.devicePixelRatio || 1, CFG.dprCap);
#|    const W = window.innerWidth, H = window.innerHeight;
#|    c.width = Math.round(W * dpr); c.height = Math.round(H * dpr);
#|    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
#|    return [W, H];
#|  }
#|  function resize() {
#|    if (canvas) [w, h] = fit(canvas, ctx);
#|    if (bCanvas) fit(bCanvas, bCtx);
#|  }
#|  let resizeTm = 0;
#|  const onResize = () => { clearTimeout(resizeTm); resizeTm = setTimeout(resize, 80); };
#|
#|  function spawn(initial) {
#|    const p = PRESETS[cfg.effect] || PRESETS.snow;
#|    const size = (6 + Math.random() * 10) * cfg.size;
#|    const o = {
#|      x: Math.random() * w, y: initial ? Math.random() * h : -20 - Math.random() * 60,
#|      r: size, vy: (30 + Math.random() * 60) * cfg.speed, vx: (Math.random() - 0.5) * 20 * cfg.speed,
#|      sway: Math.random() * Math.PI * 2, swaySpeed: 0.6 + Math.random() * 1.2,
#|      rot: Math.random() * Math.PI * 2, vr: (Math.random() - 0.5) * 2,
#|      alpha: (0.45 + Math.random() * 0.55) * cfg.opacity * CFG.fadeUnderText,
#|      color: p.kind === 'confetti' ? COLORS[Math.floor(Math.random() * COLORS.length)] : cfg.color, ch: '',
#|    };
#|    const chars = cfg.emoji ? [...cfg.emoji] : null;
#|    if (chars) o.ch = chars[Math.floor(Math.random() * chars.length)];
#|    else if (p.kind === 'emoji') o.ch = p.list[Math.floor(Math.random() * p.list.length)];
#|    if (cfg.emoji || p.kind === 'emoji') o.r *= 1.5;
#|    if (p.kind === 'bubble' || p.kind === 'spark') { o.vy = -o.vy * 0.6; if (!initial) o.y = h + 20; }
#|    return o;
#|  }
#|
#|  function drawOne(o) {
#|    const p = PRESETS[cfg.effect] || PRESETS.snow;
#|    ctx.globalAlpha = o.alpha;
#|    ctx.save(); ctx.translate(o.x, o.y);
#|    if (cfg.emoji || p.kind === 'emoji') {
#|      ctx.rotate(Math.sin(o.sway) * 0.4);
#|      if (o.ch === '\u{1FA99}') {                       // золота векторна монета замість сірої емодзі
#|        const r = o.r * 0.5, g = ctx.createRadialGradient(-r * .3, -r * .35, r * .1, 0, 0, r);
#|        g.addColorStop(0, '#fff7b8'); g.addColorStop(.4, '#ffd23f'); g.addColorStop(.8, '#f0a000'); g.addColorStop(1, '#b86a00');
#|        ctx.beginPath(); ctx.arc(0, 0, r, 0, 6.2832); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = Math.max(1, r * .14); ctx.strokeStyle = '#a35c00'; ctx.stroke();
#|        ctx.beginPath(); ctx.arc(0, 0, r * .68, 0, 6.2832); ctx.lineWidth = Math.max(1, r * .08); ctx.strokeStyle = 'rgba(140,70,0,.55)'; ctx.stroke();
#|        ctx.beginPath(); ctx.arc(0, 0, r * .8, 3.4, 4.6); ctx.lineWidth = Math.max(1, r * .12); ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.stroke();
#|      } else { ctx.font = o.r + 'px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(o.ch, 0, 0); }
#|    } else if (p.kind === 'confetti') {
#|      ctx.rotate(o.rot); ctx.fillStyle = o.color; ctx.fillRect(-o.r / 2, -o.r / 4, o.r, o.r / 2);
#|    } else if (p.kind === 'bubble') {
#|      ctx.strokeStyle = cfg.color; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(0, 0, o.r, 0, 6.283); ctx.stroke();
#|      ctx.beginPath(); ctx.arc(-o.r / 3, -o.r / 3, o.r / 5, 0, 6.283); ctx.fillStyle = cfg.color; ctx.fill();
#|    } else if (p.kind === 'spark') {
#|      ctx.rotate(o.rot); ctx.fillStyle = o.color;
#|      const s = o.r * (0.6 + 0.4 * Math.sin(o.sway * 2));
#|      ctx.beginPath(); ctx.moveTo(0, -s); ctx.lineTo(s / 4, -s / 4); ctx.lineTo(s, 0); ctx.lineTo(s / 4, s / 4);
#|      ctx.lineTo(0, s); ctx.lineTo(-s / 4, s / 4); ctx.lineTo(-s, 0); ctx.lineTo(-s / 4, -s / 4); ctx.closePath(); ctx.fill();
#|    } else {
#|      ctx.fillStyle = cfg.color; ctx.beginPath(); ctx.arc(0, 0, o.r / 3, 0, 6.283); ctx.fill();
#|    }
#|    ctx.restore();
#|  }
#|
#|  function watchFps(dt) {
#|    fpsAcc += dt; fpsN++;
#|    if (fpsN < 90) return;
#|    const fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0;
#|    if (fps < CFG.fpsFloor) { if (++lowStreak >= 2) { setLite(true); parts.length = Math.max(8, Math.floor(parts.length * 0.6)); lowStreak = 0; } }
#|    else lowStreak = 0;
#|  }
#|
#|  function frame(ts) {
#|    raf = requestAnimationFrame(frame);
#|    const dt = Math.min((ts - last) / 1000 || 0.016, 0.05); last = ts;
#|    watchFps(dt);
#|    ctx.clearRect(0, 0, w, h);
#|    const step = lite ? 2 : 1;                       // у lite-режимі оновлюємо половину частинок за кадр
#|    for (let i = 0; i < parts.length; i++) {
#|      let o = parts[i];
#|      if (step === 1 || (i + (ts | 0)) % 2 === 0) {
#|        const k = dt * step;
#|        o.sway += o.swaySpeed * k; o.x += (o.vx + Math.sin(o.sway) * 18) * k; o.y += o.vy * k; o.rot += o.vr * k;
#|        if (o.y > h + 30 || o.y < -60 || o.x < -40 || o.x > w + 40) { const old = o; o = parts[i] = spawn(false); if (old.vy < 0) o.y = h + 20; }
#|      }
#|      drawOne(o);
#|    }
#|    ctx.globalAlpha = 1;
#|  }
#|
#|  function stopBg() {
#|    cancelAnimationFrame(raf); raf = 0;
#|    if (ctx) ctx.clearRect(0, 0, w, h);
#|    if (canvas) canvas.style.display = 'none';
#|  }
#|  function startBg() {
#|    if (!cfg || raf || document.hidden) return;
#|    canvas.style.display = 'block'; last = performance.now(); fpsAcc = fpsN = 0;
#|    raf = requestAnimationFrame(frame);
#|  }
#|  const stop = () => { lastSettings = null; stopBg(); };
#|
#|  /** settings: effect, effect_on, effect_density, effect_speed, effect_size, effect_opacity, effect_color, effect_emoji */
#|  function apply(s) {
#|    stopBg(); lastSettings = s; cfg = null;
#|    if (!s || s.effect_on !== '1' || s.effect === 'none' || reduceMq.matches) return;
#|    cfg = {
#|      effect: s.effect || 'snow',
#|      density: Math.max(5, Math.min(CFG.maxParticles, parseInt(s.effect_density) || 55)),
#|      speed: Math.max(0.2, Math.min(4, parseFloat(s.effect_speed) || 1)),
#|      size: Math.max(0.4, Math.min(3, parseFloat(s.effect_size) || 1)),
#|      opacity: Math.max(0.1, Math.min(1, parseFloat(s.effect_opacity) || 0.9)),
#|      color: s.effect_color || '#FFFFFF', emoji: (s.effect_emoji || '').trim(),
#|    };
#|    if (lowPower()) setLite(true);
#|    if (!canvas) {
#|      canvas = makeCanvas('fx', CFG.layerZ); ctx = canvas.getContext('2d');
#|      window.addEventListener('resize', onResize);
#|      if (window.ResizeObserver) { ro = new ResizeObserver(onResize); ro.observe(document.documentElement); }
#|    }
#|    canvas.style.zIndex = CFG.layerZ;
#|    [w, h] = fit(canvas, ctx);
#|    parts = Array.from({ length: Math.max(5, Math.round(cfg.density * quality)) }, () => spawn(true));
#|    startBg();
#|  }
#|
#|  // ───── святковий сплеск: конфеті/іскри від точки (додавання в кошик, промокод, виграш в апгрейдері) ─────
#|  function bFrame(ts) {
#|    bRaf = requestAnimationFrame(bFrame);
#|    const dt = Math.min((ts - bLast) / 1000 || 0.016, 0.05); bLast = ts;
#|    const W = window.innerWidth, H = window.innerHeight;
#|    bCtx.clearRect(0, 0, W, H);
#|    for (let i = bParts.length - 1; i >= 0; i--) {
#|      const o = bParts[i];
#|      o.life -= dt; if (o.life <= 0 || o.y > H + 40) { bParts.splice(i, 1); continue; }
#|      o.vy += 620 * dt; o.vx *= 0.992; o.x += o.vx * dt; o.y += o.vy * dt; o.rot += o.vr * dt;
#|      bCtx.globalAlpha = Math.min(1, o.life * 2.2);
#|      bCtx.save(); bCtx.translate(o.x, o.y); bCtx.rotate(o.rot); bCtx.fillStyle = o.color;
#|      if (o.shape === 0) bCtx.fillRect(-o.s / 2, -o.s / 4, o.s, o.s / 2);
#|      else { bCtx.beginPath(); bCtx.arc(0, 0, o.s / 3, 0, 6.283); bCtx.fill(); }
#|      bCtx.restore();
#|    }
#|    bCtx.globalAlpha = 1;
#|    if (!bParts.length) { cancelAnimationFrame(bRaf); bRaf = 0; bCtx.clearRect(0, 0, W, H); }
#|  }
#|  function burst(x, y, opts) {
#|    if (reduceMq.matches || document.hidden) return;
#|    opts = opts || {};
#|    if (!bCanvas) { bCanvas = makeCanvas('fxb', 120); bCtx = bCanvas.getContext('2d'); fit(bCanvas, bCtx); }
#|    const n = Math.min(CFG.burstMax - bParts.length, Math.round((opts.count || CFG.burstCount) * (lite ? 0.5 : 1)));
#|    const spread = opts.spread || 1, power = opts.power || 1;
#|    const acc = (getComputedStyle(document.documentElement).getPropertyValue('--accent') || '#FFD60A').trim();
#|    const pal = [acc, '#FFFFFF', COLORS[0], COLORS[3], COLORS[4], COLORS[2]];
#|    for (let i = 0; i < n; i++) {
#|      const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * spread, v = (160 + Math.random() * 380) * power;
#|      bParts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 14,
#|        s: 6 + Math.random() * 7, life: 0.7 + Math.random() * 0.8, color: pal[(Math.random() * pal.length) | 0], shape: Math.random() < 0.65 ? 0 : 1 });
#|    }
#|    if (!bRaf) { bLast = performance.now(); bRaf = requestAnimationFrame(bFrame); }
#|  }
#|
#|  // ───── життєвий цикл ─────
#|  document.addEventListener('visibilitychange', () => {
#|    if (document.hidden) { cancelAnimationFrame(raf); raf = 0; cancelAnimationFrame(bRaf); bRaf = 0; }
#|    else { startBg(); if (bParts.length && !bRaf) { bLast = performance.now(); bRaf = requestAnimationFrame(bFrame); } }
#|  });
#|  const onReduce = () => { if (reduceMq.matches) { stopBg(); bParts.length = 0; } else if (lastSettings) apply(lastSettings); };
#|  if (reduceMq.addEventListener) reduceMq.addEventListener('change', onReduce); else if (reduceMq.addListener) reduceMq.addListener(onReduce);
#|  if (lowPower()) document.addEventListener('DOMContentLoaded', () => setLite(true));
#|
#|  window.Effects = { apply, stop, burst, presets: Object.keys(PRESETS), config: CFG };
#|})();
#|@@END
#|@@FILE shopbot/webapp/admin.js
#|/* Адмін-панель власника магазину */
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  if (tg) { tg.ready(); tg.expand(); }
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const initData = () => (tg ? tg.initData : '');
#|  const fmtDate = ts => new Date(ts * 1000).toLocaleString('uk-UA', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
#|
#|  async function api(path, body) {
#|    const opts = { headers: { 'X-Init-Data': initData() } };
#|    if (body !== undefined) { opts.method = 'POST'; opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
#|    const r = await fetch('/api/admin/' + path, opts);
#|    if (r.status === 403 || r.status === 401) { forbidden(); throw new Error('forbidden'); }
#|    return r.json().catch(() => ({}));
#|  }
#|  async function upload(file) {
#|    const fd = new FormData(); fd.append('file', file);
#|    const r = await fetch('/api/admin/upload', { method: 'POST', headers: { 'X-Init-Data': initData() }, body: fd });
#|    return r.json();
#|  }
#|  function forbidden() { $('#main').innerHTML = '<div class="empty"><span class="big">🔒</span>Доступ лише для власника</div>'; }
#|  function toast(msg) {
#|    const el = $('#toast'); el.textContent = msg; el.classList.add('show');
#|    clearTimeout(toast.tm); toast.tm = setTimeout(() => el.classList.remove('show'), 2000);
#|  }
#|  const openSheet = html => { $('#sheetBody').innerHTML = `<div class="grab"></div>${html}`; $('#sheet').classList.remove('hidden'); };
#|  const closeSheet = () => $('#sheet').classList.add('hidden');
#|  $('.sheet-bg').addEventListener('click', closeSheet);
#|  const ask = msg => (tg && tg.showConfirm) ? new Promise(res => tg.showConfirm(msg, res)) : Promise.resolve(confirm(msg));
#|
#|  const TABS = [['dash', '📊 Огляд'], ['products', '📦 Товари'], ['orders', '🧾 Замовлення'], ['design', '🎨 Дизайн'], ['effects', '❄️ Ефекти'],
#|    ['vault', '💳 Vault'], ['arena', '🕹 Арена'], ['shop', '⚙️ Магазин'], ['bonus', '🎁 Бонуси'], ['game', '🎮 Ігри'], ['texts', '✏️ Тексти'], ['payments', '💳 Оплата'], ['promos', '🏷 Промокоди'], ['banners', '🖼 Банери'],
#|    ['users', '👥 Юзери'], ['broadcast', '📣 Розсилка'], ['more', '📜 Відгуки/Логи']];
#|  let tab = 'dash';
#|  const main = $('#main');
#|
#|  $('#tabs').innerHTML = TABS.map(([k, l]) => `<button class="pill" data-tab="${k}">${l}</button>`).join('');
#|  $('#tabs').addEventListener('click', e => { const b = e.target.closest('[data-tab]'); if (b) go(b.dataset.tab); });
#|
#|  function go(k) {
#|    tab = k;
#|    $$('#tabs .pill').forEach(b => b.classList.toggle('on', b.dataset.tab === k));
#|    main.innerHTML = '<div class="skel"></div>';
#|    ({ dash, products, orders, design: () => settingsTab('design'), effects: () => settingsTab('effects'), shop: () => settingsTab('shop'), bonus: () => settingsTab('bonus'), game: () => settingsTab('game'), upg: upgTab, vault: vaultTab, arena: () => settingsTab('arena'), texts, payments, promos, banners, users, broadcast, more }[k])();
#|  }
#|
#|  // ───────────── універсальна форма налаштувань ─────────────
#|  const EFFECTS = [['none', 'Вимкнено'], ['snow', '❄️ Сніг'], ['stars', '⭐ Зірки'], ['hearts', '💛 Серця'], ['coins', '🪙 Монети'], ['leaves', '🍂 Листя'],
#|    ['petals', '🌸 Пелюстки'], ['candy', '🍬 Солодощі'], ['halloween', '🎃 Хелловін'], ['gifts', '🎁 Подарунки'], ['confetti', '🎉 Конфеті'], ['bubbles', '🫧 Бульбашки'], ['sparkles', '✨ Іскри']];
#|  const DEFS = {
#|    design: [
#|      ['accent', 'Основний жовтий', 'color'], ['accent2', 'Другий (бурштин)', 'color'], ['ink', 'Колір тексту/кнопок', 'color'],
#|      ['bg_from', 'Фон: початок градієнта', 'color'], ['bg_to', 'Фон: кінець градієнта', 'color'],
#|      ['card_radius', 'Заокруглення карток (px)', 'number', { min: 4, max: 40 }], ['anim_bg', 'Анімований фон', 'toggle'],
#|      ['logo_emoji', 'Логотип (емодзі)', 'text'], ['logo', 'Логотип (картинка)', 'image'],
#|      ['show_adopt', 'Показувати вкладку Adopt Me', 'toggle'], ['show_mm2', 'Показувати вкладку MM2', 'toggle'],
#|      ['show_banners', 'Банери на головній', 'toggle'], ['show_hot', 'Блок «Гарячі пропозиції»', 'toggle'],
#|      ['show_reviews', 'Відгуки на головній', 'toggle'], ['show_faq', 'Блок FAQ', 'toggle'],
#|      ['show_stock_left', 'Показувати «Залишилось: N»', 'toggle'], ['show_sold', 'Показувати «Продано: N»', 'toggle'],
#|    ],
#|    effects: [
#|      ['effect_on', 'Ефект увімкнено', 'toggle'], ['effect', 'Тип ефекту', 'select', EFFECTS],
#|      ['effect_density', 'Кількість частинок (5–200)', 'number', { min: 5, max: 200 }],
#|      ['effect_speed', 'Швидкість (0.2–4)', 'number', { min: 0.2, max: 4, step: 0.1 }],
#|      ['effect_size', 'Розмір (0.4–3)', 'number', { min: 0.4, max: 3, step: 0.1 }],
#|      ['effect_opacity', 'Прозорість (0.1–1)', 'number', { min: 0.1, max: 1, step: 0.05 }],
#|      ['effect_color', 'Колір (для снігу/бульбашок)', 'color'], ['effect_emoji', 'Свої емодзі (напр. 🐾🔪💛)', 'text'],
#|    ],
#|    game: [
#|      ['eng_on', 'Ігровий центр увімкнено', 'toggle'], ['eng_tz', 'Часовий пояс (зсув від UTC, год)', 'number'],
#|      ['eng_coin_mult', 'Множник монетних нагород (баланс економіки)', 'number', { min: 0, step: 0.1 }], ['eng_xp_mult', 'Множник XP', 'number', { min: 0, step: 0.1 }],
#|      ['eng_spin_cd_h', 'Безкоштовна крутка раз на N годин', 'number', { min: 0 }], ['eng_spin_ticket_cost', 'Ціна додаткової крутки, квитків', 'number', { min: 1 }],
#|      ['eng_loot_weights', 'Шанси лут-боксу (JSON: common/rare/epic/legendary/mythic)', 'text'],
#|      ['eng_energy_max', 'Макс. енергії', 'number', { min: 1 }], ['eng_energy_regen_min', '1 енергія за N хвилин', 'number', { min: 1 }],
#|      ['eng_game_base', 'База нагороди міні-ігор (монети)', 'number', { min: 1 }], ['eng_game_daily_cap', 'Денний ліміт монет з міні-ігор', 'number', { min: 0 }],
#|      ['eng_checkin_coins', 'Монети за відмітку (база)', 'number', { min: 0 }], ['eng_shield_cost', 'Ціна щита серії, монет', 'number', { min: 0 }], ['eng_shield_max', 'Макс. щитів', 'number', { min: 0 }],
#|      ['eng_order_coin_rate', 'Монет за 1 одиницю суми замовлення', 'number', { min: 0, step: 0.1 }], ['eng_order_xp', 'XP за оплачене замовлення', 'number', { min: 0 }],
#|      ['eng_coin_promo_cost', 'Обмін: ціна промокоду-знижки, монет', 'number', { min: 1 }], ['eng_coin_promo_percent', 'Обмін: знижка, %', 'number', { min: 0, max: 90 }],
#|      ['eng_promo_percent', 'Мікро-знижка з лут-боксу, %', 'number', { min: 0, max: 90 }], ['eng_promo_days', 'Термін дії промокодів з гри, днів', 'number', { min: 1 }],
#|      ['eng_feed_on', 'Стрічка дропів увімкнена', 'toggle'], ['eng_feed_names', 'Імена в стрічці: mask / show / hide', 'text'], ['eng_feed_min_coins', 'Мін. виграш для стрічки', 'number', { min: 0 }],
#|      ['eng_event_on', 'Івент увімкнено', 'toggle'], ['eng_event_name', 'Назва івенту', 'text'], ['eng_event_xp', 'Івент: множник XP', 'number', { min: 1, step: 0.1 }],
#|      ['eng_event_luck', 'Івент: бонус удачі (0.5 = +50%)', 'number', { min: 0, step: 0.1 }], ['eng_event_until', 'Івент до (unix-час, 0 = без обмеження)', 'number', { min: 0 }],
#|      ['eng_lucky_from', 'Щасливі години: від (0–23)', 'number', { min: 0, max: 23 }], ['eng_lucky_to', 'Щасливі години: до (0–23; рівні = вимк.)', 'number', { min: 0, max: 23 }],
#|    ],
#|    bonus: [
#|      ['vip_on', 'VIP / постійний покупець: автознижка', 'toggle'], ['vip_percent', 'VIP-знижка, %', 'number', { min: 0, max: 90, step: 0.5 }],
#|      ['vip_spent', 'VIP від суми витрат (0 = не враховувати)', 'number', { min: 0 }], ['vip_orders', 'VIP від кількості виконаних замовлень (0 = не враховувати)', 'number', { min: 0 }],
#|      ['daily_on', 'Щоденний бонус увімкнено', 'toggle'], ['daily_name', 'Назва бонусу (якщо без товару)', 'text'],
#|      ['daily_product_id', 'ID товару-бонусу (0 = звичайний бонус)', 'number', { min: 0 }], ['daily_value', 'Вартість бонусу в інвентарі (розмір)', 'number', { min: 0 }],
#|      ['ref_on', 'Реферальна програма', 'toggle'], ['ref_percent', 'Нагорода за першу покупку друга: промокод, %', 'number', { min: 0, max: 90 }],
#|      ['restock_on', 'Сповіщення «Повідомити про появу»', 'toggle'],
#|    ],
#|    upg: [
#|      ['upg_on', 'Апгрейдер відкритий', 'toggle'], ['upg_edge', 'Комісія гри, % (більше → складніше виграти)', 'number', { min: 0, max: 90 }],
#|      ['upg_max_chance', 'Максимальний шанс, %', 'number', { min: 1, max: 95 }], ['upg_min_chance', 'Мінімальний шанс, %', 'number', { min: 0.1, max: 50, step: 0.1 }],
#|      ['upg_min_mult', 'Мін. множник (ціль/ставка)', 'number', { min: 1, step: 0.1 }], ['upg_max_mult', 'Макс. множник', 'number', { min: 2 }],
#|      ['upg_max_items', 'Макс. предметів у ставці', 'number', { min: 1, max: 20 }], ['upg_daily_limit', 'Ліміт апгрейдів на добу (0 = без ліміту)', 'number', { min: 0 }],
#|      ['upg_age_gate', 'Підтвердження 18+ перед грою', 'toggle'], ['upg_wd_enabled', 'Дозволити вивід предметів у гру', 'toggle'],
#|      ['upg_notify_value', 'Сповіщати мене про виграші від (сума)', 'number', { min: 0 }],
#|      ['upg_heat_step', 'ЖАР: кожна перемога за добу множить шанс на (1 − X). Напр. 0.2', 'number', { min: 0, max: 0.9, step: 0.05 }],
#|      ['upg_win_cap', 'Макс. перемог на добу (0 = без ліміту)', 'number', { min: 0 }],
#|      ['upg_big_tax', 'Коеф. шансу для множників > ×10 (1 = без штрафу, 0.75 = −25%)', 'number', { min: 0.1, max: 1, step: 0.05 }],
#|    ],
#|    arena: [
#|      ['vault_on', 'Гаманець / карта RKIFY Pay увімкнено', 'toggle'], ['topup_min', 'Поповнення: мінімум', 'number', { min: 1 }], ['topup_max', 'Поповнення: максимум', 'number', { min: 1 }],
#|      ['wd_min', 'Виведення: мінімум', 'number', { min: 1 }], ['wd_fee', 'Виведення: комісія, %', 'number', { min: 0, max: 50, step: 0.5 }],
#|      ['tr_min', 'Перекази: мінімум', 'number', { min: 1 }], ['tr_max', 'Перекази: максимум', 'number', { min: 1 }], ['tr_fee', 'Перекази: комісія, %', 'number', { min: 0, max: 50, step: 0.5 }],
#|      ['mk_on', 'Маркетплейс увімкнено', 'toggle'], ['mk_premod', 'Оголошення спершу на модерацію', 'toggle'], ['mk_fee', 'Маркет: комісія з продавця, %', 'number', { min: 0, max: 50, step: 0.5 }],
#|      ['mk_min_price', 'Маркет: мін. ціна', 'number', { min: 1 }], ['mk_max_price', 'Маркет: макс. ціна', 'number', { min: 1 }], ['mk_max_listings', 'Макс. активних оголошень на гравця', 'number', { min: 1 }],
#|      ['mk_auto_hours', 'Авто-завершення/повернення угоди через (год)', 'number', { min: 1 }], ['mk_shop_nick', 'Твій нік у Roblox (куди передають предмети на викуп)', 'text'],
#|      ['qs_on', 'Швидкий викуп увімкнено', 'toggle'], ['qs_rate_wallet', 'Викуп на баланс ₴: % від ціни товару', 'number', { min: 1, max: 100 }],
#|      ['qs_rate_coins', 'Викуп монетами: % від ціни', 'number', { min: 1, max: 100 }], ['qs_coins_per_uah', 'Скільки 🪙 за 1 ₴ ціни (при викупі монетами)', 'number', { min: 0.1, step: 0.1 }], ['qs_max_open', 'Макс. відкритих заявок на викуп', 'number', { min: 1 }],
#|      ['ar_on', 'Арена (ігри) увімкнена', 'toggle'], ['ar_min_bet', 'Мін. ставка 🪙', 'number', { min: 1 }], ['ar_max_bet', 'Макс. ставка 🪙', 'number', { min: 1 }],
#|      ['ar_daily_cap', 'Ліміт чистого виграшу в іграх на добу 🪙', 'number', { min: 0 }], ['ar_pass_price', 'Ціна Premium батл-пасу 🪙', 'number', { min: 0 }], ['ar_season', 'ID сезону батл-пасу (змінюй = новий сезон)', 'text'],
#|      ['ar_jp_round', 'Джекпот: тривалість раунду, сек', 'number', { min: 30 }], ['ar_zoo_slots', 'Зоопарк: місць', 'number', { min: 1 }], ['ar_zoo_hours', 'Зоопарк: макс. накопичення, год', 'number', { min: 1 }],
#|      ['ar_gift_max', 'Подарунки монет: ліміт на добу', 'number', { min: 10 }], ['ar_raffle_max', 'Лотерея: макс. квитків на гравця', 'number', { min: 1 }],
#|    ],
#|    shop: [
#|      ['shop_open', 'Магазин відкритий', 'toggle'], ['lang_uk_on', 'Українська мова доступна', 'toggle'], ['lang_ru_on', 'Російська мова доступна', 'toggle'],
#|      ['sub_check_on', 'Обовʼязкова підписка на канали/ботів', 'toggle'], ['shop_name', 'Назва магазину', 'text'],
#|      ['support_username', 'Юз підтримки (видно всім)', 'text'], ['currency', 'Валюта (символ)', 'text'],
#|      ['default_lang', 'Мова за замовчуванням', 'select', [['uk', 'Українська'], ['ru', 'Русский']]],
#|      ['min_order', 'Мінімальна сума замовлення', 'number', { min: 0 }], ['max_cart_items', 'Макс. штук одного товару в кошику', 'number', { min: 1 }],
#|      ['payment_timeout_min', 'Автоскасування неоплаченого (хв, 0 = вимк.)', 'number', { min: 0 }],
#|      ['announcement_on', 'Показувати оголошення зверху', 'toggle'], ['channel', 'Посилання на канал (необовʼязково)', 'text'],
#|      ['welcome_photo', 'Фото для привітання в боті', 'image'],
#|    ],
#|  };
#|  const PRESETS = [
#|    ['🎄 Новий рік', { effect_on: '1', effect: 'snow', effect_emoji: '', effect_color: '#FFFFFF', effect_density: '70' }],
#|    ['🎃 Хелловін', { effect_on: '1', effect: 'halloween', effect_emoji: '', effect_density: '35' }],
#|    ['💛 14 лютого', { effect_on: '1', effect: 'hearts', effect_emoji: '', effect_density: '35' }],
#|    ['🌸 Весна', { effect_on: '1', effect: 'petals', effect_emoji: '', effect_density: '40' }],
#|    ['🎉 Свято', { effect_on: '1', effect: 'confetti', effect_emoji: '', effect_density: '80' }],
#|    ['🐾 Adopt Me', { effect_on: '1', effect: 'stars', effect_emoji: '🐾💛', effect_density: '35' }],
#|    ['🔪 MM2', { effect_on: '1', effect: 'sparkles', effect_emoji: '', effect_density: '45' }],
#|  ];
#|
#|  function fieldHTML([key, label, type, opt], v) {
#|    if (type === 'toggle') return `<label class="switch"><span>${esc(label)}</span><input type="checkbox" data-k="${key}" ${v === '1' ? 'checked' : ''}></label>`;
#|    let input;
#|    if (type === 'select') input = `<select class="select" data-k="${key}">${opt.map(([a, b]) => `<option value="${a}" ${a === v ? 'selected' : ''}>${esc(b)}</option>`).join('')}</select>`;
#|    else if (type === 'color') input = `<input class="input color" type="color" data-k="${key}" value="${esc(v || '#000000')}">`;
#|    else if (type === 'number') input = `<input class="input" type="number" data-k="${key}" value="${esc(v)}" ${Object.entries(opt || {}).map(([a, b]) => `${a}="${b}"`).join(' ')} step="${(opt && opt.step) || 1}">`;
#|    else if (type === 'image') input = `<div class="upl">${v ? `<img src="${esc(v)}" alt="">` : ''}<input class="input" data-k="${key}" value="${esc(v)}" placeholder="URL або завантаж файл"><label class="btn btn-sm btn-dark">⬆<input type="file" accept="image/*" data-upl="${key}" hidden></label></div>`;
#|    else input = `<input class="input" data-k="${key}" value="${esc(v)}">`;
#|    return `<div class="field"><label>${esc(label)}</label>${input}</div>`;
#|  }
#|
#|  async function settingsTab(group) {
#|    const s = await api('settings');
#|    const defs = DEFS[group];
#|    let html = '';
#|    if (group === 'effects') {
#|      html += `<div class="panel"><h3>Швидкі режими свят</h3><div class="pills" style="flex-wrap:wrap">${PRESETS.map(([n], i) => `<button class="pill" data-preset="${i}">${n}</button>`).join('')}</div>
#|        <p class="muted">Ефект одразу видно тут і у всіх користувачів після збереження.</p></div>`;
#|    }
#|    html += `<div class="panel" id="form">${defs.map(d => fieldHTML(d, s[d[0]])).join('')}
#|      <button class="btn btn-buy btn-block" id="saveSet">💾 Зберегти</button></div>`;
#|    if (group === 'shop') html += `<div class="panel"><h3>Контакт для покупців</h3><p class="muted">${s.support_username ? `Користувачі бачать <b>${esc(s.support_username)}</b> у профілі, на головній та в боті.` : 'Юз підтримки порожній — кнопки підтримки приховано.'}</p></div>
#|      <div class="panel"><h3>💾 Бекап налаштувань</h3><div class="inline"><button class="btn btn-sm btn-ghost" id="expSet">⬇ Експорт JSON</button><button class="btn btn-sm btn-ghost" id="impSet">⬆ Імпорт JSON</button></div></div>`;
#|    main.innerHTML = html;
#|    const collect = () => {
#|      const v = {};
#|      $$('#form [data-k]').forEach(el => { v[el.dataset.k] = el.type === 'checkbox' ? (el.checked ? '1' : '0') : el.value; });
#|      return v;
#|    };
#|    if (group === 'effects') {
#|      const preview = () => window.Effects.apply({ ...s, ...collect() });
#|      $('#form').addEventListener('input', preview); preview();
#|      main.onclick = e => {
#|        const b = e.target.closest('[data-preset]'); if (!b) return;
#|        Object.entries(PRESETS[+b.dataset.preset][1]).forEach(([k, v]) => {
#|          const el = $(`#form [data-k=${k}]`); if (!el) return;
#|          if (el.type === 'checkbox') el.checked = v === '1'; else el.value = v;
#|        });
#|        preview();
#|      };
#|    } else window.Effects.stop();
#|    main.onchange = async e => {
#|      const f = e.target.closest('[data-upl]'); if (!f || !f.files[0]) return;
#|      const r = await upload(f.files[0]);
#|      if (r.ok) { $(`#form [data-k=${f.dataset.upl}]`).value = r.url; toast('Завантажено — натисни «Зберегти»'); } else toast('Помилка завантаження');
#|    };
#|    if (group === 'shop') {
#|      subEditor(s);
#|      // UK і RU не можуть бути вимкнені одночасно
#|      $('#form').addEventListener('change', e => {
#|        const k = e.target.dataset && e.target.dataset.k;
#|        if (k !== 'lang_uk_on' && k !== 'lang_ru_on') return;
#|        const uk = $('#form [data-k=lang_uk_on]'), ru = $('#form [data-k=lang_ru_on]');
#|        if (!uk.checked && !ru.checked) { e.target.checked = true; toast('Хоча б одна мова має бути увімкнена'); }
#|      });
#|      $('#expSet').onclick = async () => {
#|        const r = await fetch('/api/admin/export/settings', { headers: { 'X-Init-Data': initData() } });
#|        const a = document.createElement('a'); a.href = URL.createObjectURL(await r.blob()); a.download = 'settings.json'; a.click();
#|      };
#|      $('#impSet').onclick = () => {
#|        openSheet(`<h2>Імпорт налаштувань (JSON)</h2><p class="muted">Встав вміст файлу settings.json з експорту.</p><textarea class="textarea" id="impS" style="min-height:160px"></textarea><button class="btn btn-block" id="impSGo" style="margin-top:10px">Імпортувати</button>`);
#|        $('#impSGo').onclick = async () => {
#|          let data; try { data = JSON.parse($('#impS').value); } catch (e) { return toast('Невірний JSON'); }
#|          if (!(await ask('Перезаписати поточні налаштування?'))) return;
#|          const r = await api('import/settings', { data });
#|          toast(r.ok ? `Імпортовано: ${r.settings} налашт., ${r.texts} текстів` : 'Помилка формату'); closeSheet(); if (r.ok) settingsTab('shop');
#|        };
#|      };
#|    }
#|    $('#saveSet').addEventListener('click', async () => {
#|      const r = await api('settings', { values: collect() });
#|      toast(r.ok ? 'Збережено ✅' : 'Помилка');
#|      if (r.ok && r.values && ('lang_uk_on' in r.values || 'default_lang' in r.values)) settingsTab(group);   // показати значення, виправлені сервером
#|    });
#|  }
#|
#|  // редактор списку каналів/ботів для обовʼязкової підписки
#|  function subEditor(s) {
#|    let chans = [];
#|    try { chans = JSON.parse(s.sub_channels || '[]'); } catch (e) { chans = []; }
#|    main.insertAdjacentHTML('beforeend', `<div class="panel" id="subBox"><h3>🔔 Обовʼязкова підписка</h3>
#|      <p class="muted">Канали з chat_id (@channel або -100…) перевіряються через Telegram (бот має бути адміном каналу). Боти й посилання без chat_id — підтвердження кнопкою «Перевірити». Вмикається перемикачем вище.</p>
#|      <div id="scList"></div><div class="inline"><button class="btn btn-sm btn-ghost" id="scAdd">＋ Додати</button></div>
#|      <button class="btn btn-buy btn-block" id="scSave" style="margin-top:10px">💾 Зберегти підписку</button></div>`);
#|    const draw = () => {
#|      $('#scList').innerHTML = chans.map((c, i) => `<div class="panel"><div class="field"><label>Назва кнопки</label><input class="input" data-sc="title" data-i="${i}" value="${esc(c.title)}"></div>
#|        <div class="field"><label>Посилання (https://t.me/…)</label><input class="input" data-sc="url" data-i="${i}" value="${esc(c.url)}"></div>
#|        <div class="field"><label>chat_id (@channel або -100…, порожньо для ботів)</label><input class="input" data-sc="chat_id" data-i="${i}" value="${esc(c.chat_id)}"></div>
#|        <button class="ibtn red" data-scdel="${i}">🗑 Видалити</button></div>`).join('') || '<span class="muted">Список порожній</span>';
#|    };
#|    draw();
#|    const guess = url => {      // @username з посилання (крім приватних /c/ та інвайтів +…)
#|      const m = String(url).trim().match(/^(?:https?:\/\/)?(?:t|telegram)\.me\/([A-Za-z][A-Za-z0-9_]{3,31})(?:[/?#]|$)/i) || String(url).trim().match(/^@([A-Za-z][A-Za-z0-9_]{3,31})$/);
#|      return m && !/bot$/i.test(m[1]) && !['joinchat', 'addstickers', 'share', 'proxy', 'c', 's'].includes(m[1].toLowerCase()) ? '@' + m[1] : '';
#|    };
#|    $('#subBox').addEventListener('input', e => {
#|      const el = e.target.closest('[data-sc]'); if (!el) return;
#|      const c = chans[+el.dataset.i]; c[el.dataset.sc] = el.value;
#|      if (el.dataset.sc === 'url' && !c.chat_id_manual) { c.chat_id = guess(el.value); const f = $(`[data-sc=chat_id][data-i="${el.dataset.i}"]`); if (f) f.value = c.chat_id; }
#|      if (el.dataset.sc === 'chat_id') c.chat_id_manual = true;
#|    });
#|    $('#subBox').addEventListener('click', e => { const d = e.target.closest('[data-scdel]'); if (d) { chans.splice(+d.dataset.scdel, 1); draw(); } });
#|    $('#scAdd').onclick = () => { chans.push({ title: '', url: '', chat_id: '' }); draw(); };
#|    $('#scSave').onclick = async () => {
#|      const r = await api('settings', { values: { sub_channels: JSON.stringify(chans) } });
#|      toast(r.ok ? 'Збережено ✅' : 'Помилка: перевір посилання'); if (r.ok) settingsTab('shop');
#|    };
#|  }
#|
#|  // ───────────── огляд ─────────────
#|  async function dash() {
#|    window.Effects.stop();
#|    const s = await api('stats'), set = await api('settings'), cur = set.currency || '₴';
#|    const st = s.by_status || {};
#|    const max = Math.max(1, ...s.days.map(d => d.sum));
#|    main.innerHTML = `<div class="kpis">
#|      <div class="kpi"><b>${s.revenue} ${cur}</b><span>Дохід всього</span></div>
#|      <div class="kpi"><b>${s.revenue_today} ${cur}</b><span>За добу</span></div>
#|      <div class="kpi"><b>${s.revenue_week} ${cur}</b><span>За тиждень</span></div>
#|      <div class="kpi"><b>${s.orders}</b><span>Замовлень</span></div>
#|      <div class="kpi"><b>${s.users}</b><span>Користувачів (+${s.users_today})</span></div>
#|      <div class="kpi"><b>${s.products}</b><span>Товарів (немає: ${s.out_of_stock})</span></div></div>
#|      <div class="panel" style="margin-top:12px"><h3>Продажі за 7 днів</h3><div class="bars">${s.days.map(d => `<div><span>${d.sum || ''}</span><i style="height:${Math.max(3, d.sum / max * 90)}%"></i></div>`).join('')}</div></div>
#|      <div class="panel"><h3>Статуси замовлень</h3>${['new', 'checking', 'paid', 'done', 'rejected', 'cancelled'].map(k => `<div class="kv"><span>${statusName(k)}</span><b>${st[k] || 0}</b></div>`).join('')}</div>
#|      <div class="panel"><h3>Топ товарів</h3>${s.top.map((p, i) => `<div class="kv"><span>${i + 1}. ${esc(p.name)}</span><b>${p.sold} шт. · 👁 ${p.views}</b></div>`).join('') || '—'}</div>
#|      <div class="panel"><h3>Швидкі дії</h3><div class="inline">
#|        <button class="btn btn-sm ${set.shop_open === '1' ? 'btn-ghost' : 'btn-dark'}" id="toggleShop">${set.shop_open === '1' ? '🔴 Закрити магазин' : '🟢 Відкрити магазин'}</button>
#|        <a class="btn btn-sm btn-ghost" id="expOrders" href="#">⬇ CSV замовлень</a><a class="btn btn-sm btn-ghost" id="expProducts" href="#">⬇ JSON товарів</a></div></div>`;
#|    $('#toggleShop').onclick = async () => { await api('settings', { values: { shop_open: set.shop_open === '1' ? '0' : '1' } }); dash(); };
#|    const dl = (id, path, name) => $(id).addEventListener('click', async e => {
#|      e.preventDefault();
#|      const r = await fetch('/api/admin/' + path, { headers: { 'X-Init-Data': initData() } });
#|      const a = document.createElement('a'); a.href = URL.createObjectURL(await r.blob()); a.download = name; a.click();
#|    });
#|    dl('#expOrders', 'export/orders', 'orders.csv'); dl('#expProducts', 'export/products', 'products.json');
#|  }
#|
#|  const NEXT = { new: ['checking', 'paid', 'rejected', 'cancelled'], checking: ['paid', 'rejected', 'cancelled'], paid: ['done', 'checking', 'rejected', 'cancelled'],
#|    done: ['rejected', 'cancelled'], rejected: ['checking', 'paid'], cancelled: ['checking', 'paid'] };
#|  const STATUS = { new: 'Очікує оплати', checking: 'Перевірка чека', paid: 'Оплачено', done: 'Видано', rejected: 'Відхилено', cancelled: 'Скасовано' };
#|  const statusName = k => STATUS[k] || k;
#|
#|  // ───────────── товари ─────────────
#|  const CATS = { adopt: [['pet', 'Пет'], ['potion', 'Зілля'], ['egg', 'Яйце'], ['vehicle', 'Транспорт'], ['toy', 'Іграшка'], ['other', 'Інше']],
#|    mm2: [['knife', 'Ніж'], ['gun', 'Пістолет'], ['set', 'Набір'], ['bundle', 'Бандл'], ['other', 'Інше']] };
#|  const RARS = { adopt: ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary'], mm2: ['common', 'uncommon', 'rare', 'legendary', 'godly', 'ancient', 'vintage', 'chroma', 'unique'] };
#|  const pf = { game: '', q: '' };
#|  let selected = new Set(), productCache = [];
#|
#|  async function products() {
#|    window.Effects.stop();
#|    const r = await api(`products?game=${pf.game}&q=${encodeURIComponent(pf.q)}`);
#|    productCache = r.items || [];
#|    selected = new Set();
#|    main.innerHTML = `<div class="searchbar"><input class="input" id="pq" placeholder="Пошук…" value="${esc(pf.q)}"><button class="btn btn-dark" id="newP">＋</button></div>
#|      <div class="pills">${[['', 'Усі'], ['adopt', 'Adopt Me'], ['mm2', 'MM2']].map(([k, l]) => `<button class="pill ${pf.game === k ? 'on' : ''}" data-g="${k}">${l}</button>`).join('')}
#|      <button class="pill" id="impP">⬆ Імпорт</button></div>
#|      <div id="bulk"></div><div class="muted" style="margin-bottom:8px">Всього: ${r.total}</div>
#|      ${productCache.map(rowHTML).join('') || '<div class="empty"><span class="big">📦</span>Товарів немає</div>'}`;
#|    $('#pq').addEventListener('input', e => { pf.q = e.target.value; clearTimeout(products.tm); products.tm = setTimeout(products, 350); });
#|    $('#newP').onclick = () => productForm();
#|    $('#impP').onclick = importProducts;
#|    $$('[data-g]').forEach(b => b.onclick = () => { pf.game = b.dataset.g; products(); });
#|  }
#|
#|  function rowHTML(p) {
#|    const img = p.photo && (p.photo.startsWith('/') || p.photo.startsWith('http')) ? `<img src="${esc(p.photo)}" alt="">` : '📦';
#|    return `<div class="arow" style="${p.active ? '' : 'opacity:.55'}"><input type="checkbox" data-sel="${p.id}">
#|      <div class="th" data-edit="${p.id}">${img}</div>
#|      <div class="mid"><b data-edit="${p.id}">${esc(p.name)}</b><span class="muted">${p.game === 'adopt' ? 'Adopt' : 'MM2'} · ${esc(p.rarity)} · продано ${p.sold}</span>
#|        <div class="inline"><input class="mini" type="number" value="${p.price}" data-q="price" data-id="${p.id}" title="Ціна"><input class="mini" type="number" value="${p.stock}" data-q="stock" data-id="${p.id}" title="Наявність (-1 = безліміт)">
#|        <button class="ibtn ${p.active ? 'on' : ''}" data-tg="active" data-id="${p.id}" data-v="${p.active}">👁</button>
#|        <button class="ibtn ${p.hot ? 'on' : ''}" data-tg="hot" data-id="${p.id}" data-v="${p.hot}">🔥</button>
#|        <button class="ibtn" data-dup="${p.id}">⧉</button><button class="ibtn red" data-del="${p.id}">🗑</button></div></div></div>`;
#|  }
#|
#|  main.addEventListener('change', async e => {
#|    const q = e.target.closest('[data-q]');
#|    if (q) { const r = await api('product/quick', { id: +q.dataset.id, field: q.dataset.q, value: q.value }); toast(r.ok ? 'Збережено' : 'Помилка'); return; }
#|    const sel = e.target.closest('[data-sel]');
#|    if (sel) { sel.checked ? selected.add(+sel.dataset.sel) : selected.delete(+sel.dataset.sel); renderBulk(); }
#|  });
#|  main.addEventListener('click', async e => {
#|    const ed = e.target.closest('[data-edit]'); if (ed) { productForm(productCache.find(p => p.id === +ed.dataset.edit)); return; }
#|    const tgl = e.target.closest('[data-tg]');
#|    if (tgl) { await api('product/quick', { id: +tgl.dataset.id, field: tgl.dataset.tg, value: +tgl.dataset.v ? 0 : 1 }); products(); return; }
#|    const dup = e.target.closest('[data-dup]'); if (dup) { await api('product/dup', { id: +dup.dataset.dup }); toast('Копію створено'); products(); return; }
#|    const del = e.target.closest('[data-del]');
#|    if (del && await ask('Видалити товар?')) { await api('product/delete', { id: +del.dataset.del }); products(); }
#|  });
#|
#|  function renderBulk() {
#|    const b = $('#bulk'); if (!b) return;
#|    if (!selected.size) { b.innerHTML = ''; return; }
#|    b.innerHTML = `<div class="bulk"><b style="color:var(--accent);align-self:center">Вибрано: ${selected.size}</b>
#|      <button data-bulk="activate">Показати</button><button data-bulk="deactivate">Сховати</button><button data-bulk="hot">🔥 Хіт</button>
#|      <button data-bulk="stock">Склад…</button><button data-bulk="price_pct">Ціна %…</button><button data-bulk="delete">Видалити</button></div>`;
#|    $$('[data-bulk]', b).forEach(x => x.onclick = async () => {
#|      const action = x.dataset.bulk; let value;
#|      if (action === 'stock') { value = prompt('Нова кількість (-1 = безліміт):'); if (value === null) return; }
#|      if (action === 'price_pct') { value = prompt('Змінити ціну на % (напр. 10 або -15):'); if (value === null) return; }
#|      if (action === 'delete' && !(await ask('Видалити вибрані?'))) return;
#|      await api('products/bulk', { ids: [...selected], action, value }); toast('Готово'); products();
#|    });
#|  }
#|
#|  function productForm(p) {
#|    p = p || { game: pf.game || 'adopt', category: 'pet', rarity: 'common', variant: 'normal', price: 0, old_price: 0, stock: 1, active: 1, hot: 0, fly: 0, ride: 0, sort: 0, name: '', desc_uk: '', desc_ru: '', photo: '' };
#|    const draw = () => {
#|      const g = $('#pgame').value;
#|      $('#pcat').innerHTML = CATS[g].map(([k, l]) => `<option value="${k}" ${p.category === k ? 'selected' : ''}>${l}</option>`).join('');
#|      $('#prar').innerHTML = RARS[g].map(k => `<option value="${k}" ${p.rarity === k ? 'selected' : ''}>${k}</option>`).join('');
#|    };
#|    openSheet(`<h2>${p.id ? 'Редагувати товар' : 'Новий товар'}</h2>
#|      <div class="two"><div class="field"><label>Гра</label><select class="select" id="pgame"><option value="adopt" ${p.game === 'adopt' ? 'selected' : ''}>Adopt Me</option><option value="mm2" ${p.game === 'mm2' ? 'selected' : ''}>MM2</option></select></div>
#|      <div class="field"><label>Категорія</label><select class="select" id="pcat"></select></div></div>
#|      <div class="field"><label>Назва</label><input class="input" id="pname" value="${esc(p.name)}"></div>
#|      <div class="field"><label>Опис (українською)</label><textarea class="textarea" id="pdu">${esc(p.desc_uk)}</textarea></div>
#|      <div class="field"><label>Опис (російською)</label><textarea class="textarea" id="pdr">${esc(p.desc_ru)}</textarea></div>
#|      <div class="three"><div class="field"><label>Ціна</label><input class="input" type="number" id="pprice" value="${p.price}"></div>
#|      <div class="field"><label>Стара ціна</label><input class="input" type="number" id="pold" value="${p.old_price}"></div>
#|      <div class="field"><label>Наявність</label><input class="input" type="number" id="pstock" value="${p.stock}"></div></div>
#|      <div class="two"><div class="field"><label>Рідкість</label><select class="select" id="prar"></select></div>
#|      <div class="field"><label>Версія (Adopt Me)</label><select class="select" id="pvar">${[['normal', 'Звичайний'], ['neon', 'Neon'], ['mega', 'Mega Neon']].map(([k, l]) => `<option value="${k}" ${p.variant === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div></div>
#|      <label class="switch"><span>Fly</span><input type="checkbox" id="pfly" ${p.fly ? 'checked' : ''}></label>
#|      <label class="switch"><span>Ride</span><input type="checkbox" id="pride" ${p.ride ? 'checked' : ''}></label>
#|      <label class="switch"><span>🔥 Хіт (на головній)</span><input type="checkbox" id="photf" ${p.hot ? 'checked' : ''}></label>
#|      <label class="switch"><span>Показувати в каталозі</span><input type="checkbox" id="pact" ${p.active ? 'checked' : ''}></label>
#|      <div class="field" style="margin-top:10px"><label>Порядок сортування (менше — вище)</label><input class="input" type="number" id="psort" value="${p.sort}"></div>
#|      <div class="field"><label>Фото</label><div class="upl">${p.photo ? `<img id="pprev" src="${esc(p.photo)}" alt="">` : '<img id="pprev" hidden alt="">'}
#|        <input class="input" id="pphoto" value="${esc(p.photo)}" placeholder="URL або завантаж"><label class="btn btn-sm btn-dark">⬆<input type="file" accept="image/*" id="pfile" hidden></label></div></div>
#|      <button class="btn btn-buy btn-block" id="psave">💾 Зберегти</button>`);
#|    draw(); $('#pgame').onchange = () => { p.category = ''; p.rarity = ''; draw(); };
#|    $('#pfile').onchange = async e => {
#|      const r = await upload(e.target.files[0]);
#|      if (r.ok) { $('#pphoto').value = r.url; $('#pprev').src = r.url; $('#pprev').hidden = false; toast('Фото завантажено'); } else toast('Помилка завантаження');
#|    };
#|    $('#psave').onclick = async () => {
#|      const data = { id: p.id, game: $('#pgame').value, category: $('#pcat').value, name: $('#pname').value.trim(), desc_uk: $('#pdu').value, desc_ru: $('#pdr').value,
#|        price: $('#pprice').value, old_price: $('#pold').value, stock: $('#pstock').value, rarity: $('#prar').value, variant: $('#pvar').value,
#|        fly: $('#pfly').checked ? 1 : 0, ride: $('#pride').checked ? 1 : 0, hot: $('#photf').checked ? 1 : 0, active: $('#pact').checked ? 1 : 0,
#|        sort: $('#psort').value, photo: $('#pphoto').value.trim() };
#|      const r = await api('product', data);
#|      if (r.ok) { closeSheet(); toast('Збережено ✅'); products(); } else toast('Заповни назву та гру');
#|    };
#|  }
#|
#|  function importProducts() {
#|    openSheet(`<h2>Імпорт товарів (JSON)</h2><p class="muted">Встав масив товарів у форматі експорту.</p><textarea class="textarea" id="impt" style="min-height:160px"></textarea><button class="btn btn-block" id="impGo" style="margin-top:10px">Імпортувати</button>`);
#|    $('#impGo').onclick = async () => {
#|      try { const items = JSON.parse($('#impt').value); const r = await api('import/products', { items }); toast(`Імпортовано: ${r.count}`); closeSheet(); products(); } catch (e) { toast('Невірний JSON'); }
#|    };
#|  }
#|
#|  // ───────────── замовлення ─────────────
#|  let ofilter = '', oq = '';
#|  async function orders() {
#|    window.Effects.stop();
#|    const list = await api(`orders?status=${ofilter}&q=${encodeURIComponent(oq)}`);
#|    main.innerHTML = `<div class="searchbar"><input class="input" id="oq" placeholder="№, нік, @юзер…" value="${esc(oq)}"></div>
#|      <div class="pills"><button class="pill ${ofilter === '' ? 'on' : ''}" data-of="">Усі</button>${Object.entries(STATUS).map(([k, l]) => `<button class="pill ${ofilter === k ? 'on' : ''}" data-of="${k}">${l}</button>`).join('')}</div>
#|      ${(Array.isArray(list) ? list : []).map(o => `<div class="panel"><div style="display:flex;justify-content:space-between"><b>№${o.id}</b><span class="status ${o.status}">${statusName(o.status)}</span></div>
#|        <div class="muted">${fmtDate(o.created)} · ${esc(o.source)} · ${esc(o.payment_title)}</div>
#|        <div style="margin:8px 0">${o.items.map(i => `• ${esc(i.name)} ×${i.qty} — ${i.price * i.qty}`).join('<br>')}</div>
#|        <div class="kv"><span>Roblox нік</span><b>${esc(o.roblox_nick)}</b></div>
#|        <div class="kv"><span>Клієнт</span><a href="tg://user?id=${o.user_id}">${esc(o.first_name || o.user_id)}${o.username ? ' @' + esc(o.username) : ''}</a></div>
#|        ${o.comment ? `<div class="kv"><span>Коментар</span><span>${esc(o.comment)}</span></div>` : ''}${o.promo ? `<div class="kv"><span>Промокод</span><b>${esc(o.promo)}</b></div>` : ''}
#|        ${o.receipt ? `<div class="inline"><span class="muted">🧾 Чек надіслано</span><button class="ibtn" data-rc="${o.id}">Показати чек</button></div>` : ''}
#|        ${o.admin_note && o.admin_note !== 'timeout' ? `<div class="kv"><span>Причина</span><span>${esc(o.admin_note)}</span></div>` : ''}
#|        ${o.to_inv ? '<div class="muted">📥 В інвентар (апгрейдер)</div>' : ''}
#|        <div class="inline">${o.username ? `<a class="ibtn" href="https://t.me/${esc(o.username)}">✉️ @${esc(o.username)}</a>` : `<a class="ibtn" href="tg://user?id=${o.user_id}">✉️ Написати клієнту</a>`}</div>
#|        <div class="kv"><b>Разом</b><b>${o.total}</b></div>
#|        <div class="inline">${(NEXT[o.status] || []).map(k => `<button class="ibtn" data-os="${k}" data-id="${o.id}">→ ${STATUS[k]}</button>`).join('')}</div></div>`).join('') || '<div class="empty"><span class="big">🧾</span>Замовлень немає</div>'}`;
#|    $('#oq').addEventListener('input', e => { oq = e.target.value; clearTimeout(orders.tm); orders.tm = setTimeout(orders, 350); });
#|    $$('[data-of]').forEach(b => b.onclick = () => { ofilter = b.dataset.of; orders(); });
#|  }
#|  main.addEventListener('click', async e => {
#|    const rc = e.target.closest('[data-rc]');
#|    if (rc) { const r = await api('order/receipt', { id: +rc.dataset.rc }); toast(r.message || (r.ok ? 'Надіслано' : 'Помилка')); return; }
#|    const b = e.target.closest('[data-os]'); if (!b) return;
#|    let note = '';
#|    if (b.dataset.os === 'rejected') { note = prompt('Причина відхилення (клієнт побачить):') || ''; }
#|    if (!(await ask(`Змінити статус замовлення №${b.dataset.id}? Клієнту прийде повідомлення.`))) return;
#|    const r = await api('order/status', { id: +b.dataset.id, status: b.dataset.os, note });
#|    const errs = { stock_err: 'Недостатньо товару на складі', promo_bad: 'Промокод вичерпано', conflict: 'Статус уже змінено', bad_transition: 'Такий перехід недоступний' };
#|    toast(r.ok ? 'Статус змінено' : (errs[r.error] || 'Помилка')); orders();
#|  });
#|
#|  // ───────────── тексти ─────────────
#|  let tgroup = '', tq = '';
#|  async function texts() {
#|    window.Effects.stop();
#|    const all = await api('texts');
#|    const groups = [...new Set(all.map(x => x.grp))];
#|    const shown = all.filter(x => (!tgroup || x.grp === tgroup) && (!tq || (x.key + x.uk + x.ru).toLowerCase().includes(tq.toLowerCase())));
#|    main.innerHTML = `<p class="muted">Тут редагується кожен текст міні-апки та бота. Збереження — автоматично, коли виходиш з поля. Плейсхолдери на кшталт {n}, {id} не видаляй.</p>
#|      <div class="searchbar"><input class="input" id="tq" placeholder="Пошук по тексту чи ключу…" value="${esc(tq)}"></div>
#|      <div class="pills"><button class="pill ${tgroup === '' ? 'on' : ''}" data-tg2="">Усі</button>${groups.map(g => `<button class="pill ${tgroup === g ? 'on' : ''}" data-tg2="${g}">${g}</button>`).join('')}</div>
#|      <div class="panel">${shown.map(x => `<div class="textrow" data-key="${esc(x.key)}"><code>${esc(x.key)}</code> <button class="ibtn" data-reset="${esc(x.key)}">↺</button>
#|        <textarea class="textarea" data-lang="uk" placeholder="UA">${esc(x.uk)}</textarea><textarea class="textarea" data-lang="ru" placeholder="RU">${esc(x.ru)}</textarea></div>`).join('')}</div>`;
#|    $('#tq').addEventListener('input', e => { tq = e.target.value; clearTimeout(texts.tm); texts.tm = setTimeout(texts, 400); });
#|    $$('[data-tg2]').forEach(b => b.onclick = () => { tgroup = b.dataset.tg2; texts(); });
#|  }
#|  main.addEventListener('focusout', async e => {
#|    const ta = e.target.closest('.textrow textarea'); if (!ta) return;
#|    const row = ta.closest('.textrow');
#|    const r = await api('text', { key: row.dataset.key, uk: $('[data-lang=uk]', row).value, ru: $('[data-lang=ru]', row).value });
#|    if (r.ok) toast('Текст збережено');
#|  });
#|  main.addEventListener('click', async e => {
#|    const b = e.target.closest('[data-reset]'); if (!b || !(await ask('Повернути стандартний текст?'))) return;
#|    await api('text/reset', { key: b.dataset.reset }); texts();
#|  });
#|
#|  // ───────────── універсальні CRUD-списки ─────────────
#|  function crud({ title, load, fields, rowText, save, del, empty }) {
#|    return async () => {
#|      window.Effects.stop();
#|      const items = await load();
#|      main.innerHTML = `<button class="btn btn-dark btn-block" id="addNew" style="margin-bottom:12px">＋ ${title}</button>
#|        ${items.map((it, i) => `<div class="arow"><div class="mid">${rowText(it)}</div><button class="ibtn" data-ed="${i}">✏️</button><button class="ibtn red" data-rm="${i}">🗑</button></div>`).join('') || `<div class="empty"><span class="big">🗂</span>${empty}</div>`}`;
#|      const form = it => {
#|        it = it || {};
#|        openSheet(`<h2>${title}</h2>${fields.map(([k, l, type]) => type === 'toggle'
#|          ? `<label class="switch"><span>${l}</span><input type="checkbox" data-f="${k}" ${(it[k] === undefined ? 1 : it[k]) ? 'checked' : ''}></label>`
#|          : type === 'area' ? `<div class="field"><label>${l}</label><textarea class="textarea" data-f="${k}">${esc(it[k] ?? '')}</textarea></div>`
#|            : `<div class="field"><label>${l}</label><input class="input" data-f="${k}" type="${type || 'text'}" value="${esc(it[k] ?? '')}"></div>`).join('')}
#|          <button class="btn btn-buy btn-block" id="crudSave">💾 Зберегти</button>`);
#|        $('#crudSave').onclick = async () => {
#|          const d = { ...it };
#|          $$('[data-f]', $('#sheetBody')).forEach(el => { d[el.dataset.f] = el.type === 'checkbox' ? (el.checked ? 1 : 0) : el.value; });
#|          const r = await save(d);
#|          if (r.ok) { closeSheet(); toast('Збережено ✅'); go(tab); } else toast('Заповни обовʼязкові поля');
#|        };
#|      };
#|      $('#addNew').onclick = () => form();
#|      $$('[data-ed]').forEach(b => b.onclick = () => form(items[+b.dataset.ed]));
#|      $$('[data-rm]').forEach(b => b.onclick = async () => { if (await ask('Видалити?')) { await del(items[+b.dataset.rm]); go(tab); } });
#|    };
#|  }
#|
#|  const payments = crud({
#|    title: 'Спосіб оплати', load: () => api('payments'), empty: 'Додай реквізити — інакше покупці не зможуть оплатити',
#|    fields: [['title', 'Назва (напр. Monobank)'], ['details', 'Реквізити (номер картки / IBAN / гаманець)', 'area'], ['note', 'Примітка для покупця', 'area'], ['sort', 'Порядок', 'number'], ['active', 'Активний', 'toggle']],
#|    rowText: p => `<b>${esc(p.title)} ${p.active ? '' : '(вимк.)'}</b><span class="muted">${esc(p.details)}</span>`,
#|    save: d => api('payment', d), del: p => api('payment/delete', { id: p.id }),
#|  });
#|  const promos = crud({
#|    title: 'Промокод', load: () => api('promos'), empty: 'Промокодів ще немає',
#|    fields: [['code', 'Код'], ['percent', 'Знижка, %', 'number'], ['fixed', 'Знижка фіксована', 'number'], ['uses_left', 'Скільки разів (-1 = безліміт)', 'number'], ['min_total', 'Мін. сума замовлення', 'number'], ['days', 'Діє днів від збереження (порожньо = без терміну)', 'number'], ['first_only', 'Лише для першого замовлення', 'toggle'], ['category', 'Лише категорія/гра (напр. adopt, mm2)'], ['reward_kind', 'Нагорода-ресурс: coins / tickets / energy / xp (порожньо = знижка)'], ['reward_value', 'Кількість ресурсу', 'number'], ['active', 'Активний', 'toggle']],
#|    rowText: p => `<b>${esc(p.code)}</b><span class="muted">${p.percent ? p.percent + '%' : ''} ${p.fixed ? '−' + p.fixed : ''} · залишилось: ${p.uses_left < 0 ? '∞' : p.uses_left} ${p.reward_kind ? '· ' + esc(p.reward_kind) + '=' + p.reward_value : ''} ${p.expires ? '· до ' + fmtDate(p.expires) : ''} ${p.first_only ? '· 1-е замовл.' : ''} ${p.active ? '' : '· вимк.'}</span>`,
#|    save: d => api('promo', d), del: p => api('promo/delete', { code: p.code }),
#|  });
#|  const banners = crud({
#|    title: 'Банер', load: () => api('banners'), empty: 'Банерів немає',
#|    fields: [['emoji', 'Емодзі'], ['title_uk', 'Заголовок (UA)'], ['title_ru', 'Заголовок (RU)'], ['text_uk', 'Текст (UA)'], ['text_ru', 'Текст (RU)'], ['link_game', 'Відкриває вкладку: adopt / mm2 / порожньо'], ['sort', 'Порядок', 'number'], ['active', 'Активний', 'toggle']],
#|    rowText: b => `<b>${esc(b.emoji)} ${esc(b.title_uk)}</b><span class="muted">${esc(b.text_uk)}</span>`,
#|    save: d => api('banner', d), del: b => api('banner/delete', { id: b.id }),
#|  });
#|
#|
#|  // ───────────── апгрейдер ─────────────
#|  async function upgTab() {
#|    window.Effects.stop();
#|    const [d, s, pr] = await Promise.all([api('upg'), api('settings'), api('products?limit=300')]);
#|    const st = d.stats, rate = st.n ? Math.round(st.w / st.n * 1000) / 10 : 0;
#|    const prods = pr.items || [];
#|    main.innerHTML = `<div class="panel"><h3>🎰 Апгрейдер: ${d.on ? '🟢 відкрито' : '🔴 закрито'}</h3>
#|      <button class="btn btn-block ${d.on ? 'btn-dark' : ''}" id="upgT">${d.on ? '🔒 Закрити зараз' : '🔓 Відкрити'}</button>
#|      <p class="muted">Закриття діє миттєво: нові ігри блокуються, інвентар і виведення зберігаються. Те саме в боті: /upgrader off</p></div>
#|      <div class="kpis"><div class="kpi"><b>${st.n}</b><span>Ігор</span></div><div class="kpi"><b>${rate}%</b><span>Перемог гравців</span></div>
#|      <div class="kpi"><b>${st.staked}</b><span>Поставлено</span></div><div class="kpi"><b>${st.paid}</b><span>Виграно гравцями</span></div>
#|      <div class="kpi"><b>${Math.round((st.staked - st.paid) * 100) / 100}</b><span>Профіт гри</span></div><div class="kpi"><b>${st.claims}</b><span>Запитів на вивід</span></div></div>
#|      <div class="panel" style="margin-top:12px" id="form"><h3>Налаштування</h3>${DEFS.upg.map(x => fieldHTML(x, s[x[0]])).join('')}
#|      <p class="muted">Шанс гравця = ставка / ціна цілі × (1 − комісія). Гравець бачить точний шанс до гри, а результат можна перевірити (provably fair).</p>
#|      <button class="btn btn-buy btn-block" id="saveSet">💾 Зберегти</button></div>
#|      <div class="panel"><h3>📤 Запити на вивід</h3>${d.claims.map(c => `<div class="hrow"><b>${esc(c.name)}</b> (${c.value})<div class="muted">${esc(c.first_name || '')} ${c.username ? '@' + esc(c.username) : ''} · ID ${c.user_id} · Roblox: <b>${esc(c.nick)}</b> · ${fmtDate(c.updated)}</div>
#|        <div class="inline"><button class="ibtn on" data-claim="delivered" data-id="${c.id}">✅ Передано</button><button class="ibtn" data-claim="owned" data-id="${c.id}">↩️ Повернути</button></div></div>`).join('') || '<span class="muted">Немає</span>'}</div>
#|      <div class="panel"><h3>🎁 Видати предмет в інвентар</h3><div class="field"><label>ID користувача</label><input class="input" type="number" id="gUser"></div>
#|      <div class="field"><label>Предмет</label><select class="select" id="gProd">${prods.map(p => `<option value="${p.id}">${esc(p.name)} (${p.price})</option>`).join('')}</select></div>
#|      <div class="field"><label>Вартість для апгрейду (порожньо = ціна товару)</label><input class="input" type="number" id="gVal"></div>
#|      <button class="btn btn-block" id="gGo">Видати</button></div>
#|      <div class="panel"><h3>Останні ігри</h3>${d.history.map(h => `<div class="log">${fmtDate(h.created)} · ${h.win ? '✅' : '❌'} ${esc(h.first_name || h.user_id)} ${h.username ? '@' + esc(h.username) : ''}: ${h.stake_value} → ${esc(h.target_name)} (${h.target_value}) · ${h.chance}% · roll ${h.roll}
#|      <button class="ibtn" data-uban="${h.user_id}">⛔</button></div>`).join('') || '<span class="muted">Ігор ще не було</span>'}</div>`;
#|    $('#upgT').onclick = async () => { await api('upg/toggle', { on: !d.on }); upgTab(); };
#|    $('#saveSet').onclick = async () => {
#|      const v = {}; $$('#form [data-k]').forEach(el => { v[el.dataset.k] = el.type === 'checkbox' ? (el.checked ? '1' : '0') : el.value; });
#|      const r = await api('settings', { values: v }); toast(r.ok ? 'Збережено ✅' : 'Помилка'); upgTab();
#|    };
#|    $$('[data-claim]').forEach(b => b.onclick = async () => { await api('upg/claim', { id: +b.dataset.id, status: b.dataset.claim }); upgTab(); });
#|    $$('[data-uban]').forEach(b => b.onclick = async () => { if (await ask('Заблокувати користувачу доступ до апгрейдера?')) { await api('upg/ban', { id: +b.dataset.uban, banned: true }); toast('Заблоковано'); } });
#|    $('#gGo').onclick = async () => {
#|      const r = await api('upg/grant', { user_id: +$('#gUser').value, product_id: +$('#gProd').value, value: $('#gVal').value });
#|      toast(r.ok ? 'Видано ✅' : (r.message || 'Помилка'));
#|    };
#|  }
#|
#|  // ───────────── Vault: гаманці, маркет, викуп, лотерея ─────────────
#|  async function vaultTab() {
#|    window.Effects.stop();
#|    const d = await api('vault'), o = d.overview, q = d.queue, rf = await api('arc/raffle'), prods = (await api('products?limit=300')).items || [];
#|    const nm = x => `${esc(x.first_name || '')} ${x.username ? '@' + esc(x.username) : ''} <span class="muted">ID ${x.user_id || x.buyer_id}</span>`;
#|    const row = (title, body, btns) => `<div class="hrow"><b>${title}</b><div class="muted">${body}</div><div class="inline">${btns}</div></div>`;
#|    const B = (k, id, act, label, on) => `<button class="ibtn ${on ? 'on' : ''}" data-vk="${k}" data-id="${id}" data-act="${act}">${label}</button>`;
#|    main.innerHTML = `<div class="kpis"><div class="kpi"><b>${o.wallets}</b><span>Гаманців</span></div><div class="kpi"><b>${o.balances}</b><span>На балансах</span></div><div class="kpi"><b>${o.topups_sum}</b><span>Поповнено</span></div>
#|      <div class="kpi"><b>${o.deals_n}</b><span>Угод маркету</span></div><div class="kpi"><b>${o.deals_sum}</b><span>Оборот</span></div><div class="kpi"><b>${o.fees}</b><span>Комісія</span></div></div>
#|      <div class="panel"><h3>➕ Поповнення (${q.topups.length})</h3>${q.topups.map(t => row(`#${t.id} · ${t.amount} · ${esc(t.method)}`, `${nm(t)} · ${t.status} · чек: ${t.receipt ? 'є' : 'нема'} · ${fmtDate(t.created)}`, B('topup', t.id, 'ok', '✅ Зарахувати', 1) + B('topup', t.id, 'no', '❌ Відхилити'))).join('') || '<span class="muted">Порожньо</span>'}</div>
#|      <div class="panel"><h3>📤 Виведення (${q.withdrawals.length})</h3>${q.withdrawals.map(t => row(`#${t.id} · ${t.amount} (комісія ${t.fee})`, `${nm(t)}<br>🏦 ${esc(t.details)}`, B('wd', t.id, 'ok', '✅ Виплачено', 1) + B('wd', t.id, 'no', '↩️ Відхилити+повернути'))).join('') || '<span class="muted">Порожньо</span>'}</div>
#|      <div class="panel"><h3>🏪 Оголошення на модерації (${q.listings.length})</h3>${q.listings.map(t => row(`#${t.id} · ${esc(t.name)} · ${t.price}`, `${nm({ ...t, user_id: t.seller_id })} · ${t.game} · Roblox <b>${esc(t.nick)}</b><br>${esc(t.descr || '')}${t.photo ? `<br><img src="${esc(t.photo)}" style="max-height:90px;border-radius:10px">` : ''}`, B('listing', t.id, 'ok', '✅ Опублікувати', 1) + B('listing', t.id, 'no', '❌ Відхилити'))).join('') || '<span class="muted">Порожньо</span>'}</div>
#|      <div class="panel"><h3>🤝 Активні угоди (${q.deals.length})</h3>${q.deals.map(t => row(`#${t.id} · ${esc(t.name)} · ${t.price}`, `статус: <b>${t.status}</b> · покупець ${nm(t)} → ${esc(t.buyer_nick)} · продавець ID ${t.seller_id}`, B('deal', t.id, 'done', '✅ Завершити (виплатити)', 1) + B('deal', t.id, 'back', '↩️ Повернути покупцю'))).join('') || '<span class="muted">Порожньо</span>'}</div>
#|      <div class="panel"><h3>⚡ Швидкий викуп (${q.quick.length})</h3>${q.quick.map(t => row(`#${t.id} · ${esc(t.name)} · ${t.offer} ${t.payout === 'coins' ? '🪙' : '₴'}`, `${nm(t)} · Roblox <b>${esc(t.nick)}</b> · <b>${t.status}</b>`, (t.status === 'pending' ? B('quick', t.id, 'ok', '✅ Прийняти', 1) : B('quick', t.id, 'paid', '💰 Отримав, виплатити', 1)) + B('quick', t.id, 'no', '❌'))).join('') || '<span class="muted">Порожньо</span>'}</div>
#|      <div class="panel"><h3>🛠 Корекція балансу</h3><div class="field"><label>ID користувача</label><input class="input" type="number" id="adjU"></div><div class="field"><label>Сума (мінус = списати)</label><input class="input" type="number" step="0.01" id="adjA"></div><div class="field"><label>Причина</label><input class="input" id="adjN"></div><button class="btn btn-block" id="adjGo">Застосувати</button></div>
#|      <div class="panel"><h3>🎟 Лотерея з призом із магазину</h3>${rf.items.slice(0, 4).map(r => `<div class="log">#${r.id} ${esc(r.title)} · ${esc(r.pname || '')} · ${r.status} · квитків ${r.tix} ${r.winner ? '· переможець ' + r.winner : ''}</div>`).join('')}
#|      <div class="field"><label>Назва</label><input class="input" id="rfT" value="Розіграш"></div><div class="field"><label>Приз (товар)</label><select class="select" id="rfP">${prods.map(p => `<option value="${p.id}">${esc(p.name)} (${p.price})</option>`).join('')}</select></div>
#|      <div class="field"><label>Ціна квитка 🪙</label><input class="input" type="number" id="rfC" value="50"></div><div class="field"><label>Тривалість, годин</label><input class="input" type="number" id="rfH" value="24"></div>
#|      <button class="btn btn-buy btn-block" id="rfGo">🎟 Запустити (замінює поточну)</button></div>`;
#|    $$('[data-vk]').forEach(b => b.onclick = async () => { const r = await api('vault/act', { kind: b.dataset.vk, id: +b.dataset.id, act: b.dataset.act }); toast(r.ok ? 'Готово ✅' : 'Вже оброблено'); vaultTab(); });
#|    $('#adjGo').onclick = async () => { const r = await api('vault/adjust', { user_id: +$('#adjU').value, amount: $('#adjA').value, note: $('#adjN').value }); toast(r.ok ? 'Готово ✅' : 'Не вдалося'); };
#|    $('#rfGo').onclick = async () => { const r = await api('arc/raffle', { title: $('#rfT').value, product_id: +$('#rfP').value, price: +$('#rfC').value, hours: +$('#rfH').value }); toast(r.ok ? 'Лотерею запущено 🎟' : 'Помилка'); vaultTab(); };
#|  }
#|
#|  // ───────────── користувачі ─────────────
#|  let uq = '';
#|  async function users() {
#|    window.Effects.stop();
#|    const list = await api(`users?q=${encodeURIComponent(uq)}`);
#|    main.innerHTML = `<div class="searchbar"><input class="input" id="uq" placeholder="ID, імʼя, @юзер" value="${esc(uq)}"></div>` + list.map(u => `<div class="arow" style="${u.banned ? 'opacity:.5' : ''}">
#|      <div class="mid"><b>${esc(u.first_name || '—')} ${u.username ? '@' + esc(u.username) : ''}</b><span class="muted">ID ${u.id} · ${u.lang} · замовлень ${u.orders_count} · ${u.spent}</span></div>
#|      <button class="ibtn" data-msg="${u.id}">✉️</button><button class="ibtn ${u.banned ? 'on' : ''}" data-ban="${u.id}" data-b="${u.banned}">⛔</button></div>`).join('');
#|    $('#uq').addEventListener('input', e => { uq = e.target.value; clearTimeout(users.tm); users.tm = setTimeout(users, 350); });
#|    $$('[data-ban]').forEach(b => b.onclick = async () => { await api('user/ban', { id: +b.dataset.ban, banned: !+b.dataset.b }); users(); });
#|    $$('[data-msg]').forEach(b => b.onclick = async () => {
#|      const text = prompt('Повідомлення користувачу:'); if (!text) return;
#|      const r = await api('user/msg', { id: +b.dataset.msg, text }); toast(r.ok ? 'Надіслано' : (r.message || 'Помилка'));
#|    });
#|  }
#|
#|  async function broadcast() {
#|    window.Effects.stop();
#|    const s = await api('stats');
#|    let last = ''; try { const l = JSON.parse(s.last_broadcast); last = `Остання розсилка: ${l.ok}/${l.total} (помилок ${l.fail}) — ${fmtDate(l.ts)}`; } catch (e) {}
#|    main.innerHTML = `<div class="panel"><h3>📣 Розсилка всім користувачам бота</h3><p class="muted">${last}</p>
#|      <div class="field"><label>Текст українською (HTML дозволено)</label><textarea class="textarea" id="bu" style="min-height:110px"></textarea></div>
#|      <div class="field"><label>Текст російською (необовʼязково)</label><textarea class="textarea" id="br" style="min-height:110px"></textarea></div>
#|      <div class="field"><label>Кому</label><select class="select" id="bl"><option value="">Усім</option><option value="uk">Лише українська мова</option><option value="ru">Лише російська мова</option></select></div>
#|      <div class="field"><label>Фото (URL, file_id або завантаж файл; необовʼязково)</label><div class="upl"><input class="input" id="bp"><label class="btn btn-sm btn-dark">⬆<input type="file" accept="image/*" id="bpf" hidden></label></div></div>
#|      <button class="btn btn-buy btn-block" id="bgo">🚀 Надіслати</button></div>`;
#|    $('#bpf').onchange = async e => { const r = await upload(e.target.files[0]); if (r.ok) { $('#bp').value = r.url; toast('Фото завантажено'); } else toast('Помилка завантаження'); };
#|    $('#bgo').onclick = async () => {
#|      if (!$('#bu').value.trim()) return toast('Введи текст');
#|      if (!(await ask('Запустити розсилку?'))) return;
#|      const r = await api('broadcast', { text_uk: $('#bu').value, text_ru: $('#br').value, lang: $('#bl').value, photo: $('#bp').value.trim() });
#|      toast(r.ok ? `Запущено: ${r.total} отримувачів` : (r.message || 'Помилка'));
#|    };
#|  }
#|
#|  async function more() {
#|    window.Effects.stop();
#|    const [revs, logs] = await Promise.all([api('reviews'), api('logs')]);
#|    main.innerHTML = `<div class="panel"><h3>Відгуки</h3>${(revs.length ? revs : []).map(r => `<div class="review"><div class="stars">${'★'.repeat(r.rating)}</div>${esc(r.text)}
#|      <div class="muted">${esc(r.first_name || '')} · ${fmtDate(r.created)} <button class="ibtn ${r.visible ? 'on' : ''}" data-rv="${r.id}">${r.visible ? 'видно' : 'сховано'}</button></div></div>`).join('') || '<span class="muted">Відгуків немає</span>'}</div>
#|      <div class="panel"><h3>Журнал дій</h3>${logs.map(l => `<div class="log">${fmtDate(l.ts)} · <b>${esc(l.action)}</b> ${esc(l.details)}</div>`).join('')}</div>`;
#|    $$('[data-rv]').forEach(b => b.onclick = async () => { await api('review/toggle', { id: +b.dataset.rv }); more(); });
#|  }
#|
#|  // ───────────── старт ─────────────
#|  (async () => {
#|    try {
#|      const s = await api('settings');
#|      const r = document.documentElement.style;
#|      ['accent', 'accent2', 'ink'].forEach(k => r.setProperty('--' + k, s[k]));
#|      r.setProperty('--bg-from', s.bg_from); r.setProperty('--bg-to', s.bg_to);
#|      go('dash');
#|    } catch (e) { /* forbidden() вже показано */ }
#|  })();
#|})();
#|@@END
#|@@FILE shopbot/vault.py
#|"""Vault — гаманець у ₴, віртуальна карта RKIFY Pay (діє лише всередині бота), поповнення, виведення,
#|P2P-перекази, маркетплейс (гравці продають предмети Adopt Me / MM2 за реальні гроші, гроші в ескроу) та швидкий викуп магазином.
#|
#|Усі гроші — цілі копійки (kop). Усі зміни балансу — атомарні UPDATE з умовами (CAS) + запис у журнал wtx.
#|Карта НЕ є банківською: це внутрішній ідентифікатор гаманця (префікс 7777 не належить жодній платіжній системі)."""
#|import asyncio
#|import json
#|import logging
#|import random
#|import time
#|
#|from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
#|
#|import config
#|import db
#|from services import esc, user_link
#|
#|log = logging.getLogger("vault")
#|rnd = random.SystemRandom()
#|_locks: dict[int, asyncio.Lock] = {}
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS wallets (user_id INTEGER PRIMARY KEY, bal INTEGER DEFAULT 0, card_no TEXT UNIQUE, exp TEXT,
#|    frozen INTEGER DEFAULT 0, theme TEXT DEFAULT 'gold', created INTEGER);
#|CREATE TABLE IF NOT EXISTS wtx (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, kind TEXT, amount INTEGER, ref TEXT DEFAULT '',
#|    note TEXT DEFAULT '', ts INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_wtx_user ON wtx(user_id, id);
#|CREATE TABLE IF NOT EXISTS topups (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount INTEGER, method_id INTEGER, method TEXT DEFAULT '',
#|    status TEXT DEFAULT 'new', receipt TEXT DEFAULT '', created INTEGER, updated INTEGER);
#|CREATE TABLE IF NOT EXISTS withdrawals (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount INTEGER, fee INTEGER DEFAULT 0,
#|    details TEXT, status TEXT DEFAULT 'new', created INTEGER, updated INTEGER);
#|CREATE TABLE IF NOT EXISTS m_listings (id INTEGER PRIMARY KEY AUTOINCREMENT, seller_id INTEGER, game TEXT, category TEXT DEFAULT 'other',
#|    name TEXT, descr TEXT DEFAULT '', photo TEXT DEFAULT '', price INTEGER, nick TEXT, rarity TEXT DEFAULT '', fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0,
#|    variant TEXT DEFAULT '', status TEXT DEFAULT 'pending', views INTEGER DEFAULT 0, created INTEGER, updated INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_ml_status ON m_listings(status, game, id);
#|CREATE TABLE IF NOT EXISTS m_deals (id INTEGER PRIMARY KEY AUTOINCREMENT, listing_id INTEGER, buyer_id INTEGER, seller_id INTEGER, price INTEGER,
#|    fee INTEGER DEFAULT 0, buyer_nick TEXT, status TEXT DEFAULT 'paid', name TEXT, photo TEXT DEFAULT '', created INTEGER, updated INTEGER);
#|CREATE TABLE IF NOT EXISTS m_quick (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, game TEXT, name TEXT, photo TEXT DEFAULT '', nick TEXT,
#|    product_id INTEGER DEFAULT 0, payout TEXT DEFAULT 'coins', offer INTEGER DEFAULT 0, status TEXT DEFAULT 'pending', created INTEGER, updated INTEGER);
#|"""
#|
#|VDEF = {
#|    "vault_on": "1", "mk_on": "1", "mk_premod": "1", "mk_fee": "7", "mk_min_price": "10", "mk_max_price": "50000", "mk_max_listings": "8",
#|    "mk_auto_hours": "24", "mk_shop_nick": "", "qs_on": "1", "qs_rate_wallet": "55", "qs_rate_coins": "60", "qs_coins_per_uah": "10",
#|    "qs_max_open": "4", "topup_min": "20", "topup_max": "20000", "wd_min": "50", "wd_fee": "0", "tr_min": "5", "tr_max": "10000", "tr_fee": "0",
#|}
#|UPG_EXTRA = {"upg_heat_step", "upg_win_cap", "upg_big_tax"}
#|THEMES = {"gold": 0, "night": 0, "aurora": 0, "neon": 0, "sakura": 0, "carbon": 0, "ocean": 500, "holo": 1000, "rose": 2000, "royal": 5000, "obsidian": 10000}      # тема → поріг лайфтайм-поповнень у ₴ (VIP)
#|VIP = [(0, "Bronze", "🥉"), (500, "Silver", "🥈"), (2000, "Gold", "🥇"), (10000, "Diamond", "💎")]
#|
#|
#|# ───────────── утиліти ─────────────
#|def K(v) -> int:
#|    try:
#|        return int(round(float(str(v).replace(",", ".").replace(" ", "")) * 100))
#|    except (TypeError, ValueError):
#|        return 0
#|
#|
#|def U(kop) -> float:
#|    return round((kop or 0) / 100, 2)
#|
#|
#|def fm(kop, cur="₴") -> str:
#|    s = f"{(kop or 0) / 100:,.2f}".replace(",", " ").rstrip("0").rstrip(".")
#|    return f"{s} {cur}"
#|
#|
#|def lk(uid: int) -> asyncio.Lock:
#|    return _locks.setdefault(uid, asyncio.Lock())
#|
#|
#|def L(u, uk, ru):
#|    return ru if (u or {}).get("lang") == "ru" else uk
#|
#|
#|def fnum(s, key, default):
#|    try:
#|        return float(s.get(key) or default)
#|    except (TypeError, ValueError):
#|        return float(default)
#|
#|
#|def kb(rows):
#|    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows])
#|
#|
#|async def tell(bot, uid, text, markup=None):
#|    try:
#|        await bot.send_message(uid, text, reply_markup=markup, disable_web_page_preview=True)
#|        return True
#|    except Exception as e:
#|        log.info("send to %s failed: %s", uid, e)
#|        return False
#|
#|
#|async def tell_admin(bot, text, markup=None, photo=""):
#|    if not config.ADMIN_ID:
#|        return
#|    try:
#|        if photo and (photo.startswith("p:") or photo.startswith("d:")):
#|            fn = bot.send_photo if photo[0] == "p" else bot.send_document
#|            await fn(config.ADMIN_ID, photo[2:], caption=text[:1000], reply_markup=markup)
#|        else:
#|            await bot.send_message(config.ADMIN_ID, text, reply_markup=markup, disable_web_page_preview=True)
#|    except Exception as e:
#|        log.warning("admin notify failed: %s", e)
#|
#|
#|async def migrate():
#|    await db._db.executescript(SCHEMA)
#|    for k, v in VDEF.items():
#|        await db._db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    await db._db.commit()
#|    # ускладнення апгрейдера: один раз перезаписуємо старі «м'які» значення (адмін може змінити їх після цього)
#|    if not (await db.fetchone("SELECT value FROM settings WHERE key='hard_v1'")):
#|        for k, v in {"upg_edge": "38", "upg_max_chance": "35", "upg_min_chance": "1", "upg_min_mult": "1.5", "upg_max_mult": "100",
#|                     "upg_daily_limit": "20", "upg_heat_step": "0.2", "upg_win_cap": "3", "upg_big_tax": "0.75", "hard_v1": "1"}.items():
#|            await db._db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v))
#|        await db._db.commit()
#|    else:
#|        for k, v in {"upg_heat_step": "0.2", "upg_win_cap": "3", "upg_big_tax": "0.75"}.items():
#|            await db._db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|        await db._db.commit()
#|    for k, uk, ru in (("upg_err_wincap", "🔥 Ліміт перемог на добу вичерпано — спробуй пізніше (апгрейдер стає складнішим після виграшів).",
#|                       "🔥 Лимит побед за сутки исчерпан — попробуй позже (апгрейдер усложняется после выигрышей)."),):
#|        await db._db.execute("INSERT OR IGNORE INTO texts(key,grp,uk,ru) VALUES(?,?,?,?)", (k, "upg", uk, ru))
#|    await db._db.commit()
#|    await db.texts(refresh=True)
#|    await db.settings(refresh=True)
#|
#|
#|async def on() -> bool:
#|    return (await db.setting("vault_on", "1")) == "1"
#|
#|
#|# ───────────── гаманець і карта ─────────────
#|def gen_card() -> str:
#|    return "7777" + "".join(str(rnd.randrange(10)) for _ in range(12))
#|
#|
#|async def wallet(uid: int) -> dict:
#|    w = await db.fetchone("SELECT * FROM wallets WHERE user_id=?", (uid,))
#|    for _ in range(30):
#|        if w:
#|            return w
#|        exp = time.strftime("%m/%y", time.localtime(time.time() + 4 * 365 * 86400))
#|        try:
#|            await db._db.execute("INSERT INTO wallets(user_id,card_no,exp,created) VALUES(?,?,?,?)", (uid, gen_card(), exp, db.now()))
#|            await db._db.commit()
#|        except Exception:
#|            pass
#|        w = await db.fetchone("SELECT * FROM wallets WHERE user_id=?", (uid,))
#|    return w
#|
#|
#|async def lifetime(uid: int) -> int:
#|    r = await db.fetchone("SELECT COALESCE(SUM(amount),0) s FROM topups WHERE user_id=? AND status='ok'", (uid,))
#|    return r["s"]
#|
#|
#|def vip_of(kop: int) -> dict:
#|    uah = kop / 100
#|    cur = VIP[0]
#|    for v in VIP:
#|        if uah >= v[0]:
#|            cur = v
#|    nxt = next((v for v in VIP if v[0] > uah), None)
#|    return {"name": cur[1], "icon": cur[2], "next": nxt[0] if nxt else None, "next_name": nxt[1] if nxt else None}
#|
#|
#|def cvv_of(card: str) -> str:
#|    import hashlib
#|    import hmac as _h
#|    d = _h.new((config.BOT_TOKEN or "rkify").encode(), f"cvv:{card}".encode(), hashlib.sha256).hexdigest()
#|    return str(int(d[:6], 16) % 900 + 100)
#|
#|
#|async def wallet_public(uid: int) -> dict:
#|    import pets
#|    w = await wallet(uid)
#|    life = await lifetime(uid)
#|    u = await db.get_user(uid) or {"id": uid}
#|    month = db.now() - 30 * 86400
#|    st = await db.fetchone("SELECT COALESCE(SUM(CASE WHEN amount>0 THEN amount END),0) i, COALESCE(SUM(CASE WHEN amount<0 THEN -amount END),0) o FROM wtx WHERE user_id=? AND ts>?", (uid, month))
#|    return {"balance": U(w["bal"]), "card": w["card_no"], "exp": w["exp"], "cvv": cvv_of(w["card_no"]), "holder": pets.display(u).upper(), "frozen": bool(w["frozen"]),
#|            "theme": w["theme"], "vip": vip_of(life), "lifetime": U(life), "themes": {k: (life / 100 >= v) for k, v in THEMES.items()},
#|            "theme_need": dict(THEMES), "month_in": U(st["i"]), "month_out": U(st["o"])}
#|
#|
#|async def card_lookup(card: str) -> dict | None:
#|    """Попередній перегляд отримувача перед переказом (імʼя частково приховано)."""
#|    import pets
#|    d = "".join(ch for ch in str(card) if ch.isdigit())
#|    r = await db.fetchone("SELECT user_id FROM wallets WHERE card_no=?", (d,))
#|    if not r:
#|        return None
#|    u = await db.get_user(r["user_id"]) or {"id": r["user_id"]}
#|    n = pets.display(u)
#|    return {"name": n[:2] + "•" * max(1, len(n) - 3) + n[-1:] if len(n) > 3 else n[:1] + "••", "card": d}
#|
#|
#|async def _ledger(uid, kind, amount, ref="", note=""):
#|    await db._db.execute("INSERT INTO wtx(user_id,kind,amount,ref,note,ts) VALUES(?,?,?,?,?,?)", (uid, kind, amount, str(ref), note[:120], db.now()))
#|
#|
#|async def credit(uid: int, kop: int, kind: str, ref="", note="") -> bool:
#|    if kop <= 0:
#|        return False
#|    await wallet(uid)
#|    await db._db.execute("UPDATE wallets SET bal=bal+? WHERE user_id=?", (kop, uid))
#|    await _ledger(uid, kind, kop, ref, note)
#|    await db._db.commit()
#|    return True
#|
#|
#|async def debit(uid: int, kop: int, kind: str, ref="", note="", allow_frozen=False) -> bool:
#|    if kop <= 0:
#|        return False
#|    await wallet(uid)
#|    q = "UPDATE wallets SET bal=bal-? WHERE user_id=? AND bal>=?" + ("" if allow_frozen else " AND frozen=0")
#|    cur = await db._db.execute(q, (kop, uid, kop))
#|    if cur.rowcount != 1:
#|        await db._db.commit()
#|        return False
#|    await _ledger(uid, kind, -kop, ref, note)
#|    await db._db.commit()
#|    return True
#|
#|
#|async def history(uid: int, limit=40) -> list[dict]:
#|    rows = await db.fetchall("SELECT kind, amount, ref, note, ts FROM wtx WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|    return [{**r, "amount": U(r["amount"])} for r in rows]
#|
#|
#|async def set_frozen(uid: int, v: bool):
#|    await wallet(uid)
#|    await db.execute("UPDATE wallets SET frozen=? WHERE user_id=?", (1 if v else 0, uid))
#|
#|
#|async def set_theme(uid: int, theme: str) -> bool:
#|    if theme not in THEMES:
#|        return False
#|    if await lifetime(uid) / 100 < THEMES[theme]:
#|        return False
#|    await wallet(uid)
#|    await db.execute("UPDATE wallets SET theme=? WHERE user_id=?", (theme, uid))
#|    return True
#|
#|
#|async def transfer(bot, user: dict, card: str, amount, note="") -> tuple[bool, str]:
#|    import pets
#|    g = pets.gate(user)
#|    if g:
#|        return False, g
#|    s = await db.settings()
#|    kop = K(amount)
#|    digits = "".join(ch for ch in str(card) if ch.isdigit())
#|    if not (K(s.get("tr_min", 5)) <= kop <= K(s.get("tr_max", 10000))):
#|        return False, "tr_amount"
#|    me = await wallet(user["id"])
#|    if digits == me["card_no"]:
#|        return False, "tr_self"
#|    to = await db.fetchone("SELECT user_id FROM wallets WHERE card_no=?", (digits,))
#|    if not to:
#|        return False, "tr_nocard"
#|    fee = int(round(kop * fnum(s, "tr_fee", 0) / 100))
#|    async with lk(user["id"]):
#|        if not await debit(user["id"], kop + fee, "transfer_out", f"→{digits[-4:]}", note):
#|            return False, "no_funds"
#|        await credit(to["user_id"], kop, "transfer_in", f"←{me['card_no'][-4:]}", note)
#|    rcp = await db.get_user(to["user_id"]) or {"lang": "uk"}
#|    await tell(bot, to["user_id"], L(rcp, f"💳 Вам надійшов переказ <b>{fm(kop)}</b> від {esc(pets.display(user))}"
#|                                          f"{(chr(10) + '💬 ' + esc(note)) if note else ''}",
#|                                     f"💳 Вам пришёл перевод <b>{fm(kop)}</b> от {esc(pets.display(user))}"
#|                                     f"{(chr(10) + '💬 ' + esc(note)) if note else ''}"))
#|    return True, ""
#|
#|
#|# ───────────── поповнення ─────────────
#|async def topup_create(user: dict, amount, method_id: int):
#|    s = await db.settings()
#|    kop = K(amount)
#|    if not (K(s.get("topup_min", 20)) <= kop <= K(s.get("topup_max", 20000))):
#|        return None, "tp_amount"
#|    pay = await db.get_payment(int(method_id or 0))
#|    if not pay or not pay["active"]:
#|        return None, "no_payments"
#|    open_n = (await db.fetchone("SELECT COUNT(*) c FROM topups WHERE user_id=? AND status IN ('new','checking')", (user["id"],)))["c"]
#|    if open_n >= 3:
#|        return None, "tp_many"
#|    await wallet(user["id"])
#|    tid = await db.execute("INSERT INTO topups(user_id,amount,method_id,method,created,updated) VALUES(?,?,?,?,?,?)",
#|                           (user["id"], kop, pay["id"], pay["title"], db.now(), db.now()))
#|    return {"id": tid, "amount": U(kop), "method": pay["title"], "details": pay["details"], "note": pay.get("note", "")}, None
#|
#|
#|def tp_admin_kb(tid):
#|    return kb([[("✅ Зарахувати", f"vt:ok:{tid}"), ("❌ Відхилити", f"vt:no:{tid}")]])
#|
#|
#|async def topup_paid(bot, user: dict, tid: int) -> tuple[bool, str]:
#|    t = await db.fetchone("SELECT * FROM topups WHERE id=? AND user_id=?", (tid, user["id"]))
#|    if not t or t["status"] not in ("new", "checking"):
#|        return False, "gone"
#|    first = t["status"] == "new"
#|    await db.execute("UPDATE topups SET status='checking', updated=? WHERE id=?", (db.now(), tid))
#|    await tell(bot, user["id"], L(user, f"🧾 Заявка #{tid} на <b>{fm(t['amount'])}</b> прийнята.\nНадішліть сюди <b>фото або скріншот чека</b> — так зарахування буде швидше.",
#|                                  f"🧾 Заявка #{tid} на <b>{fm(t['amount'])}</b> принята.\nОтправьте сюда <b>фото или скриншот чека</b> — так зачисление будет быстрее."))
#|    if first:
#|        await tell_admin(bot, f"💳 <b>Поповнення #{tid}</b>\n👤 {user_link(user)}\n💰 {fm(t['amount'])} · {esc(t['method'])}\n🧾 чек: очікується", tp_admin_kb(tid))
#|    return True, ""
#|
#|
#|async def topup_receipt(bot, user: dict, receipt: str) -> bool:
#|    t = await db.fetchone("SELECT * FROM topups WHERE user_id=? AND status='checking' AND receipt='' ORDER BY id DESC LIMIT 1", (user["id"],))
#|    if not t:
#|        return False
#|    await db.execute("UPDATE topups SET receipt=?, updated=? WHERE id=?", (receipt, db.now(), t["id"]))
#|    await tell(bot, user["id"], L(user, "✅ Чек отримано. Очікуйте зарахування.", "✅ Чек получен. Ожидайте зачисления."))
#|    await tell_admin(bot, f"🧾 <b>Чек до поповнення #{t['id']}</b>\n👤 {user_link(user)}\n💰 {fm(t['amount'])} · {esc(t['method'])}", tp_admin_kb(t["id"]), receipt)
#|    return True
#|
#|
#|async def awaiting_receipt(uid: int) -> bool:
#|    return bool(await db.fetchone("SELECT id FROM topups WHERE user_id=? AND status='checking' AND receipt=''", (uid,)))
#|
#|
#|async def topup_resolve(bot, tid: int, ok: bool, note="") -> bool:
#|    t = await db.fetchone("SELECT * FROM topups WHERE id=?", (tid,))
#|    if not t:
#|        return False
#|    new = "ok" if ok else "rejected"
#|    if await db.execute_rc("UPDATE topups SET status=?, updated=? WHERE id=? AND status IN ('new','checking')", (new, db.now(), tid)) != 1:
#|        return False
#|    u = await db.get_user(t["user_id"]) or {"lang": "uk"}
#|    if ok:
#|        await credit(t["user_id"], t["amount"], "topup", f"#{tid}", t["method"])
#|        await tell(bot, t["user_id"], L(u, f"✅ Баланс поповнено на <b>{fm(t['amount'])}</b>. Дякуємо!", f"✅ Баланс пополнен на <b>{fm(t['amount'])}</b>. Спасибо!"))
#|    else:
#|        await tell(bot, t["user_id"], L(u, f"❌ Поповнення #{tid} відхилено.{(chr(10) + esc(note)) if note else ''}\nЯкщо це помилка — напишіть у підтримку.",
#|                                        f"❌ Пополнение #{tid} отклонено.{(chr(10) + esc(note)) if note else ''}\nЕсли это ошибка — напишите в поддержку."))
#|    await db.log(config.ADMIN_ID, "topup_" + new, f"#{tid} {fm(t['amount'])}")
#|    return True
#|
#|
#|async def topups_of(uid: int, limit=15):
#|    rows = await db.fetchall("SELECT id, amount, method, status, created FROM topups WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|    return [{**r, "amount": U(r["amount"])} for r in rows]
#|
#|
#|# ───────────── виведення ─────────────
#|async def wd_create(bot, user: dict, amount, details: str):
#|    s = await db.settings()
#|    kop = K(amount)
#|    details = (details or "").strip()[:200]
#|    if kop < K(s.get("wd_min", 50)) or len(details) < 5:
#|        return None, "wd_bad"
#|    fee = int(round(kop * fnum(s, "wd_fee", 0) / 100))
#|    async with lk(user["id"]):
#|        if not await debit(user["id"], kop, "withdraw", "hold", "виведення"):
#|            return None, "no_funds"
#|        wid = await db.execute("INSERT INTO withdrawals(user_id,amount,fee,details,created,updated) VALUES(?,?,?,?,?,?)",
#|                               (user["id"], kop, fee, details, db.now(), db.now()))
#|    await tell_admin(bot, f"📤 <b>Виведення #{wid}</b>\n👤 {user_link(user)}\n💰 {fm(kop)} (комісія {fm(fee)}) → <b>{fm(kop - fee)}</b>\n🏦 <code>{esc(details)}</code>",
#|                     kb([[("✅ Виплачено", f"vw:ok:{wid}"), ("❌ Відхилити + повернути", f"vw:no:{wid}")]]))
#|    return wid, None
#|
#|
#|async def wd_resolve(bot, wid: int, ok: bool) -> bool:
#|    w = await db.fetchone("SELECT * FROM withdrawals WHERE id=?", (wid,))
#|    if not w or await db.execute_rc("UPDATE withdrawals SET status=?, updated=? WHERE id=? AND status='new'",
#|                                    ("paid" if ok else "rejected", db.now(), wid)) != 1:
#|        return False
#|    u = await db.get_user(w["user_id"]) or {"lang": "uk"}
#|    if ok:
#|        await tell(bot, w["user_id"], L(u, f"✅ Виведення #{wid} виплачено: <b>{fm(w['amount'] - w['fee'])}</b>.", f"✅ Вывод #{wid} выплачен: <b>{fm(w['amount'] - w['fee'])}</b>."))
#|    else:
#|        await credit(w["user_id"], w["amount"], "refund", f"wd#{wid}", "виведення відхилено")
#|        await tell(bot, w["user_id"], L(u, f"↩️ Виведення #{wid} відхилено, кошти повернуто на баланс.", f"↩️ Вывод #{wid} отклонён, средства возвращены на баланс."))
#|    return True
#|
#|
#|async def wds_of(uid: int, limit=10):
#|    rows = await db.fetchall("SELECT id, amount, fee, status, created FROM withdrawals WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, limit))
#|    return [{**r, "amount": U(r["amount"]), "fee": U(r["fee"])} for r in rows]
#|
#|
#|# ───────────── оплата замовлення з балансу ─────────────
#|async def pay_order(bot, user: dict, oid: int) -> tuple[bool, str]:
#|    import services
#|    kop = 0
#|    async with lk(user["id"]):
#|        order = await db.get_order(int(oid or 0))            # перевірка ВСЕРЕДИНІ замка: інакше подвійний клік списує двічі
#|        if not order or order["user_id"] != user["id"] or order["status"] not in ("new", "checking"):
#|            return False, "gone"
#|        kop = K(order["total"])
#|        if not await debit(user["id"], kop, "order", f"#{oid}", "оплата замовлення"):
#|            return False, "no_funds"
#|        res, err = await services.set_status(bot, oid, "paid", user["id"])
#|        if err and (res or {}).get("status") != "paid":
#|            await credit(user["id"], kop, "refund", f"#{oid}", "помилка оплати")
#|            return False, err
#|    await tell_admin(bot, f"💳 Замовлення #{oid} оплачено з балансу RKIFY Pay ({fm(kop)})")
#|    return True, ""
#|
#|
#|# ───────────── маркетплейс ─────────────
#|def photo_ok(p: str) -> str:
#|    p = (p or "").strip()
#|    return p if p.startswith("/uploads/") or p.startswith("https://") else ""
#|
#|
#|def listing_public(r: dict, me: int = 0) -> dict:
#|    return {"id": r["id"], "game": r["game"], "category": r["category"], "name": r["name"], "descr": r["descr"], "photo": r["photo"], "price": U(r["price"]),
#|            "rarity": r["rarity"], "fly": r["fly"], "ride": r["ride"], "variant": r["variant"], "status": r["status"], "views": r["views"],
#|            "seller": (r.get("seller_name") or "—")[:12], "sdeals": r.get("sdeals", 0), "mine": r["seller_id"] == me, "created": r["created"]}
#|
#|
#|async def mk_create(bot, user: dict, d: dict):
#|    s = await db.settings()
#|    if s.get("mk_on") != "1":
#|        return None, "mk_off"
#|    name, nick = (d.get("name") or "").strip()[:60], (d.get("nick") or "").strip()[:40]
#|    game = d.get("game") if d.get("game") in ("adopt", "mm2") else ""
#|    price = K(d.get("price"))
#|    if len(name) < 2 or not game or not nick:
#|        return None, "mk_bad"
#|    if not (K(s.get("mk_min_price", 10)) <= price <= K(s.get("mk_max_price", 50000))):
#|        return None, "mk_price"
#|    n = (await db.fetchone("SELECT COUNT(*) c FROM m_listings WHERE seller_id=? AND status IN ('pending','active','reserved')", (user["id"],)))["c"]
#|    if n >= int(fnum(s, "mk_max_listings", 8)):
#|        return None, "mk_limit"
#|    status = "pending" if s.get("mk_premod") == "1" else "active"
#|    lid = await db.execute(
#|        "INSERT INTO m_listings(seller_id,game,category,name,descr,photo,price,nick,rarity,fly,ride,variant,status,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
#|        (user["id"], game, (d.get("category") or "other")[:20], name, (d.get("descr") or "").strip()[:300], photo_ok(d.get("photo")), price, nick,
#|         (d.get("rarity") or "")[:20], 1 if d.get("fly") else 0, 1 if d.get("ride") else 0, (d.get("variant") or "")[:20], status, db.now(), db.now()))
#|    await db.set_nick(user["id"], nick)
#|    if status == "pending":
#|        await tell_admin(bot, f"🏪 <b>Нове оголошення #{lid}</b>\n👤 {user_link(user)}\n🎮 {game.upper()} · <b>{esc(name)}</b>\n💰 {fm(price)} · Roblox: <code>{esc(nick)}</code>\n"
#|                              f"{esc(d.get('descr') or '')[:200]}", kb([[("✅ Опублікувати", f"vm:ok:{lid}"), ("❌ Відхилити", f"vm:no:{lid}")]]))
#|    return {"id": lid, "status": status}, None
#|
#|
#|async def mk_moderate(bot, lid: int, ok: bool) -> bool:
#|    r = await db.fetchone("SELECT * FROM m_listings WHERE id=?", (lid,))
#|    if not r or await db.execute_rc("UPDATE m_listings SET status=?, updated=? WHERE id=? AND status='pending'", ("active" if ok else "rejected", db.now(), lid)) != 1:
#|        return False
#|    u = await db.get_user(r["seller_id"]) or {"lang": "uk"}
#|    await tell(bot, r["seller_id"], L(u, f"{'✅ Ваше оголошення «' + esc(r['name']) + '» опубліковано на маркеті!' if ok else '❌ Оголошення «' + esc(r['name']) + '» відхилено модератором.'}",
#|                                      f"{'✅ Ваше объявление «' + esc(r['name']) + '» опубликовано на маркете!' if ok else '❌ Объявление «' + esc(r['name']) + '» отклонено модератором.'}"))
#|    return True
#|
#|
#|async def mk_cancel(user: dict, lid: int) -> bool:
#|    return await db.execute_rc("UPDATE m_listings SET status='cancelled', updated=? WHERE id=? AND seller_id=? AND status IN ('pending','active')",
#|                               (db.now(), lid, user["id"])) == 1
#|
#|
#|async def mk_list(game="", q="", sort="new", limit=30, offset=0, me=0, pmin=0, pmax=0) -> list[dict]:
#|    where, args = ["l.status='active'"], []
#|    if game in ("adopt", "mm2"):
#|        where.append("l.game=?")
#|        args.append(game)
#|    if q:
#|        where.append("l.name LIKE ?")
#|        args.append(f"%{q[:40]}%")
#|    if pmin:
#|        where.append("l.price>=?")
#|        args.append(K(pmin))
#|    if pmax:
#|        where.append("l.price<=?")
#|        args.append(K(pmax))
#|    order = {"cheap": "l.price ASC", "exp": "l.price DESC", "hot": "l.views DESC"}.get(sort, "l.id DESC")
#|    rows = await db.fetchall(
#|        "SELECT l.*, u.first_name seller_name, (SELECT COUNT(*) FROM m_deals d WHERE d.seller_id=l.seller_id AND d.status='done') sdeals "
#|        f"FROM m_listings l LEFT JOIN users u ON u.id=l.seller_id WHERE {' AND '.join(where)} ORDER BY {order} LIMIT ? OFFSET ?", (*args, limit, offset))
#|    return [listing_public(r, me) for r in rows]
#|
#|
#|async def mk_get(lid: int, me=0):
#|    r = await db.fetchone("SELECT l.*, u.first_name seller_name, (SELECT COUNT(*) FROM m_deals d WHERE d.seller_id=l.seller_id AND d.status='done') sdeals "
#|                          "FROM m_listings l LEFT JOIN users u ON u.id=l.seller_id WHERE l.id=?", (lid,))
#|    if not r or (r["status"] not in ("active", "reserved", "sold") and r["seller_id"] != me):
#|        return None
#|    await db.execute("UPDATE m_listings SET views=views+1 WHERE id=?", (lid,))
#|    return listing_public(r, me)
#|
#|
#|async def mk_mine(uid: int):
#|    rows = await db.fetchall("SELECT * FROM m_listings WHERE seller_id=? ORDER BY id DESC LIMIT 40", (uid,))
#|    return [listing_public(r, uid) for r in rows]
#|
#|
#|def deal_public(d: dict, me: int) -> dict:
#|    return {"id": d["id"], "name": d["name"], "photo": d["photo"], "price": U(d["price"]), "fee": U(d["fee"]), "status": d["status"], "role": "seller" if d["seller_id"] == me else "buyer",
#|            "buyer_nick": d["buyer_nick"], "created": d["created"], "get": U(d["price"] - d["fee"])}
#|
#|
#|async def deals_of(uid: int):
#|    rows = await db.fetchall("SELECT * FROM m_deals WHERE buyer_id=? OR seller_id=? ORDER BY id DESC LIMIT 40", (uid, uid))
#|    return [deal_public(r, uid) for r in rows]
#|
#|
#|def deal_kb_admin(did):
#|    return kb([[("✅ Завершити (виплатити)", f"vd:done:{did}"), ("↩️ Повернути покупцю", f"vd:back:{did}")]])
#|
#|
#|async def mk_buy(bot, buyer: dict, lid: int, nick: str):
#|    s = await db.settings()
#|    if s.get("mk_on") != "1":
#|        return None, "mk_off"
#|    nick = (nick or buyer.get("roblox_nick") or "").strip()[:40]
#|    if not nick:
#|        return None, "nick_required"
#|    async with lk(buyer["id"]):
#|        r = await db.fetchone("SELECT * FROM m_listings WHERE id=?", (lid,))
#|        if not r or r["status"] != "active":
#|            return None, "mk_gone"
#|        if r["seller_id"] == buyer["id"]:
#|            return None, "mk_own"
#|        if await db.execute_rc("UPDATE m_listings SET status='reserved', updated=? WHERE id=? AND status='active'", (db.now(), lid)) != 1:
#|            return None, "mk_gone"
#|        if not await debit(buyer["id"], r["price"], "market_buy", f"#{lid}", r["name"]):
#|            await db.execute("UPDATE m_listings SET status='active' WHERE id=? AND status='reserved'", (lid,))
#|            return None, "no_funds"
#|        fee = int(round(r["price"] * fnum(s, "mk_fee", 7) / 100))
#|        did = await db.execute("INSERT INTO m_deals(listing_id,buyer_id,seller_id,price,fee,buyer_nick,name,photo,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?)",
#|                               (lid, buyer["id"], r["seller_id"], r["price"], fee, nick, r["name"], r["photo"], db.now(), db.now()))
#|    await db.set_nick(buyer["id"], nick)
#|    su = await db.get_user(r["seller_id"]) or {"lang": "uk"}
#|    await tell(bot, r["seller_id"], L(su, f"🛒 <b>Ваш предмет купили!</b> #{did}\n📦 {esc(r['name'])} · {fm(r['price'])}\n🎮 Передайте предмет в Roblox гравцю <code>{esc(nick)}</code>, "
#|                                         f"потім у Mini App → Маркет → Мої угоди натисніть «Передав». Гроші вже заблоковано, виплата — після підтвердження: <b>{fm(r['price'] - fee)}</b>.",
#|                                      f"🛒 <b>Ваш предмет купили!</b> #{did}\n📦 {esc(r['name'])} · {fm(r['price'])}\n🎮 Передайте предмет в Roblox игроку <code>{esc(nick)}</code>, "
#|                                      f"затем в Mini App → Маркет → Мои сделки нажмите «Передал». Деньги заблокированы, выплата после подтверждения: <b>{fm(r['price'] - fee)}</b>."))
#|    await tell_admin(bot, f"🛒 <b>Угода #{did}</b>\n📦 {esc(r['name'])} · {fm(r['price'])} (комісія {fm(fee)})\n👤 Покупець: {user_link(buyer)} · <code>{esc(nick)}</code>\n🧑‍💼 Продавець ID <code>{r['seller_id']}</code> · <code>{esc(r['nick'])}</code>",
#|                     deal_kb_admin(did))
#|    return {"deal": did, "price": U(r["price"])}, None
#|
#|
#|async def deal_sent(bot, user: dict, did: int) -> bool:
#|    d = await db.fetchone("SELECT * FROM m_deals WHERE id=?", (did,))
#|    if not d or d["seller_id"] != user["id"]:
#|        return False
#|    if await db.execute_rc("UPDATE m_deals SET status='sent', updated=? WHERE id=? AND status='paid'", (db.now(), did)) != 1:
#|        return False
#|    bu = await db.get_user(d["buyer_id"]) or {"lang": "uk"}
#|    await tell(bot, d["buyer_id"], L(bu, f"📦 Продавець передав «{esc(d['name'])}» (угода #{did}). Перевірте інвентар у Roblox і підтвердьте отримання: Mini App → Маркет → Мої угоди.",
#|                                     f"📦 Продавец передал «{esc(d['name'])}» (сделка #{did}). Проверьте инвентарь в Roblox и подтвердите получение: Mini App → Маркет → Мои сделки."),
#|               kb([[("✅ Отримав", f"vd:got:{did}"), ("⚠️ Проблема", f"vd:bad:{did}")]]))
#|    return True
#|
#|
#|async def deal_complete(bot, did: int) -> bool:
#|    d = await db.fetchone("SELECT * FROM m_deals WHERE id=?", (did,))
#|    if not d or await db.execute_rc("UPDATE m_deals SET status='done', updated=? WHERE id=? AND status IN ('paid','sent','dispute')", (db.now(), did)) != 1:
#|        return False
#|    await credit(d["seller_id"], d["price"] - d["fee"], "market_sell", f"#{did}", d["name"])
#|    await db.execute("UPDATE m_listings SET status='sold', updated=? WHERE id=?", (db.now(), d["listing_id"]))
#|    su, bu = await db.get_user(d["seller_id"]) or {"lang": "uk"}, await db.get_user(d["buyer_id"]) or {"lang": "uk"}
#|    await tell(bot, d["seller_id"], L(su, f"💰 Угода #{did} завершена. На баланс зараховано <b>{fm(d['price'] - d['fee'])}</b>.", f"💰 Сделка #{did} завершена. На баланс зачислено <b>{fm(d['price'] - d['fee'])}</b>."))
#|    await tell(bot, d["buyer_id"], L(bu, f"✅ Угода #{did} завершена. Приємної гри!", f"✅ Сделка #{did} завершена. Приятной игры!"))
#|    try:
#|        import engage
#|        await engage.grant_xp(bot, d["buyer_id"], 20)
#|        await engage.grant_xp(bot, d["seller_id"], 25)
#|    except Exception:
#|        pass
#|    return True
#|
#|
#|async def deal_dispute(bot, user: dict, did: int) -> bool:
#|    d = await db.fetchone("SELECT * FROM m_deals WHERE id=?", (did,))
#|    if not d or user["id"] not in (d["buyer_id"], d["seller_id"]):
#|        return False
#|    if await db.execute_rc("UPDATE m_deals SET status='dispute', updated=? WHERE id=? AND status IN ('paid','sent')", (db.now(), did)) != 1:
#|        return False
#|    await tell_admin(bot, f"⚠️ <b>Спір по угоді #{did}</b>\n📦 {esc(d['name'])} · {fm(d['price'])}\nВідкрив: {user_link(user)}\nПокупець ID <code>{d['buyer_id']}</code> · продавець ID <code>{d['seller_id']}</code>", deal_kb_admin(did))
#|    return True
#|
#|
#|async def deal_refund(bot, did: int, relist=True) -> bool:
#|    d = await db.fetchone("SELECT * FROM m_deals WHERE id=?", (did,))
#|    if not d or await db.execute_rc("UPDATE m_deals SET status='refunded', updated=? WHERE id=? AND status IN ('paid','sent','dispute')", (db.now(), did)) != 1:
#|        return False
#|    await credit(d["buyer_id"], d["price"], "refund", f"deal#{did}", d["name"])
#|    await db.execute("UPDATE m_listings SET status=?, updated=? WHERE id=?", ("active" if relist else "cancelled", db.now(), d["listing_id"]))
#|    bu = await db.get_user(d["buyer_id"]) or {"lang": "uk"}
#|    su = await db.get_user(d["seller_id"]) or {"lang": "uk"}
#|    await tell(bot, d["buyer_id"], L(bu, f"↩️ Угоду #{did} скасовано, <b>{fm(d['price'])}</b> повернуто на баланс.", f"↩️ Сделка #{did} отменена, <b>{fm(d['price'])}</b> возвращены на баланс."))
#|    await tell(bot, d["seller_id"], L(su, f"↩️ Угоду #{did} скасовано. Оголошення {'знову активне' if relist else 'знято'}.", f"↩️ Сделка #{did} отменена. Объявление {'снова активно' if relist else 'снято'}."))
#|    return True
#|
#|
#|# ───────────── швидкий викуп магазином ─────────────
#|async def qs_offer(product_id: int, payout: str) -> dict | None:
#|    s = await db.settings()
#|    p = await db.get_product(int(product_id or 0))
#|    if not p:
#|        return None
#|    if payout == "wallet":
#|        return {"offer": K(p["price"] * fnum(s, "qs_rate_wallet", 55) / 100), "unit": "₴", "product": p}
#|    return {"offer": int(round(p["price"] * fnum(s, "qs_coins_per_uah", 10) * fnum(s, "qs_rate_coins", 60) / 100)), "unit": "🪙", "product": p}
#|
#|
#|async def qs_create(bot, user: dict, d: dict):
#|    s = await db.settings()
#|    if s.get("qs_on") != "1":
#|        return None, "qs_off"
#|    payout = "wallet" if d.get("payout") == "wallet" else "coins"
#|    nick = (d.get("nick") or user.get("roblox_nick") or "").strip()[:40]
#|    if not nick:
#|        return None, "nick_required"
#|    open_n = (await db.fetchone("SELECT COUNT(*) c FROM m_quick WHERE user_id=? AND status IN ('pending','accepted')", (user["id"],)))["c"]
#|    if open_n >= int(fnum(s, "qs_max_open", 4)):
#|        return None, "qs_limit"
#|    pid, name, game, photo, offer = int(d.get("product_id") or 0), (d.get("name") or "").strip()[:60], d.get("game") or "adopt", photo_ok(d.get("photo")), 0
#|    if pid:
#|        q = await qs_offer(pid, payout)
#|        if not q:
#|            return None, "qs_bad"
#|        name, game, photo, offer = q["product"]["name"], q["product"]["game"], photo or q["product"].get("photo") or "", q["offer"]
#|    else:
#|        offer = K(d.get("ask")) if payout == "wallet" else int(float(d.get("ask") or 0))
#|    if len(name) < 2 or offer <= 0:
#|        return None, "qs_bad"
#|    qid = await db.execute("INSERT INTO m_quick(user_id,game,name,photo,nick,product_id,payout,offer,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?)",
#|                           (user["id"], game if game in ("adopt", "mm2") else "adopt", name, photo, nick, pid, payout, offer, db.now(), db.now()))
#|    await db.set_nick(user["id"], nick)
#|    shown = fm(offer) if payout == "wallet" else f"{offer} 🪙"
#|    await tell_admin(bot, f"⚡ <b>Швидкий викуп #{qid}</b>\n👤 {user_link(user)}\n📦 {esc(name)} ({game.upper()}) · Roblox: <code>{esc(nick)}</code>\n💵 Пропозиція: <b>{shown}</b> ({'на баланс ₴' if payout == 'wallet' else 'монети'}){'' if pid else ' · ⚠ ціну вказав гравець'}",
#|                     kb([[("✅ Прийняти", f"vq:ok:{qid}"), ("❌ Відхилити", f"vq:no:{qid}")]]), "")
#|    return {"id": qid, "offer": offer if payout == "coins" else U(offer), "payout": payout}, None
#|
#|
#|async def qs_resolve(bot, qid: int, act: str) -> bool:
#|    q = await db.fetchone("SELECT * FROM m_quick WHERE id=?", (qid,))
#|    if not q:
#|        return False
#|    u = await db.get_user(q["user_id"]) or {"lang": "uk"}
#|    shown = fm(q["offer"]) if q["payout"] == "wallet" else f"{q['offer']} 🪙"
#|    if act == "ok":
#|        if await db.execute_rc("UPDATE m_quick SET status='accepted', updated=? WHERE id=? AND status='pending'", (db.now(), qid)) != 1:
#|            return False
#|        nick = (await db.setting("mk_shop_nick", "")) or "—"
#|        await tell(bot, q["user_id"], L(u, f"⚡ Викуп #{qid} <b>прийнято</b>: {esc(q['name'])} за <b>{shown}</b>.\n🎮 Передайте предмет у Roblox гравцю <code>{esc(nick)}</code> — виплата одразу після отримання.",
#|                                        f"⚡ Выкуп #{qid} <b>принят</b>: {esc(q['name'])} за <b>{shown}</b>.\n🎮 Передайте предмет в Roblox игроку <code>{esc(nick)}</code> — выплата сразу после получения."))
#|        await tell_admin(bot, f"⚡ Викуп #{qid} прийнято. Коли отримаєш предмет від <code>{esc(q['nick'])}</code> — тисни:", kb([[("💰 Отримав, виплатити", f"vq:paid:{qid}"), ("❌ Скасувати", f"vq:no:{qid}")]]))
#|        return True
#|    if act == "paid":
#|        if await db.execute_rc("UPDATE m_quick SET status='paid', updated=? WHERE id=? AND status='accepted'", (db.now(), qid)) != 1:
#|            return False
#|        if q["payout"] == "wallet":
#|            await credit(q["user_id"], q["offer"], "quick_sell", f"#{qid}", q["name"])
#|        else:
#|            import engage
#|            await engage.player(q["user_id"])
#|            await engage.add(q["user_id"], coins=q["offer"])
#|        await tell(bot, q["user_id"], L(u, f"💰 Викуп #{qid} виплачено: <b>{shown}</b>. Дякуємо!", f"💰 Выкуп #{qid} выплачен: <b>{shown}</b>. Спасибо!"))
#|        return True
#|    if await db.execute_rc("UPDATE m_quick SET status='rejected', updated=? WHERE id=? AND status IN ('pending','accepted')", (db.now(), qid)) != 1:
#|        return False
#|    await tell(bot, q["user_id"], L(u, f"❌ Викуп #{qid} відхилено.", f"❌ Выкуп #{qid} отклонён."))
#|    return True
#|
#|
#|async def qs_mine(uid: int):
#|    rows = await db.fetchall("SELECT * FROM m_quick WHERE user_id=? ORDER BY id DESC LIMIT 20", (uid,))
#|    return [{"id": r["id"], "name": r["name"], "game": r["game"], "payout": r["payout"], "status": r["status"], "created": r["created"],
#|             "offer": U(r["offer"]) if r["payout"] == "wallet" else r["offer"]} for r in rows]
#|
#|
#|# ───────────── фонова обробка: авто-завершення / авто-повернення угод ─────────────
#|async def sweep(bot):
#|    s = await db.settings()
#|    hours = max(1, int(fnum(s, "mk_auto_hours", 24)))
#|    cut = db.now() - hours * 3600
#|    for d in await db.fetchall("SELECT id FROM m_deals WHERE status='sent' AND updated<?", (cut,)):
#|        await deal_complete(bot, d["id"])
#|    for d in await db.fetchall("SELECT id FROM m_deals WHERE status='paid' AND updated<?", (cut,)):
#|        await deal_refund(bot, d["id"], relist=False)
#|
#|
#|# ───────────── адмін ─────────────
#|async def admin_overview() -> dict:
#|    one = lambda q: db.fetchone(q)
#|    bal = await one("SELECT COALESCE(SUM(bal),0) s, COUNT(*) n FROM wallets")
#|    tp = await one("SELECT COALESCE(SUM(amount),0) s, COUNT(*) n FROM topups WHERE status='ok'")
#|    deals = await one("SELECT COUNT(*) n, COALESCE(SUM(price),0) s, COALESCE(SUM(fee),0) f FROM m_deals WHERE status='done'")
#|    return {"wallets": bal["n"], "balances": U(bal["s"]), "topups_sum": U(tp["s"]), "topups_n": tp["n"], "deals_n": deals["n"], "deals_sum": U(deals["s"]), "fees": U(deals["f"]),
#|            "pending": {"topups": (await one("SELECT COUNT(*) c FROM topups WHERE status IN ('new','checking')"))["c"],
#|                        "withdrawals": (await one("SELECT COUNT(*) c FROM withdrawals WHERE status='new'"))["c"],
#|                        "listings": (await one("SELECT COUNT(*) c FROM m_listings WHERE status='pending'"))["c"],
#|                        "deals": (await one("SELECT COUNT(*) c FROM m_deals WHERE status IN ('paid','sent','dispute')"))["c"],
#|                        "quick": (await one("SELECT COUNT(*) c FROM m_quick WHERE status IN ('pending','accepted')"))["c"]}}
#|
#|
#|async def admin_queue() -> dict:
#|    j = lambda rows, amt=("amount",): [{**r, **{a: U(r[a]) for a in amt if a in r}} for r in rows]
#|    return {
#|        "topups": j(await db.fetchall("SELECT t.*, u.first_name, u.username FROM topups t LEFT JOIN users u ON u.id=t.user_id WHERE t.status IN ('new','checking') ORDER BY t.id DESC LIMIT 40")),
#|        "withdrawals": j(await db.fetchall("SELECT w.*, u.first_name, u.username FROM withdrawals w LEFT JOIN users u ON u.id=w.user_id WHERE w.status='new' ORDER BY w.id DESC LIMIT 40"), ("amount", "fee")),
#|        "listings": j(await db.fetchall("SELECT l.*, u.first_name, u.username FROM m_listings l LEFT JOIN users u ON u.id=l.seller_id WHERE l.status='pending' ORDER BY l.id DESC LIMIT 40"), ("price",)),
#|        "deals": j(await db.fetchall("SELECT d.*, u.first_name FROM m_deals d LEFT JOIN users u ON u.id=d.buyer_id WHERE d.status IN ('paid','sent','dispute') ORDER BY d.id DESC LIMIT 40"), ("price", "fee")),
#|        "quick": [{**r, "offer": U(r["offer"]) if r["payout"] == "wallet" else r["offer"]} for r in await db.fetchall(
#|            "SELECT q.*, u.first_name, u.username FROM m_quick q LEFT JOIN users u ON u.id=q.user_id WHERE q.status IN ('pending','accepted') ORDER BY q.id DESC LIMIT 40")],
#|    }
#|
#|
#|async def admin_adjust(uid: int, amount, note="") -> bool:
#|    kop = K(amount)
#|    if kop == 0:
#|        return False
#|    if kop > 0:
#|        return await credit(uid, kop, "admin", "", note or "корекція адміном")
#|    return await debit(uid, -kop, "admin", "", note or "корекція адміном", allow_frozen=True)
#|@@END
#|@@FILE shopbot/arcade.py
#|"""Arcade — розширений ігровий шар Mini App: 10 ігор (скриньки, Hi-Lo, міни, краш, плінко, слоти, монетка, memory, тап-гонка, вікторина),
#|зоопарк петів (пасивний дохід), батл-пас, косметика, лотерея з призом із магазину, джекпот, дуелі, бонуси, подарунки, рейтинги.
#|
#|Усе — на внутрішніх монетах 🪙/квитках 🎟/енергії ⚡ (engage). Жодних знижок і промокодів. Результат рахується лише на сервері.
#|Щоденний ліміт чистого виграшу (ar_daily_cap) стримує інфляцію монет; RTP усіх ігор < 100%."""
#|import asyncio
#|import json
#|import logging
#|import math
#|import random
#|import time
#|
#|import config
#|import db
#|import engage
#|
#|log = logging.getLogger("arcade")
#|rnd = random.SystemRandom()
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS ar_kv (user_id INTEGER, k TEXT, v TEXT, PRIMARY KEY (user_id, k));
#|CREATE TABLE IF NOT EXISTS ar_daily (user_id INTEGER, day INTEGER, won INTEGER DEFAULT 0, PRIMARY KEY (user_id, day));
#|CREATE TABLE IF NOT EXISTS ar_stats (user_id INTEGER, week INTEGER, games INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, won INTEGER DEFAULT 0, best INTEGER DEFAULT 0,
#|    PRIMARY KEY (user_id, week));
#|CREATE TABLE IF NOT EXISTS ar_pets (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, kind TEXT, rarity TEXT, level INTEGER DEFAULT 1, created INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_ar_pets_user ON ar_pets(user_id);
#|CREATE TABLE IF NOT EXISTS ar_inv (user_id INTEGER, item TEXT, ts INTEGER, PRIMARY KEY (user_id, item));
#|CREATE TABLE IF NOT EXISTS ar_raffle (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, product_id INTEGER, price INTEGER, ends INTEGER, status TEXT DEFAULT 'open',
#|    winner INTEGER DEFAULT 0, created INTEGER);
#|CREATE TABLE IF NOT EXISTS ar_raffle_tix (raffle_id INTEGER, user_id INTEGER, n INTEGER DEFAULT 0, PRIMARY KEY (raffle_id, user_id));
#|CREATE TABLE IF NOT EXISTS ar_jp (id INTEGER PRIMARY KEY AUTOINCREMENT, status TEXT DEFAULT 'open', ends INTEGER, pot INTEGER DEFAULT 0, winner INTEGER DEFAULT 0, created INTEGER);
#|CREATE TABLE IF NOT EXISTS ar_jp_bets (id INTEGER PRIMARY KEY AUTOINCREMENT, jp_id INTEGER, user_id INTEGER, amount INTEGER);
#|CREATE TABLE IF NOT EXISTS ar_duels (id INTEGER PRIMARY KEY AUTOINCREMENT, creator INTEGER, opponent INTEGER DEFAULT 0, stake INTEGER, status TEXT DEFAULT 'open',
#|    winner INTEGER DEFAULT 0, created INTEGER);
#|"""
#|ADEF = {"ar_on": "1", "ar_min_bet": "10", "ar_max_bet": "300", "ar_daily_cap": "2500", "ar_season": "S1", "ar_pass_price": "1500", "ar_raffle_max": "50",
#|        "ar_jp_round": "180", "ar_jp_min": "10", "ar_jp_max": "500", "ar_gift_max": "500", "ar_zoo_slots": "12", "ar_zoo_hours": "8"}
#|
#|# ───────────── довідники ─────────────
#|RARS = ["common", "rare", "epic", "legendary", "mythic"]
#|PETS = {"common": [("🐶", "Пес", "Пёс"), ("🐱", "Кіт", "Кот"), ("🐰", "Кролик", "Кролик"), ("🐹", "Хом'як", "Хомяк")],
#|        "rare": [("🦊", "Лис", "Лис"), ("🐼", "Панда", "Панда"), ("🐨", "Коала", "Коала"), ("🐯", "Тигр", "Тигр")],
#|        "epic": [("🦄", "Єдиноріг", "Единорог"), ("🐲", "Дракончик", "Дракончик"), ("🦉", "Сова", "Сова")],
#|        "legendary": [("🦚", "Павич", "Павлин"), ("🐉", "Давній дракон", "Древний дракон")],
#|        "mythic": [("🪐", "Космокіт", "Космокот"), ("👑", "Король петів", "Король питомцев")]}
#|INCOME = {"common": 1.5, "rare": 4, "epic": 10, "legendary": 28, "mythic": 70}           # монет/год на 1 рівні
#|LVL_COST = {"common": 60, "rare": 150, "epic": 400, "legendary": 1000, "mythic": 2500}
#|EGGS = {"basic": (100, [70, 22, 6, 1.8, 0.2]), "rare": (450, [35, 40, 19, 5.5, 0.5]), "mythic": (1800, [0, 30, 50, 17, 3])}
#|AVATARS = {"😎": 0, "🤠": 100, "🥷": 150, "👻": 200, "🤖": 300, "🦸": 400, "🧙": 600, "🐲": 900, "👑": 1500, "💎": 3000}
#|FRAMES = {"f_none": 0, "f_gold": 500, "f_neon": 800, "f_fire": 1200, "f_ice": 1500, "f_rainbow": 2500}
#|PLINKO = {"low": [5, 2, 1.1, 0.9, 0.4, 0.9, 1.1, 2, 5], "high": [20, 4.5, 1.2, 0.35, 0.2, 0.35, 1.2, 4.5, 20]}
#|SLOT_SYM = [("🍒", 30), ("🍋", 25), ("🍇", 20), ("🔔", 14), ("⭐", 8), ("💎", 3)]
#|SLOT_PAY3 = {"🍒": 5, "🍋": 8, "🍇": 12, "🔔": 20, "⭐": 50, "💎": 200}
#|MEM_SYM = ["🐶", "🐱", "🦊", "🐼", "🦄", "🐲"]
#|TRIVIA = [
#|    ("Скільки однакових повністю виросших петів потрібно для Neon у Adopt Me?", "Сколько одинаковых полностью выросших петов нужно для Neon в Adopt Me?", ["2", "3", "4", "6"], 2),
#|    ("З чого створюється Mega Neon?", "Из чего создаётся Mega Neon?", ["З 4 Neon", "З 2 Neon", "З яйця", "З 3 зілля"], 0),
#|    ("Яку роль у MM2 має гравець із ножем?", "Какую роль в MM2 имеет игрок с ножом?", ["Шериф", "Мирний", "Вбивця", "Герой"], 2),
#|    ("Хто в MM2 починає раунд із пістолетом?", "Кто в MM2 начинает раунд с пистолетом?", ["Шериф", "Вбивця", "Мирний", "Спостерігач"], 0),
#|    ("Яка валюта в Roblox?", "Какая валюта в Roblox?", ["Coins", "Robux", "Gems", "Stars"], 1),
#|    ("Яка рідкість в Adopt Me вища за Ultra-Rare?", "Какая редкость в Adopt Me выше Ultra-Rare?", ["Common", "Uncommon", "Rare", "Legendary"], 3),
#|    ("Яка з цих рідкостей існує в MM2?", "Какая из этих редкостей существует в MM2?", ["Godly", "Divine", "Epic", "Mythic"], 0),
#|    ("Що дає Fly Potion у Adopt Me?", "Что даёт Fly Potion в Adopt Me?", ["Швидкість", "Політ", "Невидимість", "Рівень"], 1),
#|    ("Як називається вбудований застосунок усередині Telegram-бота?", "Как называется встроенное приложение внутри Telegram-бота?", ["Mini App", "Widget", "Plugin", "Story"], 0),
#|    ("Яка планета найближча до Сонця?", "Какая планета ближе всего к Солнцу?", ["Венера", "Земля", "Меркурій", "Марс"], 2),
#|    ("Скільки буде 2 + 2 × 2?", "Сколько будет 2 + 2 × 2?", ["8", "6", "4", "10"], 1),
#|    ("Який колір утвориться зі змішування синього та жовтого?", "Какой цвет получится при смешивании синего и жёлтого?", ["Зелений", "Фіолетовий", "Помаранчевий", "Рожевий"], 0)]
#|
#|
#|# ───────────── утиліти ─────────────
#|def L(u, uk, ru):
#|    return ru if (u or {}).get("lang") == "ru" else uk
#|
#|
#|def fnum(s, key, default):
#|    try:
#|        return float(s.get(key) or default)
#|    except (TypeError, ValueError):
#|        return float(default)
#|
#|
#|async def migrate():
#|    await db._db.executescript(SCHEMA)
#|    for k, v in ADEF.items():
#|        await db._db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    await db._db.commit()
#|    await db.settings(refresh=True)
#|
#|
#|async def kv(uid: int, k: str, default=None):
#|    r = await db.fetchone("SELECT v FROM ar_kv WHERE user_id=? AND k=?", (uid, k))
#|    try:
#|        return json.loads(r["v"]) if r else default
#|    except ValueError:
#|        return default
#|
#|
#|async def kv_set(uid: int, k: str, v):
#|    await db.execute("INSERT INTO ar_kv(user_id,k,v) VALUES(?,?,?) ON CONFLICT(user_id,k) DO UPDATE SET v=excluded.v", (uid, k, json.dumps(v, ensure_ascii=False)))
#|
#|
#|async def day_now() -> int:
#|    return engage.day_idx(engage.num(await db.settings(), "eng_tz", 2))
#|
#|
#|async def me(uid: int) -> dict:
#|    p = await engage.player(uid)
#|    return {"coins": p["coins"], "tickets": p["tickets"], "energy": p["energy"], "emax": p["emax"]}
#|
#|
#|async def bet_of(uid: int, b: dict):
#|    s = await db.settings()
#|    lo, hi = int(fnum(s, "ar_min_bet", 10)), int(fnum(s, "ar_max_bet", 300))
#|    try:
#|        bet = int(float(b.get("bet")))
#|    except (TypeError, ValueError):
#|        return None, "bet"
#|    if not lo <= bet <= hi:
#|        return None, "bet"
#|    await engage.player(uid)
#|    if not await engage.spend(uid, coins=bet):
#|        return None, "coins"
#|    return bet, None
#|
#|
#|async def settle(bot, uid: int, bet: int, payout: int, rounds: int = 1):
#|    """Виплата з урахуванням щоденного ліміту чистого виграшу + XP, квести, батл-пас, статистика. Повертає (виплачено, обмежено)."""
#|    s = await db.settings()
#|    cap, d = int(fnum(s, "ar_daily_cap", 2500)), await day_now()
#|    r = await db.fetchone("SELECT won FROM ar_daily WHERE user_id=? AND day=?", (uid, d))
#|    used, net, capped = (r["won"] if r else 0), payout - bet, False
#|    if net > 0:
#|        allow = max(0, cap - used)
#|        if net > allow:
#|            payout, net, capped = bet + allow, allow, True
#|        if net > 0:
#|            await db.execute("INSERT INTO ar_daily(user_id,day,won) VALUES(?,?,?) ON CONFLICT(user_id,day) DO UPDATE SET won=won+?", (uid, d, net, net))
#|    if payout > 0:
#|        await engage.add(uid, coins=payout)
#|        await db.execute("UPDATE player_stats SET coins_earned=MAX(0, coins_earned-?) WHERE user_id=?", (min(bet, payout), uid))
#|    wk = engage.week_idx(d)
#|    for w in (wk, 0):
#|        await db.execute("INSERT INTO ar_stats(user_id,week,games,wins,won,best) VALUES(?,?,1,?,?,?) ON CONFLICT(user_id,week) DO UPDATE SET games=games+1, wins=wins+?, won=won+?, best=MAX(best,?)",
#|                         (uid, w, 1 if net > 0 else 0, max(0, net), max(0, net), 1 if net > 0 else 0, max(0, net), max(0, net)))
#|    await after(bot, uid, rounds)
#|    return payout, capped
#|
#|
#|async def after(bot, uid: int, rounds: int = 1):
#|    try:
#|        await engage.grant_xp(bot, uid, 4 + min(6, rounds))
#|        await engage.progress(uid, "game")
#|        await db.execute("UPDATE player_stats SET games_played=games_played+1 WHERE user_id=?", (uid,))
#|        await bp_add(uid, 5)
#|        await engage.check_achievements(bot, uid)
#|    except Exception as e:
#|        log.warning("after-game hooks failed: %s", e)
#|
#|
#|async def active(uid: int, kind: str):
#|    r = await db.fetchone("SELECT id FROM game_sessions WHERE user_id=? AND kind=? AND status='active' AND ts>?", (uid, kind, db.now() - 3600))
#|    return await engage._load(uid, r["id"]) if r else None
#|
#|
#|async def close_sess(sid: int) -> bool:
#|    return await db.execute_rc("UPDATE game_sessions SET status='done' WHERE id=? AND status='active'", (sid,)) == 1
#|
#|
#|async def put_state(sid: int, st: dict):
#|    await db.execute("UPDATE game_sessions SET state=? WHERE id=?", (json.dumps(st), sid))
#|
#|
#|async def new_sess(uid: int, kind: str, st: dict) -> int:
#|    await db.execute("UPDATE game_sessions SET status='abandoned' WHERE user_id=? AND kind=? AND status='active'", (uid, kind))
#|    return await db.execute("INSERT INTO game_sessions(user_id,kind,state,ts) VALUES(?,?,?,?)", (uid, kind, json.dumps(st), db.now()))
#|
#|
#|def fail(err, **kw):
#|    return {"ok": False, "error": err, **kw}
#|
#|
#|# ───────────── МІНИ ─────────────
#|def mines_mult(m: int, k: int) -> float:
#|    p = 1.0
#|    for i in range(k):
#|        p *= (25 - i) / (25 - m - i)
#|    return round(0.92 * p, 2)
#|
#|
#|async def g_mines(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "start":
#|        sess = await active(uid, "a_mines")
#|        if sess:
#|            st = sess["state"]
#|            return {"ok": True, "sid": sess["id"], "resume": True, "m": st["m"], "open": st["open"], "bet": st["bet"], "mult": mines_mult(st["m"], len(st["open"])), "next": mines_mult(st["m"], len(st["open"]) + 1)}
#|        m = int(b.get("m") or 3)
#|        m = m if m in (3, 5, 8, 12) else 3
#|        bet, err = await bet_of(uid, b)
#|        if err:
#|            return fail(err)
#|        st = {"m": m, "mines": rnd.sample(range(25), m), "open": [], "bet": bet}
#|        sid = await new_sess(uid, "a_mines", st)
#|        return {"ok": True, "sid": sid, "m": m, "open": [], "bet": bet, "mult": 1, "next": mines_mult(m, 1)}
#|    sess = await engage._load(uid, int(b.get("sid") or 0))
#|    if not sess or sess["kind"] != "a_mines":
#|        return fail("gone")
#|    st = sess["state"]
#|    if a == "pick":
#|        i = int(b.get("i", -1))
#|        if not 0 <= i < 25 or i in st["open"]:
#|            return fail("bad")
#|        if i in st["mines"]:
#|            if not await close_sess(sess["id"]):
#|                return fail("gone")
#|            await settle(bot, uid, st["bet"], 0, len(st["open"]))
#|            return {"ok": True, "boom": True, "mines": st["mines"], "i": i}
#|        st["open"].append(i)
#|        k = len(st["open"])
#|        if k >= 25 - st["m"]:
#|            return await g_mines(bot, user, "cash", b)
#|        await put_state(sess["id"], st)
#|        return {"ok": True, "boom": False, "i": i, "mult": mines_mult(st["m"], k), "next": mines_mult(st["m"], k + 1), "win": int(st["bet"] * mines_mult(st["m"], k))}
#|    if a == "cash":
#|        if not st["open"] or not await close_sess(sess["id"]):
#|            return fail("gone")
#|        pay, capped = await settle(bot, uid, st["bet"], int(st["bet"] * mines_mult(st["m"], len(st["open"]))), len(st["open"]))
#|        return {"ok": True, "cashed": True, "pay": pay, "capped": capped, "mines": st["mines"]}
#|    return fail("bad")
#|
#|
#|# ───────────── КРАШ ─────────────
#|GROW = 0.09
#|
#|
#|def crash_mult(t0: float) -> float:
#|    return math.exp(GROW * max(0.0, time.time() - t0))
#|
#|
#|async def g_crash(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "start":
#|        if await active(uid, "a_crash"):
#|            return fail("active")
#|        bet, err = await bet_of(uid, b)
#|        if err:
#|            return fail(err)
#|        cp = max(1.0, min(100.0, 0.92 / (1 - rnd.random())))
#|        sid = await new_sess(uid, "a_crash", {"bet": bet, "cp": round(cp, 2), "t0": time.time()})
#|        return {"ok": True, "sid": sid, "bet": bet, "grow": GROW}
#|    sess = await engage._load(uid, int(b.get("sid") or 0))
#|    if not sess or sess["kind"] != "a_crash":
#|        return fail("gone")
#|    st = sess["state"]
#|    m = crash_mult(st["t0"])
#|    if m >= st["cp"]:
#|        if await close_sess(sess["id"]):
#|            await settle(bot, uid, st["bet"], 0)
#|        return {"ok": True, "crashed": True, "cp": st["cp"]}
#|    if a == "poll":
#|        return {"ok": True, "crashed": False, "m": round(m, 2)}
#|    if a == "cash":
#|        if not await close_sess(sess["id"]):
#|            return fail("gone")
#|        mult = math.floor(m * 100) / 100
#|        pay, capped = await settle(bot, uid, st["bet"], int(st["bet"] * mult))
#|        return {"ok": True, "crashed": False, "cashed": True, "m": mult, "pay": pay, "capped": capped, "cp": st["cp"]}
#|    return fail("bad")
#|
#|
#|# ───────────── МОНЕТКА ─────────────
#|FLIP_P, FLIP_X, FLIP_MAX = 0.48, 1.9, 8
#|
#|
#|async def g_flip(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "start":
#|        sess = await active(uid, "a_flip")
#|        if sess:
#|            st = sess["state"]
#|            return {"ok": True, "sid": sess["id"], "resume": True, "streak": st["streak"], "bet": st["bet"], "win": int(st["bet"] * FLIP_X ** st["streak"])}
#|        bet, err = await bet_of(uid, b)
#|        if err:
#|            return fail(err)
#|        return {"ok": True, "sid": await new_sess(uid, "a_flip", {"bet": bet, "streak": 0}), "streak": 0, "bet": bet, "win": 0}
#|    sess = await engage._load(uid, int(b.get("sid") or 0))
#|    if not sess or sess["kind"] != "a_flip":
#|        return fail("gone")
#|    st = sess["state"]
#|    if a == "flip":
#|        if rnd.random() < FLIP_P:
#|            st["streak"] += 1
#|            if st["streak"] >= FLIP_MAX:
#|                if not await close_sess(sess["id"]):
#|                    return fail("gone")
#|                pay, capped = await settle(bot, uid, st["bet"], int(st["bet"] * FLIP_X ** st["streak"]), st["streak"])
#|                return {"ok": True, "win": True, "done": True, "pay": pay, "capped": capped, "streak": st["streak"]}
#|            await put_state(sess["id"], st)
#|            return {"ok": True, "win": True, "done": False, "streak": st["streak"], "prize": int(st["bet"] * FLIP_X ** st["streak"])}
#|        if not await close_sess(sess["id"]):
#|            return fail("gone")
#|        await settle(bot, uid, st["bet"], 0, st["streak"])
#|        return {"ok": True, "win": False, "done": True}
#|    if a == "cash":
#|        if st["streak"] < 1 or not await close_sess(sess["id"]):
#|            return fail("gone")
#|        pay, capped = await settle(bot, uid, st["bet"], int(st["bet"] * FLIP_X ** st["streak"]), st["streak"])
#|        return {"ok": True, "cashed": True, "pay": pay, "capped": capped}
#|    return fail("bad")
#|
#|
#|# ───────────── ПЛІНКО / СЛОТИ ─────────────
#|async def g_plinko(bot, user, a, b):
#|    bet, err = await bet_of(user["id"], b)
#|    if err:
#|        return fail(err)
#|    risk = "high" if b.get("risk") == "high" else "low"
#|    path = [rnd.randrange(2) for _ in range(8)]
#|    slot = sum(path)
#|    mult = PLINKO[risk][slot]
#|    pay, capped = await settle(bot, user["id"], bet, int(bet * mult))
#|    return {"ok": True, "path": path, "slot": slot, "mult": mult, "pay": pay, "capped": capped, "table": PLINKO[risk]}
#|
#|
#|def _slot():
#|    pick = rnd.uniform(0, sum(w for _, w in SLOT_SYM))
#|    for s, w in SLOT_SYM:
#|        pick -= w
#|        if pick <= 0:
#|            return s
#|    return SLOT_SYM[0][0]
#|
#|
#|async def g_slots(bot, user, a, b):
#|    bet, err = await bet_of(user["id"], b)
#|    if err:
#|        return fail(err)
#|    reels = [_slot() for _ in range(3)]
#|    mult = 0.0
#|    if reels[0] == reels[1] == reels[2]:
#|        mult = SLOT_PAY3[reels[0]]
#|    else:
#|        ch = reels.count("🍒")
#|        if ch == 2:
#|            mult = 1.0
#|        elif ch == 1:
#|            mult = 0.4
#|        elif len(set(reels)) == 2:
#|            mult = 0.25
#|    pay, capped = await settle(bot, user["id"], bet, int(bet * mult))
#|    return {"ok": True, "reels": reels, "mult": mult, "pay": pay, "capped": capped}
#|
#|
#|# ───────────── MEMORY ─────────────
#|async def g_memory(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "start":
#|        bet, err = await bet_of(uid, b)
#|        if err:
#|            return fail(err)
#|        cards = MEM_SYM * 2
#|        rnd.shuffle(cards)
#|        sid = await new_sess(uid, "a_mem", {"cards": cards, "matched": [], "first": None, "tries": 0, "bet": bet})
#|        return {"ok": True, "sid": sid, "bet": bet}
#|    sess = await engage._load(uid, int(b.get("sid") or 0))
#|    if not sess or sess["kind"] != "a_mem" or a != "flip":
#|        return fail("gone")
#|    st, i = sess["state"], int(b.get("i", -1))
#|    if not 0 <= i < 12 or i in st["matched"] or i == st["first"]:
#|        return fail("bad")
#|    sym = st["cards"][i]
#|    if st["first"] is None:
#|        st["first"] = i
#|        await put_state(sess["id"], st)
#|        return {"ok": True, "sym": sym}
#|    first, st["tries"] = st["first"], st["tries"] + 1
#|    st["first"] = None
#|    if st["cards"][first] == sym:
#|        st["matched"] += [first, i]
#|        if len(st["matched"]) == 12:
#|            if not await close_sess(sess["id"]):
#|                return fail("gone")
#|            t = st["tries"]
#|            mult = 3 if t <= 7 else 2 if t <= 9 else 1.3 if t <= 11 else 1 if t <= 14 else 0.5
#|            pay, capped = await settle(bot, uid, st["bet"], int(st["bet"] * mult), 3)
#|            return {"ok": True, "sym": sym, "match": True, "done": True, "tries": t, "mult": mult, "pay": pay, "capped": capped}
#|        await put_state(sess["id"], st)
#|        return {"ok": True, "sym": sym, "match": True, "first": first}
#|    await put_state(sess["id"], st)
#|    return {"ok": True, "sym": sym, "match": False, "first": first, "first_sym": st["cards"][first]}
#|
#|
#|# ───────────── ТАП-ГОНКА ─────────────
#|async def g_tap(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "start":
#|        await engage.player(uid)
#|        if not await engage.spend(uid, energy=1):
#|            return fail("energy")
#|        return {"ok": True, "sid": await new_sess(uid, "a_tap", {"t0": time.time()}), "secs": 10}
#|    sess = await engage._load(uid, int(b.get("sid") or 0))
#|    if not sess or sess["kind"] != "a_tap" or a != "finish":
#|        return fail("gone")
#|    el = time.time() - sess["state"]["t0"]
#|    if not close_sess_ok(el):
#|        await close_sess(sess["id"])
#|        return fail("early")
#|    if not await close_sess(sess["id"]):
#|        return fail("gone")
#|    taps = max(0, min(int(b.get("taps") or 0), int(min(el, 12) * 11) + 5))
#|    coins = min(80, taps // 2)
#|    pay, capped = await settle(bot, uid, 0, coins, 2)
#|    return {"ok": True, "taps": taps, "pay": pay, "capped": capped}
#|
#|
#|def close_sess_ok(el: float) -> bool:
#|    return 9.0 <= el <= 40.0
#|
#|
#|# ───────────── ВІКТОРИНА ─────────────
#|async def trivia_state(user) -> dict:
#|    uid, d = user["id"], await day_now()
#|    st = await kv(uid, "tv", None)
#|    if not st or st.get("day") != d:
#|        st = {"day": d, "idx": rnd.sample(range(len(TRIVIA)), 3), "i": 0, "ok": 0, "done": False}
#|        await kv_set(uid, "tv", st)
#|    return st
#|
#|
#|def _tq(user, st):
#|    q = TRIVIA[st["idx"][st["i"]]]
#|    return {"i": st["i"], "q": L(user, q[0], q[1]), "opts": q[2], "n": 3}
#|
#|
#|async def g_trivia(bot, user, a, b):
#|    uid = user["id"]
#|    st = await trivia_state(user)
#|    if a == "get":
#|        return {"ok": True, "done": st["done"], "ok_n": st["ok"], **({} if st["done"] else {"question": _tq(user, st)})}
#|    if a == "answer" and not st["done"]:
#|        q = TRIVIA[st["idx"][st["i"]]]
#|        good = int(b.get("a", -1)) == q[3]
#|        st["ok"] += 1 if good else 0
#|        st["i"] += 1
#|        res = {"ok": True, "good": good, "right": q[3]}
#|        reward = 20 if good else 0
#|        if st["i"] >= 3:
#|            st["done"] = True
#|            reward += 40 if st["ok"] == 3 else 0
#|            res["bonus"] = st["ok"] == 3
#|        await kv_set(uid, "tv", st)
#|        if reward:
#|            await engage.add(uid, coins=reward)
#|            res["pay"] = reward
#|        if st["done"]:
#|            await after(bot, uid, st["ok"])
#|            res["done"], res["ok_n"] = True, st["ok"]
#|        else:
#|            res["question"] = _tq(user, st)
#|        return res
#|    return fail("done")
#|
#|
#|# ───────────── ЗООПАРК ─────────────
#|def pet_info(p: dict, lang: str) -> dict:
#|    em = next((x for x in PETS[p["rarity"]] if x[0] == p["kind"]), PETS[p["rarity"]][0])
#|    inc = round(INCOME[p["rarity"]] * (1 + 0.4 * (p["level"] - 1)), 2)
#|    return {"id": p["id"], "emoji": em[0], "name": em[2] if lang == "ru" else em[1], "rarity": p["rarity"], "level": p["level"], "income": inc,
#|            "up_cost": LVL_COST[p["rarity"]] * p["level"] if p["level"] < 5 else 0}
#|
#|
#|async def zoo_state(user) -> dict:
#|    uid, s = user["id"], await db.settings()
#|    pets = await db.fetchall("SELECT * FROM ar_pets WHERE user_id=? ORDER BY id", (uid,))
#|    ts = await kv(uid, "zoo_ts", db.now())
#|    hrs = min(fnum(s, "ar_zoo_hours", 8), (db.now() - ts) / 3600)
#|    rate = sum(pet_info(p, "uk")["income"] for p in pets)
#|    return {"pets": [pet_info(p, user.get("lang", "uk")) for p in pets], "rate": round(rate, 2), "pending": int(rate * hrs), "slots": int(fnum(s, "ar_zoo_slots", 12)),
#|            "eggs": {k: v[0] for k, v in EGGS.items()}, "max_h": fnum(s, "ar_zoo_hours", 8)}
#|
#|
#|async def g_zoo(bot, user, a, b):
#|    uid, s = user["id"], await db.settings()
#|    if a == "state":
#|        return {"ok": True, **await zoo_state(user)}
#|    if a == "collect":
#|        z = await zoo_state(user)
#|        await kv_set(uid, "zoo_ts", db.now())
#|        if z["pending"] > 0:
#|            await engage.add(uid, coins=z["pending"])
#|            await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (z["pending"], uid))
#|        return {"ok": True, "pay": z["pending"]}
#|    if a == "hatch":
#|        egg = EGGS.get(b.get("egg"))
#|        n = (await db.fetchone("SELECT COUNT(*) c FROM ar_pets WHERE user_id=?", (uid,)))["c"]
#|        if not egg:
#|            return fail("bad")
#|        if n >= int(fnum(s, "ar_zoo_slots", 12)):
#|            return fail("slots")
#|        await zoo_collect_before(uid)
#|        await engage.player(uid)
#|        if not await engage.spend(uid, coins=egg[0]):
#|            return fail("coins")
#|        rar = rnd.choices(RARS, weights=egg[1])[0]
#|        em = rnd.choice(PETS[rar])
#|        pid = await db.execute("INSERT INTO ar_pets(user_id,kind,rarity,created) VALUES(?,?,?,?)", (uid, em[0], rar, db.now()))
#|        await after(bot, uid, 2)
#|        if rar in ("legendary", "mythic"):
#|            await engage.feed_add(uid, "pet", {"pet": em[0], "rar": rar})
#|        return {"ok": True, "pet": pet_info({"id": pid, "kind": em[0], "rarity": rar, "level": 1}, user.get("lang", "uk"))}
#|    p = await db.fetchone("SELECT * FROM ar_pets WHERE id=? AND user_id=?", (int(b.get("id") or 0), uid))
#|    if not p:
#|        return fail("gone")
#|    if a == "up":
#|        if p["level"] >= 5:
#|            return fail("max")
#|        await zoo_collect_before(uid)
#|        if not await engage.spend(uid, coins=LVL_COST[p["rarity"]] * p["level"]):
#|            return fail("coins")
#|        await db.execute("UPDATE ar_pets SET level=level+1 WHERE id=?", (p["id"],))
#|        return {"ok": True}
#|    if a == "sell":
#|        await zoo_collect_before(uid)
#|        if await db.execute_rc("DELETE FROM ar_pets WHERE id=? AND user_id=?", (p["id"], uid)) != 1:
#|            return fail("gone")
#|        pay = int(LVL_COST[p["rarity"]] * 0.5 * p["level"])
#|        await engage.add(uid, coins=pay)
#|        await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (pay, uid))
#|        return {"ok": True, "pay": pay}
#|    return fail("bad")
#|
#|
#|async def zoo_collect_before(uid: int):
#|    """Перед зміною складу зоопарку виплачуємо накопичене, щоб дохід не «стрибав»."""
#|    s = await db.settings()
#|    pets = await db.fetchall("SELECT * FROM ar_pets WHERE user_id=?", (uid,))
#|    ts = await kv(uid, "zoo_ts", db.now())
#|    hrs = min(fnum(s, "ar_zoo_hours", 8), (db.now() - ts) / 3600)
#|    pend = int(sum(pet_info(p, "uk")["income"] for p in pets) * hrs)
#|    if pend > 0:
#|        await engage.add(uid, coins=pend)
#|        await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (pend, uid))
#|    await kv_set(uid, "zoo_ts", db.now())
#|
#|
#|# ───────────── БАТЛ-ПАС ─────────────
#|def bp_free(l):
#|    return {"coins": 30 + 10 * l, **({"tickets": 1} if l % 5 == 0 else {}), **({"energy": 3} if l % 10 == 0 else {})}
#|
#|
#|def bp_prem(l):
#|    r = {"coins": 80 + 20 * l, **({"tickets": 1} if l % 3 == 0 else {})}
#|    if l == 10:
#|        r["item"] = "f_neon"
#|    if l == 20:
#|        r["item"] = "👑"
#|    if l == 30:
#|        r["item"] = "f_rainbow"
#|        r["tickets"] = 5
#|    return r
#|
#|
#|async def _bpk():
#|    return "bp:" + (await db.setting("ar_season", "S1"))
#|
#|
#|async def bp_add(uid: int, pts: int):
#|    k = await _bpk()
#|    st = await kv(uid, k, {"pts": 0, "prem": False, "free": [], "pr": []})
#|    st["pts"] += pts
#|    await kv_set(uid, k, st)
#|
#|
#|async def bp_state(user) -> dict:
#|    uid, k = user["id"], await _bpk()
#|    st = await kv(uid, k, {"pts": 0, "prem": False, "free": [], "pr": []})
#|    lv = min(30, st["pts"] // 100)
#|    return {"season": k[3:], "pts": st["pts"], "level": lv, "into": st["pts"] % 100 if lv < 30 else 100, "prem": st["prem"], "price": int(fnum(await db.settings(), "ar_pass_price", 1500)),
#|            "levels": [{"l": l, "free": bp_free(l), "prem": bp_prem(l), "got_f": l in st["free"], "got_p": l in st["pr"]} for l in range(1, 31)]}
#|
#|
#|async def grant(uid: int, r: dict):
#|    if r.get("coins") or r.get("tickets") or r.get("energy"):
#|        await engage.player(uid)
#|        await engage.add(uid, coins=r.get("coins", 0), tickets=r.get("tickets", 0), energy=r.get("energy", 0))
#|        if r.get("coins"):
#|            await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (r["coins"], uid))
#|    if r.get("item"):
#|        await db.execute("INSERT OR IGNORE INTO ar_inv(user_id,item,ts) VALUES(?,?,?)", (uid, r["item"], db.now()))
#|
#|
#|async def g_pass(bot, user, a, b):
#|    uid, k = user["id"], await _bpk()
#|    st = await kv(uid, k, {"pts": 0, "prem": False, "free": [], "pr": []})
#|    if a == "buy":
#|        if st["prem"]:
#|            return fail("have")
#|        await engage.player(uid)
#|        if not await engage.spend(uid, coins=int(fnum(await db.settings(), "ar_pass_price", 1500))):
#|            return fail("coins")
#|        st["prem"] = True
#|        await kv_set(uid, k, st)
#|        return {"ok": True}
#|    if a == "claim":
#|        l, track = int(b.get("l") or 0), b.get("track")
#|        if not 1 <= l <= 30 or st["pts"] // 100 < l:
#|            return fail("lock")
#|        if track == "prem":
#|            if not st["prem"] or l in st["pr"]:
#|                return fail("lock")
#|            st["pr"].append(l)
#|            r = bp_prem(l)
#|        else:
#|            if l in st["free"]:
#|                return fail("lock")
#|            st["free"].append(l)
#|            r = bp_free(l)
#|        await kv_set(uid, k, st)
#|        await grant(uid, r)
#|        return {"ok": True, "reward": r}
#|    return fail("bad")
#|
#|
#|# ───────────── КОСМЕТИКА ─────────────
#|async def cos_state(user) -> dict:
#|    uid = user["id"]
#|    own = {r["item"] for r in await db.fetchall("SELECT item FROM ar_inv WHERE user_id=?", (uid,))} | {"😎", "f_none"}
#|    eq = await kv(uid, "eq", {"avatar": "😎", "frame": "f_none"})
#|    return {"avatars": [{"id": k, "price": v, "own": k in own} for k, v in AVATARS.items()], "frames": [{"id": k, "price": v, "own": k in own} for k, v in FRAMES.items()], "eq": eq}
#|
#|
#|async def g_cos(bot, user, a, b):
#|    uid, item = user["id"], b.get("item")
#|    price = AVATARS.get(item, FRAMES.get(item))
#|    if price is None:
#|        return fail("bad")
#|    own = (await db.fetchone("SELECT 1 x FROM ar_inv WHERE user_id=? AND item=?", (uid, item))) or price == 0
#|    if a == "buy":
#|        if own:
#|            return fail("have")
#|        await engage.player(uid)
#|        if not await engage.spend(uid, coins=price):
#|            return fail("coins")
#|        await db.execute("INSERT OR IGNORE INTO ar_inv(user_id,item,ts) VALUES(?,?,?)", (uid, item, db.now()))
#|        own = True
#|    if a in ("buy", "equip"):
#|        if not own:
#|            return fail("lock")
#|        eq = await kv(uid, "eq", {"avatar": "😎", "frame": "f_none"})
#|        eq["avatar" if item in AVATARS else "frame"] = item
#|        await kv_set(uid, "eq", eq)
#|        return {"ok": True, "eq": eq}
#|    return fail("bad")
#|
#|
#|# ───────────── ЛОТЕРЕЯ ─────────────
#|async def raffle_state(user) -> dict | None:
#|    r = await db.fetchone("SELECT * FROM ar_raffle WHERE status='open' ORDER BY id DESC LIMIT 1")
#|    last = await db.fetchone("SELECT r.title, r.winner, u.first_name FROM ar_raffle r LEFT JOIN users u ON u.id=r.winner WHERE r.status='done' AND r.winner>0 ORDER BY r.id DESC LIMIT 1")
#|    out = {"last": ({"title": last["title"], "winner": (last["first_name"] or "—")[:12]} if last else None), "open": None}
#|    if r:
#|        p = await db.get_product(r["product_id"]) or {}
#|        tot = (await db.fetchone("SELECT COALESCE(SUM(n),0) s, COUNT(*) c FROM ar_raffle_tix WHERE raffle_id=?", (r["id"],)))
#|        mine = await db.fetchone("SELECT n FROM ar_raffle_tix WHERE raffle_id=? AND user_id=?", (r["id"], user["id"]))
#|        out["open"] = {"id": r["id"], "title": r["title"], "price": r["price"], "ends": r["ends"], "tickets": tot["s"], "players": tot["c"], "mine": mine["n"] if mine else 0,
#|                       "prize": p.get("name", "—"), "photo": p.get("photo", ""), "max": int(fnum(await db.settings(), "ar_raffle_max", 50))}
#|    return out
#|
#|
#|async def g_raffle(bot, user, a, b):
#|    uid = user["id"]
#|    r = await db.fetchone("SELECT * FROM ar_raffle WHERE status='open' AND ends>? ORDER BY id DESC LIMIT 1", (db.now(),))
#|    if a != "buy" or not r:
#|        return fail("gone")
#|    n = max(1, min(int(b.get("n") or 1), 50))
#|    cap = int(fnum(await db.settings(), "ar_raffle_max", 50))
#|    have = await db.fetchone("SELECT n FROM ar_raffle_tix WHERE raffle_id=? AND user_id=?", (r["id"], uid))
#|    if (have["n"] if have else 0) + n > cap:
#|        return fail("max")
#|    await engage.player(uid)
#|    if not await engage.spend(uid, coins=r["price"] * n):
#|        return fail("coins")
#|    await db.execute("INSERT INTO ar_raffle_tix(raffle_id,user_id,n) VALUES(?,?,?) ON CONFLICT(raffle_id,user_id) DO UPDATE SET n=n+?", (r["id"], uid, n, n))
#|    await bp_add(uid, 2)
#|    return {"ok": True}
#|
#|
#|async def raffle_create(title: str, product_id: int, price: int, hours: float) -> int | None:
#|    if not await db.get_product(product_id):
#|        return None
#|    await db.execute("UPDATE ar_raffle SET status='cancelled' WHERE status='open'")
#|    return await db.execute("INSERT INTO ar_raffle(title,product_id,price,ends,created) VALUES(?,?,?,?,?)",
#|                            ((title or "Розіграш")[:60], product_id, max(1, int(price)), db.now() + int(hours * 3600), db.now()))
#|
#|
#|async def raffle_draw(bot):
#|    for r in await db.fetchall("SELECT * FROM ar_raffle WHERE status='open' AND ends<=?", (db.now(),)):
#|        if await db.execute_rc("UPDATE ar_raffle SET status='done' WHERE id=? AND status='open'", (r["id"],)) != 1:
#|            continue
#|        rows = await db.fetchall("SELECT user_id, n FROM ar_raffle_tix WHERE raffle_id=?", (r["id"],))
#|        if not rows:
#|            continue
#|        pick, win = rnd.uniform(0, sum(x["n"] for x in rows)), rows[-1]["user_id"]
#|        for x in rows:
#|            pick -= x["n"]
#|            if pick <= 0:
#|                win = x["user_id"]
#|                break
#|        await db.execute("UPDATE ar_raffle SET winner=? WHERE id=?", (win, r["id"]))
#|        p = await db.get_product(r["product_id"])
#|        u = await db.get_user(win) or {"lang": "uk", "id": win}
#|        if p:
#|            await db.inv_add(win, {**p, "value": p["price"]}, "raffle")
#|        await engage.feed_add(win, "raffle", {"prize": p["name"] if p else r["title"]})
#|        try:
#|            await bot.send_message(win, L(u, f"🎉 <b>Ти виграв у лотереї!</b>\n🎁 {(p or {}).get('name', r['title'])} — вже в інвентарі (розділ «Апгрейд» → Інвентар).",
#|                                          f"🎉 <b>Ты выиграл в лотерее!</b>\n🎁 {(p or {}).get('name', r['title'])} — уже в инвентаре (раздел «Апгрейд» → Инвентарь)."))
#|            if config.ADMIN_ID:
#|                await bot.send_message(config.ADMIN_ID, f"🎟 Лотерея #{r['id']} завершена. Переможець: <a href=\"tg://user?id={win}\">{win}</a>, приз: {(p or {}).get('name', '—')}")
#|        except Exception:
#|            pass
#|
#|
#|# ───────────── ДЖЕКПОТ ─────────────
#|async def jp_open():
#|    return await db.fetchone("SELECT * FROM ar_jp WHERE status='open' ORDER BY id DESC LIMIT 1")
#|
#|
#|async def jp_state(user) -> dict:
#|    j = await jp_open()
#|    if not j:
#|        return {"open": False, "pot": 0, "players": [], "ends": 0, "mine": 0}
#|    rows = await db.fetchall("SELECT b.user_id, SUM(b.amount) a, u.first_name FROM ar_jp_bets b LEFT JOIN users u ON u.id=b.user_id WHERE b.jp_id=? GROUP BY b.user_id ORDER BY a DESC", (j["id"],))
#|    mine = sum(r["a"] for r in rows if r["user_id"] == user["id"])
#|    return {"open": True, "pot": j["pot"], "ends": j["ends"], "mine": mine, "players": [{"n": (r["first_name"] or "—")[:10], "a": r["a"], "p": round(r["a"] / max(1, j["pot"]) * 100, 1)} for r in rows[:8]],
#|            "n": len(rows), "last": await jp_last()}
#|
#|
#|async def jp_last():
#|    r = await db.fetchone("SELECT j.pot, u.first_name FROM ar_jp j LEFT JOIN users u ON u.id=j.winner WHERE j.status='done' AND j.winner>0 ORDER BY j.id DESC LIMIT 1")
#|    return {"n": (r["first_name"] or "—")[:10], "pot": r["pot"]} if r else None
#|
#|
#|async def g_jackpot(bot, user, a, b):
#|    uid, s = user["id"], await db.settings()
#|    if a != "bet":
#|        return fail("bad")
#|    lo, hi = int(fnum(s, "ar_jp_min", 10)), int(fnum(s, "ar_jp_max", 500))
#|    try:
#|        amt = int(float(b.get("bet")))
#|    except (TypeError, ValueError):
#|        return fail("bet")
#|    if not lo <= amt <= hi:
#|        return fail("bet")
#|    j = await jp_open()
#|    if j and j["ends"] <= db.now():
#|        return fail("closing")
#|    mine = 0
#|    if j:
#|        mine = (await db.fetchone("SELECT COALESCE(SUM(amount),0) s FROM ar_jp_bets WHERE jp_id=? AND user_id=?", (j["id"], uid)))["s"]
#|    if mine + amt > hi:
#|        return fail("max")
#|    await engage.player(uid)
#|    if not await engage.spend(uid, coins=amt):
#|        return fail("coins")
#|    if not j:
#|        jid = await db.execute("INSERT INTO ar_jp(ends,created) VALUES(?,?)", (db.now() + int(fnum(s, "ar_jp_round", 180)), db.now()))
#|    else:
#|        jid = j["id"]
#|    await db.execute("INSERT INTO ar_jp_bets(jp_id,user_id,amount) VALUES(?,?,?)", (jid, uid, amt))
#|    await db.execute("UPDATE ar_jp SET pot=pot+? WHERE id=?", (amt, jid))
#|    await bp_add(uid, 3)
#|    return {"ok": True}
#|
#|
#|async def jp_settle(bot):
#|    j = await jp_open()
#|    if not j or j["ends"] > db.now():
#|        return
#|    if await db.execute_rc("UPDATE ar_jp SET status='closing' WHERE id=? AND status='open'", (j["id"],)) != 1:
#|        return
#|    rows = await db.fetchall("SELECT user_id, SUM(amount) a FROM ar_jp_bets WHERE jp_id=? GROUP BY user_id", (j["id"],))
#|    if len(rows) < 2:                                        # один гравець — повертаємо ставку
#|        for r in rows:
#|            await engage.add(r["user_id"], coins=r["a"])
#|            await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (r["a"], r["user_id"]))
#|        await db.execute("UPDATE ar_jp SET status='done' WHERE id=?", (j["id"],))
#|        return
#|    tot = sum(r["a"] for r in rows)
#|    pick, win = rnd.uniform(0, tot), rows[-1]["user_id"]
#|    for r in rows:
#|        pick -= r["a"]
#|        if pick <= 0:
#|            win = r["user_id"]
#|            break
#|    prize = int(tot * 0.95)
#|    await engage.add(win, coins=prize)
#|    await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (min(prize, next(r["a"] for r in rows if r["user_id"] == win)), win))
#|    await db.execute("UPDATE ar_jp SET status='done', winner=?, pot=? WHERE id=?", (win, tot, j["id"]))
#|    await engage.feed_add(win, "jackpot", {"coins": prize})
#|    for r in rows:
#|        u = await db.get_user(r["user_id"]) or {"lang": "uk"}
#|        try:
#|            await bot.send_message(r["user_id"], L(u, f"🎰 Джекпот: банк {tot} 🪙. " + (f"<b>Ти виграв {prize} 🪙!</b> 🎉" if r["user_id"] == win else "Цього разу не пощастило."),
#|                                                   f"🎰 Джекпот: банк {tot} 🪙. " + (f"<b>Ты выиграл {prize} 🪙!</b> 🎉" if r["user_id"] == win else "В этот раз не повезло.")))
#|        except Exception:
#|            pass
#|
#|
#|# ───────────── ДУЕЛІ ─────────────
#|async def duels_state(user) -> list[dict]:
#|    rows = await db.fetchall("SELECT d.*, u.first_name FROM ar_duels d LEFT JOIN users u ON u.id=d.creator WHERE d.status='open' ORDER BY d.id DESC LIMIT 15")
#|    return [{"id": r["id"], "stake": r["stake"], "by": (r["first_name"] or "—")[:10], "mine": r["creator"] == user["id"]} for r in rows]
#|
#|
#|async def g_duel(bot, user, a, b):
#|    uid = user["id"]
#|    if a == "create":
#|        bet, err = await bet_of(uid, b)
#|        if err:
#|            return fail(err)
#|        if (await db.fetchone("SELECT COUNT(*) c FROM ar_duels WHERE creator=? AND status='open'", (uid,)))["c"] >= 2:
#|            await engage.add(uid, coins=bet)
#|            return fail("many")
#|        await db.execute("INSERT INTO ar_duels(creator,stake,created) VALUES(?,?,?)", (uid, bet, db.now()))
#|        return {"ok": True}
#|    d = await db.fetchone("SELECT * FROM ar_duels WHERE id=?", (int(b.get("id") or 0),))
#|    if not d:
#|        return fail("gone")
#|    if a == "cancel":
#|        if d["creator"] != uid or await db.execute_rc("UPDATE ar_duels SET status='cancelled' WHERE id=? AND status='open'", (d["id"],)) != 1:
#|            return fail("gone")
#|        await engage.add(uid, coins=d["stake"])
#|        await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (d["stake"], uid))
#|        return {"ok": True}
#|    if a == "join":
#|        if d["creator"] == uid:
#|            return fail("own")
#|        await engage.player(uid)
#|        if not await engage.spend(uid, coins=d["stake"]):
#|            return fail("coins")
#|        if await db.execute_rc("UPDATE ar_duels SET status='busy', opponent=? WHERE id=? AND status='open'", (uid, d["id"])) != 1:
#|            await engage.add(uid, coins=d["stake"])
#|            return fail("gone")
#|        win = d["creator"] if rnd.random() < 0.5 else uid
#|        prize = int(d["stake"] * 1.9)
#|        await engage.add(win, coins=prize)
#|        await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (d["stake"], win))
#|        await db.execute("UPDATE ar_duels SET status='done', winner=? WHERE id=?", (win, d["id"]))
#|        for who in (d["creator"], uid):
#|            await after(bot, who, 1)
#|        cu = await db.get_user(d["creator"]) or {"lang": "uk"}
#|        try:
#|            await bot.send_message(d["creator"], L(cu, f"⚔️ Дуель #{d['id']}: {'<b>ти переміг!</b> +' + str(prize) + ' 🪙' if win == d['creator'] else 'ти програв ' + str(d['stake']) + ' 🪙'}",
#|                                                   f"⚔️ Дуэль #{d['id']}: {'<b>ты победил!</b> +' + str(prize) + ' 🪙' if win == d['creator'] else 'ты проиграл ' + str(d['stake']) + ' 🪙'}"))
#|        except Exception:
#|            pass
#|        return {"ok": True, "win": win == uid, "prize": prize if win == uid else 0, "stake": d["stake"]}
#|    return fail("bad")
#|
#|
#|# ───────────── БОНУСИ, ПОДАРУНКИ ─────────────
#|VIP_DAILY = {"Bronze": 0, "Silver": 40, "Gold": 120, "Diamond": 300}
#|
#|
#|async def bonus_state(user) -> dict:
#|    import vault
#|    uid = user["id"]
#|    h = await kv(uid, "bh", 0)
#|    d = await day_now()
#|    v = vault.vip_of(await vault.lifetime(uid))
#|    amt = VIP_DAILY.get(v["name"], 0)
#|    return {"hourly": {"ready": db.now() - h >= 3600, "left": max(0, 3600 - (db.now() - h))}, "vip": {"name": v["name"], "icon": v["icon"], "coins": amt, "ready": amt > 0 and await kv(uid, "bv", -1) != d}}
#|
#|
#|async def g_bonus(bot, user, a, b):
#|    uid = user["id"]
#|    st = await bonus_state(user)
#|    if a == "hourly":
#|        if not st["hourly"]["ready"]:
#|            return fail("wait")
#|        await kv_set(uid, "bh", db.now())
#|        coins, tk = rnd.randint(5, 25), (1 if rnd.random() < 0.05 else 0)
#|        await grant(uid, {"coins": coins, "tickets": tk})
#|        await bp_add(uid, 2)
#|        return {"ok": True, "coins": coins, "tickets": tk}
#|    if a == "vip":
#|        if not st["vip"]["ready"]:
#|            return fail("wait")
#|        await kv_set(uid, "bv", await day_now())
#|        await grant(uid, {"coins": st["vip"]["coins"]})
#|        return {"ok": True, "coins": st["vip"]["coins"]}
#|    return fail("bad")
#|
#|
#|async def g_gift(bot, user, a, b):
#|    uid, s = user["id"], await db.settings()
#|    to = str(b.get("to") or "").strip().lstrip("@")
#|    r = await db.fetchone("SELECT id, lang, first_name FROM users WHERE id=?", (int(to),)) if to.isdigit() else await db.fetchone("SELECT id, lang, first_name FROM users WHERE LOWER(username)=?", (to.lower(),))
#|    try:
#|        amt = int(float(b.get("amount")))
#|    except (TypeError, ValueError):
#|        return fail("bet")
#|    if not r or r["id"] == uid:
#|        return fail("nouser")
#|    if not 10 <= amt <= int(fnum(s, "ar_gift_max", 500)):
#|        return fail("bet")
#|    d = await day_now()
#|    g = await kv(uid, "gift", {"d": d, "n": 0})
#|    if g["d"] != d:
#|        g = {"d": d, "n": 0}
#|    if g["n"] + amt > int(fnum(s, "ar_gift_max", 500)):
#|        return fail("limit")
#|    await engage.player(uid)
#|    if not await engage.spend(uid, coins=amt):
#|        return fail("coins")
#|    g["n"] += amt
#|    await kv_set(uid, "gift", g)
#|    got = int(amt * 0.9)
#|    await engage.player(r["id"])
#|    await engage.add(r["id"], coins=got)
#|    await db.execute("UPDATE player_stats SET coins_earned=MAX(0,coins_earned-?) WHERE user_id=?", (got, r["id"]))
#|    try:
#|        await bot.send_message(r["id"], L(r, f"🎁 {user.get('first_name') or 'Гравець'} подарував тобі <b>{got} 🪙</b>!", f"🎁 {user.get('first_name') or 'Игрок'} подарил тебе <b>{got} 🪙</b>!"))
#|    except Exception:
#|        pass
#|    return {"ok": True, "got": got, "to": r["first_name"] or str(r["id"])}
#|
#|
#|# ───────────── РЕЙТИНГИ ─────────────
#|async def avatar_of(uid: int):
#|    eq = await kv(uid, "eq", {"avatar": "😎", "frame": "f_none"})
#|    return eq
#|
#|
#|async def leaderboard(kind: str) -> list[dict]:
#|    wk = engage.week_idx(await day_now())
#|    if kind == "week":
#|        rows = await db.fetchall("SELECT s.user_id, s.won v, u.first_name FROM ar_stats s LEFT JOIN users u ON u.id=s.user_id WHERE s.week=? AND s.won>0 ORDER BY s.won DESC LIMIT 10", (wk,))
#|    elif kind == "level":
#|        rows = await db.fetchall("SELECT p.user_id, p.xp v, u.first_name FROM player_stats p LEFT JOIN users u ON u.id=p.user_id ORDER BY p.xp DESC LIMIT 10")
#|    elif kind == "streak":
#|        rows = await db.fetchall("SELECT p.user_id, p.best_streak v, u.first_name FROM player_stats p LEFT JOIN users u ON u.id=p.user_id WHERE p.best_streak>0 ORDER BY p.best_streak DESC LIMIT 10")
#|    elif kind == "sellers":
#|        rows = await db.fetchall("SELECT d.seller_id user_id, COUNT(*) v, u.first_name FROM m_deals d LEFT JOIN users u ON u.id=d.seller_id WHERE d.status='done' GROUP BY d.seller_id ORDER BY v DESC LIMIT 10")
#|    else:
#|        rows = await db.fetchall("SELECT s.user_id, s.best v, u.first_name FROM ar_stats s LEFT JOIN users u ON u.id=s.user_id WHERE s.week=0 AND s.best>0 ORDER BY s.best DESC LIMIT 10")
#|    return [{"n": (r["first_name"] or "—")[:12], "v": r["v"], "eq": await avatar_of(r["user_id"])} for r in rows]
#|
#|
#|async def week_payout(bot):
#|    d = await day_now()
#|    wk = engage.week_idx(d)
#|    last = await db.fetchone("SELECT value FROM settings WHERE key='ar_lb_paid'")
#|    if not last:
#|        await db.execute("INSERT INTO settings(key,value) VALUES('ar_lb_paid',?)", (str(wk),))
#|        return
#|    prev = int(last["value"] or wk)
#|    if prev >= wk:
#|        return
#|    await db.execute("UPDATE settings SET value=? WHERE key='ar_lb_paid'", (str(wk),))
#|    if prev == wk - 1:
#|        prizes = [{"coins": 1000, "tickets": 3}, {"coins": 500, "tickets": 2}, {"coins": 250, "tickets": 1}]
#|        for i, r in enumerate(await db.fetchall("SELECT user_id FROM ar_stats WHERE week=? AND won>0 ORDER BY won DESC LIMIT 3", (prev,))):
#|            await grant(r["user_id"], prizes[i])
#|            u = await db.get_user(r["user_id"]) or {"lang": "uk"}
#|            try:
#|                await bot.send_message(r["user_id"], L(u, f"🏆 Підсумки тижня: ти на {i + 1} місці! Нагорода: {prizes[i]['coins']} 🪙 + {prizes[i]['tickets']} 🎟",
#|                                                       f"🏆 Итоги недели: ты на {i + 1} месте! Награда: {prizes[i]['coins']} 🪙 + {prizes[i]['tickets']} 🎟"))
#|            except Exception:
#|                pass
#|
#|
#|# ───────────── загальний стан і диспетчер ─────────────
#|async def my_stats(uid: int) -> dict:
#|    a = await db.fetchone("SELECT games, wins, won, best FROM ar_stats WHERE user_id=? AND week=0", (uid,)) or {"games": 0, "wins": 0, "won": 0, "best": 0}
#|    w = await db.fetchone("SELECT won FROM ar_stats WHERE user_id=? AND week=?", (uid, engage.week_idx(await day_now())))
#|    d = await db.fetchone("SELECT won FROM ar_daily WHERE user_id=? AND day=?", (uid, await day_now()))
#|    return {**a, "week": w["won"] if w else 0, "today": d["won"] if d else 0}
#|
#|
#|async def state(user) -> dict:
#|    s = await db.settings()
#|    uid = user["id"]
#|    await jp_settle_lazy()
#|    return {"on": s.get("ar_on") == "1", "me": await me(uid), "cfg": {"min": int(fnum(s, "ar_min_bet", 10)), "max": int(fnum(s, "ar_max_bet", 300)), "cap": int(fnum(s, "ar_daily_cap", 2500)),
#|            "jp_min": int(fnum(s, "ar_jp_min", 10)), "jp_max": int(fnum(s, "ar_jp_max", 500)), "gift_max": int(fnum(s, "ar_gift_max", 500)), "mines_mults": {m: mines_mult(m, 1) for m in (3, 5, 8, 12)}},
#|            "stats": await my_stats(uid), "bonus": await bonus_state(user), "eq": (await cos_state(user))["eq"],
#|            "pass": {k: v for k, v in (await bp_state(user)).items() if k != "levels"}, "jackpot": await jp_state(user), "raffle": await raffle_state(user),
#|            "zoo": {k: v for k, v in (await zoo_state(user)).items() if k in ("pending", "rate")}}
#|
#|
#|async def jp_settle_lazy():
#|    j = await jp_open()
#|    if j and j["ends"] <= db.now():
#|        try:
#|            await jp_settle(server_bot())
#|        except Exception as e:
#|            log.warning("lazy jackpot settle: %s", e)
#|
#|
#|_BOT = {"bot": None}
#|
#|
#|def server_bot():
#|    return _BOT["bot"]
#|
#|
#|GAMES = {"mines": g_mines, "crash": g_crash, "flip": g_flip, "plinko": g_plinko, "slots": g_slots, "memory": g_memory, "tap": g_tap, "trivia": g_trivia,
#|         "zoo": g_zoo, "pass": g_pass, "cos": g_cos, "raffle": g_raffle, "jackpot": g_jackpot, "duel": g_duel, "bonus": g_bonus, "gift": g_gift}
#|
#|
#|async def handle(bot, user: dict, g: str, a: str, b: dict) -> dict:
#|    """Єдина точка входу всіх дій (POST /api/arc/do). Повертає словник з ok, результатом та актуальним me."""
#|    uid = user["id"]
#|    if (await db.setting("ar_on", "1")) != "1":
#|        return fail("off")
#|    if not engage.rl(uid, "arc", 0.35):
#|        return fail("slow")
#|    _BOT["bot"] = bot
#|    if g == "chests":                       # engage сам бере ulock — тут його не тримаємо (asyncio.Lock не реентерабельний)
#|        if a == "start":
#|            sid, st, err = await engage.game_start(bot, user, "chests")
#|            res = fail("energy", minutes=st.get("minutes", 0)) if err else {"ok": True, "sid": sid, "round": 0}
#|        elif a == "pick":
#|            res = await _wrap(await engage.chests_pick(bot, user, int(b.get("sid") or 0), int(b.get("i", -1))))
#|        else:
#|            res = await _wrap(await engage.game_cash(bot, user, int(b.get("sid") or 0)))
#|    elif g == "hilo":
#|        if a == "start":
#|            sid, st, err = await engage.game_start(bot, user, "hilo")
#|            res = fail("energy", minutes=st.get("minutes", 0)) if err else {"ok": True, "sid": sid, "cur": st["cur"]}
#|        elif a == "guess":
#|            res = await _wrap(await engage.hilo_guess(bot, user, int(b.get("sid") or 0), bool(b.get("up"))))
#|        else:
#|            res = await _wrap(await engage.game_cash(bot, user, int(b.get("sid") or 0)))
#|    elif g in GAMES:
#|        async with engage.ulock(uid):
#|            res = await GAMES[g](bot, user, a, b)
#|    else:
#|        res = fail("bad")
#|    res["me"] = await me(uid)
#|    return res
#|
#|
#|async def _wrap(pair):
#|    r, err = pair
#|    return {"ok": False, "error": err} if err else {"ok": True, **r}
#|
#|
#|async def tick(bot):
#|    """Фоновий цикл: розіграш лотереї, джекпот, нагороди за тиждень, авто-завершення угод маркету."""
#|    import vault
#|    n = 0
#|    while True:
#|        try:
#|            await jp_settle(bot)
#|            await raffle_draw(bot)
#|            if n % 30 == 0:
#|                await week_payout(bot)
#|                await vault.sweep(bot)
#|        except Exception as e:
#|            log.warning("arcade tick: %s", e)
#|        n += 1
#|        await asyncio.sleep(20)
#|@@END
#|@@FILE shopbot/arcade_api.py
#|"""HTTP-роути розширення: Арена (ігри), гаманець/карта, маркетплейс, швидкий викуп + адмін-API."""
#|import logging
#|import secrets
#|from pathlib import Path
#|
#|from aiohttp import web
#|
#|import arcade
#|import config
#|import db
#|import engage
#|import vault
#|
#|log = logging.getLogger("arcade_api")
#|
#|
#|def j(data, status=200):
#|    return web.json_response(data, status=status, dumps=lambda o: __import__("json").dumps(o, ensure_ascii=False, default=str))
#|
#|
#|async def body(request) -> dict:
#|    try:
#|        b = await request.json()
#|        return b if isinstance(b, dict) else {}
#|    except Exception:
#|        return {}
#|
#|
#|def to_int(v, d=0):
#|    try:
#|        return int(float(v))
#|    except (TypeError, ValueError):
#|        return d
#|
#|
#|async def guard(request, key="v", secs=0.5):
#|    if not engage.rl(request["user"]["id"], "api:" + key, secs):
#|        return j({"ok": False, "error": "slow"}, 429)
#|    if (await db.setting("vault_on", "1")) != "1":
#|        return j({"ok": False, "error": "off"}, 403)
#|    return None
#|
#|
#|# ───────────── Арена ─────────────
#|async def api_arc_state(request):
#|    u = request["user"]
#|    st = await arcade.state(u)
#|    e = await engage.state(u, touch=True)
#|    st["lvl"] = {k: e[k] for k in ("level", "title", "xp", "xp_base", "xp_need", "streak")}
#|    return j(st)
#|
#|
#|async def api_arc_do(request):
#|    u, b = request["user"], await body(request)
#|    return j(await arcade.handle(request.app["bot"], u, str(b.get("g") or ""), str(b.get("a") or ""), b))
#|
#|
#|async def api_arc_panel(request):
#|    u, k = request["user"], request.match_info["k"]
#|    if k == "zoo":
#|        return j({"ok": True, **await arcade.zoo_state(u)})
#|    if k == "pass":
#|        return j({"ok": True, **await arcade.bp_state(u)})
#|    if k == "cos":
#|        return j({"ok": True, **await arcade.cos_state(u)})
#|    if k == "duels":
#|        return j({"ok": True, "items": await arcade.duels_state(u), "me": await arcade.me(u["id"])})
#|    if k == "jackpot":
#|        await arcade.jp_settle_lazy()
#|        return j({"ok": True, **await arcade.jp_state(u)})
#|    if k == "raffle":
#|        return j({"ok": True, **await arcade.raffle_state(u)})
#|    if k == "lb":
#|        return j({"ok": True, "items": await arcade.leaderboard(request.query.get("k", "week"))})
#|    return j({"ok": False}, 404)
#|
#|
#|# ───────────── Гаманець ─────────────
#|async def api_vault_state(request):
#|    u = request["user"]
#|    s = await db.settings()
#|    pays = [{"id": p["id"], "title": p["title"]} for p in await db.payments(True)]
#|    pub = {k: s.get(k, "") for k in ("topup_min", "topup_max", "wd_min", "wd_fee", "tr_min", "tr_max", "tr_fee", "mk_on", "mk_fee", "mk_min_price", "mk_max_price", "qs_on",
#|                                      "qs_rate_wallet", "qs_rate_coins", "qs_coins_per_uah", "mk_shop_nick", "mk_auto_hours", "vault_on")}
#|    return j({"ok": True, **await vault.wallet_public(u["id"]), "topups": await vault.topups_of(u["id"]), "wds": await vault.wds_of(u["id"]),
#|              "hist": await vault.history(u["id"], 30), "methods": pays, "cfg": pub, "cur": s.get("currency", "₴"), "name": u.get("first_name") or "",
#|              "orders": [{"id": o["id"], "total": o["total"], "status": o["status"]} for o in await db.user_orders(u["id"], 10) if o["status"] in ("new", "checking")]})
#|
#|
#|async def api_vault_do(request):
#|    u, b = request["user"], await body(request)
#|    bot, a = request.app["bot"], str(b.get("a") or "")
#|    g = await guard(request, "v", 0.6)
#|    if g:
#|        return g
#|    uid = u["id"]
#|    if a == "topup":
#|        r, err = await vault.topup_create(u, b.get("amount"), to_int(b.get("method_id")))
#|        return j({"ok": not err, "error": err, "topup": r})
#|    if a == "topup_paid":
#|        ok, err = await vault.topup_paid(bot, u, to_int(b.get("id")))
#|        return j({"ok": ok, "error": err})
#|    if a == "wd":
#|        r, err = await vault.wd_create(bot, u, b.get("amount"), b.get("details"))
#|        return j({"ok": not err, "error": err, "id": r})
#|    if a == "transfer":
#|        ok, err = await vault.transfer(bot, u, b.get("card"), b.get("amount"), str(b.get("note") or "")[:60])
#|        return j({"ok": ok, "error": err})
#|    if a == "freeze":
#|        await vault.set_frozen(uid, bool(b.get("on")))
#|        return j({"ok": True})
#|    if a == "theme":
#|        return j({"ok": await vault.set_theme(uid, str(b.get("theme") or ""))})
#|    if a == "payorder":
#|        ok, err = await vault.pay_order(bot, u, to_int(b.get("id")))
#|        return j({"ok": ok, "error": err})
#|    if a == "mk_create":
#|        r, err = await vault.mk_create(bot, u, b)
#|        return j({"ok": not err, "error": err, "item": r})
#|    if a == "mk_cancel":
#|        return j({"ok": await vault.mk_cancel(u, to_int(b.get("id")))})
#|    if a == "mk_buy":
#|        r, err = await vault.mk_buy(bot, u, to_int(b.get("id")), str(b.get("nick") or ""))
#|        return j({"ok": not err, "error": err, **(r or {})})
#|    if a == "deal_sent":
#|        return j({"ok": await vault.deal_sent(bot, u, to_int(b.get("id")))})
#|    if a == "deal_confirm":
#|        d = await db.fetchone("SELECT buyer_id FROM m_deals WHERE id=?", (to_int(b.get("id")),))
#|        return j({"ok": bool(d) and d["buyer_id"] == uid and await vault.deal_complete(bot, to_int(b.get("id")))})
#|    if a == "deal_dispute":
#|        return j({"ok": await vault.deal_dispute(bot, u, to_int(b.get("id")))})
#|    if a == "qs_quote":
#|        out = {}
#|        for pay in ("coins", "wallet"):
#|            q = await vault.qs_offer(to_int(b.get("product_id")), pay)
#|            if q:
#|                out[pay] = {"offer": q["offer"] if pay == "coins" else vault.U(q["offer"]), "name": q["product"]["name"], "price": q["product"]["price"]}
#|        return j({"ok": bool(out), "q": out})
#|    if a == "qs_create":
#|        r, err = await vault.qs_create(bot, u, b)
#|        return j({"ok": not err, "error": err, "item": r})
#|    return j({"ok": False, "error": "bad"}, 400)
#|
#|
#|async def api_market_list(request):
#|    q = request.query
#|    items = await vault.mk_list(q.get("game", ""), q.get("q", ""), q.get("sort", "new"), 30, to_int(q.get("off")), request["user"]["id"], q.get("pmin") or 0, q.get("pmax") or 0)
#|    return j({"ok": True, "items": items})
#|
#|
#|async def api_market_item(request):
#|    it = await vault.mk_get(to_int(request.query.get("id")), request["user"]["id"])
#|    return j({"ok": bool(it), "item": it})
#|
#|
#|async def api_market_mine(request):
#|    uid = request["user"]["id"]
#|    return j({"ok": True, "listings": await vault.mk_mine(uid), "deals": await vault.deals_of(uid), "quick": await vault.qs_mine(uid)})
#|
#|
#|async def api_upload(request):
#|    """Завантаження фото для оголошення (лише зображення, ліміт із config)."""
#|    if not engage.rl(request["user"]["id"], "upload", 3):
#|        return j({"ok": False, "error": "slow"}, 429)
#|    reader = await request.multipart()
#|    field = await reader.next()
#|    if not field or field.name != "file":
#|        return j({"ok": False, "error": "no_file"}, 400)
#|    ext = Path(field.filename or "").suffix.lower()
#|    if ext not in config.ALLOWED_IMG:
#|        return j({"ok": False, "error": "bad_type"}, 400)
#|    name = "u" + secrets.token_hex(8) + ext
#|    path, size, limit = config.UPLOAD_DIR / name, 0, config.MAX_UPLOAD_MB * 1024 * 1024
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
#|# ───────────── адмін ─────────────
#|async def adm_vault(request):
#|    return j({"ok": True, "overview": await vault.admin_overview(), "queue": await vault.admin_queue()})
#|
#|
#|async def adm_vault_act(request):
#|    b, bot = await body(request), request.app["bot"]
#|    kind, i, act = str(b.get("kind")), to_int(b.get("id")), str(b.get("act"))
#|    ok = False
#|    if kind == "topup":
#|        ok = await vault.topup_resolve(bot, i, act == "ok", str(b.get("note") or "")[:200])
#|    elif kind == "wd":
#|        ok = await vault.wd_resolve(bot, i, act == "ok")
#|    elif kind == "listing":
#|        ok = await vault.mk_moderate(bot, i, act == "ok")
#|    elif kind == "deal":
#|        ok = await (vault.deal_complete(bot, i) if act == "done" else vault.deal_refund(bot, i))
#|    elif kind == "quick":
#|        ok = await vault.qs_resolve(bot, i, act)
#|    return j({"ok": ok})
#|
#|
#|async def adm_vault_adjust(request):
#|    b = await body(request)
#|    ok = await vault.admin_adjust(to_int(b.get("user_id")), b.get("amount"), str(b.get("note") or "")[:80])
#|    await db.log(request["user"]["id"], "vault_adjust", f"{b.get('user_id')} {b.get('amount')}")
#|    return j({"ok": ok})
#|
#|
#|async def adm_raffle(request):
#|    rows = await db.fetchall("SELECT r.*, p.name pname, (SELECT COALESCE(SUM(n),0) FROM ar_raffle_tix t WHERE t.raffle_id=r.id) tix FROM ar_raffle r LEFT JOIN products p ON p.id=r.product_id ORDER BY r.id DESC LIMIT 15")
#|    return j({"ok": True, "items": rows})
#|
#|
#|async def adm_raffle_save(request):
#|    b = await body(request)
#|    rid = await arcade.raffle_create(str(b.get("title") or ""), to_int(b.get("product_id")), to_int(b.get("price"), 50), float(b.get("hours") or 24))
#|    return j({"ok": bool(rid), "id": rid})
#|
#|
#|async def adm_raffle_cancel(request):
#|    await db.execute("UPDATE ar_raffle SET status='cancelled' WHERE status='open'")
#|    return j({"ok": True})
#|
#|
#|def register(r):
#|    a = "/api/admin/"
#|    r.add_get("/api/arc/state", api_arc_state)
#|    r.add_post("/api/arc/do", api_arc_do)
#|    r.add_get("/api/arc/{k}", api_arc_panel)
#|    r.add_get("/api/vault/state", api_vault_state)
#|    r.add_post("/api/vault/do", api_vault_do)
#|    r.add_get("/api/market/list", api_market_list)
#|    r.add_get("/api/market/item", api_market_item)
#|    r.add_get("/api/market/mine", api_market_mine)
#|    r.add_post("/api/upload", api_upload)
#|    r.add_get(a + "vault", adm_vault)
#|    r.add_post(a + "vault/act", adm_vault_act)
#|    r.add_post(a + "vault/adjust", adm_vault_adjust)
#|    r.add_get(a + "arc/raffle", adm_raffle)
#|    r.add_post(a + "arc/raffle", adm_raffle_save)
#|    r.add_post(a + "arc/raffle/cancel", adm_raffle_cancel)
#|@@END
#|@@FILE shopbot/arcade_bot.py
#|"""Telegram-частина розширення: кнопки підтвердження для адміна (поповнення, виведення, оголошення, угоди, викуп),
#|прийом чеків від гравців, команди /wallet /market /arena та адмін-команди /addbal /vault."""
#|import logging
#|
#|from aiogram import F, Router
#|from aiogram.filters import Command, CommandObject
#|from aiogram.fsm.context import FSMContext
#|from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
#|
#|import config
#|import db
#|import vault
#|from services import esc
#|
#|log = logging.getLogger("arcade_bot")
#|router = Router()
#|admin = Router()
#|admin.message.filter(F.from_user.id == config.ADMIN_ID)
#|admin.callback_query.filter(F.from_user.id == config.ADMIN_ID)
#|
#|
#|def open_kb(label: str, frag: str):
#|    if not config.WEBAPP_URL:
#|        return None
#|    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=label, web_app=WebAppInfo(url=f"{config.WEBAPP_URL}/#{frag}"))]])
#|
#|
#|@router.message(Command("wallet", "card"))
#|async def cmd_wallet(m: Message, user: dict):
#|    w = await vault.wallet_public(user["id"])
#|    c = w["card"]
#|    await m.answer(f"💳 <b>RKIFY Pay</b> — картка діє лише в цьому боті\n\n<code>{c[:4]} {c[4:8]} {c[8:12]} {c[12:]}</code>\nБаланс: <b>{vault.fm(vault.K(w['balance']))}</b> · {w['vip']['icon']} {w['vip']['name']}"
#|                   f"{' · ❄️ заморожена' if w['frozen'] else ''}", reply_markup=open_kb("💳 Відкрити гаманець", "wallet"))
#|
#|
#|@router.message(Command("market"))
#|async def cmd_market(m: Message, user: dict):
#|    await m.answer("🏪 <b>Маркетплейс</b>\nПродавай і купуй предмети Adopt Me / MM2 за реальні гроші, а також швидко продай предмет магазину.", reply_markup=open_kb("🏪 Відкрити маркет", "market"))
#|
#|
#|@router.message(Command("arena"))
#|async def cmd_arena(m: Message, user: dict):
#|    await m.answer("🎮 <b>Арена</b>: міні-ігри, зоопарк петів, батл-пас, джекпот, дуелі та лотерея.", reply_markup=open_kb("🎮 Відкрити арену", "arena"))
#|
#|
#|# ───────────── чек для поповнення (фото/документ без активного стану FSM) ─────────────
#|async def _waiting(m: Message, state: FSMContext, user: dict) -> bool:
#|    if await state.get_state():
#|        return False
#|    return await vault.awaiting_receipt(user["id"])
#|
#|
#|@router.message(F.photo | F.document, _waiting)
#|async def msg_topup_receipt(m: Message, user: dict):
#|    rec = ("p:" + m.photo[-1].file_id) if m.photo else ("d:" + m.document.file_id)
#|    await vault.topup_receipt(m.bot, user, rec)
#|
#|
#|# ───────────── кнопки покупця в угоді ─────────────
#|@router.callback_query(F.data.startswith("vd:got:") | F.data.startswith("vd:bad:"))
#|async def cb_deal_buyer(c: CallbackQuery, user: dict):
#|    _, act, did = c.data.split(":")
#|    d = await db.fetchone("SELECT buyer_id FROM m_deals WHERE id=?", (int(did),))
#|    if not d or d["buyer_id"] != c.from_user.id:
#|        return await c.answer("—", show_alert=True)
#|    if act == "got":
#|        ok = await vault.deal_complete(c.bot, int(did))
#|    else:
#|        ok = await vault.deal_dispute(c.bot, user, int(did))
#|    await c.answer("OK" if ok else "Вже оброблено", show_alert=not ok)
#|    if ok:
#|        try:
#|            await c.message.edit_reply_markup(reply_markup=None)
#|        except Exception:
#|            pass
#|
#|
#|# ───────────── адмін: кнопки ─────────────
#|async def _done(c: CallbackQuery, ok: bool, label: str):
#|    await c.answer(label if ok else "Вже оброблено", show_alert=not ok)
#|    if ok:
#|        try:
#|            await c.message.edit_reply_markup(reply_markup=None)
#|            await c.message.reply(f"{label}")
#|        except Exception:
#|            pass
#|
#|
#|@admin.callback_query(F.data.startswith("vt:"))
#|async def adm_topup(c: CallbackQuery):
#|    _, act, tid = c.data.split(":")
#|    await _done(c, await vault.topup_resolve(c.bot, int(tid), act == "ok"), "✅ Зараховано" if act == "ok" else "❌ Відхилено")
#|
#|
#|@admin.callback_query(F.data.startswith("vw:"))
#|async def adm_wd(c: CallbackQuery):
#|    _, act, wid = c.data.split(":")
#|    await _done(c, await vault.wd_resolve(c.bot, int(wid), act == "ok"), "✅ Виплачено" if act == "ok" else "↩️ Повернено на баланс")
#|
#|
#|@admin.callback_query(F.data.startswith("vm:"))
#|async def adm_listing(c: CallbackQuery):
#|    _, act, lid = c.data.split(":")
#|    await _done(c, await vault.mk_moderate(c.bot, int(lid), act == "ok"), "✅ Опубліковано" if act == "ok" else "❌ Відхилено")
#|
#|
#|@admin.callback_query(F.data.startswith("vd:done:") | F.data.startswith("vd:back:"))
#|async def adm_deal(c: CallbackQuery):
#|    _, act, did = c.data.split(":")
#|    ok = await (vault.deal_complete(c.bot, int(did)) if act == "done" else vault.deal_refund(c.bot, int(did)))
#|    await _done(c, ok, "✅ Угоду завершено, продавцю виплачено" if act == "done" else "↩️ Покупцю повернено кошти")
#|
#|
#|@admin.callback_query(F.data.startswith("vq:"))
#|async def adm_quick(c: CallbackQuery):
#|    _, act, qid = c.data.split(":")
#|    ok = await vault.qs_resolve(c.bot, int(qid), act)
#|    await _done(c, ok, {"ok": "✅ Прийнято", "paid": "💰 Виплачено", "no": "❌ Відхилено"}.get(act, "OK"))
#|
#|
#|# ───────────── адмін: команди ─────────────
#|@admin.message(Command("addbal"))
#|async def cmd_addbal(m: Message, command: CommandObject):
#|    p = (command.args or "").split(maxsplit=2)
#|    if len(p) < 2 or not p[0].lstrip("-").isdigit():
#|        return await m.answer("/addbal <i>user_id сума [причина]</i> — додати (або відняти з мінусом) гроші на баланс")
#|    ok = await vault.admin_adjust(int(p[0]), p[1], p[2] if len(p) > 2 else "")
#|    await m.answer("✅ Готово" if ok else "❌ Не вдалося (сума 0 або не вистачає коштів)")
#|
#|
#|@admin.message(Command("vault"))
#|async def cmd_vault(m: Message):
#|    o = await vault.admin_overview()
#|    p = o["pending"]
#|    await m.answer(f"💳 <b>Vault</b>\nГаманців: {o['wallets']} · на балансах: {vault.fm(vault.K(o['balances']))}\nПоповнень: {o['topups_n']} на {vault.fm(vault.K(o['topups_sum']))}\n"
#|                   f"Угод: {o['deals_n']} на {vault.fm(vault.K(o['deals_sum']))} · комісія {vault.fm(vault.K(o['fees']))}\n\n"
#|                   f"⏳ Поповнень: {p['topups']} · виведень: {p['withdrawals']} · оголошень: {p['listings']} · угод: {p['deals']} · викупів: {p['quick']}")
#|@@END
#|@@FILE shopbot/webapp/arcade.js
#|/* Арена + гаманець RKIFY Pay + маркетплейс (розширення Mini App). Працює поверх app.js через window.RK / window.RKX */
#|(() => {
#|  let R = null;
#|  const X = window.RKX = { tabs: {}, init(rk) { R = rk; if (window.__arBoot) window.__arBoot(); } };
#|  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const Lg = (uk, ru) => R.S.lang === 'ru' ? ru : uk;
#|  const sleep = ms => new Promise(r => setTimeout(r, ms));
#|  const rm = () => R.reduceMotion();
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const mny = v => `${fmt(v)} ${R.S.settings.currency || '₴'}`;
#|  const mmss = s => `${Math.floor(Math.max(0, s) / 60)}:${String(Math.floor(Math.max(0, s) % 60)).padStart(2, '0')}`;
#|  const ago = ts => { const d = Math.floor(Date.now() / 1000 - ts); return d < 90 ? Lg('щойно', 'только что') : d < 5400 ? `${Math.round(d / 60)} ${Lg('хв', 'мин')}` : d < 129600 ? `${Math.round(d / 3600)} ${Lg('год', 'ч')}` : `${Math.round(d / 86400)} ${Lg('дн', 'дн')}`; };
#|  const view = html => R.setView(html);
#|
#|  const ERR = {
#|    bet: ['Неправильна ставка', 'Неверная ставка'], coins: ['Не вистачає монет 🪙', 'Не хватает монет 🪙'], energy: ['Немає енергії ⚡', 'Нет энергии ⚡'], slow: ['Не так швидко 🙂', 'Не так быстро 🙂'],
#|    active: ['Спершу заверши поточну гру', 'Сначала заверши текущую игру'], gone: ['Дію вже виконано', 'Действие уже выполнено'], off: ['Розділ вимкнено', 'Раздел выключен'], max: ['Досягнуто ліміт', 'Достигнут лимит'],
#|    lock: ['Ще недоступно', 'Пока недоступно'], have: ['Вже є', 'Уже есть'], slots: ['Зоопарк заповнений', 'Зоопарк заполнен'], many: ['Забагато відкритих', 'Слишком много открытых'], own: ['Це твоя дуель', 'Это твоя дуэль'],
#|    nouser: ['Гравця не знайдено', 'Игрок не найден'], limit: ['Денний ліміт', 'Дневной лимит'], wait: ['Ще рано', 'Ещё рано'], done: ['Вже виконано', 'Уже выполнено'], closing: ['Раунд завершується', 'Раунд завершается'],
#|    no_funds: ['Недостатньо коштів на балансі', 'Недостаточно средств на балансе'], frozen: ['Картку заморожено', 'Карта заморожена'], tr_amount: ['Сума поза лімітами', 'Сумма вне лимитов'], tr_self: ['Не можна собі', 'Нельзя себе'],
#|    tr_nocard: ['Картку не знайдено', 'Карта не найдена'], tp_amount: ['Сума поза лімітами', 'Сумма вне лимитов'], tp_many: ['Спершу заверши відкриті заявки', 'Сначала заверши открытые заявки'], no_payments: ['Спосіб оплати недоступний', 'Способ оплаты недоступен'],
#|    wd_bad: ['Перевір суму та реквізити', 'Проверь сумму и реквизиты'], mk_off: ['Маркет вимкнено', 'Маркет выключен'], mk_bad: ['Заповни назву, гру та нік', 'Заполни название, игру и ник'], mk_price: ['Ціна поза лімітами', 'Цена вне лимитов'],
#|    mk_limit: ['Забагато активних оголошень', 'Слишком много активных объявлений'], mk_gone: ['Лот вже недоступний', 'Лот уже недоступен'], mk_own: ['Це твій лот', 'Это твой лот'], nick_required: ['Вкажи нік у Roblox', 'Укажи ник в Roblox'],
#|    qs_off: ['Викуп вимкнено', 'Выкуп выключен'], qs_limit: ['Забагато відкритих заявок', 'Слишком много открытых заявок'], qs_bad: ['Перевір дані', 'Проверь данные'], server: ['Помилка сервера', 'Ошибка сервера'],
#|  };
#|  const errText = r => { const e = ERR[r && r.error]; return e ? Lg(e[0], e[1]) : ((r && r.message) || Lg('Помилка', 'Ошибка')); };
#|  const fail = r => { R.toast(errText(r), 'error'); return false; };
#|
#|  // ───────────── стан і мережа ─────────────
#|  let ME = { coins: 0, tickets: 0, energy: 0, emax: 5 }, ST = null, W = null, BET = 50;
#|  const setMe = m => { if (m) ME = m; $$('.ar-me').forEach(el => { el.innerHTML = chipsHTML(); }); };
#|  const chipsHTML = () => `<span>🪙 ${fmt(ME.coins)}</span><span>🎟 ${ME.tickets}</span><span>⚡ ${ME.energy}/${ME.emax}</span>`;
#|  const chips = () => `<div class="ar-chips ar-me">${chipsHTML()}</div>`;
#|  async function post(g, a, b = {}) { const r = await R.api('/arc/do', { g, a, ...b }); if (r.me) setMe(r.me); return r; }
#|  const vpost = (a, b = {}) => R.api('/vault/do', { a, ...b });
#|  async function refreshBal() {
#|    const r = await R.api('/vault/state'); if (!r || !r.ok) return null;
#|    W = r; const el = $('#walBal'); if (el) el.textContent = fmt(r.balance); return r;
#|  }
#|  function loop(fn, ms, key) { const id = setInterval(() => { if (!$('#' + key)) { clearInterval(id); return; } fn(); }, ms); }
#|  function rain(emoji = '🪙', n = 26) {
#|    if (rm()) return; const d = document.createElement('div'); d.className = 'ar-rain';
#|    d.innerHTML = Array.from({ length: n }, () => `<i style="left:${Math.random() * 100}%;animation-duration:${1.4 + Math.random() * 1.6}s;animation-delay:${Math.random() * .6}s;font-size:${18 + Math.random() * 18}px">${emoji}</i>`).join('');
#|    document.body.appendChild(d); setTimeout(() => d.remove(), 3600);
#|  }
#|  const burst = (n = 50) => { try { window.Effects && Effects.burst && Effects.burst(innerWidth / 2, innerHeight * .45, { count: n, spread: 1.5 }); } catch (e) {} };
#|  const winFx = (pay, big) => { R.hapN('success'); if (big) { rain('🪙', 34); burst(70); } else burst(24); };
#|  const back = (to = 'arena') => `<button class="chip" data-ar="goto" data-to="${to}">←</button>`;
#|  const head = (title, to = 'arena') => `<div class="ar-h"><div class="ar-row">${back(to)}<h2>${title}</h2></div></div>${chips()}`;
#|  const betBox = (id = 'bet') => {
#|    const c = ST ? ST.cfg : { min: 10, max: 300 }, opts = [c.min, 25, 50, 100, 200, c.max].filter((v, i, a) => v >= c.min && v <= c.max && a.indexOf(v) === i).slice(0, 5);
#|    if (BET < c.min || BET > c.max) BET = Math.min(c.max, Math.max(c.min, BET));
#|    return `<div class="ar-bets" id="${id}">${opts.map(v => `<button data-ar="bet" data-v="${v}" class="${v === BET ? 'on' : ''}">${v}</button>`).join('')}</div>`;
#|  };
#|  const payLine = (r, base) => r.capped ? `<div class="ar-muted">${Lg('Досягнуто денний ліміт виграшу — частину виплати обрізано', 'Достигнут дневной лимит выигрыша — часть выплаты обрезана')}</div>` : '';
#|
#|  // ───────────── вкладки ─────────────
#|  function labels() { const a = $('#t_arena'), m = $('#t_market'); if (a) a.textContent = Lg('Арена', 'Арена'); if (m) m.textContent = Lg('Маркет', 'Маркет'); }
#|  const GAMES = [
#|    ['chests', '📦', 'Скрині', 'Сундуки', '⚡', '#f59e0b'], ['hilo', '🃏', 'Hi-Lo', 'Hi-Lo', '⚡', '#38bdf8'], ['mines', '💣', 'Міни', 'Мины', '🪙', '#ef4444'], ['crash', '🚀', 'Краш', 'Краш', '🪙', '#a78bfa'],
#|    ['plinko', '🎯', 'Плінко', 'Плинко', '🪙', '#22d3ee'], ['slots', '🎰', 'Слоти', 'Слоты', '🪙', '#f472b6'], ['flip', '🪙', 'Монетка', 'Монетка', '🪙', '#fbbf24'], ['memory', '🧠', 'Memory', 'Memory', '🪙', '#4ade80'],
#|    ['tap', '⚡', 'Тап-гонка', 'Тап-гонка', '⚡', '#fb923c'], ['trivia', '❓', 'Вікторина', 'Викторина', 'free', '#60a5fa'], ['zoo', '🐾', 'Зоопарк', 'Зоопарк', 'passive', '#34d399'], ['pass', '🎫', 'Батл-пас', 'Батл-пасс', '30 lvl', '#c084fc'],
#|    ['jackpot', '💰', 'Джекпот', 'Джекпот', 'live', '#fde047'], ['duel', '⚔️', 'Дуелі', 'Дуэли', 'PvP', '#fb7185'], ['raffle', '🎟', 'Лотерея', 'Лотерея', 'prize', '#e879f9'], ['cos', '🎨', 'Стиль', 'Стиль', '', '#f9a8d4'],
#|    ['lb', '🏆', 'Рейтинг', 'Рейтинг', 'top', '#facc15'], ['gift', '🎁', 'Подарунок', 'Подарок', '', '#86efac'], ['upg', '🎰', 'Апгрейдер', 'Апгрейдер', 'hard', '#f97316'], ['stats', '📊', 'Статистика', 'Статистика', '', '#94a3b8'],
#|  ];
#|  X.tabs.arena = async function renderArena() {
#|    labels(); view(`<div class="ar-h"><h2>🎮 ${Lg('Арена', 'Арена')}</h2></div><div class="ar-stage pt-skel"><i></i><i></i><i></i></div>`);
#|    const r = await R.api('/arc/state'); if (r.error || !r.on) { view(`<div class="empty"><span class="big">🔒</span>${esc(Lg('Арену вимкнено', 'Арена выключена'))}</div>`); return; }
#|    ST = r; setMe(r.me); const l = r.lvl, pct = Math.min(100, Math.round((l.xp - l.xp_base) / Math.max(1, l.xp_need - l.xp_base) * 100)), cap = r.stats.today / Math.max(1, r.cfg.cap) * 100;
#|    const b = r.bonus, tiles = GAMES.map((g, i) => `<button class="ar-tile" style="--c:${g[5]};--i:${i}" data-ar="open" data-g="${g[0]}"><i>${g[1]}</i><b>${Lg(g[2], g[3])}</b><small>${g[4] === 'free' ? Lg('безкоштовно', 'бесплатно') : g[4] === 'passive' ? Lg('пасивний дохід', 'пассивный доход') : g[4] === '⚡' ? Lg('за енергію', 'за энергию') : g[4] === '🪙' ? Lg('за монети', 'за монеты') : g[4]}</small>${g[0] === 'jackpot' && r.jackpot.open ? `<em>${fmt(r.jackpot.pot)}🪙</em>` : g[0] === 'zoo' && r.zoo.pending > 0 ? `<em>+${r.zoo.pending}</em>` : g[0] === 'raffle' && r.raffle.open ? '<em>LIVE</em>' : ''}</button>`).join('');
#|    view(`<div class="ar-h"><h2>🎮 ${Lg('Арена', 'Арена')}</h2><button class="chip" data-ar="avatar">${esc(r.eq.avatar)}</button></div>${chips()}
#|      <div class="panel"><div class="ar-row"><b>${esc(l.title)} · ${Lg('рівень', 'уровень')} ${l.level}</b><span class="ar-grow"></span><span class="ar-muted">🔥 ${l.streak}</span></div>
#|      <div class="ar-bar" style="margin:8px 0 4px"><i style="width:${pct}%"></i></div><div class="ar-muted">${l.xp}/${l.xp_need} XP · ${Lg('сьогодні виграно', 'сегодня выиграно')} ${r.stats.today}/${r.cfg.cap} 🪙</div><div class="ar-bar" style="height:5px;margin-top:5px"><i style="width:${Math.min(100, cap)}%"></i></div></div>
#|      <div class="ar-row" style="margin-bottom:12px"><button class="btn btn-sm ar-grow ${b.hourly.ready ? 'btn-buy' : 'btn-ghost'}" data-ar="bonus" data-k="hourly" ${b.hourly.ready ? '' : 'disabled'}>⏰ ${b.hourly.ready ? Lg('Погодинний бонус', 'Часовой бонус') : mmss(b.hourly.left)}</button>
#|      ${b.vip.coins > 0 ? `<button class="btn btn-sm ar-grow ${b.vip.ready ? 'btn-buy' : 'btn-ghost'}" data-ar="bonus" data-k="vip" ${b.vip.ready ? '' : 'disabled'}>${b.vip.icon} VIP +${b.vip.coins}</button>` : ''}</div>
#|      <div class="ar-grid">${tiles}</div>`);
#|  };
#|  X.tabs.wallet = () => window.__walletTab();
#|  X.tabs.market = () => window.__marketTab();
#|
#|  const H = {};
#|  document.addEventListener('click', async e => {
#|    const el = e.target.closest('[data-ar]'); if (!el || !R) return;
#|    e.preventDefault(); const f = H[el.dataset.ar]; if (!f) return;
#|    if (el.dataset.busy) return; el.dataset.busy = '1';
#|    try { await f(el); } catch (err) { console.warn(err); R.toast(Lg('Помилка', 'Ошибка'), 'error'); } finally { delete el.dataset.busy; }
#|  });
#|  H.goto = el => R.go(el.dataset.to);
#|  H.bet = el => { BET = +el.dataset.v; $$('#bet button, .ar-bets button').forEach(b => b.classList.toggle('on', +b.dataset.v === BET)); R.hapS(); };
#|  H.bonus = async el => {
#|    const r = await post('bonus', el.dataset.k); if (!r.ok) return fail(r);
#|    R.toast(`+${r.coins} 🪙${r.tickets ? ' +1 🎟' : ''}`, 'success'); rain('🪙', 14); X.tabs.arena();
#|  };
#|  H.open = el => { const g = el.dataset.g; R.hap('soft'); if (g === 'upg') return R.go('upg'); (SCREENS[g] || (() => {}))(); };
#|  H.avatar = () => SCREENS.cos();
#|  const SCREENS = {};
#|  window.__AR = { H, SCREENS, post, vpost, setMe, chips, head, back, betBox, payLine, winFx, rain, burst, loop, fail, errText, view, refreshBal, esc, Lg, fmt, mny, mmss, ago, sleep, rm, $, $$, R: () => R, ME: () => ME, ST: () => ST, W: () => W, BET: () => BET, setW: w => { W = w; } };
#|
#|  // ───────────── СКРИНІ ─────────────
#|  SCREENS.chests = () => {
#|    let sid = 0, round = 0, prize = 0, over = false;
#|    const draw = (msg = '') => view(`${head('📦 ' + Lg('Скрині', 'Сундуки'))}<div class="panel ar-center"><div class="ar-muted">${Lg('3 раунди · у кожному 3 скрині, одна з пасткою. Забирай приз будь-коли!', '3 раунда · в каждом 3 сундука, один с ловушкой. Забирай приз в любой момент!')}</div>
#|      <div class="ar-stage" id="chStage">${sid ? [0, 1, 2].map(i => `<button class="ar-chest" data-ar="ch_pick" data-i="${i}">📦</button>`).join('') : '<div class="ar-egg">📦</div>'}</div>
#|      <div class="ar-big" id="chPrize">${prize ? '+' + prize + ' 🪙' : ''}</div><div class="ar-muted" id="chMsg">${msg}</div>
#|      ${sid ? `<button class="btn btn-block btn-dark" data-ar="ch_cash" ${prize ? '' : 'disabled'}>💰 ${Lg('Забрати', 'Забрать')}</button>` : `<button class="btn btn-block btn-buy" data-ar="ch_start">⚡ ${Lg('Грати (1 енергія)', 'Играть (1 энергия)')}</button>`}</div>`);
#|    H.ch_start = async () => { const r = await post('chests', 'start'); if (!r.ok) return fail(r); sid = r.sid; round = 0; prize = 0; over = false; draw(Lg('Обери скриню', 'Выбери сундук')); };
#|    H.ch_pick = async el => {
#|      const r = await post('chests', 'pick', { sid, i: +el.dataset.i }); if (!r.ok) { sid = 0; return fail(r), draw(); }
#|      if (r.trap) { el.classList.add('trap'); el.textContent = '💥'; R.hapN('error'); sid = 0; prize = 0; await sleep(700); draw(Lg('💥 Пастка! Спробуй ще раз', '💥 Ловушка! Попробуй ещё')); return; }
#|      el.classList.add('open'); el.textContent = '💎'; R.hapN('success'); prize = r.prize; if (r.done) { sid = 0; winFx(prize, true); await sleep(600); draw(Lg(`🎉 Усі раунди! +${prize} 🪙`, `🎉 Все раунды! +${prize} 🪙`)); X.refresh && 0; return; }
#|      await sleep(650); draw(Lg(`Раунд ${r.round + 1}/3 · забрати чи ризикнути?`, `Раунд ${r.round + 1}/3 · забрать или рискнуть?`));
#|    };
#|    H.ch_cash = async () => { const r = await post('chests', 'cash', { sid }); if (!r.ok) return fail(r); sid = 0; winFx(r.prize, r.prize >= 100); const p = r.prize; prize = 0; draw(Lg(`💰 Забрано +${p} 🪙`, `💰 Забрано +${p} 🪙`)); };
#|    draw();
#|  };
#|
#|  // ───────────── HI-LO ─────────────
#|  SCREENS.hilo = () => {
#|    let sid = 0, cur = 0, streak = 0, prize = 0;
#|    const face = n => ({ 1: 'A', 11: 'J', 12: 'Q', 13: 'K' }[n] || n);
#|    const draw = msg => view(`${head('🃏 Hi-Lo')}<div class="panel ar-center"><div class="ar-muted">${Lg('Вгадай, чи наступна карта буде вищою чи нижчою. Серія множить приз!', 'Угадай, будет ли следующая карта выше или ниже. Серия умножает приз!')}</div>
#|      <div class="ar-stage"><div class="ar-big ${sid ? 'ar-pop' : ''}" style="font-size:72px" id="hlCard">${sid ? face(cur) : '🃏'}</div></div><div class="ar-muted" id="hlMsg">${msg || ''}</div><div class="ar-big" style="font-size:26px">${prize ? '+' + prize + ' 🪙' : ''}</div>
#|      ${sid ? `<div class="ar-row" style="margin:10px 0"><button class="btn ar-grow" data-ar="hl" data-up="1">⬆ ${Lg('Вище', 'Выше')}</button><button class="btn btn-dark ar-grow" data-ar="hl" data-up="0">⬇ ${Lg('Нижче', 'Ниже')}</button></div><button class="btn btn-ghost btn-block" data-ar="hl_cash" ${prize ? '' : 'disabled'}>💰 ${Lg('Забрати', 'Забрать')}</button>`
#|        : `<button class="btn btn-buy btn-block" data-ar="hl_start">⚡ ${Lg('Грати (1 енергія)', 'Играть (1 энергия)')}</button>`}</div>`);
#|    H.hl_start = async () => { const r = await post('hilo', 'start'); if (!r.ok) return fail(r); sid = r.sid; cur = r.cur; streak = 0; prize = 0; draw(); };
#|    H.hl = async el => {
#|      const r = await post('hilo', 'guess', { sid, up: el.dataset.up === '1' }); if (!r.ok) { sid = 0; fail(r); return draw(); }
#|      if (r.same) { cur = r.new; draw(Lg('Однакові — без втрат!', 'Одинаковые — без потерь!')); return; }
#|      if (r.win === false) { sid = 0; prize = 0; R.hapN('error'); draw(Lg(`💥 Випала ${face(r.new)} — програш`, `💥 Выпала ${face(r.new)} — проигрыш`)); return; }
#|      cur = r.new; prize = r.prize; R.hapN('success'); if (r.done) { sid = 0; winFx(prize, true); draw(Lg('🎉 Максимальна серія!', '🎉 Максимальная серия!')); return; }
#|      draw(Lg(`🔥 Серія ${r.streak}`, `🔥 Серия ${r.streak}`));
#|    };
#|    H.hl_cash = async () => { const r = await post('hilo', 'cash', { sid }); if (!r.ok) return fail(r); sid = 0; winFx(r.prize, r.prize >= 100); const p = r.prize; prize = 0; draw(Lg(`💰 Забрано +${p} 🪙`, `💰 Забрано +${p} 🪙`)); };
#|    draw();
#|  };
#|
#|  // ───────────── МІНИ ─────────────
#|  SCREENS.mines = () => {
#|    let sid = 0, m = 3, open = [], mult = 1, next = 0, bet = 0, mines = [], over = false;
#|    const cfgm = () => ST.cfg.mines_mults;
#|    const grid = () => Array.from({ length: 25 }, (_, i) => { const o = open.includes(i), mn = mines.includes(i); return `<button data-ar="mn_pick" data-i="${i}" class="${o ? 'gem' : mn ? (over === i ? 'bomb' : 'bomb ghost') : ''}" ${(!sid || o || over) ? 'disabled' : ''}>${o ? '💎' : mn ? '💣' : '❔'}</button>`; }).join('');
#|    const draw = msg => view(`${head('💣 ' + Lg('Міни', 'Мины'))}<div class="panel">${sid ? `<div class="ar-row"><div class="ar-grow"><div class="ar-muted">${Lg('Множник', 'Множитель')}</div><div class="ar-big" style="font-size:30px">×${mult}</div></div><div class="ar-grow ar-center"><div class="ar-muted">${Lg('Виграш', 'Выигрыш')}</div><b>${Math.floor(bet * mult)} 🪙</b></div><div class="ar-grow" style="text-align:right"><div class="ar-muted">${Lg('Далі', 'Дальше')}</div><b>×${next}</b></div></div>`
#|        : `<div class="ar-muted">${Lg('Відкривай 💎, уникай 💣. Чим більше мін — тим швидше росте множник.', 'Открывай 💎, избегай 💣. Чем больше мин — тем быстрее растёт множитель.')}</div>${betBox()}
#|      <div class="ar-seg">${[3, 5, 8, 12].map(v => `<button data-ar="mn_m" data-v="${v}" class="${v === m ? 'on' : ''}">💣 ${v} · ×${cfgm()[v]}</button>`).join('')}</div>`}
#|      <div class="ar-mines" id="mnGrid" style="margin-top:10px">${grid()}</div><div class="ar-center ar-muted" style="min-height:20px" id="mnMsg">${msg || ''}</div>
#|      ${sid ? `<button class="btn btn-buy btn-block" data-ar="mn_cash" ${open.length ? '' : 'disabled'}>💰 ${Lg('Забрати', 'Забрать')} ${Math.floor(bet * mult)} 🪙</button>` : `<button class="btn btn-buy btn-block" data-ar="mn_start">${Lg('Старт', 'Старт')} · ${BET} 🪙</button>`}</div>`);
#|    H.mn_m = el => { m = +el.dataset.v; draw(); };
#|    H.mn_start = async () => { const r = await post('mines', 'start', { bet: BET, m }); if (!r.ok) return fail(r); sid = r.sid; m = r.m; open = r.open || []; bet = r.bet; mult = r.mult; next = r.next; mines = []; over = false; draw(); };
#|    H.mn_pick = async el => {
#|      const i = +el.dataset.i, r = await post('mines', 'pick', { sid, i }); if (!r.ok) { fail(r); sid = 0; return draw(); }
#|      if (r.boom) { mines = r.mines; over = i; sid = 0; R.hapN('error'); draw(Lg('💥 БУМ! Ставку втрачено', '💥 БУМ! Ставка потеряна')); return; }
#|      if (r.cashed) { sid = 0; mines = r.mines; winFx(r.pay, true); draw(Lg(`🎉 Поле очищено! +${r.pay} 🪙`, `🎉 Поле очищено! +${r.pay} 🪙`)); return; }
#|      open.push(i); mult = r.mult; next = r.next; R.hap('light'); draw();
#|    };
#|    H.mn_cash = async () => { const r = await post('mines', 'cash', { sid }); if (!r.ok) return fail(r); sid = 0; mines = r.mines; winFx(r.pay, r.pay >= 150); draw(Lg(`💰 Забрано +${r.pay} 🪙`, `💰 Забрано +${r.pay} 🪙`) + ' ' + (r.capped ? '⚠' : '')); };
#|    draw();
#|  };
#|
#|  // ───────────── МОНЕТКА ─────────────
#|  SCREENS.flip = () => {
#|    let sid = 0, streak = 0, prize = 0;
#|    const draw = msg => view(`${head('🪙 ' + Lg('Монетка', 'Монетка'))}<div class="panel ar-center"><div class="ar-muted">${Lg('Кожна перемога множить виграш ×1.9. Програш — втрата ставки. Максимум 8 поспіль.', 'Каждая победа умножает выигрыш ×1.9. Проигрыш — потеря ставки. Максимум 8 подряд.')}</div>
#|      <div class="ar-coin" id="coin">${sid ? '🦅' : '🪙'}</div><div class="ar-big" style="font-size:28px">${streak ? `🔥${streak} · ${prize} 🪙` : ''}</div><div class="ar-muted" style="min-height:20px">${msg || ''}</div>
#|      ${sid ? `<button class="btn btn-buy btn-block" data-ar="fl_flip">🪙 ${Lg('Підкинути', 'Подбросить')}</button><button class="btn btn-ghost btn-block" style="margin-top:8px" data-ar="fl_cash" ${streak ? '' : 'disabled'}>💰 ${Lg('Забрати', 'Забрать')} ${prize}</button>` : `${betBox()}<button class="btn btn-buy btn-block" data-ar="fl_start">${Lg('Старт', 'Старт')} · ${BET} 🪙</button>`}</div>`);
#|    H.fl_start = async () => { const r = await post('flip', 'start', { bet: BET }); if (!r.ok) return fail(r); sid = r.sid; streak = r.streak; prize = r.win; draw(r.resume ? Lg('Гру відновлено', 'Игра восстановлена') : ''); };
#|    H.fl_flip = async () => {
#|      const c = $('#coin'); c.classList.remove('flip'); void c.offsetWidth; if (!rm()) c.classList.add('flip'); R.hap('medium');
#|      const [r] = await Promise.all([post('flip', 'flip', { sid }), sleep(rm() ? 0 : 950)]); if (!r.ok) { sid = 0; fail(r); return draw(); }
#|      if (!r.win) { sid = 0; streak = 0; prize = 0; R.hapN('error'); draw(Lg('Решка... програш 😢', 'Решка... проигрыш 😢')); return; }
#|      streak = r.streak; prize = r.prize || r.pay; R.hapN('success'); if (r.done) { sid = 0; winFx(prize, true); draw(Lg(`🎉 Максимум! +${r.pay} 🪙`, `🎉 Максимум! +${r.pay} 🪙`)); streak = 0; prize = 0; return; }
#|      draw(Lg('Орел! Продовжуємо?', 'Орёл! Продолжаем?'));
#|    };
#|    H.fl_cash = async () => { const r = await post('flip', 'cash', { sid }); if (!r.ok) return fail(r); sid = 0; winFx(r.pay, r.pay >= 150); const p = r.pay; streak = 0; prize = 0; draw(Lg(`💰 Забрано +${p} 🪙`, `💰 Забрано +${p} 🪙`)); };
#|    draw();
#|  };
#|
#|  // ───────────── СЛОТИ ─────────────
#|  SCREENS.slots = () => {
#|    const SYM = ['🍒', '🍋', '🍇', '🔔', '⭐', '💎']; let busy = false;
#|    view(`${head('🎰 ' + Lg('Слоти', 'Слоты'))}<div class="panel ar-center"><div class="ar-muted">${Lg('3×🍒 ×5 · 3×🍋 ×8 · 3×🍇 ×12 · 3×🔔 ×20 · 3×⭐ ×50 · 3×💎 ×200. Дрібні виграші за 🍒 та пари.', '3×🍒 ×5 · 3×🍋 ×8 · 3×🍇 ×12 · 3×🔔 ×20 · 3×⭐ ×50 · 3×💎 ×200. Мелкие выигрыши за 🍒 и пары.')}</div>
#|      <div class="ar-slots">${[0, 1, 2].map(i => `<div class="ar-reel" id="rl${i}">❔</div>`).join('')}</div><div class="ar-big" style="font-size:26px;min-height:34px" id="slRes"></div>${betBox()}
#|      <button class="btn btn-buy btn-block" data-ar="sl_spin">🎰 ${Lg('Крутити', 'Крутить')}</button></div>`);
#|    H.sl_spin = async () => {
#|      if (busy) return; busy = true; const reels = [0, 1, 2].map(i => $('#rl' + i)); $('#slRes').textContent = ''; reels.forEach(r => { r.classList.remove('hit'); r.classList.add('spin'); });
#|      const iv = setInterval(() => reels.forEach(r => { if (r.classList.contains('spin')) r.textContent = SYM[Math.floor(Math.random() * 6)]; }), 70); R.hap('medium');
#|      const [r] = await Promise.all([post('slots', 'spin', { bet: BET }), sleep(rm() ? 0 : 900)]);
#|      if (!r.ok) { clearInterval(iv); reels.forEach(x => x.classList.remove('spin')); busy = false; return fail(r); }
#|      for (let i = 0; i < 3; i++) { await sleep(rm() ? 0 : 320); reels[i].classList.remove('spin'); reels[i].textContent = r.reels[i]; R.hap('light'); }
#|      clearInterval(iv); busy = false; const res = $('#slRes'); if (!res) return;
#|      if (r.pay > 0) { reels.forEach(x => x.classList.add('hit')); res.className = 'ar-big ar-win'; res.textContent = `+${r.pay} 🪙 (×${r.mult})`; winFx(r.pay, r.mult >= 8); } else { res.className = 'ar-big ar-lose'; res.textContent = Lg('Не пощастило', 'Не повезло'); R.hapN('error'); }
#|    };
#|  };
#|})();
#|(() => {
#|  const A = window.__AR, { H, SCREENS, post, head, betBox, payLine, winFx, rain, burst, loop, fail, view, esc, Lg, fmt, mmss, sleep, $, $$ } = A;
#|  const R = () => A.R();
#|  const GROW = 0.09;
#|
#|  // ───────────── КРАШ ─────────────
#|  SCREENS.crash = () => {
#|    let sid = 0, t0 = 0, raf = 0, bet = 0, ended = false, pts = [];
#|    const draw = (msg, crashed) => { view(`${head('🚀 Crash')}<div class="panel"><canvas id="crC" class="ar-canvas" width="640" height="300"></canvas><div class="ar-mult ${crashed ? 'crashed' : ''}" id="crM">×1.00</div><div class="ar-center ar-muted" style="min-height:20px" id="crMsg">${msg || ''}</div>
#|      ${sid ? `<button class="btn btn-buy btn-block" data-ar="cr_cash">💰 ${Lg('Забрати', 'Забрать')} <span id="crW">${bet}</span> 🪙</button>` : `${betBox()}<button class="btn btn-buy btn-block" data-ar="cr_start">🚀 ${Lg('Запуск', 'Запуск')} · ${A.BET()} 🪙</button>`}</div>`); paint(1); };
#|    const paint = m => {
#|      const c = $('#crC'); if (!c) return; const g = c.getContext('2d'), w = c.width, h = c.height; g.clearRect(0, 0, w, h);
#|      g.strokeStyle = 'rgba(255,255,255,.07)'; for (let i = 1; i < 5; i++) { g.beginPath(); g.moveTo(0, h * i / 5); g.lineTo(w, h * i / 5); g.stroke(); }
#|      const T = Math.max(8, Math.log(m) / GROW * 1.15), top = Math.max(2, m * 1.2); g.beginPath(); g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = '#FFD60A';
#|      for (let s = 0; s <= 60; s++) { const tt = T * s / 60, mm = Math.exp(GROW * tt); if (mm > m * 1.001) break; const x = tt / T * (w - 30) + 8, y = h - 14 - (mm - 1) / (top - 1) * (h - 40); s ? g.lineTo(x, y) : g.moveTo(x, y); }
#|      g.stroke(); const x = Math.min(w - 22, Math.log(m) / GROW / T * (w - 30) + 8), y = h - 14 - (m - 1) / (top - 1) * (h - 40); g.font = '30px serif'; g.fillText('🚀', x - 14, y + 8);
#|      const el = $('#crM'); if (el) el.textContent = '×' + m.toFixed(2); const wn = $('#crW'); if (wn) wn.textContent = Math.floor(bet * m);
#|    };
#|    const tick = () => { if (!sid || ended || !$('#crC')) return; paint(Math.exp(GROW * (performance.now() / 1000 - t0))); raf = requestAnimationFrame(tick); };
#|    const poll = async () => {
#|      if (!sid || ended) return; const r = await post('crash', 'poll', { sid }); if (!r.ok) return;
#|      if (r.crashed) { ended = true; sid = 0; cancelAnimationFrame(raf); R().hapN('error'); draw(Lg(`💥 Крах на ×${r.cp}`, `💥 Крах на ×${r.cp}`), true); const e = $('#crM'); if (e) e.textContent = '×' + Number(r.cp).toFixed(2); return; }
#|      t0 = performance.now() / 1000 - Math.log(r.m) / GROW;
#|    };
#|    H.cr_start = async () => { const r = await post('crash', 'start', { bet: A.BET() }); if (!r.ok) return fail(r); sid = r.sid; bet = r.bet; ended = false; t0 = performance.now() / 1000; draw(Lg('Забери до краху!', 'Забери до краха!')); R().hap('heavy'); tick(); loop(poll, 700, 'crC'); };
#|    H.cr_cash = async () => { const r = await post('crash', 'cash', { sid }); if (!r.ok) return fail(r); ended = true; cancelAnimationFrame(raf); sid = 0; if (r.crashed) { draw(Lg(`💥 Крах на ×${r.cp}`, `💥 Крах на ×${r.cp}`), true); R().hapN('error'); return; } winFx(r.pay, r.m >= 3); draw(Lg(`🎉 ×${r.m} · +${r.pay} 🪙 (крах був би на ×${r.cp})`, `🎉 ×${r.m} · +${r.pay} 🪙 (крах был бы на ×${r.cp})`)); const e = $('#crM'); if (e) e.textContent = '×' + r.m.toFixed(2); };
#|    draw();
#|  };
#|
#|  // ───────────── ПЛІНКО ─────────────
#|  SCREENS.plinko = () => {
#|    let risk = 'low', busy = false; const TB = { low: [5, 2, 1.1, 0.9, 0.4, 0.9, 1.1, 2, 5], high: [20, 4.5, 1.2, 0.35, 0.2, 0.35, 1.2, 4.5, 20] };
#|    const W = 640, Hh = 520, rows = 8, gx = W / 10, gy = (Hh - 110) / rows;
#|    const pegX = (r, k) => W / 2 + (k - r / 2) * gx, pegY = r => 40 + r * gy;
#|    const board = (ball, hi) => {
#|      const c = $('#plC'); if (!c) return; const g = c.getContext('2d'); g.clearRect(0, 0, W, Hh); g.fillStyle = 'rgba(255,255,255,.75)';
#|      for (let r = 0; r <= rows; r++) for (let k = 0; k <= r; k++) { g.beginPath(); g.arc(pegX(r, k), pegY(r), 6, 0, 7); g.fill(); }
#|      TB[risk].forEach((m, i) => { const x = W / 2 + (i - 4) * gx, y = Hh - 50; g.fillStyle = hi === i ? '#FFD60A' : m >= 2 ? '#f472b6' : m >= 1 ? '#a78bfa' : '#475569'; g.beginPath(); g.roundRect(x - gx / 2 + 3, y, gx - 6, 40, 8); g.fill(); g.fillStyle = hi === i ? '#2B1B00' : '#fff'; g.font = 'bold 18px sans-serif'; g.textAlign = 'center'; g.fillText('×' + m, x, y + 26); });
#|      if (ball) { g.fillStyle = '#FFD60A'; g.shadowColor = '#FFD60A'; g.shadowBlur = 18; g.beginPath(); g.arc(ball[0], ball[1], 11, 0, 7); g.fill(); g.shadowBlur = 0; }
#|    };
#|    const draw = () => { view(`${head('🎯 ' + Lg('Плінко', 'Плинко'))}<div class="panel"><canvas id="plC" class="ar-canvas" width="${W}" height="${Hh}"></canvas><div class="ar-big ar-center" style="font-size:24px;min-height:34px" id="plRes"></div>
#|      <div class="ar-seg"><button data-ar="pl_risk" data-v="low" class="${risk === 'low' ? 'on' : ''}">🟣 ${Lg('Спокійно', 'Спокойно')}</button><button data-ar="pl_risk" data-v="high" class="${risk === 'high' ? 'on' : ''}">🔴 ${Lg('Ризик', 'Риск')}</button></div>${betBox()}<button class="btn btn-buy btn-block" data-ar="pl_drop">🎯 ${Lg('Кинути кульку', 'Бросить шарик')}</button></div>`); board(); };
#|    H.pl_risk = el => { if (busy) return; risk = el.dataset.v; draw(); };
#|    H.pl_drop = async () => {
#|      if (busy) return; busy = true; const r = await post('plinko', 'spin', { bet: A.BET(), risk }); if (!r.ok) { busy = false; return fail(r); }
#|      let col = 0, pos = [[W / 2, 20]]; r.path.forEach((p, i) => { col += p; pos.push([pegX(i + 1, col), pegY(i + 1) + (i === 7 ? 30 : 0)]); }); pos.push([W / 2 + (r.slot - 4) * gx, Hh - 62]);
#|      for (let i = 0; i < pos.length - 1; i++) { const [a, b] = [pos[i], pos[i + 1]], n = A.rm() ? 1 : 9; for (let s = 1; s <= n; s++) { const t = s / n, bounce = Math.sin(t * Math.PI) * -10; board([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + bounce]); await sleep(A.rm() ? 0 : 16); } R().hap('light'); }
#|      board(null, r.slot); busy = false; const e = $('#plRes'); if (!e) return; e.className = 'ar-big ar-center ' + (r.pay > 0 && r.mult >= 1 ? 'ar-win' : ''); e.textContent = `×${r.mult} → ${r.pay} 🪙`; if (r.mult >= 1) winFx(r.pay, r.mult >= 4); else R().hapN('warning');
#|    };
#|    draw();
#|  };
#|
#|  // ───────────── MEMORY ─────────────
#|  SCREENS.memory = () => {
#|    let sid = 0, up = [], done = [], lock = false, tries = 0;
#|    const draw = msg => view(`${head('🧠 Memory')}<div class="panel ar-center"><div class="ar-muted">${Lg('Знайди 6 пар. Ставка повертається з множником залежно від кількості спроб (≤7 → ×3, ≤9 → ×2, ≤11 → ×1.3, ≤14 → ×1).', 'Найди 6 пар. Ставка возвращается с множителем в зависимости от числа попыток (≤7 → ×3, ≤9 → ×2, ≤11 → ×1.3, ≤14 → ×1).')}</div>
#|      <div class="ar-cards">${Array.from({ length: 12 }, (_, i) => { const u = up.find(x => x[0] === i), d = done.includes(i); return `<div class="ar-card ${u || d ? 'up' : ''} ${d ? 'ok' : ''}" data-ar="mm_flip" data-i="${i}"><div><span class="f">❔</span><span class="b">${u ? u[1] : ''}</span></div></div>`; }).join('')}</div>
#|      <div class="ar-muted" style="min-height:20px">${sid ? Lg('Спроби: ', 'Попытки: ') + tries : ''} ${msg || ''}</div>${sid ? '' : `${betBox()}<button class="btn btn-buy btn-block" data-ar="mm_start">${Lg('Старт', 'Старт')} · ${A.BET()} 🪙</button>`}</div>`);
#|    H.mm_start = async () => { const r = await post('memory', 'start', { bet: A.BET() }); if (!r.ok) return fail(r); sid = r.sid; up = []; done = []; tries = 0; lock = false; draw(); };
#|    H.mm_flip = async el => {
#|      if (!sid || lock) return; const i = +el.dataset.i; if (done.includes(i) || up.find(x => x[0] === i)) return; lock = true;
#|      const r = await post('memory', 'flip', { sid, i }); if (!r.ok) { lock = false; return fail(r); }
#|      up.push([i, r.sym]); R().hap('light'); el.classList.add('up'); const b = $('.b', el); if (b) b.textContent = r.sym;
#|      if (r.match === undefined) { lock = false; return; }
#|      tries++;
#|      if (r.match) { done.push(i, r.first); up = up.filter(x => !done.includes(x[0])); if (r.done) { sid = 0; winFx(r.pay, r.mult >= 2); draw(Lg(`🎉 Готово за ${r.tries} спроб · ×${r.mult} · +${r.pay} 🪙`, `🎉 Готово за ${r.tries} попыток · ×${r.mult} · +${r.pay} 🪙`)); lock = false; return; } R().hapN('success'); lock = false; draw(); return; }
#|      await sleep(750); up = []; lock = false; draw();
#|    };
#|    draw();
#|  };
#|
#|  // ───────────── ТАП-ГОНКА ─────────────
#|  SCREENS.tap = () => {
#|    let sid = 0, taps = 0, t0 = 0;
#|    const draw = msg => view(`${head('⚡ ' + Lg('Тап-гонка', 'Тап-гонка'))}<div class="panel ar-center"><div class="ar-muted">${Lg('10 секунд — тапай якомога швидше! Нагорода залежить від кількості тапів.', '10 секунд — тапай как можно быстрее! Награда зависит от числа тапов.')}</div>
#|      ${sid ? `<div class="ar-big" id="tpT">10.0</div><div class="ar-tap" data-ar="tp_tap" id="tpB">👆</div><div class="ar-big" style="font-size:26px" id="tpN">${taps}</div>` : `<div class="ar-stage"><div class="ar-egg">⚡</div></div><div class="ar-muted">${msg || ''}</div><button class="btn btn-buy btn-block" data-ar="tp_start">⚡ ${Lg('Старт (1 енергія)', 'Старт (1 энергия)')}</button>`}</div>`);
#|    H.tp_start = async () => {
#|      const r = await post('tap', 'start'); if (!r.ok) return fail(r); sid = r.sid; taps = 0; draw(); t0 = performance.now();
#|      const iv = setInterval(async () => { const left = 10 - (performance.now() - t0) / 1000, e = $('#tpT'); if (e) e.textContent = Math.max(0, left).toFixed(1); if (left > 0) return; clearInterval(iv);
#|        await sleep(300); const f = await post('tap', 'finish', { sid, taps }); sid = 0; if (!f.ok) { fail(f); draw(); return; } winFx(f.pay, f.pay >= 40); draw(Lg(`🏁 ${f.taps} тапів · +${f.pay} 🪙`, `🏁 ${f.taps} тапов · +${f.pay} 🪙`)); }, 100);
#|    };
#|    H.tp_tap = () => { taps++; const n = $('#tpN'); if (n) n.textContent = taps; R().hap('light'); };
#|    draw();
#|  };
#|
#|  // ───────────── ВІКТОРИНА ─────────────
#|  SCREENS.trivia = async () => {
#|    const show = r => {
#|      if (r.done && !r.question) { view(`${head('❓ ' + Lg('Вікторина', 'Викторина'))}<div class="panel ar-center"><div class="ar-stage"><div><div class="ar-big">🎓</div><b>${Lg(`Сьогодні: ${r.ok_n}/3`, `Сегодня: ${r.ok_n}/3`)}</b><div class="ar-muted">${Lg('Нові питання — завтра!', 'Новые вопросы — завтра!')}</div></div></div></div>`); return; }
#|      const q = r.question; view(`${head('❓ ' + Lg('Вікторина', 'Викторина'))}<div class="panel"><div class="ar-muted">${Lg('Питання', 'Вопрос')} ${q.i + 1}/3 · +20 🪙 ${Lg('за вірну, +40 бонус за всі', 'за верный, +40 бонус за все')}</div><h3 style="margin:10px 0">${esc(q.q)}</h3>
#|        ${q.opts.map((o, i) => `<button class="btn btn-ghost btn-block" style="margin-bottom:8px;justify-content:flex-start" data-ar="tv_a" data-a="${i}">${esc(o)}</button>`).join('')}</div>`);
#|    };
#|    H.tv_a = async el => {
#|      const r = await post('trivia', 'answer', { a: +el.dataset.a }); if (!r.ok) return fail(r); el.style.background = r.good ? 'var(--good)' : 'var(--bad)'; el.style.color = '#111'; R().hapN(r.good ? 'success' : 'error');
#|      if (!r.good) { const ok = $$('[data-ar=tv_a]')[r.right]; if (ok) ok.style.background = 'var(--good)'; }
#|      if (r.good) burst(14); await sleep(850); if (r.done) { if (r.bonus) rain('🎓', 22); show({ done: true, ok_n: r.ok_n }); } else show(r);
#|    };
#|    const r = await post('trivia', 'get'); show(r);
#|  };
#|
#|  // ───────────── ЗООПАРК ─────────────
#|  SCREENS.zoo = async () => {
#|    const RC = { common: '#A7B0C0', rare: '#38BDF8', epic: '#A78BFA', legendary: '#FBBF24', mythic: '#FF4D6D' };
#|    const draw = async msg => {
#|      const z = await R().api('/arc/zoo'); if (!z.ok) return;
#|      view(`${head('🐾 ' + Lg('Зоопарк', 'Зоопарк'))}<div class="panel"><div class="ar-row"><div class="ar-grow"><div class="ar-muted">${Lg('Дохід', 'Доход')}</div><b>${z.rate} 🪙/${Lg('год', 'ч')}</b></div><button class="btn ${z.pending ? 'btn-buy' : 'btn-ghost'}" data-ar="zoo_collect" ${z.pending ? '' : 'disabled'}>💰 +${z.pending}</button></div>
#|        <div class="ar-muted" style="margin-top:6px">${Lg(`Копиться до ${z.max_h} год. Місць: ${z.pets.length}/${z.slots}`, `Копится до ${z.max_h} ч. Мест: ${z.pets.length}/${z.slots}`)}</div></div>
#|        <div id="zooStage" class="ar-center">${msg || ''}</div>
#|        <div class="ar-seg">${Object.entries(z.eggs).map(([k, p]) => `<button data-ar="zoo_hatch" data-egg="${k}">🥚 ${k} · ${p} 🪙</button>`).join('')}</div>
#|        <div class="ar-pets">${z.pets.map(p => `<button class="ar-pet ${p.rarity}" data-ar="zoo_pet" data-id="${p.id}" data-j='${esc(JSON.stringify(p))}'><i>${p.emoji}</i><b>${esc(p.name)}</b><small>Lv${p.level} · ${p.income}/${Lg('год', 'ч')}</small></button>`).join('') || `<div class="ar-muted" style="grid-column:1/-1;text-align:center">${Lg('Висиди перше яйце!', 'Высиди первое яйцо!')}</div>`}</div>`);
#|    };
#|    H.zoo_collect = async () => { const r = await post('zoo', 'collect'); if (!r.ok) return fail(r); rain('🪙', 14); R().toast(`+${r.pay} 🪙`, 'success'); draw(); };
#|    H.zoo_hatch = async el => {
#|      const st = $('#zooStage'); if (st) st.innerHTML = '<div class="ar-egg">🥚</div>'; R().hap('medium'); const [r] = await Promise.all([post('zoo', 'hatch', { egg: el.dataset.egg }), sleep(A.rm() ? 0 : 1300)]);
#|      if (!r.ok) { fail(r); return draw(); } const p = r.pet; R().hapN('success'); if (['legendary', 'mythic', 'epic'].includes(p.rarity)) { rain(p.emoji, 24); burst(60); }
#|      await draw(`<div class="ar-pop panel" style="border-color:${RC[p.rarity]}"><div class="ar-big">${p.emoji}</div><b>${esc(p.name)}</b> · ${p.rarity.toUpperCase()}<div class="ar-muted">${p.income} 🪙/${Lg('год', 'ч')}</div></div>`);
#|    };
#|    H.zoo_pet = el => {
#|      const p = JSON.parse(el.dataset.j); R().openSheet(`<h2>${p.emoji} ${esc(p.name)} · Lv${p.level}</h2><div class="ar-muted">${p.rarity} · ${p.income} 🪙/${Lg('год', 'ч')}</div><div class="ar-row" style="margin-top:12px">
#|        ${p.up_cost ? `<button class="btn ar-grow" data-ar="zoo_up" data-id="${p.id}">⬆ ${p.up_cost} 🪙</button>` : `<span class="ar-stat ok ar-grow ar-center">MAX</span>`}<button class="btn btn-ghost ar-grow" data-ar="zoo_sell" data-id="${p.id}">${Lg('Продати', 'Продать')}</button></div>`);
#|    };
#|    H.zoo_up = async el => { const r = await post('zoo', 'up', { id: +el.dataset.id }); R().closeSheet(); if (!r.ok) return fail(r); rain('⬆️', 10); draw(); };
#|    H.zoo_sell = async el => { const r = await post('zoo', 'sell', { id: +el.dataset.id }); R().closeSheet(); if (!r.ok) return fail(r); R().toast(`+${r.pay} 🪙`, 'success'); draw(); };
#|    draw();
#|  };
#|
#|  // ───────────── БАТЛ-ПАС ─────────────
#|  SCREENS.pass = async () => {
#|    const draw = async () => {
#|      const p = await R().api('/arc/pass'); if (!p.ok) return; const rw = r => [r.coins && `${r.coins}🪙`, r.tickets && `${r.tickets}🎟`, r.energy && `${r.energy}⚡`, r.item && (r.item.startsWith('f_') ? '🖼' : r.item)].filter(Boolean).join(' ');
#|      view(`${head('🎫 ' + Lg('Батл-пас', 'Батл-пасс') + ' ' + esc(p.season))}<div class="panel"><div class="ar-row"><b>${Lg('Рівень', 'Уровень')} ${p.level}/30</b><span class="ar-grow"></span><span class="ar-muted">${p.pts} ${Lg('очок', 'очков')}</span></div><div class="ar-bar" style="margin:8px 0"><i style="width:${p.into}%"></i></div>
#|        <div class="ar-muted">${Lg('+5 очок за кожну гру, +100 = новий рівень', '+5 очков за каждую игру, +100 = новый уровень')}</div>${p.prem ? `<span class="ar-stat ok">👑 Premium</span>` : `<button class="btn btn-buy btn-block" style="margin-top:10px" data-ar="bp_buy">👑 ${Lg('Premium', 'Premium')} · ${p.price} 🪙</button>`}</div>
#|        ${p.levels.map(l => `<div class="ar-lv ${l.l === p.level + 1 ? 'cur' : ''}"><span class="n">${l.l}</span><div class="t">🆓 ${rw(l.free)}<br>👑 ${rw(l.prem)}</div>
#|        <button class="btn btn-sm ${l.got_f ? 'btn-ghost' : ''}" style="min-height:38px" data-ar="bp_claim" data-l="${l.l}" data-track="free" ${(l.got_f || p.level < l.l) ? 'disabled' : ''}>${l.got_f ? '✓' : '🆓'}</button>
#|        <button class="btn btn-sm ${l.got_p ? 'btn-ghost' : 'btn-dark'}" style="min-height:38px" data-ar="bp_claim" data-l="${l.l}" data-track="prem" ${(l.got_p || !p.prem || p.level < l.l) ? 'disabled' : ''}>${l.got_p ? '✓' : '👑'}</button></div>`).join('')}`);
#|    };
#|    H.bp_buy = async () => { const r = await post('pass', 'buy'); if (!r.ok) return fail(r); rain('👑', 20); draw(); };
#|    H.bp_claim = async el => { const r = await post('pass', 'claim', { l: +el.dataset.l, track: el.dataset.track }); if (!r.ok) return fail(r); R().toast('🎁 OK', 'success'); burst(30); draw(); };
#|    draw();
#|  };
#|
#|  // ───────────── КОСМЕТИКА ─────────────
#|  SCREENS.cos = async () => {
#|    const draw = async () => {
#|      const c = await R().api('/arc/cos'); if (!c.ok) return;
#|      view(`${head('🎨 ' + Lg('Стиль', 'Стиль'))}<div class="panel ar-center"><span class="ar-av ${c.eq.frame}" style="width:84px;height:84px;font-size:46px">${esc(c.eq.avatar)}</span><div class="ar-muted" style="margin-top:6px">${Lg('Це бачать усі в рейтингах', 'Это видят все в рейтингах')}</div></div>
#|        <div class="panel"><h3>${Lg('Аватари', 'Аватары')}</h3><div class="ar-cos">${c.avatars.map(a => `<button class="${c.eq.avatar === a.id ? 'on' : ''}" data-ar="cos_do" data-item="${a.id}" data-own="${a.own ? 1 : 0}"><div class="ar-av">${a.id}</div>${a.own ? (c.eq.avatar === a.id ? '✓' : Lg('Обрати', 'Выбрать')) : a.price + '🪙'}</button>`).join('')}</div></div>
#|        <div class="panel"><h3>${Lg('Рамки', 'Рамки')}</h3><div class="ar-cos">${c.frames.map(a => `<button class="${c.eq.frame === a.id ? 'on' : ''}" data-ar="cos_do" data-item="${a.id}" data-own="${a.own ? 1 : 0}"><div class="ar-av ${a.id}">😎</div>${a.own ? (c.eq.frame === a.id ? '✓' : Lg('Обрати', 'Выбрать')) : a.price + '🪙'}</button>`).join('')}</div></div>`);
#|    };
#|    H.cos_do = async el => { const r = await post('cos', el.dataset.own === '1' ? 'equip' : 'buy', { item: el.dataset.item }); if (!r.ok) return fail(r); R().hapN('success'); draw(); };
#|    draw();
#|  };
#|
#|  // ───────────── ЛОТЕРЕЯ ─────────────
#|  SCREENS.raffle = async () => {
#|    const draw = async () => {
#|      const r = await R().api('/arc/raffle'); const o = r.open;
#|      view(`${head('🎟 ' + Lg('Лотерея', 'Лотерея'))}${o ? `<div class="panel ar-center"><div class="ar-stage" style="min-height:90px">${o.photo ? `<img src="${esc(o.photo)}" style="max-height:110px;border-radius:16px">` : '<div class="ar-big">🎁</div>'}</div><h3>${esc(o.prize)}</h3><div class="ar-muted">${esc(o.title)}</div>
#|        <div class="ar-big" style="font-size:26px" id="rfT">${mmss(o.ends - Date.now() / 1000)}</div><div class="ar-muted">${Lg('Квитків у грі', 'Билетов в игре')}: ${o.tickets} · ${Lg('гравців', 'игроков')}: ${o.players} · ${Lg('твоїх', 'твоих')}: <b>${o.mine}</b>/${o.max}</div>
#|        <div class="ar-row" style="margin-top:12px"><button class="btn ar-grow" data-ar="rf_buy" data-n="1">+1 · ${o.price} 🪙</button><button class="btn btn-dark ar-grow" data-ar="rf_buy" data-n="5">+5 · ${o.price * 5} 🪙</button></div></div>` : `<div class="panel ar-center"><div class="ar-stage"><div><div class="ar-big">🎟</div>${Lg('Зараз розіграшу немає — слідкуй за новинами!', 'Сейчас розыгрыша нет — следи за новостями!')}</div></div></div>`}
#|        ${r.last ? `<div class="ar-muted ar-center">🏆 ${Lg('Минулий переможець', 'Прошлый победитель')}: <b>${esc(r.last.winner)}</b> — ${esc(r.last.title)}</div>` : ''}`);
#|      if (o) loop(() => { const e = $('#rfT'); if (e) e.textContent = mmss(o.ends - Date.now() / 1000); }, 1000, 'rfT');
#|    };
#|    H.rf_buy = async el => { const r = await post('raffle', 'buy', { n: +el.dataset.n }); if (!r.ok) return fail(r); R().hapN('success'); burst(20); draw(); };
#|    draw();
#|  };
#|
#|  // ───────────── ДЖЕКПОТ ─────────────
#|  SCREENS.jackpot = async () => {
#|    const draw = async () => {
#|      const j = await R().api('/arc/jackpot'); const cfg = A.ST().cfg;
#|      view(`${head('💰 ' + Lg('Джекпот', 'Джекпот'))}<div class="ar-jp"><div class="ar-muted">${Lg('Банк раунду', 'Банк раунда')}</div><div class="pot" id="jpPot">${fmt(j.pot)} 🪙</div>${j.open ? `<div class="ar-big" style="font-size:26px" id="jpT">${mmss(j.ends - Date.now() / 1000)}</div>` : `<div class="ar-muted">${Lg('Перша ставка запускає таймер', 'Первая ставка запускает таймер')}</div><span id="jpT"></span>`}</div>
#|        <div class="panel" style="margin-top:12px">${(j.players || []).map(p => `<div class="ar-lb"><span class="ar-grow">${esc(p.n)}</span><b>${p.a} 🪙</b><span class="ar-muted">${p.p}%</span></div>`).join('') || `<div class="ar-muted ar-center">${Lg('Ставок ще немає', 'Ставок ещё нет')}</div>`}
#|        <div class="ar-muted" style="margin-top:8px">${Lg('Виграє один гравець, шанс = частка ставки. Приз 95% банку. Ваша ставка:', 'Выигрывает один игрок, шанс = доля ставки. Приз 95% банка. Ваша ставка:')} <b>${j.mine || 0}</b></div>
#|        ${j.last ? `<div class="ar-muted">🏆 ${Lg('Останній', 'Последний')}: ${esc(j.last.n)} · ${j.last.pot} 🪙</div>` : ''}</div>
#|        <div class="ar-row"><button class="btn ar-grow" data-ar="jp_bet" data-v="${cfg.jp_min}">+${cfg.jp_min}</button><button class="btn ar-grow" data-ar="jp_bet" data-v="50">+50</button><button class="btn ar-grow" data-ar="jp_bet" data-v="100">+100</button><button class="btn btn-dark ar-grow" data-ar="jp_bet" data-v="250">+250</button></div>`);
#|      loop(() => { const e = $('#jpT'); if (e && j.open) { const left = j.ends - Date.now() / 1000; e.textContent = left > 0 ? mmss(left) : '…'; if (left < -2) draw(); } }, 1000, 'jpT'); loop(draw, 6000, 'jpPot');
#|    };
#|    H.jp_bet = async el => { const r = await post('jackpot', 'bet', { bet: +el.dataset.v }); if (!r.ok) return fail(r); R().hap('medium'); draw(); };
#|    draw();
#|  };
#|
#|  // ───────────── ДУЕЛІ ─────────────
#|  SCREENS.duel = async () => {
#|    const draw = async () => {
#|      const d = await R().api('/arc/duels'); if (!d.ok) return; A.setMe(d.me);
#|      view(`${head('⚔️ ' + Lg('Дуелі', 'Дуэли'))}<div class="panel"><div class="ar-muted">${Lg('Створи виклик зі ставкою або прийми чужий. Монетка вирішує: переможець бере 1.9× від ставки.', 'Создай вызов со ставкой или прими чужой. Монетка решает: победитель берёт 1.9× от ставки.')}</div>${betBox()}<button class="btn btn-buy btn-block" data-ar="du_new">⚔️ ${Lg('Створити виклик', 'Создать вызов')} · ${A.BET()} 🪙</button></div>
#|        <div class="panel"><h3>${Lg('Відкриті виклики', 'Открытые вызовы')}</h3>${d.items.map(x => `<div class="ar-lb"><span class="ar-grow">${esc(x.by)}</span><b>${x.stake} 🪙</b>${x.mine ? `<button class="btn btn-sm btn-ghost" style="min-height:36px" data-ar="du_cancel" data-id="${x.id}">✕</button>` : `<button class="btn btn-sm" style="min-height:36px" data-ar="du_join" data-id="${x.id}">⚔️</button>`}</div>`).join('') || `<div class="ar-muted ar-center">${Lg('Поки порожньо', 'Пока пусто')}</div>`}</div><div id="duRes"></div>`);
#|    };
#|    H.du_new = async () => { const r = await post('duel', 'create', { bet: A.BET() }); if (!r.ok) return fail(r); draw(); };
#|    H.du_cancel = async el => { const r = await post('duel', 'cancel', { id: +el.dataset.id }); if (!r.ok) return fail(r); draw(); };
#|    H.du_join = async el => {
#|      const r = await post('duel', 'join', { id: +el.dataset.id }); if (!r.ok) { fail(r); return draw(); } await draw(); const e = $('#duRes');
#|      if (e) e.innerHTML = `<div class="panel ar-center ar-pop"><div class="ar-big ${r.win ? 'ar-win' : 'ar-lose'}">${r.win ? '🏆 +' + r.prize + ' 🪙' : '💀 −' + r.stake + ' 🪙'}</div></div>`; if (r.win) winFx(r.prize, r.prize >= 150); else R().hapN('error');
#|    };
#|    draw();
#|  };
#|
#|  // ───────────── РЕЙТИНГ ─────────────
#|  SCREENS.lb = async () => {
#|    const tabs = [['week', Lg('Тиждень', 'Неделя')], ['level', Lg('Рівень', 'Уровень')], ['best', Lg('Рекорд', 'Рекорд')], ['streak', Lg('Серія', 'Серия')], ['sellers', Lg('Продавці', 'Продавцы')]];
#|    const draw = async k => {
#|      const r = await R().api('/arc/lb?k=' + k); view(`${head('🏆 ' + Lg('Рейтинг', 'Рейтинг'))}<div class="ar-seg">${tabs.map(t => `<button data-ar="lb_k" data-k="${t[0]}" class="${t[0] === k ? 'on' : ''}">${t[1]}</button>`).join('')}</div>
#|        <div class="panel">${k === 'week' ? `<div class="ar-muted" style="margin-bottom:8px">${Lg('Топ-3 тижня отримують 🪙 та 🎟 щопонеділка', 'Топ-3 недели получают 🪙 и 🎟 каждый понедельник')}</div>` : ''}${(r.items || []).map((x, i) => `<div class="ar-lb"><span class="r">${['🥇', '🥈', '🥉'][i] || i + 1}</span><span class="ar-av ${x.eq.frame}" style="width:36px;height:36px;font-size:20px">${esc(x.eq.avatar)}</span><span class="ar-grow">${esc(x.n)}</span><b>${fmt(x.v)}</b></div>`).join('') || `<div class="ar-muted ar-center">${Lg('Поки порожньо', 'Пока пусто')}</div>`}</div>`);
#|    };
#|    H.lb_k = el => draw(el.dataset.k); draw('week');
#|  };
#|
#|  // ───────────── ПОДАРУНОК / СТАТИСТИКА ─────────────
#|  SCREENS.gift = () => {
#|    const c = A.ST().cfg; view(`${head('🎁 ' + Lg('Подарунок', 'Подарок'))}<div class="panel"><div class="ar-muted">${Lg(`Подаруй монети другу (комісія 10%, до ${c.gift_max} 🪙 на добу). Друг має хоч раз відкрити бота.`, `Подари монеты другу (комиссия 10%, до ${c.gift_max} 🪙 в сутки). Друг должен хоть раз открыть бота.`)}</div>
#|      <div class="ar-field" style="margin-top:10px"><label>${Lg('ID або @username', 'ID или @username')}</label><input class="input" id="gfTo" placeholder="@username"></div><div class="ar-field"><label>${Lg('Кількість 🪙', 'Количество 🪙')}</label><input class="input" id="gfAmt" type="number" inputmode="numeric" value="50"></div>
#|      <button class="btn btn-buy btn-block" data-ar="gf_go">🎁 ${Lg('Надіслати', 'Отправить')}</button></div>`);
#|    H.gf_go = async () => { const r = await post('gift', 'x', { to: $('#gfTo').value, amount: $('#gfAmt').value }); if (!r.ok) return fail(r); rain('🎁', 16); R().toast(Lg(`Надіслано: ${r.got} 🪙 → ${r.to}`, `Отправлено: ${r.got} 🪙 → ${r.to}`), 'success'); };
#|  };
#|  SCREENS.stats = async () => {
#|    const r = await R().api('/arc/state'); const s = r.stats; view(`${head('📊 ' + Lg('Статистика', 'Статистика'))}<div class="panel"><div class="ar-grid" style="margin:0">${[['🎮', s.games, Lg('ігор', 'игр')], ['🏅', s.wins, Lg('перемог', 'побед')], ['🪙', s.won, Lg('чисто виграно', 'чисто выиграно')], ['⭐', s.best, Lg('найкращий виграш', 'лучший выигрыш')], ['📅', s.week, Lg('за тиждень', 'за неделю')], ['☀️', s.today + '/' + r.cfg.cap, Lg('сьогодні / ліміт', 'сегодня / лимит')]].map(x => `<div class="ar-tile" style="min-height:80px"><b style="font-size:20px">${x[0]} ${fmt(x[1])}</b><small>${x[2]}</small></div>`).join('')}</div></div>`);
#|  };
#|})();
#|(() => {
#|  const A = window.__AR, { H, SCREENS, vpost, fail, view, esc, Lg, fmt, mny, ago, sleep, $, $$, rain, burst } = A;
#|  const R = () => A.R();
#|  const copy = async t => { try { await navigator.clipboard.writeText(t); R().toast(Lg('Скопійовано', 'Скопировано'), 'success'); } catch (e) { R().toast(t); } };
#|  const card4 = c => c.replace(/(\d{4})(?=\d)/g, '$1 ');
#|  const STAT = { new: ['⏳', 'warn'], checking: ['🔎', 'warn'], ok: ['✅', 'ok'], paid: ['✅', 'ok'], rejected: ['❌', 'bad'], pending: ['⏳', 'warn'], active: ['🟢', 'ok'], reserved: ['🔒', 'warn'], sold: ['✔', 'ok'], cancelled: ['✕', 'bad'],
#|    sent: ['📦', 'warn'], done: ['✅', 'ok'], dispute: ['⚠️', 'bad'], refunded: ['↩️', 'warn'], accepted: ['👍', 'warn'] };
#|  const stat = s => `<span class="ar-stat ${(STAT[s] || ['', ''])[1]}">${(STAT[s] || [''])[0]} ${esc(s)}</span>`;
#|  const KIND = { topup: ['➕', 'Поповнення', 'Пополнение'], withdraw: ['📤', 'Виведення', 'Вывод'], transfer_in: ['📥', 'Переказ отримано', 'Перевод получен'], transfer_out: ['📨', 'Переказ', 'Перевод'], order: ['🛍', 'Оплата замовлення', 'Оплата заказа'],
#|    market_buy: ['🏪', 'Покупка на маркеті', 'Покупка на маркете'], market_sell: ['💰', 'Продаж на маркеті', 'Продажа на маркете'], quick_sell: ['⚡', 'Швидкий викуп', 'Быстрый выкуп'], refund: ['↩️', 'Повернення', 'Возврат'], admin: ['🛠', 'Корекція', 'Коррекция'] };
#|
#|  // ───────────── ГАМАНЕЦЬ ─────────────
#|  window.__walletTab = async function () {
#|    view('<div class="ar-h"><h2>💳 RKIFY Pay</h2></div><div class="ar-stage pt-skel"><i></i><i></i><i></i></div>');
#|    const w = await A.refreshBal(); if (!w) { view(`<div class="empty"><span class="big">🔒</span>${esc(Lg('Гаманець недоступний', 'Кошелёк недоступен'))}</div>`); return; }
#|    const cur = w.cur, v = w.vip, nx = v.next ? Math.min(100, Math.round(w.lifetime / v.next * 100)) : 100;
#|    view(`<div class="ar-h"><h2>💳 RKIFY Pay</h2><span class="ar-stat ok">${v.icon} ${v.name}</span></div>
#|      <div class="ar-scene"><div class="ar-card3d ${w.frozen ? 'frozen' : ''}" id="card3d" data-ar="flipcard">
#|        <div class="ar-face ar-th-${w.theme}"><div class="ar-row"><b style="font-size:16px;letter-spacing:1px">RKIFY PAY</b><span class="ar-grow"></span><span>${v.icon}</span></div><div class="ar-chip"></div><div class="ar-num">${card4(w.card)}</div>
#|          <div class="ar-row"><div class="ar-grow"><div style="font-size:9px;opacity:.7">${Lg('ВЛАСНИК', 'ВЛАДЕЛЕЦ')}</div><b style="font-size:13px">${esc((w.name || 'PLAYER').toUpperCase().slice(0, 18))}</b></div><div><div style="font-size:9px;opacity:.7">VALID</div><b style="font-size:13px">${esc(w.exp)}</b></div></div></div>
#|        <div class="ar-face back ar-th-${w.theme}"><div class="ar-strip"></div><div style="font-size:12px;line-height:1.5">${Lg('Віртуальна картка діє <b>лише в цьому боті</b>: оплата замовлень, маркет, перекази між гравцями. Це не банківська картка.', 'Виртуальная карта действует <b>только в этом боте</b>: оплата заказов, маркет, переводы между игроками. Это не банковская карта.')}</div><div class="ar-row"><b>${w.frozen ? '❄️ ' + Lg('Заморожено', 'Заморожено') : '✅ ' + Lg('Активна', 'Активна')}</b></div></div></div></div>
#|      <div class="panel ar-center"><div class="ar-muted">${Lg('Баланс', 'Баланс')}</div><div class="ar-big" id="walBig">${fmt(w.balance)} ${esc(cur)}</div>${v.next ? `<div class="ar-bar" style="margin-top:8px"><i style="width:${nx}%"></i></div><div class="ar-muted">${Lg(`До ${v.next_name}: ${fmt(v.next - w.lifetime)} ${cur}`, `До ${v.next_name}: ${fmt(v.next - w.lifetime)} ${cur}`)}</div>` : ''}</div>
#|      <div class="ar-grid" style="grid-template-columns:repeat(4,1fr);gap:8px">${[['wl_top', '➕', Lg('Поповнити', 'Пополнить')], ['wl_tr', '📨', Lg('Переказ', 'Перевод')], ['wl_wd', '📤', Lg('Вивести', 'Вывести')], ['wl_frz', w.frozen ? '🔥' : '❄️', w.frozen ? Lg('Розморозити', 'Разморозить') : Lg('Заморозити', 'Заморозить')]].map((x, i) => `<button class="ar-tile" style="min-height:84px;padding:10px 4px;text-align:center;--i:${i}" data-ar="${x[0]}"><i style="font-size:26px;margin-bottom:2px">${x[1]}</i><small>${x[2]}</small></button>`).join('')}</div>
#|      <div class="ar-seg">${Object.entries(w.themes).map(([k, ok]) => `<button class="${w.theme === k ? 'on' : ''}" data-ar="wl_theme" data-k="${k}" ${ok ? '' : 'disabled style="opacity:.45"'}>${ok ? '' : '🔒 '}${k}</button>`).join('')}</div>
#|      ${w.orders.length ? `<div class="panel"><h3>🛍 ${Lg('Неоплачені замовлення', 'Неоплаченные заказы')}</h3>${w.orders.map(o => `<div class="ar-lb"><span class="ar-grow">#${o.id} · ${mny(o.total)}</span><button class="btn btn-sm" style="min-height:38px" data-ar="payorder" data-id="${o.id}">💳 ${Lg('Оплатити', 'Оплатить')}</button></div>`).join('')}</div>` : ''}
#|      ${(w.topups.length || w.wds.length) ? `<div class="panel"><h3>${Lg('Заявки', 'Заявки')}</h3>${w.topups.slice(0, 4).map(t => `<div class="ar-lb"><span class="ar-grow">➕ ${mny(t.amount)} <span class="ar-muted">${esc(t.method)}</span></span>${stat(t.status)}${t.status === 'new' ? `<button class="btn btn-sm" style="min-height:34px" data-ar="tp_paid" data-id="${t.id}">${Lg('Я оплатив', 'Я оплатил')}</button>` : ''}</div>`).join('')}${w.wds.slice(0, 3).map(t => `<div class="ar-lb"><span class="ar-grow">📤 ${mny(t.amount)}</span>${stat(t.status)}</div>`).join('')}</div>` : ''}
#|      <div class="panel"><h3>${Lg('Історія', 'История')}</h3>${w.hist.map(h => { const k = KIND[h.kind] || ['•', h.kind, h.kind]; return `<div class="ar-lb"><span>${k[0]}</span><span class="ar-grow">${Lg(k[1], k[2])}<div class="ar-muted">${esc(h.note || h.ref || '')} · ${ago(h.ts)}</div></span><b class="${h.amount > 0 ? 'ar-good' : 'ar-bad'}">${h.amount > 0 ? '+' : ''}${fmt(h.amount)}</b></div>`; }).join('') || `<div class="ar-muted ar-center">${Lg('Операцій ще немає', 'Операций ещё нет')}</div>`}</div>`);
#|  };
#|  H.flipcard = () => { $('#card3d').classList.toggle('flip'); R().hap('light'); };
#|  H.wl_theme = async el => { const r = await vpost('theme', { theme: el.dataset.k }); if (!r.ok) return fail(r); window.__walletTab(); };
#|  H.wl_frz = async () => { await vpost('freeze', { on: !A.W().frozen }); R().hap('medium'); window.__walletTab(); };
#|  H.payorder = async el => {
#|    const r = await vpost('payorder', { id: +el.dataset.id }); if (!r.ok) { fail(r); if (r.error === 'no_funds') H.wl_top(); return; }
#|    R().hapN('success'); rain('✅', 14); R().toast(Lg('Замовлення оплачено з балансу!', 'Заказ оплачен с баланса!'), 'success'); A.refreshBal(); if (R().S.tab === 'profile') R().renderProfile(); else window.__walletTab();
#|  };
#|  H.wl_top = () => {
#|    const c = A.W().cfg, ms = A.W().methods; if (!ms.length) return R().toast(Lg('Способи оплати не налаштовані', 'Способы оплаты не настроены'), 'warn');
#|    R().openSheet(`<h2>➕ ${Lg('Поповнення', 'Пополнение')}</h2><div class="ar-field"><label>${Lg('Сума', 'Сумма')} (${c.topup_min}–${c.topup_max})</label><input class="input" id="tpAmt" type="number" inputmode="decimal" value="100"></div>
#|      <div class="ar-seg">${[50, 100, 200, 500, 1000].map(v => `<button data-ar="tp_q" data-v="${v}">${v}</button>`).join('')}</div><div class="ar-field"><label>${Lg('Спосіб оплати', 'Способ оплаты')}</label><select class="select" id="tpM">${ms.map(m => `<option value="${m.id}">${esc(m.title)}</option>`).join('')}</select></div>
#|      <button class="btn btn-buy btn-block" data-ar="tp_go">${Lg('Створити заявку', 'Создать заявку')}</button>`);
#|  };
#|  H.tp_q = el => { $('#tpAmt').value = el.dataset.v; };
#|  H.tp_go = async () => {
#|    const r = await vpost('topup', { amount: $('#tpAmt').value, method_id: +$('#tpM').value }); if (!r.ok) return fail(r); const t = r.topup;
#|    R().openSheet(`<h2>💳 ${Lg('Реквізити', 'Реквизиты')}</h2><div class="panel"><div class="ar-muted">${Lg('Переведи рівно', 'Переведи ровно')}</div><div class="ar-big" style="font-size:30px">${mny(t.amount)}</div><div class="ar-muted">${esc(t.method)}</div>
#|      <div style="margin:10px 0;padding:12px;border-radius:14px;background:var(--glass-3);word-break:break-all;font-weight:800;white-space:pre-wrap">${esc(t.details)}</div>${t.note ? `<div class="ar-muted">${esc(t.note)}</div>` : ''}
#|      <button class="btn btn-ghost btn-block" style="margin-top:10px" data-ar="copy" data-t="${esc(t.details)}">📋 ${Lg('Скопіювати', 'Скопировать')}</button></div>
#|      <div class="ar-muted" style="margin-bottom:10px">${Lg('Після оплати натисни «Я оплатив» і надішли фото чека боту — гроші будуть зараховані після перевірки.', 'После оплаты нажми «Я оплатил» и отправь фото чека боту — деньги будут зачислены после проверки.')}</div>
#|      <button class="btn btn-buy btn-block" data-ar="tp_paid" data-id="${t.id}">✅ ${Lg('Я оплатив', 'Я оплатил')}</button>`);
#|  };
#|  H.copy = el => copy(el.dataset.t);
#|  H.tp_paid = async el => { const r = await vpost('topup_paid', { id: +el.dataset.id }); if (!r.ok) return fail(r); R().closeSheet(); R().toast(Lg('Надішли фото чека в чат з ботом 📸', 'Отправь фото чека в чат с ботом 📸'), 'success'); R().hapN('success'); setTimeout(() => window.__walletTab(), 400); };
#|  H.wl_tr = () => R().openSheet(`<h2>📨 ${Lg('Переказ гравцю', 'Перевод игроку')}</h2><div class="ar-field"><label>${Lg('Номер картки отримувача', 'Номер карты получателя')}</label><input class="input" id="trC" inputmode="numeric" placeholder="7777 0000 0000 0000"></div>
#|    <div class="ar-field"><label>${Lg('Сума', 'Сумма')} (${A.W().cfg.tr_min}–${A.W().cfg.tr_max})</label><input class="input" id="trA" type="number" inputmode="decimal"></div><div class="ar-field"><label>${Lg('Коментар', 'Комментарий')}</label><input class="input" id="trN" maxlength="60"></div>
#|    <button class="btn btn-buy btn-block" data-ar="tr_go">${Lg('Надіслати', 'Отправить')}</button>`);
#|  H.tr_go = async () => { const r = await vpost('transfer', { card: $('#trC').value, amount: $('#trA').value, note: $('#trN').value }); if (!r.ok) return fail(r); R().closeSheet(); R().hapN('success'); rain('💸', 14); window.__walletTab(); };
#|  H.wl_wd = () => R().openSheet(`<h2>📤 ${Lg('Виведення коштів', 'Вывод средств')}</h2><div class="ar-muted">${Lg(`Мінімум ${A.W().cfg.wd_min}, комісія ${A.W().cfg.wd_fee}%. Адмін виплатить вручну.`, `Минимум ${A.W().cfg.wd_min}, комиссия ${A.W().cfg.wd_fee}%. Админ выплатит вручную.`)}</div>
#|    <div class="ar-field"><label>${Lg('Сума', 'Сумма')}</label><input class="input" id="wdA" type="number" inputmode="decimal"></div><div class="ar-field"><label>${Lg('Реквізити (картка / IBAN / гаманець)', 'Реквизиты (карта / IBAN / кошелёк)')}</label><textarea class="textarea" id="wdD" style="min-height:70px"></textarea></div>
#|    <button class="btn btn-buy btn-block" data-ar="wd_go">${Lg('Запросити', 'Запросить')}</button>`);
#|  H.wd_go = async () => { const r = await vpost('wd', { amount: $('#wdA').value, details: $('#wdD').value }); if (!r.ok) return fail(r); R().closeSheet(); R().toast(Lg('Заявку надіслано адміну', 'Заявка отправлена админу'), 'success'); window.__walletTab(); };
#|
#|  // ───────────── МАРКЕТПЛЕЙС ─────────────
#|  const MK = { sub: 'browse', game: '', q: '', sort: 'new', photo: '' };
#|  window.__marketTab = async function () {
#|    const tabs = [['browse', '🏪', Lg('Каталог', 'Каталог')], ['sell', '➕', Lg('Продати', 'Продать')], ['quick', '⚡', Lg('Викуп', 'Выкуп')], ['mine', '📋', Lg('Мої угоди', 'Мои сделки')]];
#|    const w = A.W() || await A.refreshBal(); const on = w && w.cfg.mk_on === '1';
#|    view(`<div class="ar-h"><h2>🏪 ${Lg('Маркет', 'Маркет')}</h2><button class="chip" data-go="wallet">💳 ${w ? fmt(w.balance) : ''}</button></div><div class="ar-seg">${tabs.map(t => `<button data-ar="mk_sub" data-k="${t[0]}" class="${MK.sub === t[0] ? 'on' : ''}">${t[1]} ${t[2]}</button>`).join('')}</div><div id="mkBody"><div class="ar-stage pt-skel"><i></i><i></i><i></i></div></div>`);
#|    if (!on && MK.sub !== 'quick') { $('#mkBody').innerHTML = `<div class="empty"><span class="big">🔒</span>${esc(Lg('Маркет вимкнено', 'Маркет выключен'))}</div>`; return; }
#|    ({ browse: mkBrowse, sell: mkSell, quick: mkQuick, mine: mkMine }[MK.sub])();
#|  };
#|  H.mk_sub = el => { MK.sub = el.dataset.k; window.__marketTab(); };
#|
#|  async function mkBrowse() {
#|    const r = await R().api(`/market/list?game=${MK.game}&q=${encodeURIComponent(MK.q)}&sort=${MK.sort}`); if (!$('#mkBody')) return;
#|    $('#mkBody').innerHTML = `<div class="ar-row" style="margin-bottom:8px"><input class="input ar-grow" id="mkQ" placeholder="🔎 ${Lg('Пошук', 'Поиск')}" value="${esc(MK.q)}"><select class="select" id="mkS" style="width:auto">${[['new', Lg('Нові', 'Новые')], ['cheap', Lg('Дешеві', 'Дешёвые')], ['exp', Lg('Дорогі', 'Дорогие')], ['hot', 'Hot']].map(o => `<option value="${o[0]}" ${MK.sort === o[0] ? 'selected' : ''}>${o[1]}</option>`).join('')}</select></div>
#|      <div class="ar-seg">${[['', Lg('Усі', 'Все')], ['adopt', '🐾 Adopt Me'], ['mm2', '🔪 MM2']].map(g => `<button data-ar="mk_g" data-v="${g[0]}" class="${MK.game === g[0] ? 'on' : ''}">${g[1]}</button>`).join('')}</div>
#|      <div class="ar-items">${r.items.map((it, i) => `<button class="ar-item" style="--i:${i}" data-ar="mk_open" data-id="${it.id}"><div class="ph">${it.photo ? `<img src="${esc(it.photo)}" loading="lazy" alt="">` : (it.game === 'mm2' ? '🔪' : '🐾')}</div><div class="bd"><b>${esc(it.name)}</b><span class="ar-price">${mny(it.price)}</span><div class="ar-muted">${esc(it.seller)} · ✔${it.sdeals}${it.mine ? ' · ' + Lg('твій', 'твой') : ''}</div></div></button>`).join('') || `<div class="ar-muted ar-center" style="grid-column:1/-1">${Lg('Лотів поки немає — стань першим продавцем!', 'Лотов пока нет — стань первым продавцом!')}</div>`}</div>`;
#|    $('#mkQ').addEventListener('change', e => { MK.q = e.target.value.trim(); mkBrowse(); }); $('#mkS').addEventListener('change', e => { MK.sort = e.target.value; mkBrowse(); });
#|  }
#|  H.mk_g = el => { MK.game = el.dataset.v; window.__marketTab(); };
#|  H.mk_open = async el => {
#|    const r = await R().api('/market/item?id=' + el.dataset.id); if (!r.ok) return R().toast(Lg('Лот недоступний', 'Лот недоступен'), 'warn'); const it = r.item;
#|    R().openSheet(`<div class="ar-item" style="animation:none"><div class="ph" style="aspect-ratio:1.6">${it.photo ? `<img src="${esc(it.photo)}" alt="">` : (it.game === 'mm2' ? '🔪' : '🐾')}</div></div><h2 style="margin-top:10px">${esc(it.name)}</h2>
#|      <div class="ar-row" style="margin:6px 0">${stat(it.status)}<span class="ar-stat">${it.game.toUpperCase()}</span>${it.fly ? '<span class="ar-stat">F</span>' : ''}${it.ride ? '<span class="ar-stat">R</span>' : ''}${it.variant ? `<span class="ar-stat">${esc(it.variant)}</span>` : ''}</div>
#|      <div class="ar-muted">${esc(it.descr || '')}</div><div class="ar-muted" style="margin:6px 0">${Lg('Продавець', 'Продавец')}: ${esc(it.seller)} · ✔ ${it.sdeals} ${Lg('угод', 'сделок')}</div><div class="ar-big" style="font-size:30px;color:var(--accent)">${mny(it.price)}</div>
#|      ${it.mine ? `<button class="btn btn-ghost btn-block" data-ar="mk_cancel" data-id="${it.id}">✕ ${Lg('Зняти з продажу', 'Снять с продажи')}</button>` : it.status === 'active' ? `<div class="ar-field" style="margin-top:10px"><label>${Lg('Твій нік у Roblox (куди передати)', 'Твой ник в Roblox (куда передать)')}</label><input class="input" id="mkNick" maxlength="40" value="${esc(R().S.me.roblox_nick || '')}"></div>
#|      <button class="btn btn-buy btn-block" data-ar="mk_buy" data-id="${it.id}">🛒 ${Lg('Купити з балансу', 'Купить с баланса')}</button><div class="ar-muted ar-center" style="margin-top:6px">🛡 ${Lg('Гроші в ескроу, поки ти не отримаєш предмет', 'Деньги в эскроу, пока ты не получишь предмет')}</div>` : ''}`);
#|  };
#|  H.mk_buy = async el => {
#|    const r = await vpost('mk_buy', { id: +el.dataset.id, nick: $('#mkNick').value }); if (!r.ok) { fail(r); if (r.error === 'no_funds') { R().closeSheet(); H.wl_top(); } return; }
#|    R().closeSheet(); R().hapN('success'); rain('🛍', 18); burst(40); R().toast(Lg('Куплено! Продавця сповіщено — чекай на предмет в Roblox', 'Куплено! Продавец уведомлён — жди предмет в Roblox'), 'success'); MK.sub = 'mine'; A.refreshBal(); window.__marketTab();
#|  };
#|  H.mk_cancel = async el => { const r = await vpost('mk_cancel', { id: +el.dataset.id }); R().closeSheet(); R().toast(r.ok ? '✓' : Lg('Не вдалося', 'Не удалось')); window.__marketTab(); };
#|
#|  function mkSell() {
#|    const c = A.W().cfg; MK.photo = '';
#|    $('#mkBody').innerHTML = `<div class="panel"><h3>➕ ${Lg('Нове оголошення', 'Новое объявление')}</h3><div class="ar-muted" style="margin-bottom:10px">${Lg(`Комісія ${c.mk_fee}% лише з успішного продажу. Ціна ${c.mk_min_price}–${c.mk_max_price} ${A.R().S.settings.currency || '₴'}. Оголошення перевіряє модератор.`, `Комиссия ${c.mk_fee}% только с успешной продажи. Цена ${c.mk_min_price}–${c.mk_max_price} ${A.R().S.settings.currency || '₴'}. Объявление проверяет модератор.`)}</div>
#|      <div class="ar-seg"><button data-ar="sl_g" data-v="adopt" class="on">🐾 Adopt Me</button><button data-ar="sl_g" data-v="mm2">🔪 MM2</button></div>
#|      <div class="ar-field"><label>${Lg('Назва предмета', 'Название предмета')}</label><input class="input" id="sName" maxlength="60" placeholder="Neon Shadow Dragon"></div>
#|      <div class="ar-row"><div class="ar-field ar-grow"><label>${Lg('Ціна', 'Цена')}</label><input class="input" id="sPrice" type="number" inputmode="decimal"></div><div class="ar-field ar-grow"><label>${Lg('Рідкість', 'Редкость')}</label><select class="select" id="sRar"><option value="">—</option>${['common', 'uncommon', 'rare', 'ultra_rare', 'legendary', 'godly', 'ancient', 'vintage', 'chroma', 'unique'].map(x => `<option>${x}</option>`).join('')}</select></div></div>
#|      <div class="ar-row" style="margin-bottom:10px"><label class="ar-stat"><input type="checkbox" id="sFly"> Fly</label><label class="ar-stat"><input type="checkbox" id="sRide"> Ride</label><select class="select ar-grow" id="sVar"><option value="">${Lg('Звичайний', 'Обычный')}</option><option>neon</option><option>mega</option></select></div>
#|      <div class="ar-field"><label>${Lg('Твій нік у Roblox', 'Твой ник в Roblox')}</label><input class="input" id="sNick" maxlength="40" value="${esc(R().S.me.roblox_nick || '')}"></div><div class="ar-field"><label>${Lg('Опис', 'Описание')}</label><textarea class="textarea" id="sDesc" maxlength="300" style="min-height:64px"></textarea></div>
#|      <div class="ar-row" style="margin-bottom:10px"><label class="btn btn-ghost btn-sm">📷 ${Lg('Фото', 'Фото')}<input type="file" accept="image/*" id="sFile" hidden></label><span class="ar-muted" id="sPh"></span></div><button class="btn btn-buy btn-block" data-ar="sl_go">${Lg('Надіслати на модерацію', 'Отправить на модерацию')}</button></div>`;
#|    $('#sFile').onchange = async e => {
#|      const f = e.target.files[0]; if (!f) return; const fd = new FormData(); fd.append('file', f); $('#sPh').textContent = '⏳';
#|      const rs = await fetch('/api/upload', { method: 'POST', headers: { 'X-Init-Data': R().tg ? R().tg.initData : '' }, body: fd }).then(x => x.json()).catch(() => ({}));
#|      if (rs.ok) { MK.photo = rs.url; $('#sPh').textContent = '✅'; } else { $('#sPh').textContent = '❌'; R().toast(Lg('Не вдалося завантажити', 'Не удалось загрузить'), 'error'); }
#|    };
#|  }
#|  let SG = 'adopt'; H.sl_g = el => { SG = el.dataset.v; $$('[data-ar=sl_g]').forEach(b => b.classList.toggle('on', b === el)); };
#|  H.sl_go = async () => {
#|    const r = await vpost('mk_create', { game: SG, name: $('#sName').value, price: $('#sPrice').value, rarity: $('#sRar').value, fly: $('#sFly').checked, ride: $('#sRide').checked, variant: $('#sVar').value, nick: $('#sNick').value, descr: $('#sDesc').value, photo: MK.photo });
#|    if (!r.ok) return fail(r); R().hapN('success'); burst(30); R().toast(r.item.status === 'pending' ? Lg('Надіслано на модерацію ✅', 'Отправлено на модерацию ✅') : Lg('Опубліковано! 🎉', 'Опубликовано! 🎉'), 'success'); MK.sub = 'mine'; window.__marketTab();
#|  };
#|
#|  // ───────────── ШВИДКИЙ ВИКУП ─────────────
#|  let QS = { pid: 0, q: null, payout: 'coins' };
#|  function mkQuick() {
#|    const c = A.W().cfg; QS = { pid: 0, q: null, payout: 'coins' };
#|    $('#mkBody').innerHTML = c.qs_on !== '1' ? `<div class="empty"><span class="big">🔒</span>${esc(Lg('Викуп вимкнено', 'Выкуп выключен'))}</div>` : `<div class="panel"><h3>⚡ ${Lg('Швидкий викуп', 'Быстрый выкуп')}</h3><div class="ar-muted">${Lg(`Продай предмет магазину одразу: монетами 🪙 (${c.qs_rate_coins}% від ціни) або на баланс ₴ (${c.qs_rate_wallet}%). Без очікування покупця.`, `Продай предмет магазину сразу: монетами 🪙 (${c.qs_rate_coins}% от цены) или на баланс ₴ (${c.qs_rate_wallet}%). Без ожидания покупателя.`)}</div>
#|      <div class="ar-field" style="margin-top:10px"><label>${Lg('Знайди предмет у каталозі', 'Найди предмет в каталоге')}</label><input class="input" id="qsQ" placeholder="🔎 Shadow Dragon"></div><div id="qsList"></div><div id="qsForm"></div></div>`;
#|    const q = $('#qsQ'); if (q) q.addEventListener('input', () => { clearTimeout(mkQuick.t); mkQuick.t = setTimeout(async () => { const r = await R().api(`/products?q=${encodeURIComponent(q.value)}&limit=6`); const l = $('#qsList'); if (!l) return; l.innerHTML = (r.items || []).map(p => `<button class="btn btn-ghost btn-block" style="justify-content:space-between;margin-bottom:6px" data-ar="qs_pick" data-id="${p.id}"><span>${esc(p.name)}</span><b>${mny(p.price)}</b></button>`).join('') || `<button class="btn btn-ghost btn-block" data-ar="qs_custom">✍️ ${Lg('Немає в каталозі — вказати вручну', 'Нет в каталоге — указать вручную')}</button>`; }, 300); });
#|  }
#|  H.qs_pick = async el => {
#|    QS.pid = +el.dataset.id; const r = await vpost('qs_quote', { product_id: QS.pid }); if (!r.ok) return fail(r); QS.q = r.q; $('#qsList').innerHTML = '';
#|    const o = r.q, nm = (o.coins || o.wallet).name;
#|    $('#qsForm').innerHTML = `<div class="panel" style="margin:8px 0"><b>${esc(nm)}</b><div class="ar-seg" style="margin-top:8px"><button data-ar="qs_pay" data-v="coins" class="on">🪙 ${o.coins.offer}</button><button data-ar="qs_pay" data-v="wallet">💳 ${mny(o.wallet.offer)}</button></div>
#|      <div class="ar-field"><label>${Lg('Твій нік у Roblox', 'Твой ник в Roblox')}</label><input class="input" id="qsNick" value="${esc(R().S.me.roblox_nick || '')}" maxlength="40"></div><button class="btn btn-buy btn-block" data-ar="qs_go">⚡ ${Lg('Продати магазину', 'Продать магазину')}</button></div>`;
#|  };
#|  H.qs_pay = el => { QS.payout = el.dataset.v; $$('[data-ar=qs_pay]').forEach(b => b.classList.toggle('on', b === el)); };
#|  H.qs_custom = () => { QS.pid = 0; $('#qsList').innerHTML = ''; $('#qsForm').innerHTML = `<div class="panel" style="margin:8px 0"><div class="ar-seg"><button data-ar="sl_g" data-v="adopt" class="on">🐾 Adopt</button><button data-ar="sl_g" data-v="mm2">🔪 MM2</button></div><div class="ar-field"><label>${Lg('Назва', 'Название')}</label><input class="input" id="qsName" maxlength="60"></div>
#|    <div class="ar-seg"><button data-ar="qs_pay" data-v="coins" class="on">🪙 ${Lg('монети', 'монеты')}</button><button data-ar="qs_pay" data-v="wallet">💳 ₴</button></div><div class="ar-field"><label>${Lg('Бажана ціна (адмін може відхилити)', 'Желаемая цена (админ может отклонить)')}</label><input class="input" id="qsAsk" type="number"></div>
#|    <div class="ar-field"><label>Roblox</label><input class="input" id="qsNick" value="${esc(R().S.me.roblox_nick || '')}" maxlength="40"></div><button class="btn btn-buy btn-block" data-ar="qs_go">⚡ ${Lg('Надіслати', 'Отправить')}</button></div>`; };
#|  H.qs_go = async () => {
#|    const b = { product_id: QS.pid, payout: QS.payout, nick: $('#qsNick').value }; if (!QS.pid) { b.name = $('#qsName').value; b.ask = $('#qsAsk').value; b.game = SG; }
#|    const r = await vpost('qs_create', b); if (!r.ok) return fail(r); R().hapN('success'); R().toast(Lg('Заявку надіслано адміну ⚡', 'Заявка отправлена админу ⚡'), 'success'); MK.sub = 'mine'; window.__marketTab();
#|  };
#|
#|  // ───────────── МОЇ УГОДИ ─────────────
#|  async function mkMine() {
#|    const r = await R().api('/market/mine'); if (!$('#mkBody')) return;
#|    const act = d => d.status === 'paid' && d.role === 'seller' ? `<button class="btn btn-sm" style="min-height:36px" data-ar="dl_sent" data-id="${d.id}">📦 ${Lg('Передав', 'Передал')}</button>`
#|      : d.status === 'sent' && d.role === 'buyer' ? `<button class="btn btn-sm" style="min-height:36px" data-ar="dl_ok" data-id="${d.id}">✅ ${Lg('Отримав', 'Получил')}</button>` : '';
#|    const dis = d => ['paid', 'sent'].includes(d.status) ? `<button class="btn btn-sm btn-ghost" style="min-height:36px" data-ar="dl_bad" data-id="${d.id}">⚠️</button>` : '';
#|    $('#mkBody').innerHTML = `<div class="panel"><h3>🤝 ${Lg('Угоди', 'Сделки')}</h3>${r.deals.map(d => `<div class="ar-lb"><span class="ar-grow"><b>${esc(d.name)}</b><div class="ar-muted">${d.role === 'seller' ? Lg('Ти продаєш → ', 'Ты продаёшь → ') + esc(d.buyer_nick) + ' · ' + Lg('отримаєш', 'получишь') + ' ' + mny(d.get) : Lg('Ти купуєш', 'Ты покупаешь') + ' · ' + mny(d.price)} · ${ago(d.created)}</div></span>${stat(d.status)}${act(d)}${dis(d)}</div>`).join('') || `<div class="ar-muted ar-center">${Lg('Угод ще немає', 'Сделок ещё нет')}</div>`}</div>
#|      <div class="panel"><h3>📋 ${Lg('Мої оголошення', 'Мои объявления')}</h3>${r.listings.map(l => `<div class="ar-lb"><span class="ar-grow"><b>${esc(l.name)}</b><div class="ar-muted">${mny(l.price)} · 👁 ${l.views}</div></span>${stat(l.status)}${['pending', 'active'].includes(l.status) ? `<button class="btn btn-sm btn-ghost" style="min-height:36px" data-ar="mk_cancel" data-id="${l.id}">✕</button>` : ''}</div>`).join('') || `<div class="ar-muted ar-center">—</div>`}</div>
#|      <div class="panel"><h3>⚡ ${Lg('Викуп', 'Выкуп')}</h3>${r.quick.map(q => `<div class="ar-lb"><span class="ar-grow"><b>${esc(q.name)}</b><div class="ar-muted">${q.payout === 'coins' ? q.offer + ' 🪙' : mny(q.offer)} · ${ago(q.created)}</div></span>${stat(q.status)}</div>`).join('') || `<div class="ar-muted ar-center">—</div>`}</div>`;
#|  }
#|  const dealDo = (a, ok) => async el => { const r = await vpost(a, { id: +el.dataset.id }); R().toast(r.ok ? ok : Lg('Не вдалося', 'Не удалось'), r.ok ? 'success' : 'error'); A.refreshBal(); window.__marketTab(); };
#|  H.dl_sent = dealDo('deal_sent', Lg('Покупця сповіщено', 'Покупатель уведомлён')); H.dl_ok = dealDo('deal_confirm', Lg('Угоду завершено 🎉', 'Сделка завершена 🎉')); H.dl_bad = dealDo('deal_dispute', Lg('Спір відкрито, адмін розбереться', 'Спор открыт, админ разберётся'));
#|
#|  // ───────────── старт ─────────────
#|  window.__arBoot = () => { A.refreshBal(); const l = $('#t_arena'), m = $('#t_market'); if (l) l.textContent = Lg('Арена', 'Арена'); if (m) m.textContent = Lg('Маркет', 'Маркет'); };
#|})();
#|@@END
#|@@FILE shopbot/webapp/arcade.css
#|/* Арена, гаманець, маркет — стилі розширення (префікс ar-) */
#|.tma .chip-wal { gap: 4px; display: inline-flex; align-items: center; } .tma .chip-wal b { font-variant-numeric: tabular-nums; }
#|.tma #cartTop { position: relative; } .tma #cartTop b { position: absolute; top: -4px; right: -2px; min-width: 18px; height: 18px; padding: 0 4px; border-radius: 9px; background: var(--bad); color: #fff; font-size: 11px; display: grid; place-items: center; }
#|.ar-h { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 4px 0 10px; } .ar-h h2 { font-size: 18px; }
#|.ar-chips { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; } .ar-chips span { padding: 7px 12px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; font-variant-numeric: tabular-nums; }
#|.ar-row { display: flex; gap: 8px; align-items: center; } .ar-row > * { min-width: 0; } .ar-grow { flex: 1; }
#|.ar-seg { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; margin-bottom: 10px; scrollbar-width: none; } .ar-seg::-webkit-scrollbar { display: none; }
#|.ar-seg button { flex: none; padding: 9px 14px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; color: var(--text); transition: transform .2s var(--spring), background .2s; }
#|.ar-seg button.on { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); border-color: transparent; transform: translateY(-1px); }
#|.ar-muted { color: var(--text-2); font-size: 12.5px; } .ar-good { color: var(--good); } .ar-bad { color: var(--bad); } .ar-center { text-align: center; }
#|.ar-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 14px; }
#|.ar-tile { position: relative; overflow: hidden; text-align: left; padding: 14px 12px; border-radius: 22px; min-height: 104px; color: var(--text); border: 1px solid var(--stroke); background: linear-gradient(160deg, color-mix(in srgb, var(--c, var(--accent)) 34%, transparent), var(--glass));
#|  transition: transform .25s var(--spring); animation: arIn .5s var(--spring) both; animation-delay: calc(var(--i, 0) * 45ms); }
#|.ar-tile:active { transform: scale(.95); } .ar-tile i { font-style: normal; display: block; font-size: 34px; margin-bottom: 6px; animation: arFloat 3.2s ease-in-out infinite; animation-delay: calc(var(--i, 0) * -300ms); }
#|.ar-tile b { display: block; font-size: 14px; } .ar-tile small { color: var(--text-2); font-size: 11.5px; } .ar-tile em { position: absolute; top: 8px; right: 8px; font-style: normal; font-size: 10px; font-weight: 800; padding: 3px 8px; border-radius: 999px; background: var(--bad); color: #fff; }
#|.ar-tile::after { content: ""; position: absolute; inset: 0; background: linear-gradient(115deg, transparent 40%, rgba(255,255,255,.16) 50%, transparent 60%); transform: translateX(-120%); animation: arShine 5s ease-in-out infinite; animation-delay: calc(var(--i, 0) * 400ms); }
#|@keyframes arIn { from { opacity: 0; transform: translateY(14px) scale(.94); } to { opacity: 1; transform: none; } }
#|@keyframes arFloat { 0%, 100% { transform: translateY(0) rotate(-4deg); } 50% { transform: translateY(-5px) rotate(4deg); } }
#|@keyframes arShine { 0%, 60% { transform: translateX(-120%); } 100% { transform: translateX(120%); } }
#|@keyframes arPop { 0% { transform: scale(.4); opacity: 0; } 70% { transform: scale(1.15); } 100% { transform: scale(1); opacity: 1; } }
#|@keyframes arShake { 0%, 100% { transform: none; } 20% { transform: translateX(-7px) rotate(-3deg); } 40% { transform: translateX(7px) rotate(3deg); } 60% { transform: translateX(-5px); } 80% { transform: translateX(5px); } }
#|@keyframes arPulse { 0%, 100% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--accent) 50%, transparent); } 50% { box-shadow: 0 0 0 10px transparent; } }
#|@keyframes arSpin { to { transform: rotate(360deg); } } @keyframes arGlow { 0%, 100% { filter: brightness(1); } 50% { filter: brightness(1.35); } }
#|.ar-pop { animation: arPop .5s var(--spring) both; } .ar-shake { animation: arShake .5s both; }
#|.ar-bar { height: 9px; border-radius: 6px; background: var(--glass-3); overflow: hidden; } .ar-bar i { display: block; height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent2)); border-radius: 6px; transition: width .6s var(--ease); }
#|.ar-bets { display: flex; gap: 6px; margin: 10px 0; } .ar-bets button { flex: 1; min-height: 42px; border-radius: 13px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; color: var(--text); } .ar-bets button.on { background: var(--accent); color: var(--ink); }
#|.ar-stage { min-height: 120px; display: grid; place-items: center; text-align: center; padding: 10px 0; }
#|.ar-big { font-family: var(--display); font-size: 40px; font-weight: 800; font-variant-numeric: tabular-nums; }
#|.ar-win { animation: arPop .5s var(--spring) both; color: var(--good); } .ar-lose { color: var(--bad); animation: arShake .5s both; }
#|/* міни */
#|.ar-mines { display: grid; grid-template-columns: repeat(5, 1fr); gap: 7px; max-width: 340px; margin: 0 auto 10px; }
#|.ar-mines button { aspect-ratio: 1; border-radius: 14px; font-size: 24px; background: linear-gradient(160deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke); color: var(--text); transition: transform .25s var(--spring), background .25s; }
#|.ar-mines button:active { transform: scale(.88); } .ar-mines button.gem { background: color-mix(in srgb, var(--good) 28%, transparent); animation: arPop .4s var(--spring); } .ar-mines button.bomb { background: color-mix(in srgb, var(--bad) 35%, transparent); animation: arShake .5s; } .ar-mines button.ghost { opacity: .45; }
#|/* краш / плінко */
#|.ar-canvas { width: 100%; border-radius: 20px; background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 8%, #0a0714), #0a0714); border: 1px solid var(--stroke); display: block; }
#|.ar-mult { font-family: var(--display); font-size: 44px; font-weight: 800; text-align: center; margin: 6px 0; font-variant-numeric: tabular-nums; } .ar-mult.crashed { color: var(--bad); animation: arShake .5s; }
#|.ar-slots { display: flex; gap: 8px; justify-content: center; margin: 8px 0; } .ar-reel { width: 84px; height: 96px; border-radius: 18px; display: grid; place-items: center; font-size: 46px; background: linear-gradient(180deg, #1a1230, #0d0a1c); border: 2px solid var(--stroke-hi); overflow: hidden; }
#|.ar-reel.spin { animation: arGlow .25s linear infinite; filter: blur(1.5px); } .ar-reel.hit { border-color: var(--accent); box-shadow: 0 0 22px color-mix(in srgb, var(--accent) 60%, transparent); }
#|.ar-coin { width: 120px; height: 120px; margin: 6px auto; border-radius: 50%; display: grid; place-items: center; font-size: 56px; background: radial-gradient(circle at 30% 30%, #fff3a0, var(--accent) 45%, var(--accent2)); box-shadow: 0 8px 30px color-mix(in srgb, var(--accent) 50%, transparent); transform-style: preserve-3d; }
#|.ar-coin.flip { animation: arCoin 1s var(--ease); } @keyframes arCoin { from { transform: rotateY(0) translateY(0); } 50% { transform: rotateY(900deg) translateY(-40px); } to { transform: rotateY(1800deg) translateY(0); } }
#|.ar-chest { font-size: 56px; background: none; border: 0; transition: transform .3s var(--spring); } .ar-chest:active { transform: scale(.85); } .ar-chest.open { animation: arPop .5s var(--spring); } .ar-chest.trap { animation: arShake .5s; }
#|.ar-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; max-width: 340px; margin: 8px auto; } .ar-card { aspect-ratio: 3/4; perspective: 600px; } .ar-card > div { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; transition: transform .45s var(--ease); }
#|.ar-card.up > div { transform: rotateY(180deg); } .ar-card .f, .ar-card .b { position: absolute; inset: 0; border-radius: 14px; display: grid; place-items: center; backface-visibility: hidden; font-size: 30px; border: 1px solid var(--stroke-hi); }
#|.ar-card .f { background: linear-gradient(145deg, var(--accent), var(--accent2)); color: var(--ink); } .ar-card .b { transform: rotateY(180deg); background: var(--glass-3); } .ar-card.ok .b { background: color-mix(in srgb, var(--good) 30%, transparent); }
#|.ar-tap { width: 170px; height: 170px; border-radius: 50%; margin: 10px auto; display: grid; place-items: center; font-size: 62px; background: radial-gradient(circle at 30% 30%, #fff, var(--accent) 40%, var(--accent2)); color: var(--ink); box-shadow: 0 10px 40px color-mix(in srgb, var(--accent) 55%, transparent); touch-action: manipulation; user-select: none; animation: arPulse 1.2s infinite; } .ar-tap:active { transform: scale(.9); }
#|/* зоопарк, пас, косметика */
#|.ar-pets { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; } .ar-pet { padding: 10px 6px; border-radius: 18px; text-align: center; border: 1px solid var(--stroke); background: linear-gradient(160deg, color-mix(in srgb, var(--rc, #A7B0C0) 24%, transparent), var(--glass)); }
#|.ar-pet i { font-style: normal; display: block; font-size: 34px; animation: arFloat 3s ease-in-out infinite; } .ar-pet b { font-size: 12px; display: block; } .ar-pet small { font-size: 10.5px; color: var(--text-2); }
#|.ar-pet.common { --rc: #A7B0C0; } .ar-pet.rare { --rc: #38BDF8; } .ar-pet.epic { --rc: #A78BFA; } .ar-pet.legendary { --rc: #FBBF24; } .ar-pet.mythic { --rc: #FF4D6D; animation: arGlow 2s infinite; }
#|.ar-egg { font-size: 64px; animation: arShake .6s infinite; display: inline-block; }
#|.ar-lv { display: flex; align-items: center; gap: 10px; padding: 9px 10px; border-radius: 16px; margin-bottom: 6px; background: var(--glass-2); border: 1px solid var(--stroke); } .ar-lv.cur { border-color: var(--accent); animation: arPulse 2s infinite; } .ar-lv .n { width: 30px; height: 30px; border-radius: 50%; display: grid; place-items: center; font-weight: 800; background: var(--glass-3); } .ar-lv .t { flex: 1; font-size: 12.5px; }
#|.ar-av { width: 44px; height: 44px; border-radius: 50%; display: inline-grid; place-items: center; font-size: 24px; background: var(--glass-3); border: 3px solid transparent; flex: none; }
#|.f_gold { border-color: #FBBF24; box-shadow: 0 0 14px #FBBF2488; } .f_neon { border-color: #22D3EE; box-shadow: 0 0 16px #22D3EE; animation: arGlow 1.6s infinite; } .f_fire { border-color: #FB7185; box-shadow: 0 0 16px #FF7A00; animation: arGlow 1s infinite; }
#|.f_ice { border-color: #BAE6FD; box-shadow: 0 0 16px #7DD3FC; } .f_rainbow { border-color: transparent; background: linear-gradient(var(--scene-1), var(--scene-1)) padding-box, conic-gradient(red, orange, yellow, lime, cyan, blue, magenta, red) border-box; animation: arSpin 4s linear infinite; }
#|.ar-cos { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; } .ar-cos button { padding: 8px 2px; border-radius: 14px; background: var(--glass-2); border: 1px solid var(--stroke); color: var(--text); font-size: 11px; font-weight: 800; } .ar-cos button.on { border-color: var(--accent); } .ar-cos .ar-av { margin-bottom: 3px; }
#|.ar-lb { display: flex; align-items: center; gap: 10px; padding: 8px 4px; border-bottom: 1px solid var(--stroke); } .ar-lb .r { width: 26px; text-align: center; font-weight: 800; } .ar-lb:nth-child(1) .r { font-size: 20px; }
#|/* картка RKIFY Pay */
#|.ar-scene { perspective: 1000px; margin: 4px auto 14px; max-width: 360px; } .ar-card3d { position: relative; aspect-ratio: 1.586; transform-style: preserve-3d; transition: transform .8s var(--ease); cursor: pointer; } .ar-card3d.flip { transform: rotateY(180deg); }
#|.ar-face { position: absolute; inset: 0; border-radius: 22px; padding: 18px; backface-visibility: hidden; color: #fff; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 24px 50px -22px rgba(0,0,0,.9); }
#|.ar-face::after { content: ""; position: absolute; inset: 0; background: linear-gradient(115deg, transparent 35%, rgba(255,255,255,.28) 50%, transparent 65%); transform: translateX(-130%); animation: arShine 4.5s ease-in-out infinite; pointer-events: none; }
#|.ar-face.back { transform: rotateY(180deg); } .ar-th-gold { background: linear-gradient(135deg, #f7c948, #b8860b 60%, #ffdf70); color: #3b2800; } .ar-th-night { background: linear-gradient(135deg, #1b1740, #3a2c8a 60%, #0c0a24); }
#|.ar-th-ocean { background: linear-gradient(135deg, #0ea5e9, #1e3a8a 70%, #22d3ee); } .ar-th-rose { background: linear-gradient(135deg, #f472b6, #9d174d 65%, #fb7185); } .ar-th-obsidian { background: linear-gradient(135deg, #111, #444 55%, #0a0a0a); box-shadow: 0 0 0 1px #FBBF2477, 0 24px 50px -22px #000; }
#|.ar-card3d.frozen .ar-face { filter: grayscale(.8) brightness(.8); } .ar-num { font-family: ui-monospace, Menlo, monospace; font-size: 19px; letter-spacing: 2px; font-weight: 700; } .ar-chip { width: 42px; height: 30px; border-radius: 7px; background: linear-gradient(135deg, #e5e7eb, #9ca3af); opacity: .9; }
#|.ar-bal { font-family: var(--display); font-size: 26px; font-weight: 800; } .ar-strip { height: 38px; background: #111; margin: 12px -18px; } .ar-th-gold .ar-strip { background: #3b2800; }
#|/* маркет */
#|.ar-items { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; } .ar-item { border-radius: 20px; overflow: hidden; text-align: left; border: 1px solid var(--stroke); background: linear-gradient(180deg, var(--glass-3), var(--glass)); color: var(--text); animation: arIn .45s var(--spring) both; animation-delay: calc(var(--i, 0) * 40ms); transition: transform .2s var(--spring); } .ar-item:active { transform: scale(.96); }
#|.ar-item .ph { aspect-ratio: 1; display: grid; place-items: center; font-size: 50px; background: color-mix(in srgb, var(--accent) 10%, transparent); } .ar-item .ph img { width: 100%; height: 100%; object-fit: cover; } .ar-item .bd { padding: 9px 10px 11px; } .ar-item b { font-size: 13px; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .ar-price { font-family: var(--display); font-weight: 800; color: var(--accent); font-size: 15px; }
#|.ar-stat { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800; background: var(--glass-2); border: 1px solid var(--stroke); } .ar-stat.ok { color: var(--good); } .ar-stat.warn { color: var(--warn); } .ar-stat.bad { color: var(--bad); }
#|.ar-field { margin-bottom: 10px; } .ar-field label { display: block; font-size: 12px; font-weight: 800; color: var(--text-2); margin-bottom: 5px; }
#|.ar-jp { text-align: center; padding: 14px; border-radius: 24px; background: radial-gradient(circle at 50% 0%, color-mix(in srgb, var(--accent) 35%, transparent), var(--glass)); border: 1px solid var(--stroke-hi); } .ar-jp .pot { font-family: var(--display); font-size: 38px; font-weight: 800; animation: arGlow 2s infinite; }
#|.ar-rain { position: fixed; inset: 0; pointer-events: none; z-index: 90; overflow: hidden; } .ar-rain i { position: absolute; top: -40px; font-style: normal; font-size: 24px; animation: arFall linear forwards; } @keyframes arFall { to { transform: translateY(110vh) rotate(540deg); } }
#|@media (prefers-reduced-motion: reduce) { .ar-tile, .ar-tile i, .ar-tile::after, .ar-item, .ar-pet i, .ar-face::after, .ar-egg { animation: none !important; } }
#|@@END
#|@@FILE shopbot/pets.py
#|"""Пети, інвентар, маркет (комісія), апгрейд-батли між гравцями, обовʼязкова реєстрація, мʼют.
#|
#|Пет = запис каталогу (фото й рідкість задає ТІЛЬКИ адмін) + власник. Гравець не може завантажити своє фото.
#|Усі переходи стану предмета — атомарні (CAS) під одним замком; гроші — через vault.credit/debit (копійки).
#|Батл: творець ставить пета, інші пропонують пета або гроші, творець приймає — колесо (чесний hmac-рол із зафіксованим хешем).
#|"""
#|import asyncio
#|import hashlib
#|import hmac
#|import logging
#|import re
#|import secrets
#|import time
#|
#|import config
#|import db
#|import vault
#|from services import esc
#|
#|log = logging.getLogger("pets")
#|_L = asyncio.Lock()
#|rnd = secrets.SystemRandom()
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS pet_catalog (id INTEGER PRIMARY KEY AUTOINCREMENT, game TEXT DEFAULT 'adopt', name TEXT, photo TEXT DEFAULT '',
#|    rarity TEXT DEFAULT 'common', value INTEGER DEFAULT 0, active INTEGER DEFAULT 1, sort INTEGER DEFAULT 0, created INTEGER);
#|CREATE TABLE IF NOT EXISTS pet_items (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, cat_id INTEGER, fly INTEGER DEFAULT 0, ride INTEGER DEFAULT 0,
#|    neon INTEGER DEFAULT 0, mega INTEGER DEFAULT 0, status TEXT DEFAULT 'owned', source TEXT DEFAULT '', created INTEGER, updated INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_pi_user ON pet_items(user_id, status);
#|CREATE TABLE IF NOT EXISTS pm_listings (id INTEGER PRIMARY KEY AUTOINCREMENT, seller_id INTEGER, item_id INTEGER, cat_id INTEGER, price INTEGER,
#|    fee INTEGER DEFAULT 0, buyer_id INTEGER DEFAULT 0, status TEXT DEFAULT 'active', created INTEGER, updated INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_pm_status ON pm_listings(status, id);
#|CREATE TABLE IF NOT EXISTS pb_battles (id INTEGER PRIMARY KEY AUTOINCREMENT, creator_id INTEGER, item_id INTEGER, cat_id INTEGER, want_cat INTEGER DEFAULT 0,
#|    mode TEXT DEFAULT 'fifty', note TEXT DEFAULT '', status TEXT DEFAULT 'open', offer_id INTEGER DEFAULT 0, opponent_id INTEGER DEFAULT 0,
#|    winner_id INTEGER DEFAULT 0, chance REAL DEFAULT 50, roll REAL DEFAULT 0, seed TEXT DEFAULT '', seed_hash TEXT DEFAULT '', created INTEGER, finished INTEGER DEFAULT 0);
#|CREATE INDEX IF NOT EXISTS idx_pb_status ON pb_battles(status, id);
#|CREATE TABLE IF NOT EXISTS pb_offers (id INTEGER PRIMARY KEY AUTOINCREMENT, battle_id INTEGER, user_id INTEGER, kind TEXT, item_id INTEGER DEFAULT 0,
#|    cat_id INTEGER DEFAULT 0, amount INTEGER DEFAULT 0, status TEXT DEFAULT 'pending', created INTEGER);
#|CREATE INDEX IF NOT EXISTS idx_po_battle ON pb_offers(battle_id, status);
#|CREATE TABLE IF NOT EXISTS pet_wd (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, item_id INTEGER, nick TEXT, fee INTEGER DEFAULT 0,
#|    status TEXT DEFAULT 'new', created INTEGER, updated INTEGER);
#|"""
#|
#|PDEF = {
#|    "pm_on": "1", "pm_fee": "4", "pm_min": "1", "pm_max": "100000", "pm_max_listings": "20",
#|    "pb_on": "1", "pb_fee": "0", "pb_max_open": "5", "pb_max_offers": "15", "pb_min_money": "1", "pb_expire_hours": "72",
#|    "pet_wd_fee": "0", "reg_required": "1",
#|}
#|USER_COLS = (("reg_done", "INTEGER DEFAULT 0"), ("reg_ts", "INTEGER DEFAULT 0"), ("pl_name", "TEXT DEFAULT ''"),
#|             ("muted_until", "INTEGER DEFAULT 0"), ("mute_reason", "TEXT DEFAULT ''"))
#|RARITY = ("common", "uncommon", "rare", "ultra_rare", "legendary", "godly", "ancient", "unique", "vintage")
#|NAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
#|
#|
#|def K(v):
#|    return vault.K(v)
#|
#|
#|def U(v):
#|    return vault.U(v)
#|
#|
#|def fnum(s, k, d):
#|    return vault.fnum(s, k, d)
#|
#|
#|async def migrate():
#|    await db._db.executescript(SCHEMA)
#|    cols = {r["name"] for r in await db.fetchall("PRAGMA table_info(users)")}
#|    for c, ddl in USER_COLS:
#|        if c not in cols:
#|            await db._db.execute(f"ALTER TABLE users ADD COLUMN {c} {ddl}")
#|    await db._db.execute("CREATE INDEX IF NOT EXISTS idx_users_pl ON users(pl_name)")
#|    for k, v in PDEF.items():
#|        await db._db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
#|    await db._db.execute("UPDATE settings SET value='0' WHERE key='upg_on'")      # старий платний апгрейдер вимкнено назавжди
#|    await db._db.commit()
#|    await db.settings(refresh=True)
#|
#|
#|# ───────────── реєстрація / мʼют ─────────────
#|def is_admin(uid) -> bool:
#|    return bool(config.ADMIN_ID) and uid == config.ADMIN_ID
#|
#|
#|def registered(u: dict) -> bool:
#|    return bool(u.get("reg_done")) or is_admin(u["id"])
#|
#|
#|def muted(u: dict) -> bool:
#|    mu = int(u.get("muted_until") or 0)
#|    return mu == -1 or mu > db.now()
#|
#|
#|def display(u: dict) -> str:
#|    return (u.get("pl_name") or u.get("first_name") or f"#{u['id']}")[:20]
#|
#|
#|async def name_of(uid: int) -> str:
#|    u = await db.get_user(uid)
#|    return display(u) if u else f"#{uid}"
#|
#|
#|async def register(user: dict, name: str) -> tuple[bool, str]:
#|    name = (name or "").strip()
#|    if not NAME_RE.match(name):
#|        return False, "reg_name"
#|    if await db.fetchone("SELECT id FROM users WHERE LOWER(pl_name)=LOWER(?) AND id!=?", (name, user["id"])):
#|        return False, "reg_taken"
#|    await db.execute("UPDATE users SET pl_name=?, reg_done=1, reg_ts=?, roblox_nick=CASE WHEN COALESCE(roblox_nick,'')='' THEN ? ELSE roblox_nick END WHERE id=?",
#|                     (name, db.now(), name, user["id"]))
#|    await vault.wallet(user["id"])
#|    return True, ""
#|
#|
#|async def rename(user: dict, name: str) -> tuple[bool, str]:
#|    return await register(user, name)
#|
#|
#|def gate(u: dict, need_trade=True) -> str:
#|    """Повертає код помилки або ''."""
#|    if not registered(u):
#|        return "reg_required"
#|    if need_trade and muted(u):
#|        return "muted"
#|    return ""
#|
#|
#|async def on(key: str) -> bool:
#|    return (await db.setting(key, PDEF.get(key, "1"))) == "1"
#|
#|
#|# ───────────── каталог ─────────────
#|def cat_public(r: dict) -> dict:
#|    return {"id": r["id"], "game": r["game"], "name": r["name"], "photo": r["photo"], "rarity": r["rarity"], "value": U(r["value"]),
#|            "active": r["active"], "sort": r["sort"]}
#|
#|
#|async def cat_list(active_only=True, game="", q="") -> list[dict]:
#|    sql, p = "SELECT * FROM pet_catalog WHERE 1=1", []
#|    if active_only:
#|        sql += " AND active=1"
#|    if game in ("adopt", "mm2"):
#|        sql += " AND game=?"
#|        p.append(game)
#|    if q:
#|        sql += " AND name LIKE ?"
#|        p.append(f"%{q}%")
#|    return [cat_public(r) for r in await db.fetchall(sql + " ORDER BY sort DESC, id DESC LIMIT 500", p)]
#|
#|
#|async def cat_get(cid: int):
#|    return await db.fetchone("SELECT * FROM pet_catalog WHERE id=?", (int(cid or 0),))
#|
#|
#|def photo_ok(p: str) -> str:
#|    p = (p or "").strip()
#|    return p if p.startswith("/uploads/") or p.startswith("https://") else ""
#|
#|
#|async def cat_save(d: dict) -> tuple[int, str]:
#|    name = (d.get("name") or "").strip()[:60]
#|    game = d.get("game") if d.get("game") in ("adopt", "mm2") else "adopt"
#|    rar = d.get("rarity") if d.get("rarity") in RARITY else "common"
#|    if len(name) < 2:
#|        return 0, "bad"
#|    val, photo = K(d.get("value")), photo_ok(d.get("photo"))
#|    act, sort = 1 if d.get("active", 1) in (1, "1", True) else 0, int(d.get("sort") or 0)
#|    cid = int(d.get("id") or 0)
#|    if cid and await cat_get(cid):
#|        await db.execute("UPDATE pet_catalog SET game=?,name=?,photo=?,rarity=?,value=?,active=?,sort=? WHERE id=?", (game, name, photo, rar, val, act, sort, cid))
#|        return cid, ""
#|    cid = await db.execute("INSERT INTO pet_catalog(game,name,photo,rarity,value,active,sort,created) VALUES(?,?,?,?,?,?,?,?)", (game, name, photo, rar, val, act, sort, db.now()))
#|    return cid, ""
#|
#|
#|async def cat_delete(cid: int) -> str:
#|    n = (await db.fetchone("SELECT COUNT(*) c FROM pet_items WHERE cat_id=?", (cid,)))["c"]
#|    if n:
#|        await db.execute("UPDATE pet_catalog SET active=0 WHERE id=?", (cid,))
#|        return "hidden"
#|    await db.execute("DELETE FROM pet_catalog WHERE id=?", (cid,))
#|    return "deleted"
#|
#|
#|# ───────────── предмети ─────────────
#|ITEM_SQL = ("SELECT i.*, c.name, c.photo, c.rarity, c.game, c.value FROM pet_items i JOIN pet_catalog c ON c.id=i.cat_id ")
#|
#|
#|def item_public(r: dict) -> dict:
#|    return {"id": r["id"], "cat_id": r["cat_id"], "name": r["name"], "photo": r["photo"], "rarity": r["rarity"], "game": r["game"], "value": U(r["value"]),
#|            "fly": r["fly"], "ride": r["ride"], "neon": r["neon"], "mega": r["mega"], "status": r["status"], "created": r["created"]}
#|
#|
#|async def inventory(uid: int) -> list[dict]:
#|    rows = await db.fetchall(ITEM_SQL + "WHERE i.user_id=? AND i.status IN ('owned','listed','battle','offered','wd') ORDER BY i.id DESC", (uid,))
#|    return [item_public(r) for r in rows]
#|
#|
#|async def give(uid: int, cat_id: int, n=1, flags=None, source="admin") -> list[int]:
#|    c = await cat_get(cat_id)
#|    if not c:
#|        return []
#|    f = flags or {}
#|    ids = []
#|    for _ in range(max(1, min(int(n or 1), 50))):
#|        ids.append(await db.execute("INSERT INTO pet_items(user_id,cat_id,fly,ride,neon,mega,status,source,created,updated) VALUES(?,?,?,?,?,?,'owned',?,?,?)",
#|                                    (uid, cat_id, 1 if f.get("fly") else 0, 1 if f.get("ride") else 0, 1 if f.get("neon") else 0, 1 if f.get("mega") else 0,
#|                                     source[:20], db.now(), db.now())))
#|    return ids
#|
#|
#|async def _cas_item(item_id: int, uid: int, frm: str, to: str) -> bool:
#|    return await db.execute_rc("UPDATE pet_items SET status=?, updated=? WHERE id=? AND user_id=? AND status=?", (to, db.now(), item_id, uid, frm)) == 1
#|
#|
#|async def _release(item_id: int):
#|    await db.execute("UPDATE pet_items SET status='owned', updated=? WHERE id=? AND status IN ('listed','battle','offered','wd')", (db.now(), item_id))
#|
#|
#|# ───────────── маркет ─────────────
#|def listing_public(r: dict, me=0) -> dict:
#|    return {"id": r["id"], "item_id": r["item_id"], "price": U(r["price"]), "seller": (r.get("seller_name") or "—")[:20], "mine": r["seller_id"] == me, "created": r["created"],
#|            "status": r["status"], "name": r["name"], "photo": r["photo"], "rarity": r["rarity"], "game": r["game"], "value": U(r["value"]),
#|            "fly": r["fly"], "ride": r["ride"], "neon": r["neon"], "mega": r["mega"], "cat_id": r["cat_id"]}
#|
#|
#|LST_SQL = ("SELECT l.*, COALESCE(NULLIF(u.pl_name,''),u.first_name) seller_name, c.name, c.photo, c.rarity, c.game, c.value, i.fly, i.ride, i.neon, i.mega "
#|           "FROM pm_listings l JOIN pet_items i ON i.id=l.item_id JOIN pet_catalog c ON c.id=l.cat_id LEFT JOIN users u ON u.id=l.seller_id ")
#|
#|
#|async def pm_list(game="", q="", sort="new", limit=40, offset=0, me=0, pmin=0, pmax=0, rarity="") -> list[dict]:
#|    sql, p = LST_SQL + "WHERE l.status='active'", []
#|    if game in ("adopt", "mm2"):
#|        sql += " AND c.game=?"
#|        p.append(game)
#|    if q:
#|        sql += " AND c.name LIKE ?"
#|        p.append(f"%{q.strip()[:30]}%")
#|    if rarity in RARITY:
#|        sql += " AND c.rarity=?"
#|        p.append(rarity)
#|    if pmin:
#|        sql += " AND l.price>=?"
#|        p.append(K(pmin))
#|    if pmax:
#|        sql += " AND l.price<=?"
#|        p.append(K(pmax))
#|    order = {"cheap": "l.price ASC", "exp": "l.price DESC", "new": "l.id DESC"}.get(sort, "l.id DESC")
#|    rows = await db.fetchall(f"{sql} ORDER BY {order} LIMIT ? OFFSET ?", (*p, min(int(limit), 80), max(0, int(offset))))
#|    return [listing_public(r, me) for r in rows]
#|
#|
#|async def pm_mine(uid: int) -> list[dict]:
#|    rows = await db.fetchall(LST_SQL + "WHERE l.seller_id=? AND l.status='active' ORDER BY l.id DESC", (uid,))
#|    return [listing_public(r, uid) for r in rows]
#|
#|
#|async def pm_history(uid: int, limit=20) -> list[dict]:
#|    rows = await db.fetchall(LST_SQL + "WHERE l.status='sold' AND (l.seller_id=? OR l.buyer_id=?) ORDER BY l.updated DESC LIMIT ?", (uid, uid, limit))
#|    out = []
#|    for r in rows:
#|        d = listing_public(r, uid)
#|        d["bought"] = r["buyer_id"] == uid
#|        d["fee"] = U(r["fee"]) if r["seller_id"] == uid else 0
#|        out.append(d)
#|    return out
#|
#|
#|async def pm_sell(user: dict, item_id: int, price) -> tuple[int, str]:
#|    e = gate(user)
#|    if e:
#|        return 0, e
#|    s = await db.settings()
#|    if s.get("pm_on") != "1":
#|        return 0, "off"
#|    kop = K(price)
#|    if not (K(s.get("pm_min", 1)) <= kop <= K(s.get("pm_max", 100000))):
#|        return 0, "mk_price"
#|    async with _L:
#|        n = (await db.fetchone("SELECT COUNT(*) c FROM pm_listings WHERE seller_id=? AND status='active'", (user["id"],)))["c"]
#|        if n >= int(fnum(s, "pm_max_listings", 20)):
#|            return 0, "mk_limit"
#|        it = await db.fetchone("SELECT cat_id FROM pet_items WHERE id=? AND user_id=? AND status='owned'", (int(item_id or 0), user["id"]))
#|        if not it or not await _cas_item(int(item_id), user["id"], "owned", "listed"):
#|            return 0, "item_busy"
#|        lid = await db.execute("INSERT INTO pm_listings(seller_id,item_id,cat_id,price,created,updated) VALUES(?,?,?,?,?,?)", (user["id"], int(item_id), it["cat_id"], kop, db.now(), db.now()))
#|    return lid, ""
#|
#|
#|async def pm_cancel(user: dict, lid: int, force=False) -> bool:
#|    async with _L:
#|        r = await db.fetchone("SELECT * FROM pm_listings WHERE id=? AND status='active'", (int(lid or 0),))
#|        if not r or (r["seller_id"] != user["id"] and not force):
#|            return False
#|        await db.execute("UPDATE pm_listings SET status='cancelled', updated=? WHERE id=?", (db.now(), r["id"]))
#|        await _release(r["item_id"])
#|    return True
#|
#|
#|async def pm_buy(bot, buyer: dict, lid: int) -> tuple[dict | None, str]:
#|    e = gate(buyer)
#|    if e:
#|        return None, e
#|    s = await db.settings()
#|    if s.get("pm_on") != "1":
#|        return None, "off"
#|    async with _L:
#|        r = await db.fetchone("SELECT * FROM pm_listings WHERE id=? AND status='active'", (int(lid or 0),))
#|        if not r:
#|            return None, "mk_gone"
#|        if r["seller_id"] == buyer["id"]:
#|            return None, "mk_own"
#|        if not await vault.debit(buyer["id"], r["price"], "pet_buy", f"#{lid}", "маркет петів"):
#|            return None, "no_funds"
#|        fee = int(round(r["price"] * fnum(s, "pm_fee", 4) / 100))
#|        ok = await db.execute_rc("UPDATE pm_listings SET status='sold', buyer_id=?, fee=?, updated=? WHERE id=? AND status='active'", (buyer["id"], fee, db.now(), r["id"])) == 1
#|        moved = ok and await db.execute_rc("UPDATE pet_items SET user_id=?, status='owned', source='market', updated=? WHERE id=? AND status='listed'", (buyer["id"], db.now(), r["item_id"])) == 1
#|        if not moved:
#|            await vault.credit(buyer["id"], r["price"], "refund", f"pm#{lid}", "маркет: помилка")
#|            if ok:
#|                await db.execute("UPDATE pm_listings SET status='cancelled' WHERE id=?", (r["id"],))
#|            return None, "mk_gone"
#|        await vault.credit(r["seller_id"], r["price"] - fee, "pet_sell", f"#{lid}", "продаж пета")
#|    c = await cat_get(r["cat_id"])
#|    su = await db.get_user(r["seller_id"]) or {"lang": "uk"}
#|    await vault.tell(bot, r["seller_id"], vault.L(su, f"💰 <b>Твого пета купили!</b>\n🐾 {esc(c['name'])} · {vault.fm(r['price'])}\nКомісія {vault.fm(fee)} · на баланс: <b>{vault.fm(r['price'] - fee)}</b>",
#|                                                   f"💰 <b>Твоего пета купили!</b>\n🐾 {esc(c['name'])} · {vault.fm(r['price'])}\nКомиссия {vault.fm(fee)} · на баланс: <b>{vault.fm(r['price'] - fee)}</b>"))
#|    return {"price": U(r["price"]), "name": c["name"], "item_id": r["item_id"]}, ""
#|
#|
#|# ───────────── виведення пета в гру ─────────────
#|async def wd_request(bot, user: dict, item_id: int, nick: str) -> tuple[int, str]:
#|    e = gate(user)
#|    if e:
#|        return 0, e
#|    nick = (nick or user.get("pl_name") or "").strip()[:40]
#|    if len(nick) < 3:
#|        return 0, "nick_required"
#|    s = await db.settings()
#|    async with _L:
#|        it = await db.fetchone(ITEM_SQL + "WHERE i.id=? AND i.user_id=? AND i.status='owned'", (int(item_id or 0), user["id"]))
#|        if not it:
#|            return 0, "item_busy"
#|        fee = int(round(it["value"] * fnum(s, "pet_wd_fee", 0) / 100))
#|        if fee and not await vault.debit(user["id"], fee, "pet_wd_fee", f"item#{item_id}", "комісія виведення"):
#|            return 0, "no_funds"
#|        await _cas_item(it["id"], user["id"], "owned", "wd")
#|        wid = await db.execute("INSERT INTO pet_wd(user_id,item_id,nick,fee,created,updated) VALUES(?,?,?,?,?,?)", (user["id"], it["id"], nick, fee, db.now(), db.now()))
#|    await vault.tell_admin(bot, f"📤 <b>Виведення пета #{wid}</b>\n👤 {esc(display(user))} · ID <code>{user['id']}</code>\n🐾 {esc(it['name'])} ({U(it['value'])})\n🎮 Roblox: <code>{esc(nick)}</code>"
#|                                f"{' · комісія ' + vault.fm(fee) if fee else ''}",
#|                           vault.kb([[("✅ Передано", f"pw:ok:{wid}"), ("↩️ Повернути в інвентар", f"pw:no:{wid}")]]))
#|    return wid, ""
#|
#|
#|async def pet_wd_resolve(bot, wid: int, ok: bool) -> bool:
#|    async with _L:
#|        w = await db.fetchone("SELECT * FROM pet_wd WHERE id=?", (wid,))
#|        if not w or await db.execute_rc("UPDATE pet_wd SET status=?, updated=? WHERE id=? AND status='new'", ("done" if ok else "rejected", db.now(), wid)) != 1:
#|            return False
#|        if ok:
#|            await db.execute("UPDATE pet_items SET status='out', updated=? WHERE id=?", (db.now(), w["item_id"]))
#|        else:
#|            await _release(w["item_id"])
#|            if w["fee"]:
#|                await vault.credit(w["user_id"], w["fee"], "refund", f"petwd#{wid}", "виведення скасовано")
#|    u = await db.get_user(w["user_id"]) or {"lang": "uk"}
#|    await vault.tell(bot, w["user_id"], vault.L(u, "✅ Пета передано в грі — перевір інвентар Roblox!" if ok else "↩️ Виведення скасовано, пет повернувся в інвентар.",
#|                                                "✅ Пет передан в игре — проверь инвентарь Roblox!" if ok else "↩️ Вывод отменён, пет вернулся в инвентарь."))
#|    return True
#|
#|
#|# ───────────── батли ─────────────
#|def _roll(seed: str, bid: int, oid: int) -> float:
#|    h = hmac.new(seed.encode(), f"battle:{bid}:{oid}".encode(), hashlib.sha256).hexdigest()
#|    return round(int(h[:10], 16) / 0x10000000000 * 100, 4)
#|
#|
#|async def pb_create(bot, user: dict, item_id: int, want_cat=0, mode="fifty", note="") -> tuple[int, str]:
#|    e = gate(user)
#|    if e:
#|        return 0, e
#|    s = await db.settings()
#|    if s.get("pb_on") != "1":
#|        return 0, "off"
#|    mode = mode if mode in ("fifty", "value") else "fifty"
#|    want = int(want_cat or 0)
#|    if want and not await cat_get(want):
#|        want = 0
#|    async with _L:
#|        n = (await db.fetchone("SELECT COUNT(*) c FROM pb_battles WHERE creator_id=? AND status='open'", (user["id"],)))["c"]
#|        if n >= int(fnum(s, "pb_max_open", 5)):
#|            return 0, "pb_many"
#|        it = await db.fetchone("SELECT cat_id FROM pet_items WHERE id=? AND user_id=? AND status='owned'", (int(item_id or 0), user["id"]))
#|        if not it or not await _cas_item(int(item_id), user["id"], "owned", "battle"):
#|            return 0, "item_busy"
#|        seed = secrets.token_hex(16)
#|        bid = await db.execute("INSERT INTO pb_battles(creator_id,item_id,cat_id,want_cat,mode,note,seed,seed_hash,created) VALUES(?,?,?,?,?,?,?,?,?)",
#|                               (user["id"], int(item_id), it["cat_id"], want, mode, (note or "").strip()[:80], seed, hashlib.sha256(seed.encode()).hexdigest(), db.now()))
#|    return bid, ""
#|
#|
#|async def _return_offer(o: dict, status: str):
#|    """Повертає ставку учасника (пета або гроші) і ставить статус пропозиції."""
#|    if await db.execute_rc("UPDATE pb_offers SET status=? WHERE id=? AND status='pending'", (status, o["id"])) != 1:
#|        return False
#|    if o["kind"] == "pet":
#|        await _release(o["item_id"])
#|    else:
#|        await vault.credit(o["user_id"], o["amount"], "refund", f"pb#{o['battle_id']}", "батл: повернення ставки")
#|    return True
#|
#|
#|async def pb_cancel(bot, user: dict, bid: int, force=False) -> bool:
#|    async with _L:
#|        b = await db.fetchone("SELECT * FROM pb_battles WHERE id=? AND status='open'", (int(bid or 0),))
#|        if not b or (b["creator_id"] != user["id"] and not force):
#|            return False
#|        await db.execute("UPDATE pb_battles SET status='cancelled', finished=? WHERE id=?", (db.now(), b["id"]))
#|        await _release(b["item_id"])
#|        offs = await db.fetchall("SELECT * FROM pb_offers WHERE battle_id=? AND status='pending'", (b["id"],))
#|        for o in offs:
#|            await _return_offer(o, "rejected")
#|    for o in offs:
#|        u = await db.get_user(o["user_id"]) or {"lang": "uk"}
#|        await vault.tell(bot, o["user_id"], vault.L(u, f"↩️ Батл #{b['id']} скасовано, твою ставку повернено.", f"↩️ Батл #{b['id']} отменён, твоя ставка возвращена."))
#|    return True
#|
#|
#|async def pb_offer(bot, user: dict, bid: int, kind: str, item_id=0, amount=0) -> tuple[int, str]:
#|    e = gate(user)
#|    if e:
#|        return 0, e
#|    s = await db.settings()
#|    if s.get("pb_on") != "1":
#|        return 0, "off"
#|    async with _L:
#|        b = await db.fetchone("SELECT * FROM pb_battles WHERE id=? AND status='open'", (int(bid or 0),))
#|        if not b:
#|            return 0, "pb_gone"
#|        if b["creator_id"] == user["id"]:
#|            return 0, "mk_own"
#|        if await db.fetchone("SELECT id FROM pb_offers WHERE battle_id=? AND user_id=? AND status='pending'", (b["id"], user["id"])):
#|            return 0, "pb_dup"
#|        n = (await db.fetchone("SELECT COUNT(*) c FROM pb_offers WHERE battle_id=? AND status='pending'", (b["id"],)))["c"]
#|        if n >= int(fnum(s, "pb_max_offers", 15)):
#|            return 0, "pb_full"
#|        cat_id, kop, iid = 0, 0, 0
#|        if kind == "pet":
#|            it = await db.fetchone("SELECT cat_id FROM pet_items WHERE id=? AND user_id=? AND status='owned'", (int(item_id or 0), user["id"]))
#|            if not it or not await _cas_item(int(item_id), user["id"], "owned", "offered"):
#|                return 0, "item_busy"
#|            cat_id, iid = it["cat_id"], int(item_id)
#|        elif kind == "money":
#|            kop = K(amount)
#|            if kop < K(s.get("pb_min_money", 1)) or kop > K(s.get("pm_max", 100000)):
#|                return 0, "tr_amount"
#|            if not await vault.debit(user["id"], kop, "pb_hold", f"battle#{b['id']}", "ставка в батлі"):
#|                return 0, "no_funds"
#|        else:
#|            return 0, "bad"
#|        oid = await db.execute("INSERT INTO pb_offers(battle_id,user_id,kind,item_id,cat_id,amount,created) VALUES(?,?,?,?,?,?,?)", (b["id"], user["id"], kind, iid, cat_id, kop, db.now()))
#|    cu = await db.get_user(b["creator_id"]) or {"lang": "uk"}
#|    what = (await cat_get(cat_id))["name"] if kind == "pet" else vault.fm(kop)
#|    await vault.tell(bot, b["creator_id"], vault.L(cu, f"⚔️ <b>Нова пропозиція в батлі #{b['id']}</b>\n👤 {esc(display(user))} ставить: <b>{esc(what)}</b>\nВідкрий Mini App → Батли, щоб прийняти або відхилити.",
#|                                                   f"⚔️ <b>Новое предложение в батле #{b['id']}</b>\n👤 {esc(display(user))} ставит: <b>{esc(what)}</b>\nОткрой Mini App → Батлы, чтобы принять или отклонить."))
#|    return oid, ""
#|
#|
#|async def pb_offer_cancel(user: dict, oid: int) -> bool:
#|    async with _L:
#|        o = await db.fetchone("SELECT * FROM pb_offers WHERE id=? AND user_id=? AND status='pending'", (int(oid or 0), user["id"]))
#|        return bool(o) and await _return_offer(o, "withdrawn")
#|
#|
#|async def pb_reject(bot, user: dict, oid: int) -> bool:
#|    async with _L:
#|        o = await db.fetchone("SELECT o.* FROM pb_offers o JOIN pb_battles b ON b.id=o.battle_id WHERE o.id=? AND b.creator_id=? AND b.status='open' AND o.status='pending'", (int(oid or 0), user["id"]))
#|        if not o or not await _return_offer(o, "rejected"):
#|            return False
#|    u = await db.get_user(o["user_id"]) or {"lang": "uk"}
#|    await vault.tell(bot, o["user_id"], vault.L(u, f"❌ Твою пропозицію в батлі #{o['battle_id']} відхилено, ставку повернено.", f"❌ Твоё предложение в батле #{o['battle_id']} отклонено, ставка возвращена."))
#|    return True
#|
#|
#|async def pb_accept(bot, user: dict, oid: int) -> tuple[dict | None, str]:
#|    e = gate(user)
#|    if e:
#|        return None, e
#|    s = await db.settings()
#|    async with _L:
#|        o = await db.fetchone("SELECT o.* FROM pb_offers o JOIN pb_battles b ON b.id=o.battle_id WHERE o.id=? AND b.creator_id=? AND b.status='open' AND o.status='pending'", (int(oid or 0), user["id"]))
#|        if not o:
#|            return None, "pb_gone"
#|        b = await db.fetchone("SELECT * FROM pb_battles WHERE id=?", (o["battle_id"],))
#|        mine = await cat_get(b["cat_id"])
#|        chance = 50.0
#|        if b["mode"] == "value":
#|            theirs = (await cat_get(o["cat_id"]))["value"] if o["kind"] == "pet" else o["amount"]
#|            tot = mine["value"] + theirs
#|            chance = round(min(95.0, max(5.0, mine["value"] / tot * 100)), 2) if tot > 0 else 50.0
#|        roll = _roll(b["seed"], b["id"], o["id"])
#|        creator_wins = roll < chance
#|        winner = b["creator_id"] if creator_wins else o["user_id"]
#|        loser = o["user_id"] if creator_wins else b["creator_id"]
#|        if await db.execute_rc("UPDATE pb_battles SET status='done', offer_id=?, opponent_id=?, winner_id=?, chance=?, roll=?, finished=? WHERE id=? AND status='open'",
#|                               (o["id"], o["user_id"], winner, chance, roll, db.now(), b["id"])) != 1:
#|            return None, "pb_gone"
#|        await db.execute("UPDATE pb_offers SET status='accepted' WHERE id=?", (o["id"],))
#|        # призи: пет творця
#|        await db.execute("UPDATE pet_items SET user_id=?, status='owned', source='battle', updated=? WHERE id=?", (winner, db.now(), b["item_id"]))
#|        fee = 0
#|        if o["kind"] == "pet":
#|            await db.execute("UPDATE pet_items SET user_id=?, status='owned', source='battle', updated=? WHERE id=?", (winner, db.now(), o["item_id"]))
#|        else:
#|            if creator_wins:   # гроші суперника: комісія лише з програної грошової ставки
#|                fee = int(round(o["amount"] * fnum(s, "pb_fee", 0) / 100))
#|                await vault.credit(b["creator_id"], o["amount"] - fee, "pb_win", f"battle#{b['id']}", "виграш у батлі")
#|            else:
#|                await vault.credit(o["user_id"], o["amount"], "pb_win", f"battle#{b['id']}", "ставка повернена (виграв пета)")
#|        others = await db.fetchall("SELECT * FROM pb_offers WHERE battle_id=? AND status='pending'", (b["id"],))
#|        for x in others:
#|            await _return_offer(x, "rejected")
#|    theirs_name = (await cat_get(o["cat_id"]))["name"] if o["kind"] == "pet" else vault.fm(o["amount"])
#|    for uid, won in ((b["creator_id"], creator_wins), (o["user_id"], not creator_wins)):
#|        u = await db.get_user(uid) or {"lang": "uk"}
#|        other = await name_of(o["user_id"] if uid == b["creator_id"] else b["creator_id"])
#|        await vault.tell(bot, uid, vault.L(u, f"{'🏆 <b>Ти виграв батл' if won else '💔 <b>Ти програв батл'} #{b['id']}</b>\nПроти: {esc(other)}\n🐾 {esc(mine['name'])} ⚔️ {esc(theirs_name)}\nШанс творця: {chance}% · ролл {roll}",
#|                                                f"{'🏆 <b>Ты выиграл батл' if won else '💔 <b>Ты проиграл батл'} #{b['id']}</b>\nПротив: {esc(other)}\n🐾 {esc(mine['name'])} ⚔️ {esc(theirs_name)}\nШанс создателя: {chance}% · ролл {roll}"))
#|    for x in others:
#|        u = await db.get_user(x["user_id"]) or {"lang": "uk"}
#|        await vault.tell(bot, x["user_id"], vault.L(u, f"ℹ️ Батл #{b['id']} завершився з іншим суперником, ставку повернено.", f"ℹ️ Батл #{b['id']} завершился с другим соперником, ставка возвращена."))
#|    return {"id": b["id"], "winner": winner, "loser": loser, "chance": chance, "roll": roll}, ""
#|
#|
#|def battle_public(b: dict, me=0, full=False) -> dict:
#|    d = {"id": b["id"], "creator": b["creator_id"], "cname": b.get("cname") or "—", "mode": b["mode"], "note": b["note"], "status": b["status"], "created": b["created"],
#|         "name": b["name"], "photo": b["photo"], "rarity": b["rarity"], "game": b["game"], "value": U(b["value"]), "want_cat": b["want_cat"],
#|         "want_name": b.get("want_name") or "", "want_photo": b.get("want_photo") or "", "mine": b["creator_id"] == me, "seed_hash": b["seed_hash"],
#|         "offers_n": b.get("offers_n", 0), "winner": b["winner_id"], "opponent": b["opponent_id"], "oname": b.get("oname") or "", "chance": b["chance"], "roll": b["roll"],
#|         "finished": b["finished"]}
#|    if b["status"] == "done":
#|        d["seed"] = b["seed"]
#|    return d
#|
#|
#|BT_SQL = ("SELECT b.*, COALESCE(NULLIF(u.pl_name,''),u.first_name) cname, COALESCE(NULLIF(o.pl_name,''),o.first_name) oname, c.name, c.photo, c.rarity, c.game, c.value, "
#|          "w.name want_name, w.photo want_photo, (SELECT COUNT(*) FROM pb_offers x WHERE x.battle_id=b.id AND x.status='pending') offers_n "
#|          "FROM pb_battles b JOIN pet_catalog c ON c.id=b.cat_id LEFT JOIN pet_catalog w ON w.id=b.want_cat LEFT JOIN users u ON u.id=b.creator_id LEFT JOIN users o ON o.id=b.opponent_id ")
#|
#|
#|async def pb_list(me=0, scope="open", game="", limit=40, offset=0) -> list[dict]:
#|    sql, p = BT_SQL + "WHERE 1=1", []
#|    if scope == "open":
#|        sql += " AND b.status='open'"
#|    elif scope == "mine":
#|        sql += " AND (b.creator_id=? OR b.opponent_id=? OR EXISTS(SELECT 1 FROM pb_offers z WHERE z.battle_id=b.id AND z.user_id=? AND z.status='pending'))"
#|        p += [me, me, me]
#|    elif scope == "done":
#|        sql += " AND b.status='done'"
#|    if game in ("adopt", "mm2"):
#|        sql += " AND c.game=?"
#|        p.append(game)
#|    order = "b.finished DESC" if scope == "done" else "b.id DESC"
#|    rows = await db.fetchall(f"{sql} ORDER BY {order} LIMIT ? OFFSET ?", (*p, min(int(limit), 80), max(0, int(offset))))
#|    return [battle_public(r, me) for r in rows]
#|
#|
#|async def pb_get(bid: int, me=0) -> dict | None:
#|    b = await db.fetchone(BT_SQL + "WHERE b.id=?", (int(bid or 0),))
#|    if not b:
#|        return None
#|    d = battle_public(b, me)
#|    rows = await db.fetchall("SELECT o.*, COALESCE(NULLIF(u.pl_name,''),u.first_name) uname, c.name, c.photo, c.rarity, c.value FROM pb_offers o LEFT JOIN users u ON u.id=o.user_id "
#|                             "LEFT JOIN pet_catalog c ON c.id=o.cat_id WHERE o.battle_id=? ORDER BY (o.status='pending') DESC, o.id DESC LIMIT 40", (b["id"],))
#|    d["offers"] = [{"id": o["id"], "user": o["user_id"], "uname": o["uname"] or "—", "kind": o["kind"], "amount": U(o["amount"]), "name": o["name"] or "", "photo": o["photo"] or "",
#|                    "rarity": o["rarity"] or "", "value": U(o["value"] or 0), "status": o["status"], "mine": o["user_id"] == me} for o in rows]
#|    if b["status"] == "done" and b["offer_id"]:
#|        d["won_offer"] = next((x for x in d["offers"] if x["id"] == b["offer_id"]), None)
#|    return d
#|
#|
#|async def sweep(bot):
#|    hrs = fnum(await db.settings(), "pb_expire_hours", 72)
#|    if hrs <= 0:
#|        return
#|    for b in await db.fetchall("SELECT id, creator_id FROM pb_battles WHERE status='open' AND created<?", (db.now() - int(hrs * 3600),)):
#|        if await pb_cancel(bot, {"id": b["creator_id"]}, b["id"]):
#|            u = await db.get_user(b["creator_id"]) or {"lang": "uk"}
#|            await vault.tell(bot, b["creator_id"], vault.L(u, f"⌛ Батл #{b['id']} закрито за часом, пета повернено в інвентар.", f"⌛ Батл #{b['id']} закрыт по времени, пет возвращён в инвентарь."))
#|
#|
#|async def loop(bot):
#|    while True:
#|        try:
#|            await asyncio.sleep(600)
#|            await sweep(bot)
#|        except asyncio.CancelledError:
#|            raise
#|        except Exception as e:
#|            log.warning("pets loop: %s", e)
#|
#|
#|# ───────────── адмінка ─────────────
#|async def admin_users(q="", limit=60, offset=0) -> list[dict]:
#|    sql = ("SELECT u.id, u.username, u.first_name, u.pl_name, u.banned, u.reg_done, u.reg_ts, u.muted_until, u.mute_reason, u.last_seen, w.card_no, COALESCE(w.bal,0) bal, "
#|           "(SELECT COUNT(*) FROM pet_items i WHERE i.user_id=u.id AND i.status IN ('owned','listed','battle','offered','wd')) pets "
#|           "FROM users u LEFT JOIN wallets w ON w.user_id=u.id WHERE 1=1")
#|    p = []
#|    q = (q or "").strip()
#|    if q:
#|        digits = "".join(ch for ch in q if ch.isdigit())
#|        sql += " AND (u.username LIKE ? OR u.first_name LIKE ? OR u.pl_name LIKE ? OR CAST(u.id AS TEXT)=?" + (" OR w.card_no=?" if len(digits) >= 12 else "") + ")"
#|        p += [f"%{q.lstrip('@')}%", f"%{q}%", f"%{q}%", q]
#|        if len(digits) >= 12:
#|            p.append(digits)
#|    rows = await db.fetchall(sql + " ORDER BY u.last_seen DESC LIMIT ? OFFSET ?", (*p, min(int(limit), 200), max(0, int(offset))))
#|    for r in rows:
#|        r["bal"] = U(r["bal"])
#|        r["muted"] = bool(r["muted_until"] == -1 or r["muted_until"] > db.now())
#|    return rows
#|
#|
#|async def admin_user(uid: int) -> dict | None:
#|    u = await db.get_user(uid)
#|    if not u:
#|        return None
#|    w = await vault.wallet(uid)
#|    return {"user": {k: u.get(k) for k in ("id", "username", "first_name", "pl_name", "banned", "reg_done", "reg_ts", "muted_until", "mute_reason", "last_seen", "joined", "roblox_nick")},
#|            "muted": muted(u), "card": w["card_no"], "bal": U(w["bal"]), "frozen": bool(w["frozen"]), "items": await inventory(uid), "hist": await vault.history(uid, 15),
#|            "battles": await pb_list(uid, "mine", limit=10)}
#|
#|
#|async def admin_find_card(card: str):
#|    d = "".join(ch for ch in str(card) if ch.isdigit())
#|    r = await db.fetchone("SELECT user_id FROM wallets WHERE card_no=?", (d,))
#|    return r["user_id"] if r else 0
#|
#|
#|async def admin_take(item_id: int) -> bool:
#|    async with _L:
#|        it = await db.fetchone("SELECT * FROM pet_items WHERE id=?", (int(item_id or 0),))
#|        if not it or it["status"] == "out":
#|            return False
#|        await db.execute("UPDATE pm_listings SET status='cancelled' WHERE item_id=? AND status='active'", (it["id"],))
#|        await db.execute("UPDATE pet_items SET status='out', updated=? WHERE id=?", (db.now(), it["id"]))
#|    return True
#|
#|
#|async def set_mute(uid: int, minutes: int, reason="") -> int:
#|    until = 0 if minutes == 0 else (-1 if minutes < 0 else db.now() + minutes * 60)
#|    await db.execute("UPDATE users SET muted_until=?, mute_reason=? WHERE id=?", (until, reason[:100], uid))
#|    return until
#|
#|
#|async def admin_overview() -> dict:
#|    f = lambda sql: db.fetchone(sql)
#|    users, regs = (await f("SELECT COUNT(*) c FROM users"))["c"], (await f("SELECT COUNT(*) c FROM users WHERE reg_done=1"))["c"]
#|    pets = (await f("SELECT COUNT(*) c FROM pet_items WHERE status IN ('owned','listed','battle','offered','wd')"))["c"]
#|    sold = await f("SELECT COUNT(*) c, COALESCE(SUM(price),0) s, COALESCE(SUM(fee),0) f FROM pm_listings WHERE status='sold'")
#|    bt = await f("SELECT COUNT(*) c FROM pb_battles WHERE status='done'")
#|    return {"users": users, "regs": regs, "pets": pets, "catalog": (await f("SELECT COUNT(*) c FROM pet_catalog WHERE active=1"))["c"], "sold_n": sold["c"], "sold_sum": U(sold["s"]),
#|            "fees": U(sold["f"]), "battles_done": bt["c"], "battles_open": (await f("SELECT COUNT(*) c FROM pb_battles WHERE status='open'"))["c"],
#|            "wd_open": (await f("SELECT COUNT(*) c FROM pet_wd WHERE status='new'"))["c"], "muted": (await f("SELECT COUNT(*) c FROM users WHERE muted_until=-1 OR muted_until>?" .replace("?", str(db.now()))))["c"]}
#|@@END
#|@@FILE shopbot/pets_api.py
#|"""HTTP-роути: реєстрація, інвентар петів, маркет, батли + адмін-API (каталог, гравці, мʼют, баланс за карткою)."""
#|import logging
#|
#|from aiohttp import web
#|
#|import config
#|import db
#|import engage
#|import pets
#|import vault
#|from arcade_api import body, j, to_int
#|
#|log = logging.getLogger("pets_api")
#|
#|
#|def err(code, status=200):
#|    return j({"ok": False, "error": code}, status)
#|
#|
#|async def rl(request, key="p", secs=0.4):
#|    if not engage.rl(request["user"]["id"], "pets:" + key, secs):
#|        return err("slow", 429)
#|    return None
#|
#|
#|async def fresh(request):
#|    return await db.get_user(request["user"]["id"])
#|
#|
#|def fees(s):
#|    return {"pm_fee": float(s.get("pm_fee", 4)), "pb_fee": float(s.get("pb_fee", 0)), "pet_wd_fee": float(s.get("pet_wd_fee", 0)),
#|            "pm_min": float(s.get("pm_min", 1)), "pm_max": float(s.get("pm_max", 100000)), "pb_min_money": float(s.get("pb_min_money", 1)),
#|            "pm_on": s.get("pm_on") == "1", "pb_on": s.get("pb_on") == "1"}
#|
#|
#|# ───────────── реєстрація ─────────────
#|async def api_reg_state(request):
#|    u = await fresh(request)
#|    return j({"ok": True, "registered": pets.registered(u), "name": u.get("pl_name") or "", "tg_name": u.get("first_name") or "", "lang": u.get("lang", "uk"),
#|              "required": (await db.setting("reg_required", "1")) == "1"})
#|
#|
#|async def api_reg_do(request):
#|    u, b = await fresh(request), await body(request)
#|    if (r := await rl(request, "reg", 1.0)):
#|        return r
#|    ok, e = await pets.register(u, str(b.get("name") or ""))
#|    return j({"ok": ok, "error": e})
#|
#|
#|# ───────────── гравець ─────────────
#|async def api_pets_state(request):
#|    u = await fresh(request)
#|    s = await db.settings()
#|    inv = await pets.inventory(u["id"])
#|    return j({"ok": True, "me": {"id": u["id"], "name": pets.display(u), "muted": pets.muted(u), "muted_until": u.get("muted_until", 0), "reason": u.get("mute_reason", "")},
#|              "inv": inv, "fees": fees(s), "wallet": await vault.wallet_public(u["id"]), "rarities": list(pets.RARITY),
#|              "catalog": await pets.cat_list(True)})
#|
#|
#|async def api_pets_market(request):
#|    u, q = request["user"], request.query
#|    return j({"ok": True, "items": await pets.pm_list(q.get("game", ""), q.get("q", ""), q.get("sort", "new"), to_int(q.get("limit"), 40), to_int(q.get("offset"), 0), u["id"],
#|                                                    float(q.get("pmin") or 0), float(q.get("pmax") or 0), q.get("rarity", "")),
#|              "mine": await pets.pm_mine(u["id"]), "history": await pets.pm_history(u["id"])})
#|
#|
#|async def api_pets_battles(request):
#|    u, q = request["user"], request.query
#|    scope = q.get("scope", "open")
#|    out = {"ok": True, "items": await pets.pb_list(u["id"], scope, q.get("game", ""), to_int(q.get("limit"), 40), to_int(q.get("offset"), 0))}
#|    if scope == "open":
#|        out["recent"] = await pets.pb_list(u["id"], "done", limit=8)
#|    return j(out)
#|
#|
#|async def api_pets_battle(request):
#|    d = await pets.pb_get(to_int(request.match_info["id"]), request["user"]["id"])
#|    return j({"ok": True, "battle": d}) if d else err("pb_gone", 404)
#|
#|
#|async def api_pets_do(request):
#|    u, b, bot = await fresh(request), await body(request), request.app["bot"]
#|    if (r := await rl(request, "do", 0.5)):
#|        return r
#|    a = str(b.get("a") or "")
#|    i = lambda k: to_int(b.get(k))
#|    if a == "sell":
#|        lid, e = await pets.pm_sell(u, i("item"), b.get("price"))
#|        return j({"ok": bool(lid), "error": e, "id": lid})
#|    if a == "unlist":
#|        return j({"ok": await pets.pm_cancel(u, i("id"))})
#|    if a == "buy":
#|        res, e = await pets.pm_buy(bot, u, i("id"))
#|        return j({"ok": bool(res), "error": e, "res": res})
#|    if a == "wd":
#|        wid, e = await pets.wd_request(bot, u, i("item"), str(b.get("nick") or ""))
#|        return j({"ok": bool(wid), "error": e})
#|    if a == "bt_create":
#|        bid, e = await pets.pb_create(bot, u, i("item"), i("want"), str(b.get("mode") or "fifty"), str(b.get("note") or ""))
#|        return j({"ok": bool(bid), "error": e, "id": bid})
#|    if a == "bt_cancel":
#|        return j({"ok": await pets.pb_cancel(bot, u, i("id"))})
#|    if a == "bt_offer":
#|        oid, e = await pets.pb_offer(bot, u, i("id"), str(b.get("kind") or ""), i("item"), b.get("amount"))
#|        return j({"ok": bool(oid), "error": e})
#|    if a == "bt_offer_cancel":
#|        return j({"ok": await pets.pb_offer_cancel(u, i("id"))})
#|    if a == "bt_reject":
#|        return j({"ok": await pets.pb_reject(bot, u, i("id"))})
#|    if a == "bt_accept":
#|        res, e = await pets.pb_accept(bot, u, i("id"))
#|        return j({"ok": bool(res), "error": e, "res": res})
#|    if a == "rename":
#|        ok, e = await pets.rename(u, str(b.get("name") or ""))
#|        return j({"ok": ok, "error": e})
#|    return err("bad", 400)
#|
#|
#|async def api_card_lookup(request):
#|    r = await vault.card_lookup(request.query.get("card", ""))
#|    return j({"ok": bool(r), "to": r})
#|
#|
#|# ───────────── адмін ─────────────
#|async def adm_overview(request):
#|    return j({"ok": True, **await pets.admin_overview()})
#|
#|
#|async def adm_cat(request):
#|    return j({"ok": True, "items": await pets.cat_list(False, request.query.get("game", ""), request.query.get("q", "")), "rarities": list(pets.RARITY)})
#|
#|
#|async def adm_cat_save(request):
#|    b = await body(request)
#|    cid, e = await pets.cat_save(b)
#|    return j({"ok": bool(cid), "error": e, "id": cid})
#|
#|
#|async def adm_cat_del(request):
#|    b = await body(request)
#|    return j({"ok": True, "res": await pets.cat_delete(to_int(b.get("id")))})
#|
#|
#|async def adm_users(request):
#|    q = request.query
#|    return j({"ok": True, "items": await pets.admin_users(q.get("q", ""), to_int(q.get("limit"), 60), to_int(q.get("offset"), 0))})
#|
#|
#|async def adm_user(request):
#|    d = await pets.admin_user(to_int(request.match_info["id"]))
#|    return j({"ok": True, **d}) if d else err("nouser", 404)
#|
#|
#|async def adm_do(request):
#|    b, bot, admin = await body(request), request.app["bot"], request["user"]["id"]
#|    a = str(b.get("a") or "")
#|    uid = to_int(b.get("uid"))
#|    if b.get("card"):
#|        uid = await pets.admin_find_card(str(b.get("card")))
#|    if a in ("give_pet", "money", "mute", "ban", "unban", "msg") and not (uid and await db.get_user(uid)):
#|        return err("nouser")
#|    if a == "give_pet":
#|        ids = await pets.give(uid, to_int(b.get("cat")), to_int(b.get("n"), 1), {k: b.get(k) for k in ("fly", "ride", "neon", "mega")}, "admin")
#|        if ids:
#|            c = await pets.cat_get(to_int(b.get("cat")))
#|            u = await db.get_user(uid)
#|            await vault.tell(bot, uid, vault.L(u, f"🎁 Тобі додано {len(ids)}× <b>{c['name']}</b> в інвентар!", f"🎁 Тебе добавлено {len(ids)}× <b>{c['name']}</b> в инвентарь!"))
#|        await db.log(admin, "give_pet", f"{uid} cat{b.get('cat')} x{len(ids)}")
#|        return j({"ok": bool(ids), "ids": ids})
#|    if a == "take_item":
#|        await db.log(admin, "take_item", str(b.get("item")))
#|        return j({"ok": await pets.admin_take(to_int(b.get("item")))})
#|    if a == "money":
#|        amt = float(b.get("amount") or 0)
#|        ok = await vault.admin_adjust(uid, amt, str(b.get("note") or "")[:80])
#|        if ok and amt > 0:
#|            u = await db.get_user(uid)
#|            await vault.tell(bot, uid, vault.L(u, f"💳 На твою карту зараховано <b>{vault.fm(vault.K(amt))}</b>", f"💳 На твою карту зачислено <b>{vault.fm(vault.K(amt))}</b>"))
#|        await db.log(admin, "money", f"{uid} {amt}")
#|        return j({"ok": ok, "uid": uid, "name": await pets.name_of(uid)})
#|    if a == "mute":
#|        until = await pets.set_mute(uid, to_int(b.get("minutes")), str(b.get("reason") or ""))
#|        u = await db.get_user(uid)
#|        if until:
#|            await vault.tell(bot, uid, vault.L(u, "🔇 Тебе замучено: торгівля, батли й перекази недоступні." + (f"\nПричина: {b.get('reason')}" if b.get("reason") else ""),
#|                                               "🔇 Тебя замутили: торговля, батлы и переводы недоступны." + (f"\nПричина: {b.get('reason')}" if b.get("reason") else "")))
#|        await db.log(admin, "mute", f"{uid} {b.get('minutes')}")
#|        return j({"ok": True, "until": until})
#|    if a in ("ban", "unban"):
#|        if uid == config.ADMIN_ID:
#|            return err("bad")
#|        await db.set_banned(uid, a == "ban")
#|        await db.log(admin, a, str(uid))
#|        return j({"ok": True})
#|    if a == "msg":
#|        await vault.tell(bot, uid, str(b.get("text") or "")[:1500])
#|        return j({"ok": True})
#|    if a == "cancel_battle":
#|        return j({"ok": await pets.pb_cancel(bot, {"id": 0}, to_int(b.get("id")), force=True)})
#|    if a == "cancel_listing":
#|        return j({"ok": await pets.pm_cancel({"id": 0}, to_int(b.get("id")), force=True)})
#|    if a == "wd":
#|        return j({"ok": await pets.pet_wd_resolve(bot, to_int(b.get("id")), b.get("act") == "ok")})
#|    return err("bad", 400)
#|
#|
#|async def adm_lists(request):
#|    k = request.query.get("k", "")
#|    if k == "battles":
#|        return j({"ok": True, "items": await pets.pb_list(0, request.query.get("scope", "open"), limit=60)})
#|    if k == "market":
#|        return j({"ok": True, "items": await pets.pm_list(limit=80)})
#|    if k == "wd":
#|        rows = await db.fetchall("SELECT w.*, c.name, c.photo, COALESCE(NULLIF(u.pl_name,''),u.first_name) uname FROM pet_wd w JOIN pet_items i ON i.id=w.item_id JOIN pet_catalog c ON c.id=i.cat_id "
#|                                 "LEFT JOIN users u ON u.id=w.user_id WHERE w.status='new' ORDER BY w.id DESC LIMIT 60")
#|        return j({"ok": True, "items": rows})
#|    return err("bad", 400)
#|
#|
#|def register(r: web.UrlDispatcher):
#|    r.add_get("/api/reg/state", api_reg_state)
#|    r.add_post("/api/reg/do", api_reg_do)
#|    r.add_get("/api/pets/state", api_pets_state)
#|    r.add_get("/api/pets/market", api_pets_market)
#|    r.add_get("/api/pets/battles", api_pets_battles)
#|    r.add_get("/api/pets/battle/{id}", api_pets_battle)
#|    r.add_post("/api/pets/do", api_pets_do)
#|    r.add_get("/api/card/lookup", api_card_lookup)
#|    r.add_get("/api/admin/p/overview", adm_overview)
#|    r.add_get("/api/admin/p/cat", adm_cat)
#|    r.add_post("/api/admin/p/cat", adm_cat_save)
#|    r.add_post("/api/admin/p/cat/del", adm_cat_del)
#|    r.add_get("/api/admin/p/users", adm_users)
#|    r.add_get("/api/admin/p/user/{id}", adm_user)
#|    r.add_post("/api/admin/p/do", adm_do)
#|    r.add_get("/api/admin/p/list", adm_lists)
#|@@END
#|@@FILE shopbot/pets_bot.py
#|"""Бот: обовʼязкова реєстрація (нік Roblox) + кнопки адміна для виведення петів."""
#|from aiogram import F, Router
#|from aiogram.exceptions import TelegramBadRequest
#|from aiogram.filters import StateFilter
#|from aiogram.fsm.context import FSMContext
#|from aiogram.fsm.state import State, StatesGroup
#|from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
#|
#|import config
#|import db
#|import pets
#|from services import esc
#|
#|router = Router()
#|admin = Router()
#|admin.message.filter(F.from_user.id == config.ADMIN_ID)
#|admin.callback_query.filter(F.from_user.id == config.ADMIN_ID)
#|
#|
#|class Reg(StatesGroup):
#|    nick = State()
#|
#|
#|ERR = {"reg_name": ("❗ Нік: 3–20 символів, лише англійські літери, цифри та _", "❗ Ник: 3–20 символов, только английские буквы, цифры и _"),
#|       "reg_taken": ("❗ Цей нік уже зайнятий. Введи інший.", "❗ Этот ник уже занят. Введи другой.")}
#|
#|
#|def _kb(rows):
#|    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(**b) for b in row] for row in rows])
#|
#|
#|async def reg_screen(ev, user):
#|    ru = user.get("lang") == "ru"
#|    text = ("📝 <b>Реєстрація</b>\n\nЩоб користуватися магазином, маркетом, батлами та карткою, створи профіль — вкажи свій <b>нік у Roblox</b>. "
#|            "Саме його бачитимуть інші гравці.") if not ru else ("📝 <b>Регистрация</b>\n\nЧтобы пользоваться магазином, маркетом, батлами и картой, создай профиль — укажи свой <b>ник в Roblox</b>. "
#|                                                               "Именно его будут видеть другие игроки.")
#|    rows = [[{"text": "✍️ Ввести нік" if not ru else "✍️ Ввести ник", "callback_data": "reg:start"}]]
#|    if config.WEBAPP_URL:
#|        rows.append([{"text": "📱 Відкрити Mini App" if not ru else "📱 Открыть Mini App", "web_app": WebAppInfo(url=config.WEBAPP_URL + "/")}])
#|    msg = ev.message if isinstance(ev, CallbackQuery) else ev
#|    try:
#|        if isinstance(ev, CallbackQuery) and not (msg.photo or msg.document):
#|            await msg.edit_text(text, reply_markup=_kb(rows))
#|        else:
#|            await msg.answer(text, reply_markup=_kb(rows))
#|    except TelegramBadRequest:
#|        await msg.answer(text, reply_markup=_kb(rows))
#|    if isinstance(ev, CallbackQuery):
#|        try:
#|            await ev.answer()
#|        except TelegramBadRequest:
#|            pass
#|
#|
#|@router.callback_query(F.data == "reg:start")
#|async def reg_start(c: CallbackQuery, user: dict, state: FSMContext):
#|    await state.set_state(Reg.nick)
#|    await c.message.answer("✍️ Напиши свій нік у Roblox (3–20 символів):" if user.get("lang") != "ru" else "✍️ Напиши свой ник в Roblox (3–20 символов):")
#|    await c.answer()
#|
#|
#|@router.message(StateFilter(Reg.nick), F.text)
#|async def reg_nick(m: Message, user: dict, state: FSMContext):
#|    ok, e = await pets.register(user, m.text)
#|    if not ok:
#|        i = 1 if user.get("lang") == "ru" else 0
#|        await m.answer(ERR[e][i])
#|        return
#|    await state.clear()
#|    ru = user.get("lang") == "ru"
#|    await m.answer(("✅ Готово! Ласкаво просимо, <b>%s</b>. Тобі створено віртуальну картку." if not ru else "✅ Готово! Добро пожаловать, <b>%s</b>. Тебе создана виртуальная карта.") % esc(m.text.strip()),
#|                   reply_markup=_kb([[{"text": "🏠 Меню" if not ru else "🏠 Меню", "callback_data": "menu"}]]))
#|
#|
#|@admin.callback_query(F.data.startswith("pw:"))
#|async def pet_wd(c: CallbackQuery):
#|    _, act, wid = c.data.split(":")
#|    ok = await pets.pet_wd_resolve(c.bot, int(wid), act == "ok")
#|    if ok:
#|        try:
#|            await c.message.edit_text(c.message.html_text + ("\n\n✅ Передано" if act == "ok" else "\n\n↩️ Повернуто в інвентар"), reply_markup=None)
#|        except TelegramBadRequest:
#|            pass
#|    await c.answer("Готово" if ok else "Вже оброблено")
#|@@END
#|@@FILE shopbot/webapp/admin2.css
#|/* Адмінка 2.0 — сучасний вигляд */
#|.adm-top { background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 85%, #fff0), color-mix(in srgb, var(--accent2, var(--accent)) 70%, #fff0)) !important; box-shadow: 0 10px 30px -12px #0006; }
#|.adm-top h1 { font-size: 17px !important; }
#|.pills { display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; padding: 2px 0 4px; scroll-snap-type: x proximity; } .pills::-webkit-scrollbar { display: none; }
#|.pills .pill { flex: 0 0 auto; scroll-snap-align: center; transition: transform .2s, box-shadow .2s; } .pills .pill:active { transform: scale(.94); }
#|.pills .pill.on { box-shadow: 0 6px 16px -4px #0006; transform: translateY(-1px); }
#|.pills .pill.pnew:not(.on) { background: color-mix(in srgb, var(--ink) 14%, transparent); }
#|.wrap { animation: apin .35s cubic-bezier(.22, 1, .36, 1) both; } @keyframes apin { from { opacity: 0; transform: translateY(10px); } }
#|@media (min-width: 900px) { .wrap { max-width: 1040px !important; } .ap-grid { grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)) !important; } .kpis { grid-template-columns: repeat(3, 1fr) !important; } }
#|.ap-hero { padding: 18px 18px 16px; margin-bottom: 12px; border-radius: 24px; color: #fff; background: radial-gradient(circle at 15% 0, #ffb02055, transparent 55%), linear-gradient(135deg, #2b1760, #0f0a2a); box-shadow: 0 18px 40px -16px #2b1760aa; position: relative; overflow: hidden; }
#|.ap-hero::after { content: ''; position: absolute; right: -30px; top: -30px; width: 130px; height: 130px; border-radius: 50%; background: radial-gradient(#ff4d8d66, transparent 70%); }
#|.ap-hero h2 { margin: 0 0 4px; font-size: 19px; } .ap-hero p { margin: 0; font-size: 12.5px; opacity: .8; }
#|.ap-kpis .kpi { position: relative; overflow: hidden; border: 1px solid var(--line); transition: transform .2s; } .ap-kpis .kpi:hover { transform: translateY(-2px); }
#|.kpi.hot { background: linear-gradient(135deg, #ff7a18, #ff2d55); color: #fff; } .kpi.hot span { color: #fff9; } .kpi.gold { background: linear-gradient(135deg, #ffe27a, #f2a516); color: #3a2100; } .kpi.gold span { color: #3a2100aa; }
#|.ap-actions { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; margin: 12px 0; }
#|.ap-btn { min-height: 44px; padding: 0 16px; border-radius: 14px; font-weight: 800; font-size: 13.5px; background: var(--card); border: 1.5px solid var(--line); color: inherit; box-shadow: var(--shadow); transition: transform .15s, box-shadow .2s; } .ap-btn:active { transform: scale(.96); }
#|.ap-btn.solid { background: linear-gradient(135deg, var(--accent), var(--accent2, var(--accent))); color: var(--ink); border: 0; } .ap-btn.danger { background: #ff3b30; color: #fff; border: 0; } .ap-btn.wide { display: block; width: 100%; margin-top: 10px; } .ap-btn:disabled { opacity: .45; }
#|.ap-h { margin: 18px 2px 8px; font-size: 14px; } .ap-muted { font-size: 12px; opacity: .65; margin: 3px 0; }
#|.ap-card, .ap-cardbox { padding: 14px; border-radius: 20px; background: var(--card); box-shadow: var(--shadow); border: 1px solid var(--line); }
#|.ap-in { display: block; margin: 9px 0; } .ap-in span { display: block; font-size: 12px; font-weight: 700; opacity: .7; margin-bottom: 5px; } .ap-in .input, .ap-in .select { width: 100%; }
#|.ap-sw { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 2px; font-size: 13.5px; font-weight: 700; border-bottom: 1px solid var(--line); } .ap-sw input { width: 22px; height: 22px; accent-color: #ff9f0a; }
#|.ap-two { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 8px 0; } .ap-bar { display: flex; gap: 8px; margin-bottom: 10px; } .ap-bar .input { flex: 1; min-width: 0; }
#|.ap-seg { display: flex; gap: 6px; margin-bottom: 10px; overflow-x: auto; } .ap-seg button, .ap-chips button { flex: 0 0 auto; height: 36px; padding: 0 13px; border-radius: 999px; font-weight: 800; font-size: 12.5px; background: var(--card); border: 1.5px solid var(--line); } .ap-seg button.on { background: var(--ink); color: var(--accent); border-color: var(--ink); }
#|.ap-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; } .ap-chips button:active { transform: scale(.94); }
#|.ap-note { padding: 10px 12px; border-radius: 14px; background: color-mix(in srgb, var(--accent) 22%, transparent); font-size: 12.5px; margin-bottom: 10px; } .ap-warn { margin: 10px 0; padding: 10px 12px; border-radius: 14px; background: #ff3b3022; border: 1px solid #ff3b3066; font-weight: 700; font-size: 13px; }
#|.ap-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 10px; }
#|.ap-tile { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 10px 8px; border-radius: 18px; background: linear-gradient(180deg, color-mix(in srgb, var(--rc) 18%, var(--card)), var(--card)); border: 1.5px solid color-mix(in srgb, var(--rc) 55%, transparent); text-align: center; transition: transform .2s, box-shadow .2s; } .ap-tile:hover { transform: translateY(-3px); box-shadow: 0 12px 26px -10px var(--rc); } .ap-tile.off { opacity: .45; }
#|.ap-tile b { font-size: 12.5px; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .ap-tile span { font-size: 11px; opacity: .7; } .ap-tile em { font-style: normal; font-size: 10px; font-weight: 800; color: var(--rc); }
#|.ap-th { width: 100%; aspect-ratio: 1; border-radius: 14px; display: grid; place-items: center; font-size: 34px; overflow: hidden; background: radial-gradient(circle at 50% 35%, color-mix(in srgb, var(--rc, #999) 30%, transparent), #0002); } .ap-th img { width: 88%; height: 88%; object-fit: contain; } .ap-th.sm { width: 46px; height: 46px; flex: none; font-size: 22px; } .ap-th.lg { width: 92px; height: 92px; flex: none; }
#|.ap-upl { display: flex; gap: 12px; align-items: center; margin-bottom: 8px; }
#|.ap-user { display: flex; align-items: center; gap: 12px; width: 100%; padding: 11px; margin-bottom: 8px; border-radius: 18px; text-align: left; background: var(--card); box-shadow: var(--shadow); border: 1px solid var(--line); transition: transform .15s; } .ap-user:active { transform: scale(.985); } .ap-user.ban { opacity: .55; }
#|.av { width: 44px; height: 44px; flex: none; border-radius: 50%; display: grid; place-items: center; font-weight: 900; font-size: 18px; background: linear-gradient(135deg, #7c4dff, #ff4d8d); color: #fff; } .av.lg { width: 58px; height: 58px; font-size: 24px; }
#|.ap-user .mid { flex: 1; min-width: 0; } .ap-user .mid b { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .ap-user .mid i { font-style: normal; opacity: .6; font-weight: 600; } .ap-user .mid span { display: block; font-size: 11.5px; opacity: .65; }
#|.ap-user .rt { text-align: right; display: flex; flex-direction: column; gap: 3px; align-items: flex-end; } .ap-user em { font-style: normal; font-size: 9.5px; font-weight: 900; padding: 2px 7px; border-radius: 999px; color: #fff; } .ap-user em.b { background: #ff3b30; } .ap-user em.m { background: #ff9f0a; }
#|.ap-uh { display: flex; gap: 12px; align-items: center; margin-bottom: 10px; } .ap-uh h2 { margin: 0; }
#|.ap-cardbox { display: flex; gap: 16px; align-items: center; background: linear-gradient(135deg, #2b1760, #0f0a2a); color: #fff; } .ap-cardbox div { flex: 1; } .ap-cardbox small { display: block; font-size: 9.5px; opacity: .6; letter-spacing: 1px; } .ap-cardbox b { font-family: ui-monospace, monospace; font-size: 14px; }
#|.ap-mini { width: 38px; height: 38px; flex: none; border-radius: 12px; font-weight: 800; background: var(--card); border: 1.5px solid var(--line); } .ap-mini.ok { background: #34c759; color: #fff; border: 0; } .ap-mini.danger { background: #ff3b30; color: #fff; border: 0; }
#|.ap-flags { display: flex; gap: 6px; align-items: center; } .ap-flags label { position: relative; } .ap-flags input { position: absolute; opacity: 0; } .ap-flags span { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 10px; font-weight: 900; border: 1.5px solid var(--line); background: var(--card); } .ap-flags input:checked + span { background: var(--ink); color: var(--accent); }
#|.ap-row { display: flex; align-items: center; gap: 10px; padding: 8px; margin: 6px 0; border-radius: 16px; background: var(--card); border: 1px solid var(--line); } .ap-row .mid { flex: 1; min-width: 0; } .ap-row .mid b { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .ap-row .mid i { font-style: normal; opacity: .6; } .ap-row .mid span { font-size: 11.5px; opacity: .65; } .ap-row.big { padding: 10px; }
#|.ap-line { display: flex; justify-content: space-between; gap: 8px; padding: 6px 2px; font-size: 12.5px; border-bottom: 1px dashed var(--line); } .ap-line i { opacity: .55; font-style: normal; } .g { color: #1f9d55; } .r { color: #e0352b; }
#|.ap-who { min-height: 22px; margin: 4px 2px 8px; font-size: 13px; }
#|@@END
#|@@FILE shopbot/webapp/admin_p.js
#|/* Адмінка 2.0: центр, каталог петів, гравці (пет/гроші/мʼют/бан), поповнення за карткою, батли, маркет, виведення */
#|(() => {
#|  'use strict';
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const dt = ts => ts ? new Date(ts * 1000).toLocaleString('uk-UA', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : '—';
#|  const hdr = () => ({ 'X-Init-Data': tg ? tg.initData : '' });
#|  async function api(path, body) {
#|    const o = { headers: hdr() };
#|    if (body !== undefined) { o.method = 'POST'; o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
#|    const r = await fetch('/api/admin/' + path, o);
#|    return r.json().catch(() => ({}));
#|  }
#|  const toast = m => { const el = $('#toast'); if (!el) return; el.textContent = m; el.classList.add('show'); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.remove('show'), 2200); };
#|  const sheet = html => { $('#sheetBody').innerHTML = `<div class="grab"></div>${html}`; $('#sheet').classList.remove('hidden'); };
#|  const close = () => $('#sheet').classList.add('hidden');
#|  const ask = m => (tg && tg.showConfirm) ? new Promise(r => tg.showConfirm(m, r)) : Promise.resolve(confirm(m));
#|  const main = $('#main');
#|  const RAR = ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary', 'godly', 'ancient', 'unique', 'vintage'];
#|  const RC = { common: '#9aa3b2', uncommon: '#5ad17a', rare: '#4aa3ff', ultra_rare: '#b46bff', legendary: '#ffb020', godly: '#ff4d6d', ancient: '#22e6c8', unique: '#ff7ad9', vintage: '#d9b38c' };
#|  const thumb = (p, cls = '') => `<div class="ap-th ${cls}" style="--rc:${RC[p.rarity] || '#999'}">${p.photo ? `<img loading="lazy" alt="" src="${esc(p.photo)}">` : '🐾'}</div>`;
#|
#|  const TABS = [['p_dash', '🏠 Центр'], ['p_users', '👥 Гравці'], ['p_cat', '🐾 Каталог петів'], ['p_card', '💳 На картку'], ['p_bt', '⚔️ Батли'], ['p_mk', '🏪 Маркет петів'], ['p_wd', '📤 Виведення']];
#|  const tabsEl = $('#tabs');
#|  // прибираємо старий апгрейдер, додаємо нові вкладки першими
#|  const oldUpg = tabsEl.querySelector('[data-tab="upg"]'); if (oldUpg) oldUpg.remove();
#|  tabsEl.insertAdjacentHTML('afterbegin', TABS.map(([k, l]) => `<button class="pill pnew" data-tab="${k}">${l}</button>`).join(''));
#|  const SEC = { p_dash: dash, p_users: users, p_cat: catalog, p_card: cardTop, p_bt: battles, p_mk: market, p_wd: withdrawals };
#|  tabsEl.addEventListener('click', e => {
#|    const b = e.target.closest('[data-tab]'); if (!b || !SEC[b.dataset.tab]) return;
#|    e.stopImmediatePropagation(); e.preventDefault();
#|    $$('#tabs .pill').forEach(x => x.classList.toggle('on', x === b));
#|    main.innerHTML = '<div class="skel"></div>'; window.scrollTo({ top: 0 }); b.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
#|    SEC[b.dataset.tab]();
#|  }, true);
#|
#|  // ───────── центр ─────────
#|  const SET = [['pm_on', 'Маркет петів увімкнено', 'bool'], ['pm_fee', 'Комісія маркету, %', 'num'], ['pm_min', 'Мін. ціна', 'num'], ['pm_max', 'Макс. ціна', 'num'], ['pm_max_listings', 'Макс. лотів на гравця', 'num'],
#|    ['pb_on', 'Батли увімкнено', 'bool'], ['pb_fee', 'Комісія батлу з грошової ставки, %', 'num'], ['pb_max_open', 'Макс. відкритих батлів на гравця', 'num'], ['pb_max_offers', 'Макс. пропозицій у батлі', 'num'],
#|    ['pb_min_money', 'Мін. грошова ставка', 'num'], ['pb_expire_hours', 'Автоскасування батлу через, год (0 = ні)', 'num'], ['pet_wd_fee', 'Комісія виведення пета в гру, %', 'num'], ['reg_required', 'Обовʼязкова реєстрація', 'bool']];
#|  async function dash() {
#|    const [o, s] = await Promise.all([api('p/overview'), api('settings')]);
#|    const k = (v, l, c = '') => `<div class="kpi ${c}"><b>${v}</b><span>${l}</span></div>`;
#|    main.innerHTML = `<div class="ap-hero"><h2>Центр керування</h2><p>Гравці, пети, маркет, батли — все в одному місці</p></div>
#|      <div class="kpis ap-kpis">${k(o.regs + ' / ' + o.users, 'Зареєстровано / усього')}${k(o.pets, 'Петів у гравців')}${k(o.catalog, 'Петів у каталозі')}${k(o.battles_open, 'Відкритих батлів', 'hot')}${k(o.battles_done, 'Завершених батлів')}
#|        ${k(o.sold_n + ' · ' + fmt(o.sold_sum), 'Продажів · обіг')}${k(fmt(o.fees), 'Твоя комісія 💰', 'gold')}${k(o.wd_open, 'Виведення в черзі', o.wd_open ? 'hot' : '')}${k(o.muted, 'У муті')}</div>
#|      <div class="ap-actions"><button class="ap-btn" data-go="p_users">👥 Гравці</button><button class="ap-btn" data-go="p_card">💳 Закинути на картку</button><button class="ap-btn" data-go="p_cat">➕ Новий пет</button></div>
#|      <h3 class="ap-h">⚙️ Налаштування</h3><div class="ap-card" id="apSet">${SET.map(([key, l, t]) => t === 'bool'
#|        ? `<label class="ap-sw"><span>${l}</span><input type="checkbox" data-k="${key}" ${s[key] === '1' ? 'checked' : ''}></label>`
#|        : `<label class="ap-in"><span>${l}</span><input type="number" step="any" data-k="${key}" value="${esc(s[key] ?? '')}"></label>`).join('')}
#|        <button class="ap-btn solid" id="apSave">💾 Зберегти</button></div>`;
#|    $$('[data-go]').forEach(b => b.onclick = () => $(`#tabs [data-tab="${b.dataset.go}"]`).click());
#|    $('#apSave').onclick = async () => {
#|      const values = {}; $$('#apSet [data-k]').forEach(i => { values[i.dataset.k] = i.type === 'checkbox' ? (i.checked ? '1' : '0') : String(i.value); });
#|      const r = await api('settings', { values }); toast(r.ok ? 'Збережено ✅' : 'Помилка');
#|    };
#|  }
#|
#|  // ───────── каталог ─────────
#|  let CAT = { game: '', q: '' }, CATL = [];
#|  async function catalog() {
#|    const r = await api(`p/cat?game=${CAT.game}&q=${encodeURIComponent(CAT.q)}`); CATL = r.items || [];
#|    main.innerHTML = `<div class="ap-bar"><input class="input" id="cq" placeholder="🔎 Пошук пета" value="${esc(CAT.q)}"><button class="ap-btn solid" id="cNew">➕ Додати</button></div>
#|      <div class="ap-seg">${[['', '🌐 Усі'], ['adopt', '🐾 Adopt Me'], ['mm2', '🔪 MM2']].map(([k, n]) => `<button data-g="${k}" class="${CAT.game === k ? 'on' : ''}">${n}</button>`).join('')}</div>
#|      <div class="ap-note">Тут ти один раз додаєш пета з фото й ціною — гравці вибирають лише з цього каталогу й не можуть ставити свої фото.</div>
#|      <div class="ap-grid">${CATL.map(p => `<button class="ap-tile ${p.active ? '' : 'off'}" data-id="${p.id}" style="--rc:${RC[p.rarity]}">${thumb(p)}<b>${esc(p.name)}</b><span>${fmt(p.value)} · ${p.rarity.replace('_', ' ')}</span><em>${p.game === 'mm2' ? 'MM2' : 'Adopt'}${p.active ? '' : ' · сховано'}</em></button>`).join('') || '<div class="empty">Каталог порожній — додай першого пета 🐾</div>'}</div>`;
#|    $('#cNew').onclick = () => catEdit({});
#|    $$('[data-g]').forEach(b => b.onclick = () => { CAT.game = b.dataset.g; catalog(); });
#|    $$('.ap-tile').forEach(b => b.onclick = () => catEdit(CATL.find(p => p.id === +b.dataset.id)));
#|    let tm; $('#cq').addEventListener('input', e => { CAT.q = e.target.value; clearTimeout(tm); tm = setTimeout(catalog, 350); });
#|  }
#|  function catEdit(p) {
#|    sheet(`<h2>${p.id ? '✏️ Редагувати пета' : '➕ Новий пет'}</h2>
#|      <div class="ap-upl"><div class="ap-th lg" id="cPrev">${p.photo ? `<img alt="" src="${esc(p.photo)}">` : '🐾'}</div><div><input type="file" id="cFile" accept="image/*" hidden><button class="ap-btn" id="cPick">📷 Завантажити фото</button><div class="ap-muted">PNG з прозорим фоном виглядає найкраще</div></div></div>
#|      <label class="ap-in"><span>Назва</span><input class="input" id="cName" maxlength="60" value="${esc(p.name || '')}" placeholder="Shadow Dragon"></label>
#|      <div class="ap-two"><label class="ap-in"><span>Гра</span><select class="select" id="cGame"><option value="adopt">🐾 Adopt Me</option><option value="mm2">🔪 MM2</option></select></label>
#|        <label class="ap-in"><span>Рідкість</span><select class="select" id="cRar">${RAR.map(r => `<option value="${r}">${r.replace('_', ' ')}</option>`).join('')}</select></label></div>
#|      <div class="ap-two"><label class="ap-in"><span>Орієнтовна ціна (₴)</span><input class="input" id="cVal" type="number" step="any" value="${p.value || ''}"></label>
#|        <label class="ap-in"><span>Порядок (більше = вище)</span><input class="input" id="cSort" type="number" value="${p.sort || 0}"></label></div>
#|      <label class="ap-sw"><span>Показувати гравцям</span><input type="checkbox" id="cAct" ${p.active === 0 ? '' : 'checked'}></label>
#|      <button class="ap-btn solid wide" id="cSave">💾 Зберегти</button>${p.id ? '<button class="ap-btn danger wide" id="cDel">🗑 Видалити</button>' : ''}`);
#|    $('#cGame').value = p.game || 'adopt'; $('#cRar').value = p.rarity || 'common';
#|    let photo = p.photo || '';
#|    $('#cPick').onclick = () => $('#cFile').click();
#|    $('#cFile').onchange = async e => {
#|      const f = e.target.files[0]; if (!f) return; const fd = new FormData(); fd.append('file', f);
#|      const r = await (await fetch('/api/admin/upload', { method: 'POST', headers: hdr(), body: fd })).json().catch(() => ({}));
#|      if (r.ok) { photo = r.url; $('#cPrev').innerHTML = `<img alt="" src="${esc(photo)}">`; } else toast('Помилка завантаження');
#|    };
#|    $('#cSave').onclick = async () => {
#|      const r = await api('p/cat', { id: p.id || 0, name: $('#cName').value, game: $('#cGame').value, rarity: $('#cRar').value, value: $('#cVal').value, sort: $('#cSort').value, active: $('#cAct').checked ? 1 : 0, photo });
#|      if (!r.ok) return toast('Вкажи назву'); close(); toast('Збережено ✅'); catalog();
#|    };
#|    if (p.id) $('#cDel').onclick = async () => { if (!await ask('Видалити пета з каталогу? Якщо він є у гравців — його лише сховають.')) return; const r = await api('p/cat/del', { id: p.id }); close(); toast(r.res === 'hidden' ? 'Сховано (є у гравців)' : 'Видалено'); catalog(); };
#|  }
#|
#|  // ───────── гравці ─────────
#|  let UQ = '';
#|  async function users() {
#|    const r = await api(`p/users?q=${encodeURIComponent(UQ)}&limit=80`);
#|    main.innerHTML = `<div class="ap-bar"><input class="input" id="uq" placeholder="🔎 Нік, @юзер, ID або номер картки" value="${esc(UQ)}"></div>
#|      ${(r.items || []).map(u => `<button class="ap-user ${u.banned ? 'ban' : ''}" data-id="${u.id}"><div class="av">${esc((u.pl_name || u.first_name || '?')[0].toUpperCase())}</div>
#|        <div class="mid"><b>${esc(u.pl_name || u.first_name || '—')} ${u.username ? '<i>@' + esc(u.username) + '</i>' : ''}</b><span>ID ${u.id} · ${u.card_no ? '💳 ' + u.card_no.replace(/(.{4})/g, '$1 ').trim() : ''}</span>
#|        <span>${u.reg_done ? '✅' : '⏳ не зареєстр.'} · 🐾 ${u.pets} · було ${dt(u.last_seen)}</span></div>
#|        <div class="rt"><b>${fmt(u.bal)} ₴</b>${u.banned ? '<em class="b">БАН</em>' : ''}${u.muted ? '<em class="m">МУТ</em>' : ''}</div></button>`).join('') || '<div class="empty">Нікого не знайдено</div>'}`;
#|    let tm; $('#uq').addEventListener('input', e => { UQ = e.target.value; clearTimeout(tm); tm = setTimeout(users, 350); });
#|    $$('.ap-user').forEach(b => b.onclick = () => userOpen(+b.dataset.id));
#|  }
#|  async function userOpen(id) {
#|    const [d, c] = await Promise.all([api('p/user/' + id), api('p/cat')]);
#|    if (!d.ok) return toast('Не знайдено');
#|    const u = d.user, name = u.pl_name || u.first_name || id, cat = c.items.filter(x => x.active);
#|    sheet(`<div class="ap-uh"><div class="av lg">${esc(String(name)[0].toUpperCase())}</div><div><h2>${esc(name)}</h2><div class="ap-muted">ID ${u.id} ${u.username ? '· @' + esc(u.username) : ''} · Roblox: ${esc(u.roblox_nick || '—')}</div>
#|      <div class="ap-muted">Реєстрація: ${u.reg_done ? dt(u.reg_ts) : 'ні'} · бачили ${dt(u.last_seen)}</div></div></div>
#|      <div class="ap-cardbox"><div><small>КАРТКА</small><b>${d.card.replace(/(.{4})/g, '$1 ').trim()}</b></div><div><small>БАЛАНС</small><b>${fmt(d.bal)} ₴</b></div><button class="ap-mini" id="uCopy">📋</button></div>
#|      ${d.muted ? `<div class="ap-warn">🔇 У муті ${u.muted_until === -1 ? 'назавжди' : 'до ' + dt(u.muted_until)} ${u.mute_reason ? '· ' + esc(u.mute_reason) : ''}</div>` : ''}${u.banned ? '<div class="ap-warn">⛔ Забанений</div>' : ''}
#|      <h3 class="ap-h">💰 Гроші</h3><div class="ap-two"><input class="input" id="uAmt" type="number" step="any" placeholder="Сума (мінус = забрати)"><input class="input" id="uNote" placeholder="Нотатка"></div>
#|      <div class="ap-chips">${[50, 100, 200, 500, 1000].map(v => `<button data-q="${v}">+${v}</button>`).join('')}</div><button class="ap-btn solid wide" id="uMoney">💳 Зарахувати / списати</button>
#|      <h3 class="ap-h">🐾 Додати пета</h3><select class="select" id="uCat">${cat.map(p => `<option value="${p.id}">${esc(p.name)} (${fmt(p.value)} ₴)</option>`).join('')}</select>
#|      <div class="ap-two"><input class="input" id="uN" type="number" min="1" max="50" value="1"><div class="ap-flags">${[['mega', 'M'], ['neon', 'N'], ['fly', 'F'], ['ride', 'R']].map(([k, l]) => `<label><input type="checkbox" data-f="${k}"><span>${l}</span></label>`).join('')}</div></div>
#|      <button class="ap-btn solid wide" id="uPet">🎁 Видати пета</button>
#|      <h3 class="ap-h">🎒 Інвентар (${d.items.length})</h3>${d.items.map(i => `<div class="ap-row">${thumb(i, 'sm')}<div class="mid"><b>${esc(i.name)}</b><span>${fmt(i.value)} ₴ · ${i.status}</span></div><button class="ap-mini danger" data-take="${i.id}">🗑</button></div>`).join('') || '<div class="ap-muted">Порожньо</div>'}
#|      <h3 class="ap-h">🛡 Модерація</h3><div class="ap-chips"><button data-mute="60">🔇 1 год</button><button data-mute="1440">🔇 24 год</button><button data-mute="10080">🔇 7 днів</button><button data-mute="-1">🔇 Назавжди</button><button data-mute="0">🔊 Зняти мут</button></div>
#|      <div class="ap-two"><button class="ap-btn" id="uMsg">✉️ Написати</button><button class="ap-btn ${u.banned ? '' : 'danger'}" id="uBan">${u.banned ? '✅ Розбанити' : '⛔ Забанити'}</button></div>
#|      <h3 class="ap-h">🧾 Остання історія</h3>${d.hist.map(h => `<div class="ap-line"><span>${esc(h.kind)} <i>${esc(h.note || '')}</i></span><b class="${h.amount > 0 ? 'g' : 'r'}">${h.amount > 0 ? '+' : ''}${fmt(h.amount)}</b></div>`).join('') || '<div class="ap-muted">Порожньо</div>'}`);
#|    const act = async (a, b = {}) => { const r = await api('p/do', { a, uid: id, ...b }); toast(r.ok ? 'Готово ✅' : 'Помилка'); return r; };
#|    $('#uCopy').onclick = () => { navigator.clipboard && navigator.clipboard.writeText(d.card); toast('Скопійовано'); };
#|    $$('[data-q]').forEach(b => b.onclick = () => { $('#uAmt').value = b.dataset.q; });
#|    $('#uMoney').onclick = async () => { const a = parseFloat($('#uAmt').value); if (!a) return toast('Введи суму'); if (!await ask(`${a > 0 ? 'Зарахувати' : 'Списати'} ${fmt(Math.abs(a))} ₴ гравцю ${name}?`)) return; const r = await act('money', { amount: a, note: $('#uNote').value }); if (r.ok) userOpen(id); };
#|    $('#uPet').onclick = async () => { const f = {}; $$('[data-f]').forEach(i => { f[i.dataset.f] = i.checked ? 1 : 0; }); const r = await act('give_pet', { cat: +$('#uCat').value, n: +$('#uN').value, ...f }); if (r.ok) userOpen(id); };
#|    $$('[data-take]').forEach(b => b.onclick = async () => { if (!await ask('Забрати цього пета в гравця?')) return; const r = await act('take_item', { item: +b.dataset.take }); if (r.ok) userOpen(id); });
#|    $$('[data-mute]').forEach(b => b.onclick = async () => { const reason = +b.dataset.mute ? (prompt('Причина (необовʼязково):') || '') : ''; await act('mute', { minutes: +b.dataset.mute, reason }); userOpen(id); });
#|    $('#uMsg').onclick = async () => { const t = prompt('Повідомлення гравцю:'); if (t) await act('msg', { text: t }); };
#|    $('#uBan').onclick = async () => { if (!await ask(u.banned ? 'Розбанити?' : 'Забанити гравця?')) return; await act(u.banned ? 'unban' : 'ban'); userOpen(id); users(); };
#|  }
#|
#|  // ───────── гроші за номером картки ─────────
#|  function cardTop() {
#|    main.innerHTML = `<div class="ap-hero"><h2>💳 Поповнення за номером картки</h2><p>Клієнт дав номер своєї віртуальної картки — введи його, перевір власника й закинь гроші.</p></div>
#|      <div class="ap-card"><label class="ap-in"><span>Номер картки</span><input class="input" id="tcCard" inputmode="numeric" placeholder="7777 0000 0000 0000"></label><div id="tcWho" class="ap-who"></div>
#|        <label class="ap-in"><span>Сума (₴)</span><input class="input" id="tcAmt" type="number" step="any"></label>
#|        <div class="ap-chips">${[50, 100, 200, 500, 1000, 2000].map(v => `<button data-q="${v}">${v}</button>`).join('')}</div>
#|        <label class="ap-in"><span>Нотатка</span><input class="input" id="tcNote" maxlength="80" placeholder="напр. оплата Monobank"></label>
#|        <button class="ap-btn solid wide" id="tcGo" disabled>💸 Зарахувати</button></div>`;
#|    let uid = 0, tm;
#|    $$('[data-q]').forEach(b => b.onclick = () => { $('#tcAmt').value = b.dataset.q; });
#|    $('#tcCard').addEventListener('input', e => {
#|      const d = e.target.value.replace(/\D/g, ''); e.target.value = d.replace(/(.{4})/g, '$1 ').trim(); uid = 0; $('#tcGo').disabled = true; clearTimeout(tm);
#|      if (d.length < 16) { $('#tcWho').textContent = ''; return; }
#|      tm = setTimeout(async () => { const r = await api('p/users?q=' + d); const u = (r.items || [])[0]; if (u) { uid = u.id; $('#tcWho').innerHTML = `✅ <b>${esc(u.pl_name || u.first_name)}</b> ${u.username ? '@' + esc(u.username) : ''} · баланс ${fmt(u.bal)} ₴`; $('#tcGo').disabled = false; } else $('#tcWho').innerHTML = '❌ Картку не знайдено'; }, 250);
#|    });
#|    $('#tcGo').onclick = async () => {
#|      const a = parseFloat($('#tcAmt').value); if (!a || !uid) return toast('Введи суму');
#|      if (!await ask(`Зарахувати ${fmt(a)} ₴ на картку?`)) return;
#|      const r = await api('p/do', { a: 'money', uid, amount: a, note: $('#tcNote').value || 'поповнення адміном' });
#|      if (r.ok) { toast(`✅ ${fmt(a)} ₴ → ${r.name}`); $('#tcAmt').value = ''; $('#tcCard').value = ''; $('#tcWho').textContent = ''; $('#tcGo').disabled = true; uid = 0; } else toast('Помилка');
#|    };
#|  }
#|
#|  // ───────── батли / маркет / виведення ─────────
#|  let BS = 'open';
#|  async function battles() {
#|    const r = await api(`p/list?k=battles&scope=${BS}`);
#|    main.innerHTML = `<div class="ap-seg">${[['open', '⚔️ Відкриті'], ['done', '🏆 Завершені']].map(([k, n]) => `<button data-s="${k}" class="${BS === k ? 'on' : ''}">${n}</button>`).join('')}</div>
#|      ${(r.items || []).map(b => `<div class="ap-row big">${thumb(b, 'sm')}<div class="mid"><b>#${b.id} · ${esc(b.name)} <i>${fmt(b.value)} ₴</i></b><span>@${esc(b.cname)} ${b.status === 'done' ? `→ переміг ${b.winner === b.creator ? esc(b.cname) : esc(b.oname)} (шанс ${b.chance}%, ролл ${b.roll})` : `· 🤝 ${b.offers_n} · ${b.mode}`}</span></div>
#|        ${b.status === 'open' ? `<button class="ap-mini danger" data-c="${b.id}">✖</button>` : ''}</div>`).join('') || '<div class="empty">Порожньо</div>'}`;
#|    $$('[data-s]').forEach(b => b.onclick = () => { BS = b.dataset.s; battles(); });
#|    $$('[data-c]').forEach(b => b.onclick = async () => { if (!await ask('Скасувати батл? Усі ставки повернуться.')) return; const r = await api('p/do', { a: 'cancel_battle', id: +b.dataset.c }); toast(r.ok ? 'Скасовано' : 'Помилка'); battles(); });
#|  }
#|  async function market() {
#|    const r = await api('p/list?k=market');
#|    main.innerHTML = (r.items || []).map(l => `<div class="ap-row big">${thumb(l, 'sm')}<div class="mid"><b>#${l.id} · ${esc(l.name)}</b><span>@${esc(l.seller)} · ${fmt(l.price)} ₴ (орієнтир ${fmt(l.value)})</span></div><button class="ap-mini danger" data-c="${l.id}">✖</button></div>`).join('') || '<div class="empty">Лотів немає</div>';
#|    $$('[data-c]').forEach(b => b.onclick = async () => { if (!await ask('Зняти лот?')) return; const r2 = await api('p/do', { a: 'cancel_listing', id: +b.dataset.c }); toast(r2.ok ? 'Знято' : 'Помилка'); market(); });
#|  }
#|  async function withdrawals() {
#|    const r = await api('p/list?k=wd');
#|    main.innerHTML = (r.items || []).map(w => `<div class="ap-row big">${thumb(w, 'sm')}<div class="mid"><b>#${w.id} · ${esc(w.name)}</b><span>@${esc(w.uname)} → Roblox: <b>${esc(w.nick)}</b> · ${dt(w.created)}</span></div>
#|      <button class="ap-mini ok" data-ok="${w.id}">✅</button><button class="ap-mini danger" data-no="${w.id}">↩️</button></div>`).join('') || '<div class="empty">Черга порожня 🎉</div>';
#|    $$('[data-ok]').forEach(b => b.onclick = async () => { await api('p/do', { a: 'wd', id: +b.dataset.ok, act: 'ok' }); toast('Передано'); withdrawals(); });
#|    $$('[data-no]').forEach(b => b.onclick = async () => { await api('p/do', { a: 'wd', id: +b.dataset.no, act: 'no' }); toast('Повернуто в інвентар'); withdrawals(); });
#|  }
#|
#|  // стартуємо з нового центру
#|  setTimeout(() => { const f = $('#tabs [data-tab="p_dash"]'); if (f) f.click(); }, 60);
#|})();
#|@@END
#|@@FILE shopbot/webapp/pets.css
#|/* ===== Пети · маркет · батли · реєстрація · нова картка ===== */
#|:root { --rc: #9aa3b2; --pt-r: 18px; }
#|.tma, .tma button { -webkit-tap-highlight-color: transparent; touch-action: manipulation; }
#|.tma .page { animation: pagein .3s var(--ease) both; will-change: opacity, transform; }
#|.tma .page.still { animation: none; }
#|.tma button { transition: transform .18s var(--ease), background .2s, box-shadow .2s, opacity .2s; }
#|.tma button:active:not(:disabled) { transform: scale(.96); }
#|@media (min-width: 900px) { .tma .view { max-width: 980px; } .tma .tabbar { max-width: 720px; } .pt-grid { grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)) !important; } .bt-card { max-width: 760px; margin-left: auto; margin-right: auto; } }
#|@media (max-width: 380px) { .pt-grid { grid-template-columns: repeat(2, 1fr) !important; gap: 8px !important; } .pc-num { font-size: 17px !important; } }
#|
#|/* skeleton */
#|.pt-skel { display: grid; grid-template-columns: repeat(auto-fill, minmax(132px, 1fr)); gap: 10px; padding: 6px 0; }
#|.pt-skel i { height: 150px; border-radius: var(--pt-r); background: linear-gradient(100deg, var(--glass-2) 30%, var(--glass-3) 50%, var(--glass-2) 70%); background-size: 220% 100%; animation: ptsh 1.2s linear infinite; }
#|.ar-stage.pt-skel { min-height: 0; } .ar-stage.pt-skel i { height: 90px; }
#|@keyframes ptsh { to { background-position: -220% 0; } }
#|
#|/* header */
#|.pt-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 2px 0 12px; }
#|.pt-head h2 { margin: 0; font-size: 19px; } .pt-right { display: flex; gap: 6px; align-items: center; }
#|.pt-chip { height: 38px; padding: 0 13px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; color: var(--text); }
#|.pt-chip.hot { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); border: 0; box-shadow: 0 6px 18px color-mix(in srgb, var(--accent2) 45%, transparent); }
#|.pt-seg { display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; padding: 2px 0 10px; margin-bottom: 2px; }
#|.pt-seg::-webkit-scrollbar { display: none; }
#|.pt-seg button { flex: 0 0 auto; height: 38px; padding: 0 14px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 13px; color: var(--text-2); }
#|.pt-seg button.on { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); border-color: transparent; box-shadow: 0 6px 16px color-mix(in srgb, var(--accent2) 40%, transparent); }
#|.pt-seg.sm button { height: 32px; padding: 0 11px; font-size: 12px; }
#|.pt-sec { margin: 16px 2px 8px; font-weight: 800; font-size: 14px; }
#|.pt-muted { font-size: 12px; color: var(--text-2); margin: 4px 0; } .pt-muted.ctr { text-align: center; margin: 10px 0; }
#|.pt-note { margin: 12px 0; padding: 11px 13px; border-radius: 14px; background: var(--glass-2); border: 1px dashed var(--stroke); font-size: 12.5px; color: var(--text-2); }
#|.pt-how { margin: 0 0 12px; padding: 12px 14px; border-radius: 16px; background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 16%, transparent), color-mix(in srgb, #7c4dff 14%, transparent)); font-size: 12.5px; line-height: 1.45; }
#|.pt-empty { text-align: center; padding: 36px 14px; color: var(--text-2); font-size: 13.5px; line-height: 1.45; } .pt-empty span { display: block; font-size: 46px; margin-bottom: 8px; animation: ptfl 3s ease-in-out infinite; }
#|@keyframes ptfl { 50% { transform: translateY(-6px); } }
#|.pt-filters { display: flex; gap: 8px; margin-bottom: 8px; } .pt-filters .input { flex: 1; min-width: 0; } .pt-filters .select { width: 128px; }
#|.pt-info { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 10px 0; }
#|.pt-info > div { padding: 12px; border-radius: 16px; background: var(--glass-2); border: 1px solid var(--stroke); text-align: center; }
#|.pt-info b { display: block; font-size: 17px; font-family: var(--display); word-break: break-word; } .pt-info span { font-size: 11px; color: var(--text-2); }
#|.pt-btn { min-height: 48px; padding: 0 18px; border-radius: 16px; font-weight: 800; font-size: 14px; background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink); box-shadow: 0 8px 22px color-mix(in srgb, var(--accent2) 40%, transparent); }
#|.pt-btn.big { display: block; width: 100%; margin-top: 10px; } .pt-btn.ghost { background: var(--glass-2); color: var(--text); box-shadow: none; border: 1px solid var(--stroke); } .pt-btn:disabled { opacity: .5; }
#|.pt-field { margin: 12px 0; } .pt-field label { display: block; font-size: 12px; font-weight: 700; margin-bottom: 6px; color: var(--text-2); }
#|.pt-tags { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0; justify-content: center; } .pt-tags span { padding: 5px 10px; border-radius: 999px; background: var(--glass-2); font-size: 11.5px; font-weight: 700; }
#|.pt-row { display: flex; align-items: center; gap: 10px; padding: 9px 11px; margin: 6px 0; border-radius: 16px; background: var(--glass-2); border: 1px solid var(--stroke); } .pt-row.win { border-color: var(--good); box-shadow: 0 0 18px color-mix(in srgb, var(--good) 35%, transparent); }
#|.pt-grow { flex: 1; min-width: 0; } .pt-grow b { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .good { color: var(--good); } .bad { color: var(--bad); }
#|.pt-mini { width: 38px; height: 38px; border-radius: 12px; font-size: 16px; font-weight: 800; } .pt-mini.ok { background: var(--good); color: #052; } .pt-mini.no { background: var(--glass-3); color: var(--text); }
#|.pt-fair { margin: 10px 0; font-size: 12px; } .pt-fair .mono, .mono { font-family: ui-monospace, Menlo, monospace; word-break: break-all; font-size: 11px; color: var(--text-2); }
#|.pt-st { display: inline-block; margin-top: 4px; padding: 3px 8px; border-radius: 999px; background: var(--glass-3); font-size: 10.5px; font-weight: 800; }
#|
#|/* пети */
#|.pt-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
#|@media (max-width: 520px) { .pt-grid { grid-template-columns: repeat(2, 1fr); } }
#|.pt-tile { position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 10px 8px 12px; border-radius: var(--pt-r); text-align: center; color: var(--text);
#|  background: linear-gradient(180deg, color-mix(in srgb, var(--rc) 20%, var(--glass-2)), var(--glass-2)); border: 1px solid color-mix(in srgb, var(--rc) 50%, transparent); content-visibility: auto; contain-intrinsic-size: 190px; overflow: hidden; }
#|.pt-tile::before { content: ''; position: absolute; inset: -40% -10% auto; height: 80%; background: radial-gradient(closest-side, color-mix(in srgb, var(--rc) 40%, transparent), transparent); opacity: .55; pointer-events: none; }
#|.pt-tile:hover { box-shadow: 0 10px 28px color-mix(in srgb, var(--rc) 35%, transparent); transform: translateY(-3px); }
#|.pt-img { position: relative; width: 100%; aspect-ratio: 1; border-radius: 14px; display: grid; place-items: center; font-size: 40px; overflow: hidden; background: radial-gradient(circle at 50% 35%, color-mix(in srgb, var(--rc) 30%, #0000), #0003); }
#|.pt-img img { width: 86%; height: 86%; object-fit: contain; filter: drop-shadow(0 6px 10px #0006); transition: transform .35s var(--spring); } .pt-tile:hover .pt-img img { transform: scale(1.08) rotate(-3deg); }
#|.pt-img.sm { width: 44px; height: 44px; flex: none; font-size: 22px; } .pt-img.md { width: 74px; height: 74px; margin: 0 auto; font-size: 30px; } .pt-img.lg { width: 118px; height: 118px; margin: 0 auto; font-size: 50px; }
#|.pt-fl { position: absolute; left: 4px; bottom: 4px; display: flex; gap: 2px; } .fl { font-style: normal; font-size: 9px; font-weight: 900; width: 15px; height: 15px; display: grid; place-items: center; border-radius: 5px; color: #111; }
#|.fl.m { background: #e879f9; } .fl.n { background: #4ade80; } .fl.f { background: #38bdf8; } .fl.r { background: #fbbf24; }
#|.pt-name { font-size: 12.5px; line-height: 1.2; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; position: relative; } .pt-val { font-size: 11px; color: var(--text-2); position: relative; }
#|.pt-price { position: relative; font-weight: 900; font-size: 14px; color: var(--accent); } .pt-by { font-size: 10.5px; color: var(--text-2); position: relative; } .pt-x { font-size: 11px; color: var(--bad); font-weight: 800; position: relative; } .pt-star { position: absolute; top: 6px; right: 8px; font-size: 16px; }
#|.pt-hero { text-align: center; padding: 6px 0 4px; } .pt-hero h2 { margin: 10px 0 2px; } .pt-rar { color: var(--rc); font-weight: 800; font-size: 12px; text-transform: capitalize; }
#|.pt-hero .pt-img.lg { box-shadow: 0 0 0 2px color-mix(in srgb, var(--rc) 60%, transparent), 0 12px 38px color-mix(in srgb, var(--rc) 50%, transparent); animation: ptfl 3.4s ease-in-out infinite; }
#|
#|/* батли */
#|.bt-card { position: relative; display: grid; grid-template-columns: 1fr 52px 1fr; grid-template-rows: auto auto; gap: 4px 0; width: 100%; padding: 14px 10px 8px; margin-bottom: 10px; border-radius: 22px; text-align: center; color: var(--text); overflow: hidden;
#|  background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 12%, var(--glass-2)), color-mix(in srgb, #7c4dff 14%, var(--glass-2))); border: 1px solid var(--stroke); content-visibility: auto; contain-intrinsic-size: 220px; }
#|.bt-card:hover { box-shadow: 0 12px 30px #0004; transform: translateY(-2px); } .bt-card.done { opacity: .88; }
#|.bt-side { display: flex; flex-direction: column; gap: 2px; align-items: center; min-width: 0; } .bt-side b { font-size: 12.5px; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .bt-side span { font-size: 11px; color: var(--text-2); } .bt-side em { font-style: normal; font-size: 11px; color: var(--accent); font-weight: 800; }
#|.bt-vs { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; } .bt-vs i { font-style: normal; font-family: var(--display); font-weight: 800; font-size: 15px; color: var(--accent); text-shadow: 0 0 14px var(--accent); animation: vsp 1.6s ease-in-out infinite; } .bt-vs small { font-size: 9px; font-weight: 800; color: var(--text-2); }
#|@keyframes vsp { 50% { transform: scale(1.25) rotate(-4deg); } }
#|.bt-foot { grid-column: 1 / -1; display: flex; justify-content: space-between; font-size: 11px; color: var(--text-2); margin-top: 6px; padding: 0 6px; }
#|.bt-arena { display: grid; grid-template-columns: 1fr 50px 1fr; align-items: center; gap: 4px; margin: 6px 0 10px; text-align: center; } .bt-a { display: flex; flex-direction: column; gap: 4px; align-items: center; min-width: 0; } .bt-a b { font-size: 13px; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .bt-a span { font-size: 11px; color: var(--accent); font-weight: 800; }
#|.bt-vs.big i { font-size: 22px; }
#|
#|/* колесо */
#|.pw-ov { position: fixed; inset: 0; z-index: 9998; display: grid; place-items: center; padding: 16px; background: radial-gradient(circle at 50% 30%, #2a1650ee, #05020bf5); animation: pwin .35s var(--ease) both; overflow-y: auto; }
#|.pw-ov.out { opacity: 0; transition: opacity .3s; } @keyframes pwin { from { opacity: 0; } }
#|.pw-box { width: 100%; max-width: 420px; text-align: center; color: #fff; } .pw-title { font-family: var(--display); font-weight: 800; font-size: 18px; margin-bottom: 10px; }
#|.pw-vs { display: grid; grid-template-columns: 1fr 34px 1fr; align-items: center; margin-bottom: 14px; } .pw-vs i { font-style: normal; font-weight: 900; color: #ffb020; font-family: var(--display); }
#|.pw-p { padding: 8px; border-radius: 14px; } .pw-p b { display: block; font-size: 14px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .pw-p span { font-size: 11px; opacity: .75; } .pw-p.a b { color: #ffb020; } .pw-p.b b { color: #b79cff; }
#|.pw-wheel { position: relative; width: min(78vw, 340px); aspect-ratio: 1; margin: 6px auto 16px; filter: drop-shadow(0 18px 40px #7c4dff66); }
#|.pw-disc { width: 100%; height: 100%; border-radius: 50%; transform: rotate(0); box-shadow: 0 0 0 6px #ffffff18, 0 0 0 10px #ffffff0c; will-change: transform; } .pw-t { fill: #fff; font: 800 9px var(--body, sans-serif); paint-order: stroke; stroke: #0007; stroke-width: 2px; }
#|.pw-arrow { position: absolute; left: 50%; top: -14px; width: 0; height: 0; margin-left: -14px; border-left: 14px solid transparent; border-right: 14px solid transparent; border-top: 30px solid #fff; z-index: 3; filter: drop-shadow(0 4px 6px #000a); }
#|.pw-res { min-height: 92px; display: grid; place-items: center; } .pw-sp { font-weight: 800; letter-spacing: 1px; animation: vsp 1s infinite; }
#|.pw-win { animation: pwpop .6s var(--spring) both; } .pw-win div { font-size: 44px; } .pw-win b { display: block; font-family: var(--display); font-size: 20px; color: #ffd60a; } .pw-win span { font-size: 13px; opacity: .85; } @keyframes pwpop { from { transform: scale(.3); opacity: 0; } }
#|.pw-box .pt-btn { margin-top: 10px; color: #fff; }
#|
#|/* реєстрація */
#|.reg-ov { position: fixed; inset: 0; z-index: 9999; display: grid; place-items: center; padding: 18px; background: #07030f; overflow-y: auto; transition: opacity .5s, transform .5s; } .reg-ov.out { opacity: 0; transform: scale(1.05); }
#|.reg-bg { position: absolute; inset: 0; overflow: hidden; } .reg-bg i { position: absolute; width: 60vmax; height: 60vmax; border-radius: 50%; filter: blur(70px); opacity: .5; animation: regd 14s ease-in-out infinite alternate; }
#|.reg-bg i:nth-child(1) { background: #ffb020; left: -20vmax; top: -20vmax; } .reg-bg i:nth-child(2) { background: #7c4dff; right: -24vmax; bottom: -24vmax; animation-delay: -5s; } .reg-bg i:nth-child(3) { background: #ff4d8d; width: 34vmax; height: 34vmax; left: 30%; top: 40%; opacity: .25; animation-delay: -9s; }
#|@keyframes regd { to { transform: translate(8vmax, 6vmax) scale(1.2); } }
#|.reg-box { position: relative; width: 100%; max-width: 400px; color: #fff; text-align: center; animation: pagein .6s var(--ease) both; } .reg-box h1 { font-family: var(--display); font-size: 24px; margin: 18px 0 8px; } .reg-box p { font-size: 13px; opacity: .8; line-height: 1.5; margin: 0 0 16px; }
#|.reg-card { position: relative; width: 100%; max-width: 310px; aspect-ratio: 1.586; margin: 0 auto; padding: 16px 18px; border-radius: 20px; text-align: left; overflow: hidden; background: linear-gradient(135deg, #ffd60a, #ff8a00 55%, #ff5e3a); color: #3a2100; box-shadow: 0 24px 60px #ff8a0055; animation: regf 5s ease-in-out infinite; }
#|.reg-card::after { content: ''; position: absolute; inset: 0; background: linear-gradient(115deg, transparent 30%, #fff8 48%, transparent 66%); transform: translateX(-120%); animation: regs 3.2s ease-in-out infinite; }
#|.reg-card b { font-size: 14px; letter-spacing: 1px; } .reg-card span { position: absolute; left: 18px; bottom: 16px; font-weight: 800; font-size: 13px; } .reg-card em { position: absolute; left: 18px; bottom: 40px; font-style: normal; font-weight: 800; font-size: 17px; letter-spacing: 2px; }
#|.reg-chip { position: absolute; left: 18px; top: 46px; width: 40px; height: 30px; border-radius: 7px; background: linear-gradient(135deg, #f6e3a4, #c79a3b); }
#|@keyframes regf { 50% { transform: translateY(-8px) rotate(-1.2deg); } } @keyframes regs { to { transform: translateX(120%); } }
#|.reg-in { width: 100%; height: 54px; border-radius: 16px; border: 1.5px solid #ffffff30; background: #ffffff12; color: #fff; padding: 0 16px; font-size: 17px; font-weight: 700; text-align: center; outline: none; } .reg-in:focus { border-color: #ffb020; box-shadow: 0 0 0 4px #ffb02030; }
#|.reg-hint { font-size: 12px; opacity: .65; margin: 8px 0 12px; } .reg-hint.bad { color: #ff7a7a; opacity: 1; }
#|.reg-ok { display: flex; gap: 10px; text-align: left; font-size: 12px; opacity: .85; line-height: 1.4; margin-bottom: 14px; } .reg-ok input { width: 20px; height: 20px; flex: none; accent-color: #ffb020; margin-top: 1px; }
#|.reg-btn { width: 100%; height: 54px; border-radius: 16px; font-weight: 900; font-size: 16px; color: #2b1b00; background: linear-gradient(135deg, #ffd60a, #ff9f0a); box-shadow: 0 10px 30px #ff9f0a55; } .reg-btn:disabled { opacity: .4; box-shadow: none; }
#|
#|/* ===== нова віртуальна картка ===== */
#|.pc-wrap { margin: 6px 0 14px; }
#|.pc-scene { perspective: 1100px; width: 100%; max-width: 380px; margin: 4px auto 0; touch-action: pan-y; }
#|.pc { --rx: 0deg; --ry: 0deg; --mx: 50%; --my: 50%; position: relative; width: 100%; aspect-ratio: 1.586; transform-style: preserve-3d; transform: rotateX(var(--rx)) rotateY(var(--ry)); transition: transform .6s var(--spring); animation: pcfloat 6s ease-in-out infinite; cursor: pointer; border-radius: 24px; }
#|.pc.live { transition: transform .08s linear; animation: none; } .pc.flip { transform: rotateY(180deg); animation: none; }
#|@keyframes pcfloat { 0%,100% { transform: rotateX(4deg) rotateY(-6deg) translateY(0); } 50% { transform: rotateX(-3deg) rotateY(7deg) translateY(-7px); } }
#|.pc-face { position: absolute; inset: 0; border-radius: 24px; padding: 18px 20px; overflow: hidden; color: #fff; backface-visibility: hidden; -webkit-backface-visibility: hidden; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 28px 60px -12px rgba(0,0,0,.55), 0 0 0 1px #ffffff22 inset; }
#|.pc-face.back { transform: rotateY(180deg); justify-content: flex-start; gap: 12px; }
#|.pc-bg { position: absolute; inset: 0; background: var(--g, linear-gradient(135deg, #f7c948, #e8890c 50%, #b85a00)); z-index: 0; } .pc-face > *:not(.pc-bg):not(.pc-orb):not(.pc-holo):not(.pc-glare) { position: relative; z-index: 2; }
#|.pc-orb { position: absolute; width: 70%; aspect-ratio: 1; border-radius: 50%; filter: blur(34px); opacity: .55; z-index: 1; animation: pco 9s ease-in-out infinite alternate; } .pc-orb.a { background: var(--o1, #fff3); left: -20%; top: -30%; } .pc-orb.b { background: var(--o2, #0003); right: -25%; bottom: -35%; animation-delay: -4s; }
#|@keyframes pco { to { transform: translate(18%, 12%) scale(1.25); } }
#|.pc-holo { position: absolute; inset: 0; z-index: 3; mix-blend-mode: color-dodge; opacity: .38; pointer-events: none; background: repeating-linear-gradient(115deg, #ff0080 0, #ff8c00 8%, #ffe600 16%, #00ff9d 24%, #00b8ff 32%, #7a00ff 40%, #ff0080 48%); background-size: 260% 260%; background-position: var(--mx) var(--my); transition: background-position .1s; -webkit-mask: radial-gradient(circle at var(--mx) var(--my), #000 0, transparent 70%); mask: radial-gradient(circle at var(--mx) var(--my), #000 0, transparent 70%); }
#|.pc-glare { position: absolute; inset: 0; z-index: 4; pointer-events: none; background: radial-gradient(circle at var(--mx) var(--my), #ffffff66, transparent 46%); mix-blend-mode: overlay; }
#|.pc:not(.live) .pc-glare::after { content: ''; position: absolute; inset: -20%; background: linear-gradient(110deg, transparent 40%, #fff7 50%, transparent 60%); transform: translateX(-100%); animation: pcsh 4.5s ease-in-out infinite; } @keyframes pcsh { 55%, 100% { transform: translateX(100%); } }
#|.pc-top { display: flex; align-items: center; gap: 8px; } .pc-top b { font-family: var(--display); font-size: 15px; letter-spacing: 1.5px; } .pc-top b em { font-style: normal; opacity: .75; font-weight: 600; } .pc-vip { margin-left: auto; padding: 3px 9px; border-radius: 999px; background: #0003; backdrop-filter: blur(6px); font-size: 11px; font-weight: 800; } .pc-nfc { opacity: .8; }
#|.pc-chip { width: 46px; height: 35px; border-radius: 8px; position: relative; background: linear-gradient(135deg, #f8e7a8, #c9a13c 55%, #ecd37a); box-shadow: inset 0 0 0 1px #0003; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 2px; padding: 5px; } .pc-chip i { border: 1px solid #0003; border-radius: 3px; }
#|.pc-num { display: flex; justify-content: space-between; font-family: ui-monospace, 'SF Mono', Menlo, monospace; font-size: clamp(16px, 5.2vw, 22px); font-weight: 700; letter-spacing: 1px; text-shadow: 0 1px 0 #fff6, 0 -1px 0 #0006, 0 3px 8px #0005; }
#|.pc-bot { display: flex; align-items: flex-end; gap: 16px; } .pc-bot small { display: block; font-size: 8.5px; opacity: .75; letter-spacing: .8px; } .pc-bot b { font-size: 13px; letter-spacing: .5px; text-shadow: 0 2px 6px #0004; } .pc-bot > div:first-child { flex: 1; min-width: 0; } .pc-bot > div:first-child b { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#|.pc-logo { position: relative; width: 42px; height: 28px; margin-left: auto; } .pc-logo i { position: absolute; top: 0; width: 28px; height: 28px; border-radius: 50%; } .pc-logo i:first-child { left: 0; background: #ff3b30cc; } .pc-logo i:last-child { right: 0; background: #ffcc00cc; mix-blend-mode: screen; }
#|.pc-strip { height: 42px; margin: 6px -20px 0; background: #111; } .pc-sign { display: flex; align-items: center; gap: 8px; padding: 8px 10px; border-radius: 8px; background: repeating-linear-gradient(45deg, #fff, #fff 6px, #eee 6px, #eee 12px); color: #111; font-size: 11px; } .pc-sign b { margin-left: auto; font-family: ui-monospace, monospace; font-style: italic; font-size: 15px; }
#|.pc-face.back p { font-size: 11px; line-height: 1.5; opacity: .85; margin: 0; }
#|.pc-ice { position: absolute !important; inset: 0; display: grid; place-items: center; z-index: 6; background: #bfe9ff55; backdrop-filter: blur(3px); font-weight: 900; letter-spacing: 3px; font-size: 17px; text-shadow: 0 2px 10px #0008; }
#|.pc.frozen { filter: saturate(.6); }
#|.pc-actions { display: flex; gap: 8px; justify-content: center; margin: 14px 0 10px; } .pc-actions button { height: 38px; padding: 0 14px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 12.5px; color: var(--text); }
#|.pc-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; } .pc-stats > div { padding: 10px 12px; border-radius: 16px; background: var(--glass-2); border: 1px solid var(--stroke); } .pc-stats span { display: block; font-size: 10.5px; color: var(--text-2); } .pc-stats b { font-family: var(--display); font-size: 15px; } .pc-stats .in b { color: var(--good); } .pc-stats .out b { color: var(--bad); }
#|/* теми */
#|.pc.t-gold { --g: linear-gradient(135deg, #ffe27a, #f2a516 48%, #b8620a); --o1: #fff8; --o2: #7a3b0044; }
#|.pc.t-night { --g: linear-gradient(135deg, #1b1f4b, #0b0d2a 55%, #2a1458); --o1: #5b6bff55; --o2: #b44bff55; }
#|.pc.t-ocean { --g: linear-gradient(135deg, #00c6ff, #0072ff 55%, #00296b); --o1: #7ff9ff66; --o2: #003bff55; }
#|.pc.t-rose { --g: linear-gradient(135deg, #ff9a9e, #f2468a 55%, #8a1c5c); --o1: #fff7; --o2: #ff008466; }
#|.pc.t-obsidian { --g: linear-gradient(135deg, #3b3b46, #0c0c10 55%, #25252e); --o1: #ffffff2a; --o2: #8888ff33; }
#|.pc.t-aurora { --g: linear-gradient(135deg, #00f5a0, #00b4d8 45%, #7b2ff7); --o1: #b9ffd8aa; --o2: #c77dffaa; }
#|.pc.t-neon { --g: linear-gradient(135deg, #12002b, #3b0a77 50%, #08001a); --o1: #ff2bd6aa; --o2: #00f0ffaa; } .pc.t-neon .pc-face { box-shadow: 0 0 40px #ff2bd655, 0 28px 60px -12px #000a, 0 0 0 1px #ff2bd666 inset; }
#|.pc.t-sakura { --g: linear-gradient(135deg, #ffd1dc, #ff8fb1 52%, #c9477a); --o1: #fffa; --o2: #ff5c8a77; } .pc.t-sakura .pc-face { color: #4a0d28; }
#|.pc.t-carbon { --g: repeating-linear-gradient(45deg, #1b1b1f 0 4px, #232329 4px 8px); --o1: #ffffff22; --o2: #ff3b3b33; }
#|.pc.t-holo { --g: linear-gradient(135deg, #a1c4fd, #c2e9fb 30%, #fbc2eb 60%, #a6c1ee); --o1: #fffb; --o2: #ff9cf566; } .pc.t-holo .pc-face { color: #1b1b3a; } .pc.t-holo .pc-holo { opacity: .6; }
#|.pc.t-royal { --g: linear-gradient(135deg, #4a00e0, #8e2de2 50%, #1c0050); --o1: #ffd70088; --o2: #ff00ff44; }
#|/* теми для старого вибору */
#|.ar-th-aurora, .ar-th-neon, .ar-th-sakura, .ar-th-carbon, .ar-th-holo, .ar-th-royal { background: linear-gradient(135deg, #00f5a0, #7b2ff7); }
#|
#|@media (prefers-reduced-motion: reduce) { .pc, .pc-orb, .reg-card, .reg-bg i, .bt-vs i, .pt-empty span { animation: none !important; } .tma .page { animation: none; } }
#|@@END
#|@@FILE shopbot/webapp/pets.js
#|/* Пети · інвентар · маркет · батли · реєстрація · нова карта. Працює поверх app.js/arcade.js через window.RK / window.RKX */
#|(() => {
#|  'use strict';
#|  const P = window.PETS = {};
#|  let R = null;
#|  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const Lg = (uk, ru) => (R && R.S.lang === 'ru') ? ru : uk;
#|  const sleep = ms => new Promise(r => setTimeout(r, ms));
#|  const rm = () => R && R.reduceMotion && R.reduceMotion();
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const cur = () => (R && R.S.settings && R.S.settings.currency) || '₴';
#|  const mny = v => `${fmt(v)} ${cur()}`;
#|  const ago = ts => { const d = Math.floor(Date.now() / 1000 - ts); return d < 90 ? Lg('щойно', 'только что') : d < 5400 ? `${Math.round(d / 60)} ${Lg('хв', 'мин')}` : d < 129600 ? `${Math.round(d / 3600)} ${Lg('год', 'ч')}` : `${Math.round(d / 86400)} ${Lg('дн', 'дн')}`; };
#|  const view = html => R.setView(html);
#|  const api = (p, b) => R.api(p, b);
#|  const hap = k => { try { R.hap(k); } catch (e) {} };
#|
#|  const ERR = {
#|    reg_required: ['Спершу зареєструйся', 'Сначала зарегистрируйся'], muted: ['Ти в муті — торгівля й батли недоступні', 'Ты в муте — торговля и батлы недоступны'],
#|    item_busy: ['Цей пет зараз зайнятий', 'Этот пет сейчас занят'], mk_gone: ['Лот вже недоступний', 'Лот уже недоступен'], mk_own: ['Це твоє', 'Это твоё'],
#|    mk_price: ['Ціна поза лімітами', 'Цена вне лимитов'], mk_limit: ['Забагато активних лотів', 'Слишком много активных лотов'], no_funds: ['Недостатньо коштів на картці', 'Недостаточно средств на карте'],
#|    pb_gone: ['Батл вже недоступний', 'Батл уже недоступен'], pb_dup: ['Ти вже зробив пропозицію', 'Ты уже сделал предложение'], pb_full: ['У батлі забагато пропозицій', 'В батле слишком много предложений'],
#|    pb_many: ['Забагато відкритих батлів', 'Слишком много открытых батлов'], off: ['Розділ вимкнено', 'Раздел выключен'], slow: ['Не так швидко 🙂', 'Не так быстро 🙂'],
#|    reg_name: ['Нік: 3–20 символів, англ. літери, цифри, _', 'Ник: 3–20 символов, англ. буквы, цифры, _'], reg_taken: ['Цей нік уже зайнятий', 'Этот ник уже занят'],
#|    nick_required: ['Вкажи нік у Roblox', 'Укажи ник в Roblox'], tr_amount: ['Сума поза лімітами', 'Сумма вне лимитов'], bad: ['Перевір дані', 'Проверь данные'], banned: ['Доступ обмежено', 'Доступ ограничен'],
#|  };
#|  const errText = r => { const e = ERR[r && r.error]; return e ? Lg(e[0], e[1]) : ((r && r.message) || Lg('Помилка', 'Ошибка')); };
#|  const fail = r => { R.toast(errText(r), 'error'); hap('error'); return false; };
#|
#|  const RAR = { common: '#9aa3b2', uncommon: '#5ad17a', rare: '#4aa3ff', ultra_rare: '#b46bff', legendary: '#ffb020', godly: '#ff4d6d', ancient: '#22e6c8', unique: '#ff7ad9', vintage: '#d9b38c' };
#|  const rcol = r => RAR[r] || RAR.common;
#|  const photo = p => (p ? R.photoUrl(typeof p === 'string' ? { photo: p } : p) : '');
#|
#|  // ───────────── стан ─────────────
#|  let ST = { inv: [], fees: {}, wallet: {}, me: {}, catalog: [] };
#|  async function load() {
#|    const r = await api('/pets/state');
#|    if (r && r.ok) ST = r;
#|    return ST;
#|  }
#|  const flags = p => `${p.mega ? '<i class="fl m">M</i>' : ''}${p.neon ? '<i class="fl n">N</i>' : ''}${p.fly ? '<i class="fl f">F</i>' : ''}${p.ride ? '<i class="fl r">R</i>' : ''}`;
#|  const img = (p, cls = '') => `<div class="pt-img ${cls}" style="--rc:${rcol(p.rarity)}">${p.photo ? `<img loading="lazy" decoding="async" alt="" src="${esc(photo(p.photo))}">` : '<span>🐾</span>'}<div class="pt-fl">${flags(p)}</div></div>`;
#|  const tile = (p, attrs = '', extra = '') => `<button class="pt-tile" style="--rc:${rcol(p.rarity)}" ${attrs}>${img(p)}<b class="pt-name">${esc(p.name)}</b><span class="pt-val">${mny(p.value)}</span>${extra}</button>`;
#|  const skel = n => `<div class="pt-skel">${Array.from({ length: n }, () => '<i></i>').join('')}</div>`;
#|  const empty = (e, t) => `<div class="pt-empty"><span>${e}</span>${esc(t)}</div>`;
#|  const STATUS = { listed: ['🏪', 'На маркеті', 'На маркете'], battle: ['⚔️', 'У батлі', 'В батле'], offered: ['🤝', 'Запропоновано', 'Предложено'], wd: ['📤', 'Виведення', 'Вывод'] };
#|  const badge = s => STATUS[s] ? `<span class="pt-st">${STATUS[s][0]} ${Lg(STATUS[s][1], STATUS[s][2])}</span>` : '';
#|  const head = (title, right = '') => `<div class="pt-head"><h2>${title}</h2><div class="pt-right">${right}<button class="pt-chip" data-go="wallet">💳 <b id="ptBal">${fmt(ST.wallet && ST.wallet.balance)}</b></button></div></div>`;
#|  const ownedList = () => (ST.inv || []).filter(i => i.status === 'owned');
#|
#|  // ───────────── реєстрація ─────────────
#|  let regResolve = null;
#|  P.ensureReg = async () => {
#|    const rg = await api('/reg/state');
#|    if (!rg || !rg.ok || rg.registered || !rg.required) return true;
#|    return new Promise(res => { regResolve = res; showReg(rg); });
#|  };
#|  P.regLater = () => { if (!$('#regOv')) { regResolve = () => location.reload(); api('/reg/state').then(rg => showReg(rg && rg.ok ? rg : {})); } };
#|  function showReg(rg) {
#|    const uk = (rg.lang || (R && R.S.lang) || 'uk') !== 'ru', L = (a, b) => uk ? a : b;
#|    const o = document.createElement('div'); o.id = 'regOv'; o.className = 'reg-ov';
#|    o.innerHTML = `<div class="reg-bg"><i></i><i></i><i></i></div><div class="reg-box">
#|      <div class="reg-card"><div class="reg-chip"></div><b>RKIFY PAY</b><span id="regPrev">${esc((rg.tg_name || 'PLAYER').toUpperCase().slice(0, 18))}</span><em>7777 •••• •••• ••••</em></div>
#|      <h1>${L('Створи профіль', 'Создай профиль')}</h1>
#|      <p>${L('Вкажи свій нік у Roblox — його бачитимуть інші гравці в маркеті та батлах. Ми одразу створимо тобі віртуальну картку.', 'Укажи свой ник в Roblox — его будут видеть другие игроки в маркете и батлах. Мы сразу создадим тебе виртуальную карту.')}</p>
#|      <input id="regNick" class="reg-in" maxlength="20" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Roblox nickname" value="">
#|      <div class="reg-hint" id="regHint">${L('3–20 символів: A–Z, 0–9, _', '3–20 символов: A–Z, 0–9, _')}</div>
#|      <label class="reg-ok"><input type="checkbox" id="regAgree"><span>${L('Мені є 13+ років, я погоджуюсь з правилами магазину та маркету. Віртуальна картка діє лише в цьому боті.', 'Мне есть 13+ лет, я согласен с правилами магазина и маркета. Виртуальная карта действует только в этом боте.')}</span></label>
#|      <button class="reg-btn" id="regGo" disabled>${L('Зареєструватись', 'Зарегистрироваться')}</button></div>`;
#|    document.body.appendChild(o);
#|    const inp = $('#regNick'), ag = $('#regAgree'), go = $('#regGo'), hint = $('#regHint');
#|    const valid = () => /^[A-Za-z0-9_]{3,20}$/.test(inp.value.trim());
#|    const upd = () => { go.disabled = !(valid() && ag.checked); $('#regPrev').textContent = (inp.value.trim() || rg.tg_name || 'PLAYER').toUpperCase().slice(0, 18); hint.classList.toggle('bad', inp.value.length > 0 && !valid()); };
#|    inp.addEventListener('input', upd); ag.addEventListener('change', upd);
#|    go.onclick = async () => {
#|      go.disabled = true;
#|      const r = await api('/reg/do', { name: inp.value.trim() });
#|      if (!r.ok) { hint.textContent = errText(r); hint.classList.add('bad'); upd(); try { navigator.vibrate && navigator.vibrate(60); } catch (e) {} return; }
#|      o.classList.add('out'); setTimeout(() => o.remove(), 500);
#|      if (regResolve) { const f = regResolve; regResolve = null; f(true); }
#|    };
#|    setTimeout(() => inp.focus(), 300);
#|  }
#|
#|  // ───────────── інвентар ─────────────
#|  let INV = { f: '' };
#|  async function invTab() {
#|    view(`${head('🎒 ' + Lg('Інвентар', 'Инвентарь'))}${skel(6)}`);
#|    await load();
#|    const list = (ST.inv || []).filter(i => !INV.f || i.game === INV.f);
#|    const cnt = (ST.inv || []).length, sum = (ST.inv || []).reduce((a, i) => a + i.value, 0);
#|    view(`${head('🎒 ' + Lg('Інвентар', 'Инвентарь'))}
#|      <div class="pt-info"><div><b>${cnt}</b><span>${Lg('петів', 'петов')}</span></div><div><b>${mny(sum)}</b><span>${Lg('орієнтовна вартість', 'ориентировочная стоимость')}</span></div></div>
#|      <div class="pt-seg">${[['', '🌐 ' + Lg('Усі', 'Все')], ['adopt', '🐾 Adopt Me'], ['mm2', '🔪 MM2']].map(([k, n]) => `<button data-pt="inv_f" data-k="${k}" class="${INV.f === k ? 'on' : ''}">${n}</button>`).join('')}</div>
#|      ${list.length ? `<div class="pt-grid">${list.map(p => tile(p, `data-pt="inv_open" data-id="${p.id}"`, badge(p.status))).join('')}</div>`
#|        : empty('🎒', Lg('Тут поки порожньо. Віддай пета адміну в Adopt Me — його додадуть тобі в інвентар.', 'Тут пока пусто. Отдай пета админу в Adopt Me — его добавят в твой инвентарь.'))}
#|      <div class="pt-note">ℹ️ ${Lg('Пети додаються адміністратором після передачі в грі. Продавати можна лише на маркеті нижче.', 'Петы добавляются администратором после передачи в игре. Продавать можно только на маркете ниже.')}</div>
#|      <button class="pt-btn big" data-pt="goto" data-to="market">🏪 ${Lg('Відкрити маркет', 'Открыть маркет')}</button>`);
#|  }
#|  function invOpen(id) {
#|    const p = ST.inv.find(i => i.id === id); if (!p) return;
#|    const fee = (ST.fees && ST.fees.pm_fee) || 0, own = p.status === 'owned';
#|    R.openSheet(`<div class="pt-sheet"><div class="pt-hero" style="--rc:${rcol(p.rarity)}">${img(p, 'lg')}<h2>${esc(p.name)}</h2><div class="pt-rar">${esc(p.rarity.replace('_', ' '))} · ${mny(p.value)}</div>${badge(p.status)}</div>
#|      ${own ? `<div class="pt-field"><label>💰 ${Lg('Продати на маркеті', 'Продать на маркете')} (${cur()})</label><input class="input" id="ptPrice" type="number" inputmode="decimal" value="${p.value || ''}" data-fee="${fee}">
#|        <div class="pt-muted" id="ptGet"></div></div>
#|        <button class="pt-btn big" data-pt="sell" data-id="${p.id}">🏪 ${Lg('Виставити на маркет', 'Выставить на маркет')}</button>
#|        <button class="pt-btn ghost big" data-pt="bt_new" data-id="${p.id}">⚔️ ${Lg('Створити батл', 'Создать батл')}</button>
#|        <button class="pt-btn ghost big" data-pt="wd" data-id="${p.id}">📤 ${Lg('Вивести в гру', 'Вывести в игру')}</button>` : `<div class="pt-note">${Lg('Цей пет зараз зайнятий — доступні дії з’являться, коли він повернеться.', 'Этот пет сейчас занят — действия появятся, когда он вернётся.')}</div>`}</div>`);
#|    const upd = () => { const e = $('#ptPrice'); if (!e) return; const v = parseFloat(e.value) || 0; $('#ptGet').textContent = Lg(`Комісія маркету ${fee}% · ти отримаєш ${mny(v - v * fee / 100)}`, `Комиссия маркета ${fee}% · ты получишь ${mny(v - v * fee / 100)}`); };
#|    const e = $('#ptPrice'); if (e) { e.addEventListener('input', upd); upd(); }
#|  }
#|
#|  // ───────────── маркет ─────────────
#|  const MK = { sub: 'browse', game: '', q: '', sort: 'new', rarity: '', items: [], mine: [], hist: [] };
#|  async function marketTab() {
#|    const subs = [['browse', '🏪', Lg('Каталог', 'Каталог')], ['inv', '🎒', Lg('Мої пети', 'Мои петы')], ['mine', '📋', Lg('Мої лоти', 'Мои лоты')], ['hist', '🧾', Lg('Історія', 'История')]];
#|    view(`${head('🏪 ' + Lg('Маркет петів', 'Маркет петов'))}<div class="pt-seg" id="mkSeg">${subs.map(([k, e, n]) => `<button data-pt="mk_sub" data-k="${k}" class="${MK.sub === k ? 'on' : ''}">${e} ${n}</button>`).join('')}</div><div id="mkBody">${skel(6)}</div>`);
#|    await Promise.all([load(), loadMarket()]);
#|    const bal = $('#ptBal'); if (bal) bal.textContent = fmt(ST.wallet.balance);
#|    renderMk();
#|  }
#|  async function loadMarket() {
#|    const q = new URLSearchParams({ game: MK.game, q: MK.q, sort: MK.sort, rarity: MK.rarity }).toString();
#|    const r = await api('/pets/market?' + q);
#|    if (r && r.ok) { MK.items = r.items; MK.mine = r.mine; MK.hist = r.history; }
#|  }
#|  function renderMk() {
#|    const b = $('#mkBody'); if (!b) return;
#|    $$('#mkSeg button').forEach(x => x.classList.toggle('on', x.dataset.k === MK.sub));
#|    if (MK.sub === 'browse') {
#|      b.innerHTML = `<div class="pt-filters"><input class="input" id="mkQ" placeholder="🔎 ${Lg('Пошук пета…', 'Поиск пета…')}" value="${esc(MK.q)}">
#|        <select class="select" id="mkS"><option value="new">${Lg('Нові', 'Новые')}</option><option value="cheap">${Lg('Дешевші', 'Дешевле')}</option><option value="exp">${Lg('Дорожчі', 'Дороже')}</option></select></div>
#|        <div class="pt-seg sm">${[['', '🌐'], ['adopt', '🐾 Adopt'], ['mm2', '🔪 MM2']].map(([k, n]) => `<button data-pt="mk_game" data-k="${k}" class="${MK.game === k ? 'on' : ''}">${n}</button>`).join('')}</div>
#|        <div id="mkList">${listHTML()}</div>`;
#|      $('#mkS').value = MK.sort;
#|      let tm; $('#mkQ').addEventListener('input', e => { clearTimeout(tm); tm = setTimeout(async () => { MK.q = e.target.value.trim(); await loadMarket(); $('#mkList').innerHTML = listHTML(); }, 300); });
#|      $('#mkS').addEventListener('change', async e => { MK.sort = e.target.value; await loadMarket(); $('#mkList').innerHTML = listHTML(); });
#|    } else if (MK.sub === 'inv') {
#|      const o = ownedList();
#|      b.innerHTML = o.length ? `<div class="pt-note">${Lg('Обери пета, щоб виставити його на продаж.', 'Выбери пета, чтобы выставить его на продажу.')}</div><div class="pt-grid">${o.map(p => tile(p, `data-pt="inv_open" data-id="${p.id}"`)).join('')}</div>`
#|        : empty('🎒', Lg('Немає вільних петів. Віддай пета адміну в грі — і він з’явиться тут.', 'Нет свободных петов. Отдай пета админу в игре — и он появится здесь.'));
#|    } else if (MK.sub === 'mine') {
#|      b.innerHTML = MK.mine.length ? `<div class="pt-grid">${MK.mine.map(l => tile(l, `data-pt="unlist" data-id="${l.id}"`, `<span class="pt-price">${mny(l.price)}</span><span class="pt-x">✖ ${Lg('Зняти', 'Снять')}</span>`)).join('')}</div>` : empty('📋', Lg('Активних лотів немає', 'Активных лотов нет'));
#|    } else {
#|      b.innerHTML = MK.hist.length ? MK.hist.map(h => `<div class="pt-row">${img(h, 'sm')}<div class="pt-grow"><b>${esc(h.name)}</b><div class="pt-muted">${h.bought ? Lg('Куплено у', 'Куплено у') + ' ' + esc(h.seller) : Lg('Продано', 'Продано') + (h.fee ? ` · ${Lg('комісія', 'комиссия')} ${mny(h.fee)}` : '')} · ${ago(h.created)}</div></div><b class="${h.bought ? 'bad' : 'good'}">${h.bought ? '−' : '+'}${mny(h.price)}</b></div>`).join('') : empty('🧾', Lg('Угод ще не було', 'Сделок ещё не было'));
#|    }
#|  }
#|  const listHTML = () => MK.items.length ? `<div class="pt-grid">${MK.items.map(l => tile(l, `data-pt="mk_open" data-id="${l.id}"`, `<span class="pt-price">${mny(l.price)}</span><span class="pt-by">@${esc(l.seller)}</span>`)).join('')}</div>` : empty('🔍', Lg('Нічого не знайдено', 'Ничего не найдено'));
#|  function mkOpen(id) {
#|    const l = MK.items.find(x => x.id === id); if (!l) return;
#|    const own = l.mine, have = (ST.wallet && ST.wallet.balance) || 0;
#|    R.openSheet(`<div class="pt-sheet"><div class="pt-hero" style="--rc:${rcol(l.rarity)}">${img(l, 'lg')}<h2>${esc(l.name)}</h2><div class="pt-rar">${esc(l.rarity.replace('_', ' '))} · ${Lg('орієнтир', 'ориентир')} ${mny(l.value)}</div></div>
#|      <div class="pt-info"><div><b>${mny(l.price)}</b><span>${Lg('ціна', 'цена')}</span></div><div><b>@${esc(l.seller)}</b><span>${Lg('продавець', 'продавец')}</span></div></div>
#|      ${own ? `<button class="pt-btn ghost big" data-pt="unlist" data-id="${l.id}">✖ ${Lg('Зняти з маркету', 'Снять с маркета')}</button>`
#|        : `<div class="pt-muted ctr">${Lg('На картці', 'На карте')}: ${mny(have)}</div><button class="pt-btn big" data-pt="buy" data-id="${l.id}">🛒 ${Lg('Купити за', 'Купить за')} ${mny(l.price)}</button>`}</div>`);
#|  }
#|
#|  // ───────────── батли ─────────────
#|  const BT = { sub: 'open', game: '' };
#|  const MODE = { fifty: ['🎯 50/50', '🎯 50/50'], value: ['⚖️ За вартістю', '⚖️ По стоимости'] };
#|  async function battlesTab() {
#|    const subs = [['open', '⚔️', Lg('Відкриті', 'Открытые')], ['mine', '🎯', Lg('Мої', 'Мои')], ['done', '🏆', Lg('Історія', 'История')]];
#|    view(`${head('⚔️ ' + Lg('Апгрейд-батли', 'Апгрейд-батлы'), `<button class="pt-chip hot" data-pt="bt_pick">➕ ${Lg('Створити', 'Создать')}</button>`)}
#|      <div class="pt-seg" id="btSeg">${subs.map(([k, e, n]) => `<button data-pt="bt_sub" data-k="${k}" class="${BT.sub === k ? 'on' : ''}">${e} ${n}</button>`).join('')}</div><div id="btBody">${skel(4)}</div>`);
#|    const [r] = await Promise.all([api('/pets/battles?scope=' + BT.sub), load()]);
#|    const b = $('#btBody'); if (!b) return;
#|    const bal = $('#ptBal'); if (bal) bal.textContent = fmt(ST.wallet.balance);
#|    if (!r || !r.ok) { b.innerHTML = empty('⚠️', errText(r)); return; }
#|    let html = '';
#|    if (BT.sub === 'open') html += `<div class="pt-how">${Lg('Постав пета — інші запропонують пета чи гроші. Приймаєш пропозицію → колесо вирішує, хто забере обидва призи.', 'Поставь пета — другие предложат пета или деньги. Принимаешь предложение → колесо решает, кто заберёт оба приза.')}</div>`;
#|    html += r.items.length ? r.items.map(btCard).join('') : empty(BT.sub === 'open' ? '⚔️' : '🎯', BT.sub === 'open' ? Lg('Відкритих батлів поки немає — створи перший!', 'Открытых батлов пока нет — создай первый!') : Lg('Нічого немає', 'Ничего нет'));
#|    if (BT.sub === 'open' && r.recent && r.recent.length) html += `<div class="pt-sec">🏆 ${Lg('Останні результати', 'Последние результаты')}</div>${r.recent.map(btCard).join('')}`;
#|    b.innerHTML = html;
#|  }
#|  const btCard = b => {
#|    const done = b.status === 'done', win = done && b.winner === b.creator ? b.cname : b.oname;
#|    return `<button class="bt-card ${done ? 'done' : ''}" data-pt="bt_open" data-id="${b.id}">
#|      <div class="bt-side">${img(b, 'md')}<b>${esc(b.name)}</b><span>${mny(b.value)}</span><em>@${esc(b.cname)}</em></div>
#|      <div class="bt-vs"><i>VS</i>${done ? `<small>${b.chance}%</small>` : `<small>${Lg(MODE[b.mode][0], MODE[b.mode][1])}</small>`}</div>
#|      <div class="bt-side q">${done ? `<div class="pt-img md"><span>🏆</span></div><b>${esc(win || '—')}</b><span>${Lg('переміг', 'победил')}</span><em>@${esc(b.oname)}</em>`
#|        : b.want_cat ? `<div class="pt-img md" style="--rc:#ffb020">${b.want_photo ? `<img loading="lazy" alt="" src="${esc(photo(b.want_photo))}">` : '<span>🎯</span>'}</div><b>${esc(b.want_name)}</b><span>${Lg('хоче цього', 'хочет этого')}</span>`
#|          : `<div class="pt-img md"><span>❓</span></div><b>${Lg('Будь-що', 'Что угодно')}</b><span>${Lg('пет або гроші', 'пет или деньги')}</span>`}</div>
#|      <div class="bt-foot"><span>${b.mine ? '👑 ' + Lg('Твій батл', 'Твой батл') : ''}</span><span>${done ? ago(b.finished) : `🤝 ${b.offers_n} · ${ago(b.created)}`}</span></div></button>`;
#|  };
#|  async function btOpen(id) {
#|    const r = await api('/pets/battle/' + id); if (!r || !r.ok) return fail(r);
#|    const b = r.battle, done = b.status === 'done', open = b.status === 'open';
#|    const offs = b.offers.filter(o => open ? o.status === 'pending' : true);
#|    const oHTML = o => `<div class="pt-row ${o.status === 'accepted' ? 'win' : ''}">${o.kind === 'pet' ? img(o, 'sm') : '<div class="pt-img sm"><span>💰</span></div>'}<div class="pt-grow"><b>${o.kind === 'pet' ? esc(o.name) : mny(o.amount)}</b>
#|      <div class="pt-muted">@${esc(o.uname)}${o.kind === 'pet' ? ' · ' + mny(o.value) : ''}${o.status !== 'pending' ? ' · ' + ({ accepted: '✅', rejected: '❌', withdrawn: '↩️' }[o.status] || '') : ''}</div></div>
#|      ${open && o.status === 'pending' && b.mine ? `<button class="pt-mini ok" data-pt="bt_accept" data-id="${o.id}" data-b="${b.id}">✅</button><button class="pt-mini no" data-pt="bt_reject" data-id="${o.id}" data-b="${b.id}">✖</button>` : ''}
#|      ${open && o.mine && o.status === 'pending' ? `<button class="pt-mini no" data-pt="bt_off_cancel" data-id="${o.id}" data-b="${b.id}">↩️</button>` : ''}</div>`;
#|    const myOffer = b.offers.some(o => o.mine && o.status === 'pending');
#|    R.openSheet(`<div class="pt-sheet"><div class="bt-arena"><div class="bt-a">${img(b, 'lg')}<b>${esc(b.name)}</b><span>@${esc(b.cname)}</span></div><div class="bt-vs big"><i>VS</i></div>
#|      <div class="bt-a">${done && b.won_offer ? (b.won_offer.kind === 'pet' ? img(b.won_offer, 'lg') : '<div class="pt-img lg"><span>💰</span></div>') : b.want_cat ? `<div class="pt-img lg" style="--rc:#ffb020">${b.want_photo ? `<img alt="" src="${esc(photo(b.want_photo))}">` : '<span>🎯</span>'}</div>` : '<div class="pt-img lg"><span>❓</span></div>'}
#|      <b>${done && b.won_offer ? (b.won_offer.kind === 'pet' ? esc(b.won_offer.name) : mny(b.won_offer.amount)) : b.want_cat ? esc(b.want_name) : Lg('Будь-що', 'Что угодно')}</b><span>${done ? '@' + esc(b.oname) : Lg('очікуємо суперника', 'ждём соперника')}</span></div></div>
#|      <div class="pt-tags"><span>${Lg(MODE[b.mode][0], MODE[b.mode][1])}</span>${b.note ? `<span>💬 ${esc(b.note)}</span>` : ''}<span>${Lg('Переможець забирає обидва призи', 'Победитель забирает оба приза')}</span></div>
#|      ${done ? `<div class="pt-info"><div><b>${b.chance}%</b><span>${Lg('шанс творця', 'шанс создателя')}</span></div><div><b>${b.roll}</b><span>ролл</span></div></div>
#|        <button class="pt-btn big" data-pt="bt_replay" data-id="${b.id}">▶️ ${Lg('Переглянути колесо', 'Посмотреть колесо')}</button>
#|        <details class="pt-fair"><summary>🛡 ${Lg('Чесність', 'Честность')}</summary><div class="mono">hash: ${esc(b.seed_hash)}<br>seed: ${esc(b.seed || '')}<br>roll = HMAC-SHA256(seed, "battle:${b.id}:${b.won_offer ? b.won_offer.id : ''}")${Lg(' → перші 10 hex ÷ 2⁴⁰ × 100', ' → первые 10 hex ÷ 2⁴⁰ × 100')}</div></details>`
#|        : `<div class="pt-sec">🤝 ${Lg('Пропозиції', 'Предложения')} (${offs.length})</div>${offs.map(oHTML).join('') || `<div class="pt-muted ctr">${Lg('Поки нічого — будь першим!', 'Пока ничего — будь первым!')}</div>`}
#|        ${open && b.mine ? `<button class="pt-btn ghost big" data-pt="bt_cancel" data-id="${b.id}">✖ ${Lg('Скасувати батл', 'Отменить батл')}</button>` : ''}
#|        ${open && !b.mine && !myOffer ? `<button class="pt-btn big" data-pt="bt_off_open" data-id="${b.id}">🤝 ${Lg('Запропонувати', 'Предложить')}</button>` : ''}`}
#|      ${done ? `<div class="pt-sec">🤝 ${Lg('Пропозиції', 'Предложения')}</div>${offs.map(oHTML).join('')}` : ''}
#|      <div class="pt-muted ctr">🛡 hash: <span class="mono">${esc(b.seed_hash.slice(0, 18))}…</span></div></div>`);
#|  }
#|  function btNew(itemId) {
#|    const p = ST.inv.find(i => i.id === itemId); if (!p) return;
#|    const cat = (ST.catalog || []).slice().sort((a, b) => a.name.localeCompare(b.name));
#|    R.openSheet(`<div class="pt-sheet"><div class="pt-hero" style="--rc:${rcol(p.rarity)}">${img(p, 'lg')}<h2>⚔️ ${Lg('Новий батл', 'Новый батл')}</h2><div class="pt-rar">${esc(p.name)} · ${mny(p.value)}</div></div>
#|      <div class="pt-field"><label>${Lg('Режим', 'Режим')}</label><div class="pt-seg" id="btMode"><button data-pt="bt_mode" data-k="fifty" class="on">🎯 50/50</button><button data-pt="bt_mode" data-k="value" class="">⚖️ ${Lg('За вартістю', 'По стоимости')}</button></div>
#|      <div class="pt-muted">${Lg('«За вартістю» — шанс залежить від ціни вашого пета та ставки суперника.', '«По стоимости» — шанс зависит от цены вашего пета и ставки соперника.')}</div></div>
#|      <div class="pt-field"><label>${Lg('На кого хочеш обмінятись?', 'На кого хочешь обменяться?')}</label><select class="select" id="btWant"><option value="0">${Lg('— Будь-що (пет або гроші) —', '— Что угодно (пет или деньги) —')}</option>${cat.map(c => `<option value="${c.id}">${esc(c.name)} · ${mny(c.value)}</option>`).join('')}</select></div>
#|      <div class="pt-field"><label>${Lg('Коментар (необовʼязково)', 'Комментарий (необязательно)')}</label><input class="input" id="btNote" maxlength="80"></div>
#|      <button class="pt-btn big" data-pt="bt_make" data-id="${p.id}" id="btMake">🚀 ${Lg('Створити батл', 'Создать батл')}</button></div>`);
#|    BT.mode = 'fifty';
#|  }
#|  function btPick() {
#|    const o = ownedList();
#|    R.openSheet(`<div class="pt-sheet"><h2>⚔️ ${Lg('Обери пета для батлу', 'Выбери пета для батла')}</h2>${o.length ? `<div class="pt-grid">${o.map(p => tile(p, `data-pt="bt_new" data-id="${p.id}"`)).join('')}</div>` : empty('🎒', Lg('Немає вільних петів', 'Нет свободных петов'))}</div>`);
#|  }
#|  async function btOffOpen(id) {
#|    const r = await api('/pets/battle/' + id); if (!r || !r.ok) return fail(r);
#|    const b = r.battle, o = ownedList(), min = (ST.fees && ST.fees.pb_min_money) || 1;
#|    const sug = [Math.round(b.value * .5), b.value, Math.round(b.value * 1.5)].filter(v => v >= min);
#|    R.openSheet(`<div class="pt-sheet"><h2>🤝 ${Lg('Твоя пропозиція', 'Твоё предложение')}</h2><div class="pt-muted">${Lg('Проти', 'Против')}: <b>${esc(b.name)}</b> (${mny(b.value)}) ${b.want_cat ? '· ' + Lg('хоче', 'хочет') + ' <b>' + esc(b.want_name) + '</b>' : ''}</div>
#|      <div class="pt-sec">🐾 ${Lg('Запропонувати пета', 'Предложить пета')}</div>
#|      ${o.length ? `<div class="pt-grid">${o.map(p => tile(p, `data-pt="bt_off_pet" data-id="${b.id}" data-item="${p.id}"`, p.cat_id === b.want_cat ? '<span class="pt-star">⭐</span>' : '')).join('')}</div>` : `<div class="pt-muted">${Lg('Немає вільних петів', 'Нет свободных петов')}</div>`}
#|      <div class="pt-sec">💰 ${Lg('Або запропонувати гроші', 'Или предложить деньги')}</div>
#|      <div class="pt-seg sm">${sug.map(v => `<button data-pt="bt_q" data-v="${v}">${fmt(v)}</button>`).join('')}</div>
#|      <input class="input" id="btMoney" type="number" inputmode="decimal" placeholder="${Lg('Сума', 'Сумма')} (${cur()})">
#|      <div class="pt-muted">${Lg('Гроші списуються з картки одразу й повертаються, якщо пропозицію відхилять.', 'Деньги списываются с карты сразу и возвращаются, если предложение отклонят.')}</div>
#|      <button class="pt-btn big" data-pt="bt_off_money" data-id="${b.id}">💰 ${Lg('Запропонувати гроші', 'Предложить деньги')}</button></div>`);
#|  }
#|
#|  // ───────────── колесо ─────────────
#|  const seenGet = () => { try { return JSON.parse(localStorage.getItem('pb_seen') || '[]'); } catch (e) { return []; } };
#|  const seenAdd = id => { try { const s = seenGet(); s.push(id); localStorage.setItem('pb_seen', JSON.stringify(s.slice(-60))); } catch (e) {} };
#|  function playWheel(b) {
#|    if (!b) return;
#|    $('#pwOv') && $('#pwOv').remove();
#|    const ch = Math.max(1, Math.min(99, Number(b.chance) || 50)), a1 = ch * 3.6, pt = (a, r = 96) => `${(r * Math.sin(a * Math.PI / 180)).toFixed(2)} ${(-r * Math.cos(a * Math.PI / 180)).toFixed(2)}`;
#|    const seg = (s, e, col) => `<path d="M0 0 L${pt(s)} A96 96 0 ${e - s > 180 ? 1 : 0} 1 ${pt(e)} Z" fill="${col}"/>`;
#|    const nm = (a0, a1_, n) => `<text transform="rotate(${(a0 + a1_) / 2}) translate(0 -58)" text-anchor="middle" class="pw-t">${esc(String(n).slice(0, 11))}</text>`;
#|    const won = b.winner === b.creator, wname = won ? b.cname : b.oname, wo = b.won_offer;
#|    const prize = `${esc(b.name)} + ${wo ? (wo.kind === 'pet' ? esc(wo.name) : mny(wo.amount)) : ''}`;
#|    const o = document.createElement('div'); o.id = 'pwOv'; o.className = 'pw-ov';
#|    o.innerHTML = `<div class="pw-box"><div class="pw-title">⚔️ ${Lg('Батл', 'Батл')} #${b.id}</div>
#|      <div class="pw-vs"><div class="pw-p a"><b>${esc(b.cname)}</b><span>${esc(b.name)}</span></div><i>VS</i><div class="pw-p b"><b>${esc(b.oname)}</b><span>${wo ? (wo.kind === 'pet' ? esc(wo.name) : mny(wo.amount)) : ''}</span></div></div>
#|      <div class="pw-wheel"><div class="pw-arrow"></div><svg class="pw-disc" viewBox="-100 -100 200 200" id="pwDisc"><circle r="99" fill="#111"/>${seg(0, a1, '#ffb020')}${seg(a1, 360, '#7c4dff')}${nm(0, a1, b.cname)}${nm(a1, 360, b.oname)}<circle r="14" fill="#0b0712" stroke="#fff3" stroke-width="2"/></svg></div>
#|      <div class="pw-res" id="pwRes"><span class="pw-sp">${Lg('Крутимо…', 'Крутим…')}</span></div><button class="pt-btn ghost hidden" id="pwClose">${Lg('Закрити', 'Закрыть')}</button></div>`;
#|    document.body.appendChild(o);
#|    const disc = $('#pwDisc'), end = () => { $('#pwRes').innerHTML = `<div class="pw-win"><div>🏆</div><b>${esc(wname)}</b><span>${Lg('забирає', 'забирает')}: ${prize}</span></div>`; $('#pwClose').classList.remove('hidden'); hap('success'); try { window.Effects && Effects.burst && Effects.burst(innerWidth / 2, innerHeight * .5, { count: 90, spread: 1.6 }); } catch (e) {} };
#|    $('#pwClose').onclick = () => { o.classList.add('out'); setTimeout(() => o.remove(), 300); };
#|    const target = 360 * 7 + (360 - ((Number(b.roll) || 0) * 3.6) % 360);
#|    if (rm()) { disc.style.transform = `rotate(${target}deg)`; end(); return; }
#|    let n = 0; const tick = setInterval(() => { hap('light'); if (++n > 30) clearInterval(tick); }, 170);
#|    requestAnimationFrame(() => requestAnimationFrame(() => { disc.style.transition = 'transform 6s cubic-bezier(.1,.75,.12,1)'; disc.style.transform = `rotate(${target}deg)`; }));
#|    setTimeout(() => { clearInterval(tick); end(); }, 6200);
#|  }
#|  async function watchDone() {
#|    if (document.hidden || $('#pwOv') || $('#regOv')) return;
#|    const r = await api('/pets/battles?scope=mine&limit=6'); if (!r || !r.ok) return;
#|    const seen = seenGet();
#|    for (const b of r.items) {
#|      if (b.status !== 'done' || seen.includes(b.id)) continue;
#|      seenAdd(b.id);
#|      if (Date.now() / 1000 - b.finished > 240) continue;
#|      const d = await api('/pets/battle/' + b.id); if (d && d.ok) { playWheel(d.battle); break; }
#|    }
#|  }
#|
#|  // ───────────── дії ─────────────
#|  const refreshTab = () => { const t = R.S.tab; if (t === 'upg') battlesTab(); else if (t === 'market') marketTab(); else if (t === 'inv') invTab(); };
#|  const doit = async (a, b = {}) => { const r = await api('/pets/do', { a, ...b }); if (!r.ok) fail(r); return r; };
#|  const H = {
#|    inv_f: el => { INV.f = el.dataset.k; invTab(); },
#|    inv_open: el => invOpen(+el.dataset.id),
#|    goto: el => R.go(el.dataset.to),
#|    sell: async el => { const r = await doit('sell', { item: +el.dataset.id, price: $('#ptPrice').value }); if (!r.ok) return; hap('success'); R.closeSheet(); R.toast(Lg('Пета виставлено на маркет 🏪', 'Пет выставлен на маркет 🏪'), 'success'); MK.sub = 'mine'; R.go('market'); },
#|    wd: el => { const p = ST.inv.find(i => i.id === +el.dataset.id), fee = (ST.fees.pet_wd_fee || 0);
#|      R.openSheet(`<div class="pt-sheet"><h2>📤 ${Lg('Вивести в гру', 'Вывести в игру')}</h2><div class="pt-muted">${Lg('Адмін передасть пета на твій акаунт Roblox.', 'Админ передаст пета на твой аккаунт Roblox.')}${fee ? ' ' + Lg('Комісія', 'Комиссия') + ' ' + fee + '%.' : ''}</div>
#|        <div class="pt-field"><label>${Lg('Нік у Roblox', 'Ник в Roblox')}</label><input class="input" id="wdNick" maxlength="30" value="${esc(ST.me.name || '')}"></div><button class="pt-btn big" data-pt="wd_go" data-id="${p.id}">📤 ${Lg('Запросити виведення', 'Запросить вывод')}</button></div>`); },
#|    wd_go: async el => { const r = await doit('wd', { item: +el.dataset.id, nick: $('#wdNick').value }); if (!r.ok) return; R.closeSheet(); R.toast(Lg('Заявку надіслано адміну 📤', 'Заявка отправлена админу 📤'), 'success'); invTab(); },
#|    mk_sub: el => { MK.sub = el.dataset.k; renderMk(); },
#|    mk_game: async el => { MK.game = el.dataset.k; await loadMarket(); renderMk(); },
#|    mk_open: el => mkOpen(+el.dataset.id),
#|    unlist: async el => { const r = await doit('unlist', { id: +el.dataset.id }); if (r.ok) { R.closeSheet(); R.toast(Lg('Лот знято', 'Лот снят')); marketTab(); } },
#|    buy: async el => { el.disabled = true; const r = await doit('buy', { id: +el.dataset.id }); if (!r.ok) { el.disabled = false; return; } hap('success'); R.closeSheet(); R.toast(Lg(`Куплено: ${r.res.name} 🎉`, `Куплено: ${r.res.name} 🎉`), 'success'); try { Effects.burst(innerWidth / 2, innerHeight * .5, { count: 60 }); } catch (e) {} MK.sub = 'inv'; marketTab(); },
#|    bt_sub: el => { BT.sub = el.dataset.k; battlesTab(); },
#|    bt_open: el => btOpen(+el.dataset.id),
#|    bt_pick: btPick,
#|    bt_new: el => btNew(+el.dataset.id),
#|    bt_mode: el => { BT.mode = el.dataset.k; $$('#btMode button').forEach(b => b.classList.toggle('on', b === el)); },
#|    bt_make: async el => { el.disabled = true; const r = await doit('bt_create', { item: +el.dataset.id, want: +$('#btWant').value, mode: BT.mode || 'fifty', note: $('#btNote').value }); if (!r.ok) { el.disabled = false; return; } hap('success'); R.closeSheet(); R.toast(Lg('Батл створено ⚔️', 'Батл создан ⚔️'), 'success'); BT.sub = 'mine'; R.go('upg'); },
#|    bt_cancel: async el => { const r = await doit('bt_cancel', { id: +el.dataset.id }); if (r.ok) { R.closeSheet(); R.toast(Lg('Батл скасовано, пета повернуто', 'Батл отменён, пет возвращён')); battlesTab(); } },
#|    bt_off_open: el => btOffOpen(+el.dataset.id),
#|    bt_q: el => { $('#btMoney').value = el.dataset.v; },
#|    bt_off_pet: async el => { const r = await doit('bt_offer', { id: +el.dataset.id, kind: 'pet', item: +el.dataset.item }); if (r.ok) { hap('success'); R.closeSheet(); R.toast(Lg('Пропозицію надіслано 🤝', 'Предложение отправлено 🤝'), 'success'); battlesTab(); } },
#|    bt_off_money: async el => { const r = await doit('bt_offer', { id: +el.dataset.id, kind: 'money', amount: $('#btMoney').value }); if (r.ok) { hap('success'); R.closeSheet(); R.toast(Lg('Пропозицію надіслано 🤝', 'Предложение отправлено 🤝'), 'success'); battlesTab(); } },
#|    bt_off_cancel: async el => { const r = await doit('bt_offer_cancel', { id: +el.dataset.id }); if (r.ok) { R.closeSheet(); battlesTab(); } },
#|    bt_reject: async el => { const r = await doit('bt_reject', { id: +el.dataset.id }); if (r.ok) btOpen(+el.dataset.b); },
#|    bt_accept: async el => {
#|      el.disabled = true; const r = await doit('bt_accept', { id: +el.dataset.id }); if (!r.ok) { el.disabled = false; return; }
#|      R.closeSheet(); seenAdd(r.res.id); const d = await api('/pets/battle/' + r.res.id); if (d && d.ok) playWheel(d.battle); battlesTab();
#|    },
#|    bt_replay: async el => { const d = await api('/pets/battle/' + el.dataset.id); if (d && d.ok) { R.closeSheet(); playWheel(d.battle); } },
#|    copy: el => { const t = el.dataset.t; (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).catch(() => { const a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove(); }); R.toast(Lg('Скопійовано ✅', 'Скопировано ✅'), 'success'); hap('light'); },
#|    flip: () => { const c = $('#pc'); if (c) { c.classList.toggle('flip'); hap('light'); } },
#|  };
#|  document.addEventListener('click', e => { const el = e.target.closest('[data-pt]'); if (!el || !H[el.dataset.pt]) return; e.preventDefault(); H[el.dataset.pt](el); });
#|
#|  // ───────────── нова віртуальна картка ─────────────
#|  const grp = n => String(n || '').replace(/\D/g, '').replace(/(.{4})/g, '$1 ').trim();
#|  function cardHTML(w) {
#|    return `<div class="pc-scene" id="pcScene"><div class="pc t-${esc(w.theme)} ${w.frozen ? 'frozen' : ''}" id="pc" data-pt="flip">
#|      <div class="pc-face front"><div class="pc-bg"></div><div class="pc-orb a"></div><div class="pc-orb b"></div><div class="pc-holo"></div><div class="pc-glare"></div>
#|        <div class="pc-top"><b>RKIFY <em>PAY</em></b><span class="pc-vip">${esc(w.vip.icon)} ${esc(w.vip.name)}</span>
#|          <svg class="pc-nfc" viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M8 6a8 8 0 0 1 0 12M12 4a12 12 0 0 1 0 16M16 2a16 16 0 0 1 0 20"/></svg></div>
#|        <div class="pc-chip"><i></i><i></i><i></i><i></i></div>
#|        <div class="pc-num">${grp(w.card).split(' ').map(g => `<span>${g}</span>`).join('')}</div>
#|        <div class="pc-bot"><div><small>${Lg('ВЛАСНИК', 'ВЛАДЕЛЕЦ')}</small><b>${esc(w.holder || 'PLAYER')}</b></div><div><small>VALID</small><b>${esc(w.exp)}</b></div><div class="pc-logo"><i></i><i></i></div></div>
#|        ${w.frozen ? `<div class="pc-ice">❄️ ${Lg('ЗАМОРОЖЕНО', 'ЗАМОРОЖЕНО')}</div>` : ''}</div>
#|      <div class="pc-face back"><div class="pc-bg"></div><div class="pc-strip"></div><div class="pc-sign"><span>${Lg('Підпис', 'Подпись')}</span><b>${esc(w.cvv)}</b></div>
#|        <p>${Lg('Віртуальна картка діє лише в цьому боті: оплата замовлень, маркет петів, перекази. Це не банківська картка.', 'Виртуальная карта действует только в этом боте: оплата заказов, маркет петов, переводы. Это не банковская карта.')}</p></div></div></div>
#|      <div class="pc-actions"><button data-pt="copy" data-t="${esc(String(w.card))}">📋 ${Lg('Номер картки', 'Номер карты')}</button><button data-pt="flip">🔄 ${Lg('Перевернути', 'Перевернуть')}</button></div>
#|      <div class="pc-stats"><div class="in"><span>⬇️ ${Lg('Надходження за 30 дн', 'Поступления за 30 дн')}</span><b>+${mny(w.month_in)}</b></div><div class="out"><span>⬆️ ${Lg('Витрати за 30 дн', 'Расходы за 30 дн')}</span><b>−${mny(w.month_out)}</b></div></div>`;
#|  }
#|  function tilt() {
#|    const sc = $('#pcScene'), c = $('#pc'); if (!sc || !c || rm()) return;
#|    let raf = 0;
#|    const set = (x, y) => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { c.style.setProperty('--ry', (x * 16).toFixed(2) + 'deg'); c.style.setProperty('--rx', (-y * 12).toFixed(2) + 'deg'); c.style.setProperty('--mx', ((x + 1) * 50).toFixed(1) + '%'); c.style.setProperty('--my', ((y + 1) * 50).toFixed(1) + '%'); }); };
#|    sc.addEventListener('pointermove', e => { const r = sc.getBoundingClientRect(); c.classList.add('live'); set(((e.clientX - r.left) / r.width) * 2 - 1, ((e.clientY - r.top) / r.height) * 2 - 1); });
#|    const rst = () => { c.classList.remove('live'); c.style.setProperty('--rx', '0deg'); c.style.setProperty('--ry', '0deg'); };
#|    sc.addEventListener('pointerleave', rst); sc.addEventListener('pointerup', () => setTimeout(rst, 600));
#|    if (window.DeviceOrientationEvent) window.addEventListener('deviceorientation', ev => { if (!document.body.contains(c) || ev.gamma == null) return; c.classList.add('live'); set(Math.max(-1, Math.min(1, ev.gamma / 30)), Math.max(-1, Math.min(1, ((ev.beta || 0) - 45) / 30))); }, { passive: true });
#|  }
#|  async function enhanceWallet() {
#|    const w = await api('/vault/state'); if (!w || !w.ok) return;
#|    const old = $('.ar-scene'); if (!old) return;
#|    const box = document.createElement('div'); box.className = 'pc-wrap'; box.innerHTML = cardHTML(w);
#|    old.replaceWith(box); tilt();
#|    const big = $('#walBig'); if (big && !rm()) { const to = w.balance, t0 = performance.now(); const step = t => { const k = Math.min(1, (t - t0) / 900), v = to * (1 - Math.pow(1 - k, 3)); big.textContent = `${fmt(v)} ${w.cur}`; if (k < 1 && document.body.contains(big)) requestAnimationFrame(step); }; requestAnimationFrame(step); }
#|  }
#|  // попередній перегляд отримувача при переказі
#|  new MutationObserver(() => {
#|    const i = $('#trC'); if (!i || i.dataset.pv) return; i.dataset.pv = 1;
#|    const pv = document.createElement('div'); pv.className = 'pt-muted'; pv.id = 'trPv'; i.after(pv); let tm;
#|    i.addEventListener('input', () => { clearTimeout(tm); const d = i.value.replace(/\D/g, ''); if (d.length < 16) { pv.textContent = ''; return; } tm = setTimeout(async () => { const r = await api('/card/lookup?card=' + d); pv.innerHTML = r && r.ok ? `✅ ${Lg('Отримувач', 'Получатель')}: <b>${esc(r.to.name)}</b>` : `❌ ${Lg('Картку не знайдено', 'Карта не найдена')}`; }, 300); });
#|  }).observe(document.body, { childList: true, subtree: true });
#|
#|  // ───────────── підключення ─────────────
#|  P.boot = () => {
#|    R = window.RK;
#|    if (R.S.texts) R.S.texts.tab_upg = Lg('Батли', 'Батлы');
#|    const tu = $('#t_upg'); if (tu) tu.textContent = Lg('Батли', 'Батлы');
#|    const bt = $('#tabbar [data-tab="upg"]'); if (bt) { bt.classList.remove('hidden'); const s = bt.querySelector('span'); if (s) s.textContent = '⚔️'; }
#|    const X = window.RKX; X.tabs.upg = battlesTab; X.tabs.inv = invTab;
#|    window.__marketTab = marketTab;
#|    const ow = window.__walletTab; if (ow && !ow.__pw) { window.__walletTab = async function () { await ow.apply(this, arguments); await enhanceWallet(); }; window.__walletTab.__pw = 1; }
#|    load();
#|    setTimeout(() => { api('/pets/battles?scope=mine&limit=10').then(r => { if (r && r.ok) r.items.forEach(b => { if (b.status === 'done' && Date.now() / 1000 - b.finished > 240) seenAdd(b.id); }); }); }, 800);
#|    setInterval(watchDone, 9000);
#|  };
#|  R = window.RK;
#|  if (window.RKX) { const oi = window.RKX.init; window.RKX.init = function (rk) { oi.call(this, rk); try { P.boot(); } catch (e) { console.warn('pets boot', e); } }; }
#|  if (window.__petsResolve) window.__petsResolve();
#|})();
#|@@END
#|@@FILE shopbot/webapp/polish.css
#|/* RKIFY polish: золота монета, живий баланс, нова арена та маркет 2.0 */
#|:root { --coin: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3CradialGradient id='g' cx='.35' cy='.3' r='.85'%3E%3Cstop offset='0' stop-color='%23fff7b8'/%3E%3Cstop offset='.35' stop-color='%23ffd23f'/%3E%3Cstop offset='.75' stop-color='%23f0a000'/%3E%3Cstop offset='1' stop-color='%23b86a00'/%3E%3C/radialGradient%3E%3ClinearGradient id='r' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%23fff1a0'/%3E%3Cstop offset='.5' stop-color='%23e59500'/%3E%3Cstop offset='1' stop-color='%238a4b00'/%3E%3C/linearGradient%3E%3C/defs%3E%3Ccircle cx='32' cy='32' r='30' fill='url(%23r)'/%3E%3Ccircle cx='32' cy='32' r='26' fill='url(%23g)'/%3E%3Ccircle cx='32' cy='32' r='21' fill='none' stroke='%23b36b00' stroke-opacity='.55' stroke-width='2'/%3E%3Cpath d='M32 17l4.4 9 9.9 1.4-7.2 7 1.8 9.8L32 39.4l-8.9 4.8 1.8-9.8-7.2-7 9.9-1.4z' fill='%23fff2a8' stroke='%23b36b00' stroke-opacity='.6' stroke-width='1.4' stroke-linejoin='round'/%3E%3Cpath d='M14 22a21 21 0 0 1 14-9' fill='none' stroke='%23fff' stroke-opacity='.75' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E"); --gold1: #fff0a0; --gold2: #ffc933; --gold3: #ff9d00; }
#|
#|/* ───────── золота монета замість сірої емодзі 🪙 ───────── */
#|rk-coin.cn { display: inline-block; width: 1.12em; height: 1.12em; vertical-align: -.2em; margin: 0 .1em 0 0; background: var(--coin) center / contain no-repeat; filter: drop-shadow(0 .05em .05em rgba(120, 60, 0, .5)); flex: none; }
#|body.anim rk-coin.cn.spin { animation: cnSpin 3.6s linear infinite; }
#|@keyframes cnSpin { 0% { transform: rotateY(0); } 100% { transform: rotateY(360deg); } }
#|.ar-coin { background: none !important; box-shadow: none !important; font-size: 0 !important; filter: drop-shadow(0 14px 22px rgba(255, 170, 0, .45)); }
#|.ar-coin rk-coin.cn { width: 100%; height: 100%; margin: 0; vertical-align: top; }
#|.ar-coin.flip { animation: arCoin 1s var(--ease); }
#|
#|/* ───────── баланс угорі ───────── */
#|.tma .chip-wal { background: linear-gradient(135deg, rgba(255, 201, 51, .26), rgba(255, 140, 0, .12)); border: 1px solid rgba(255, 201, 51, .5); box-shadow: 0 0 18px -6px rgba(255, 190, 50, .7), inset 0 1px 0 rgba(255, 255, 255, .25); }
#|.tma .chip-wal b { color: var(--gold1); text-shadow: 0 1px 6px rgba(255, 150, 0, .5); min-width: 1ch; }
#|.tma .chip-wal.bump { animation: balBump .8s var(--spring); }
#|@keyframes balBump { 0% { transform: scale(1); } 30% { transform: scale(1.18); box-shadow: 0 0 28px 2px rgba(255, 201, 51, .8); } 100% { transform: scale(1); } }
#|
#|/* ───────── спільне оновлення дизайну ігор ───────── */
#|.tma .ar-chips { gap: 8px; }
#|.tma .ar-chips span { display: inline-flex; align-items: center; gap: 2px; padding: 8px 13px; background: linear-gradient(160deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke-hi); box-shadow: 0 6px 16px -10px rgba(0, 0, 0, .8); }
#|.tma .ar-chips span:first-child { color: var(--gold1); border-color: rgba(255, 201, 51, .5); background: linear-gradient(160deg, rgba(255, 201, 51, .22), var(--glass)); }
#|.tma .ar-h h2 { font-family: var(--display); letter-spacing: .2px; }
#|.tma .panel.ar-center, .tma .ar-jp { position: relative; overflow: hidden; border-radius: 26px; border: 1px solid var(--stroke-hi); background: radial-gradient(120% 80% at 50% -10%, color-mix(in srgb, var(--accent) 22%, transparent), transparent 60%), linear-gradient(170deg, var(--glass-3), var(--glass)); box-shadow: 0 18px 40px -26px rgba(0, 0, 0, .9); }
#|.tma .ar-stage { border-radius: 22px; background: radial-gradient(70% 90% at 50% 50%, color-mix(in srgb, var(--accent) 14%, transparent), transparent 75%); }
#|.tma .ar-big:not(.ar-win):not(.ar-lose) { background: linear-gradient(180deg, var(--gold1), var(--gold2) 60%, var(--gold3)); -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 2px 10px rgba(255, 160, 0, .3)); }
#|.tma .ar-big .cn, .tma .ar-big rk-coin { -webkit-text-fill-color: initial; }
#|.tma .ar-bets { gap: 8px; }
#|.tma .ar-bets button { min-height: 46px; border-radius: 15px; transition: transform .2s var(--spring), box-shadow .2s; }
#|.tma .ar-bets button.on { background: linear-gradient(135deg, var(--gold1), var(--gold2) 55%, var(--gold3)); color: #4a2a00; border-color: transparent; box-shadow: 0 8px 20px -8px rgba(255, 170, 0, .85); transform: translateY(-2px); }
#|.tma .ar-chest { width: 92px; height: 92px; border-radius: 26px; font-size: 54px; background: linear-gradient(160deg, var(--glass-3), var(--glass)); border: 1px solid var(--stroke-hi); box-shadow: 0 14px 26px -16px #000; }
#|.tma .ar-mines button { border-radius: 16px; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .12), 0 6px 12px -8px #000; }
#|.tma .ar-reel { box-shadow: inset 0 0 22px rgba(0, 0, 0, .55); }
#|.tma .ar-canvas { box-shadow: 0 18px 40px -24px rgba(0, 0, 0, .9); }
#|.tma .ar-lb { padding: 10px 6px; border-radius: 14px; } .tma .ar-lb:nth-child(odd) { background: rgba(255, 255, 255, .025); }
#|
#|@media (prefers-reduced-motion: reduce) { rk-coin.cn.spin, .chip-wal.bump { animation: none !important; } }
#|
#|/* ═════════════ АРЕНА 2.0 ═════════════ */
#|.ax-hero { position: relative; overflow: hidden; border-radius: 28px; padding: 16px; margin: 2px 0 14px; color: #fff; border: 1px solid rgba(255, 255, 255, .2);
#|  background: radial-gradient(120% 140% at 0% 0%, #6d28d9 0, transparent 55%), radial-gradient(120% 120% at 100% 0%, #db2777 0, transparent 52%), radial-gradient(100% 120% at 50% 125%, #f59e0b 0, transparent 58%), #14102b;
#|  box-shadow: 0 26px 50px -24px rgba(124, 58, 237, .75), inset 0 1px 0 rgba(255, 255, 255, .28); }
#|body.anim .ax-hero::before { content: ""; position: absolute; inset: -40%; background: conic-gradient(from 0deg, transparent 0 60%, rgba(255, 255, 255, .13) 75%, transparent 90%); animation: arSpin 14s linear infinite; pointer-events: none; }
#|.ax-fl { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
#|.ax-fl rk-coin { position: absolute; bottom: -24px; font-size: 20px; opacity: .85; }
#|body.anim .ax-fl rk-coin { animation: axRise linear infinite; }
#|@keyframes axRise { 0% { transform: translateY(0) rotate(0) scale(.7); opacity: 0; } 15% { opacity: .9; } 100% { transform: translateY(-190px) rotate(300deg) scale(1.1); opacity: 0; } }
#|.ax-top, .ax-coins, .ax-pills, .ax-xp, .ax-sub { position: relative; z-index: 1; }
#|.ax-top { display: flex; align-items: center; gap: 12px; }
#|.ax-av { --p: 0; width: 62px; height: 62px; border-radius: 50%; flex: none; display: grid; place-items: center; font-size: 31px; position: relative; color: #fff; background: conic-gradient(var(--gold2) calc(var(--p) * 1%), rgba(255, 255, 255, .2) 0); box-shadow: 0 0 22px -4px rgba(255, 201, 51, .7); transition: transform .25s var(--spring); }
#|.ax-av::before { content: ""; position: absolute; inset: 5px; border-radius: 50%; background: radial-gradient(circle at 30% 25%, #3b2a7a, #1b1536); }
#|.ax-av > span { position: relative; } .ax-av:active { transform: scale(.92); }
#|.ax-av em { position: absolute; right: -4px; bottom: -4px; z-index: 2; min-width: 24px; height: 24px; padding: 0 5px; border-radius: 12px; display: grid; place-items: center; font-style: normal; font-size: 12px; font-weight: 800; color: #4a2a00; background: linear-gradient(135deg, var(--gold1), var(--gold3)); border: 2px solid #1b1536; }
#|.ax-who { flex: 1; min-width: 0; } .ax-who b { display: block; font-family: var(--display); font-size: 17px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .ax-who span { font-size: 12px; opacity: .8; }
#|.ax-streak { display: inline-flex; align-items: center; gap: 4px; padding: 6px 11px; border-radius: 999px; font-weight: 800; font-size: 13px; background: rgba(255, 120, 40, .25); border: 1px solid rgba(255, 150, 60, .55); }
#|.ax-coins { display: flex; align-items: center; gap: 10px; margin: 14px 0 10px; }
#|.ax-coins rk-coin.cn { font-size: 42px; margin: 0; vertical-align: baseline; }
#|.ax-coins b { font-family: var(--display); font-size: 40px; line-height: 1; font-variant-numeric: tabular-nums; background: linear-gradient(180deg, #fff7c2, var(--gold2) 60%, var(--gold3)); -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 2px 10px rgba(255, 170, 0, .5)); }
#|.ax-coins span { align-self: flex-end; font-size: 12px; font-weight: 800; opacity: .75; padding-bottom: 5px; }
#|.ax-pills { display: flex; gap: 8px; flex-wrap: wrap; }
#|.ax-pill { display: inline-flex; align-items: center; gap: 6px; padding: 7px 12px; border-radius: 999px; background: rgba(255, 255, 255, .13); border: 1px solid rgba(255, 255, 255, .22); backdrop-filter: blur(8px); font-weight: 800; font-size: 13px; color: #fff; font-variant-numeric: tabular-nums; transition: transform .2s var(--spring); } button.ax-pill:active { transform: scale(.94); }
#|.ax-pips { display: inline-flex; gap: 3px; } .ax-pips i { width: 7px; height: 15px; border-radius: 3px; background: rgba(255, 255, 255, .25); } .ax-pips i.on { background: linear-gradient(#fff3a0, #ffb81f); box-shadow: 0 0 8px #ffb81f; }
#|.ax-xp { height: 8px; border-radius: 5px; background: rgba(255, 255, 255, .18); overflow: hidden; margin-top: 14px; } .ax-xp i { display: block; height: 100%; border-radius: 5px; background: linear-gradient(90deg, #fde047, #fb923c, #f472b6); box-shadow: 0 0 12px rgba(251, 146, 60, .8); transition: width .8s var(--ease); }
#|.ax-xp.cap { height: 5px; margin-top: 7px; opacity: .85; } .ax-xp.cap i { background: linear-gradient(90deg, #34d399, #22d3ee); box-shadow: 0 0 10px rgba(34, 211, 238, .7); }
#|.ax-sub { display: flex; justify-content: space-between; gap: 8px; font-size: 11.5px; opacity: .88; margin-top: 5px; font-variant-numeric: tabular-nums; }
#|
#|.ax-bonus { display: flex; gap: 10px; margin-bottom: 4px; }
#|.ax-bn { flex: 1; min-height: 54px; padding: 8px 12px; border-radius: 18px; display: flex; align-items: center; justify-content: center; gap: 9px; font-weight: 800; font-size: 14px; text-align: left; color: var(--text); border: 1px solid var(--stroke-hi); background: linear-gradient(160deg, var(--glass-3), var(--glass)); transition: transform .2s var(--spring); }
#|.ax-bn:active { transform: scale(.95); } .ax-bn i { font-style: normal; font-size: 24px; } .ax-bn small { display: block; font-size: 11px; font-weight: 700; opacity: .75; }
#|.ax-bn.ready { color: #4a2a00; border-color: transparent; background: linear-gradient(135deg, var(--gold1), var(--gold2) 55%, var(--gold3)); box-shadow: 0 12px 26px -10px rgba(255, 160, 0, .9); }
#|body.anim .ax-bn.ready { animation: axGlow 1.7s ease-in-out infinite; } @keyframes axGlow { 0%, 100% { box-shadow: 0 10px 22px -10px rgba(255, 160, 0, .8); } 50% { box-shadow: 0 12px 34px -4px rgba(255, 190, 40, 1); } }
#|.ax-bn:disabled:not(.ready) { opacity: .8; }
#|
#|.ax-sec { display: flex; align-items: center; gap: 8px; margin: 20px 2px 10px; font-weight: 800; font-size: 15.5px; font-family: var(--display); }
#|.ax-sec::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, var(--stroke-hi), transparent); } .ax-sec small { font-family: inherit; font-weight: 700; font-size: 11.5px; color: var(--text-2); }
#|.ax-feat { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 4px 2px 12px; scrollbar-width: none; margin-top: 14px; } .ax-feat::-webkit-scrollbar { display: none; }
#|.ax-fc { flex: none; width: 74%; max-width: 270px; min-height: 148px; scroll-snap-align: start; position: relative; overflow: hidden; text-align: left; border-radius: 26px; padding: 16px; color: #fff; border: 1px solid rgba(255, 255, 255, .25);
#|  background: radial-gradient(90% 100% at 100% 100%, color-mix(in srgb, var(--c) 70%, #fff) 0, transparent 60%), linear-gradient(150deg, color-mix(in srgb, var(--c) 82%, #000), color-mix(in srgb, var(--c) 35%, #160f2b)); box-shadow: 0 22px 36px -22px var(--c); transition: transform .25s var(--spring); }
#|.ax-fc:active { transform: scale(.96); }
#|.ax-fc em { position: absolute; right: -6px; bottom: -14px; font-style: normal; font-size: 96px; line-height: 1; transform: rotate(-12deg); filter: drop-shadow(0 12px 14px rgba(0, 0, 0, .35)); }
#|body.anim .ax-fc em { animation: arFloat 3.6s ease-in-out infinite; }
#|.ax-fc b { display: block; font-family: var(--display); font-size: 21px; margin-bottom: 4px; text-shadow: 0 2px 10px rgba(0, 0, 0, .35); } .ax-fc span { display: block; font-size: 12.5px; max-width: 62%; opacity: .92; }
#|.ax-fc u { text-decoration: none; position: absolute; left: 16px; bottom: 14px; padding: 8px 16px; border-radius: 999px; font-weight: 800; font-size: 13px; color: #1a1030; background: #fff; box-shadow: 0 8px 16px -8px rgba(0, 0, 0, .6); }
#|.ax-fc i.hot { position: absolute; top: 12px; right: 12px; font-style: normal; font-size: 10.5px; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: #ef4444; color: #fff; letter-spacing: .5px; }
#|
#|.ax-g { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
#|.ax-t { position: relative; overflow: hidden; text-align: left; padding: 14px 12px 12px; min-height: 124px; border-radius: 22px; color: var(--text); border: 1px solid color-mix(in srgb, var(--c) 42%, var(--stroke));
#|  background: radial-gradient(90% 90% at 100% 0%, color-mix(in srgb, var(--c) 36%, transparent), transparent 70%), linear-gradient(165deg, color-mix(in srgb, var(--c) 14%, var(--glass-3)), var(--glass));
#|  transition: transform .25s var(--spring), box-shadow .25s; animation: arIn .5s var(--spring) both; animation-delay: calc(var(--i, 0) * 38ms); }
#|.ax-t:active { transform: scale(.95); box-shadow: 0 0 0 2px var(--c); }
#|.ax-t::after { content: ""; position: absolute; inset: 0; background: linear-gradient(115deg, transparent 40%, rgba(255, 255, 255, .14) 50%, transparent 60%); transform: translateX(-130%); pointer-events: none; }
#|body.anim .ax-t::after { animation: arShine 6s ease-in-out infinite; animation-delay: calc(var(--i, 0) * 450ms); }
#|.ax-orb { width: 48px; height: 48px; border-radius: 16px; display: grid; place-items: center; font-size: 27px; margin-bottom: 9px; background: linear-gradient(145deg, color-mix(in srgb, var(--c) 70%, #fff), color-mix(in srgb, var(--c) 78%, #000)); box-shadow: 0 10px 20px -8px var(--c), inset 0 1px 0 rgba(255, 255, 255, .55); }
#|body.anim .ax-orb { animation: arFloat 3.4s ease-in-out infinite; animation-delay: calc(var(--i, 0) * -280ms); }
#|.ax-t b { display: block; font-size: 14.5px; } .ax-t small { display: block; color: var(--text-2); font-size: 11.5px; margin-top: 2px; line-height: 1.25; }
#|.ax-cost { position: absolute; top: 10px; right: 10px; display: inline-flex; align-items: center; gap: 2px; font-size: 10.5px; font-weight: 800; padding: 3px 8px; border-radius: 999px; background: rgba(0, 0, 0, .38); color: #fff; backdrop-filter: blur(6px); }
#|.ax-cost.free { background: rgba(34, 197, 94, .35); } .ax-cost.live { background: rgba(239, 68, 68, .5); } .ax-cost.pvp { background: rgba(244, 63, 94, .45); }
#|.ax-t:disabled { opacity: .5; }
#|@media (min-width: 560px) { .ax-g { grid-template-columns: repeat(3, 1fr); } }
#|@media (prefers-reduced-motion: reduce) { .ax-fl rk-coin, .ax-orb, .ax-t::after, .ax-fc em, .ax-bn.ready { animation: none !important; } }
#|
#|/* ═════════════ Оплата з балансу ═════════════ */
#|.btn.btn-bal { color: #4a2a00; font-weight: 800; border: 0; background: linear-gradient(135deg, var(--gold1), var(--gold2) 55%, var(--gold3)); box-shadow: 0 12px 26px -12px rgba(255, 160, 0, .9), inset 0 1px 0 rgba(255, 255, 255, .6); }
#|.btn.btn-bal:active { transform: scale(.97); }
#|.balpay { text-align: center; } .balpay h2 { margin: 2px 0 10px; }
#|.bp-ico { width: 64px; height: 64px; margin: 0 auto 6px; border-radius: 20px; display: grid; place-items: center; font-size: 32px; background: linear-gradient(145deg, var(--gold1), var(--gold3)); box-shadow: 0 14px 28px -12px rgba(255, 160, 0, .9); }
#|.bp-sum { display: flex; flex-direction: column; align-items: center; margin: 4px 0 12px; } .bp-sum span { font-size: 12px; color: var(--text-2); font-weight: 800; }
#|.bp-sum b { font-family: var(--display); font-size: 34px; background: linear-gradient(180deg, var(--gold1), var(--gold2) 60%, var(--gold3)); -webkit-background-clip: text; background-clip: text; color: transparent; }
#|.bp-line { display: flex; justify-content: space-between; padding: 9px 12px; margin-bottom: 6px; border-radius: 14px; background: var(--glass-2); border: 1px solid var(--stroke); font-size: 13.5px; } .bp-line b.ok { color: var(--good); } .bp-line b.bad { color: var(--bad); }
#|.bp-need { margin: 10px 0; padding: 10px; border-radius: 14px; background: color-mix(in srgb, var(--bad) 16%, transparent); border: 1px solid color-mix(in srgb, var(--bad) 40%, transparent); font-weight: 700; }
#|
#|/* ═════════════ МАРКЕТ 2.0 ═════════════ */
#|.mx-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin: 4px 0 12px; } .mx-top h2 { font-family: var(--display); font-size: 21px; } .mx-top p { font-size: 12px; color: var(--text-2); margin-top: 2px; }
#|.mx-bal { display: inline-flex; align-items: center; gap: 6px; padding: 9px 14px; border-radius: 999px; font-weight: 800; color: var(--gold1); border: 1px solid rgba(255, 201, 51, .5); background: linear-gradient(135deg, rgba(255, 201, 51, .24), rgba(255, 140, 0, .1)); box-shadow: 0 0 18px -6px rgba(255, 190, 50, .7); }
#|.mx-hero { display: flex; gap: 8px; align-items: stretch; padding: 12px; margin-bottom: 12px; border-radius: 24px; border: 1px solid var(--stroke-hi); background: radial-gradient(120% 140% at 0% 0%, color-mix(in srgb, var(--accent) 28%, transparent), transparent 60%), linear-gradient(165deg, var(--glass-3), var(--glass)); }
#|.mx-stat { flex: 1; display: flex; flex-direction: column; justify-content: center; padding: 4px 6px; } .mx-stat b { font-family: var(--display); font-size: 22px; } .mx-stat span { font-size: 11px; color: var(--text-2); font-weight: 700; }
#|.mx-sell { flex: none; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; min-width: 76px; padding: 8px 12px; border-radius: 18px; font-size: 20px; font-weight: 800; color: #4a2a00; background: linear-gradient(135deg, var(--gold1), var(--gold2) 55%, var(--gold3)); box-shadow: 0 12px 24px -10px rgba(255, 160, 0, .9); transition: transform .2s var(--spring); } .mx-sell span { font-size: 11.5px; } .mx-sell:active { transform: scale(.93); }
#|.mx-tabs { display: flex; gap: 4px; padding: 4px; margin-bottom: 12px; border-radius: 18px; background: var(--glass-2); border: 1px solid var(--stroke); position: sticky; top: 0; z-index: 5; backdrop-filter: blur(14px); }
#|.mx-tabs button { flex: 1; padding: 10px 4px; border-radius: 14px; font-weight: 800; font-size: 12.5px; color: var(--text-2); transition: background .25s, color .25s, transform .2s var(--spring); } .mx-tabs button.on { color: var(--ink); background: linear-gradient(135deg, var(--accent), var(--accent2)); box-shadow: 0 8px 18px -10px var(--accent); } .mx-tabs button:active { transform: scale(.94); }
#|.mx-search { display: flex; align-items: center; gap: 8px; padding: 0 12px; margin-bottom: 10px; border-radius: 16px; background: var(--glass-2); border: 1px solid var(--stroke-hi); } .mx-search input { flex: 1; min-width: 0; height: 46px; background: none; border: 0; outline: 0; color: var(--text); font-size: 15px; } .mx-search button { width: 26px; height: 26px; border-radius: 50%; background: var(--glass-3); color: var(--text); font-size: 12px; }
#|.mx-chips { display: flex; gap: 6px; overflow-x: auto; padding: 2px 0 8px; scrollbar-width: none; align-items: center; } .mx-chips::-webkit-scrollbar { display: none; }
#|.mx-chips button, .mx-ck { flex: none; padding: 8px 13px; border-radius: 999px; background: var(--glass-2); border: 1px solid var(--stroke); font-weight: 800; font-size: 12.5px; color: var(--text); transition: transform .2s var(--spring), background .2s; white-space: nowrap; }
#|.mx-chips button.on { color: var(--ink); background: linear-gradient(135deg, var(--accent), var(--accent2)); border-color: transparent; transform: translateY(-1px); } .mx-chips .sep { flex: none; width: 1px; height: 20px; background: var(--stroke-hi); margin: 0 2px; }
#|.mx-chips.rar button i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--rc); margin-right: 6px; box-shadow: 0 0 8px var(--rc); } .mx-chips.rar button.on { background: color-mix(in srgb, var(--rc) 55%, var(--glass)); color: #fff; }
#|.mx-ck { display: inline-flex; align-items: center; gap: 6px; } .mx-ck input { accent-color: var(--accent); }
#|#mxList.busy { opacity: .5; transition: opacity .2s; }
#|.mx-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; } .mx-grid.sm { grid-template-columns: repeat(3, 1fr); gap: 8px; } @media (min-width: 560px) { .mx-grid { grid-template-columns: repeat(3, 1fr); } }
#|.mx-card { position: relative; display: flex; flex-direction: column; gap: 4px; text-align: left; padding: 8px; border-radius: 22px; color: var(--text); border: 1px solid color-mix(in srgb, var(--rc) 50%, var(--stroke)); background: radial-gradient(100% 70% at 50% 0%, color-mix(in srgb, var(--rc) 26%, transparent), transparent 70%), linear-gradient(180deg, var(--glass-3), var(--glass)); animation: arIn .45s var(--spring) both; animation-delay: calc(var(--i, 0) * 40ms); transition: transform .2s var(--spring), box-shadow .25s; }
#|.mx-card:active { transform: scale(.95); box-shadow: 0 0 0 2px var(--rc); } .mx-card.dim { opacity: .55; }
#|.mx-img { position: relative; aspect-ratio: 1; border-radius: 16px; display: grid; place-items: center; overflow: hidden; background: radial-gradient(circle at 50% 40%, color-mix(in srgb, var(--rc) 35%, transparent), rgba(0, 0, 0, .22)); } .mx-img img { width: 100%; height: 100%; object-fit: contain; filter: drop-shadow(0 8px 10px rgba(0, 0, 0, .45)); } .mx-emo { font-size: 46px; }
#|.mx-fl { position: absolute; left: 6px; bottom: 6px; display: flex; gap: 3px; } .mx-f { font-style: normal; width: 19px; height: 19px; border-radius: 6px; display: grid; place-items: center; font-size: 10.5px; font-weight: 800; color: #fff; background: #475569; } .mx-f.m { background: linear-gradient(135deg, #a855f7, #ec4899); } .mx-f.n { background: linear-gradient(135deg, #22d3ee, #3b82f6); } .mx-f.f { background: #0ea5e9; } .mx-f.r { background: #f97316; }
#|.mx-deal { position: absolute; top: 6px; left: 6px; font-style: normal; font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 999px; color: #052e16; background: linear-gradient(135deg, #86efac, #22c55e); box-shadow: 0 6px 12px -6px #22c55e; }
#|.mx-mine, .mx-gm { position: absolute; top: 6px; right: 6px; font-style: normal; font-size: 10px; font-weight: 800; padding: 3px 8px; border-radius: 999px; background: rgba(0, 0, 0, .55); color: #fff; } .mx-gm { top: auto; bottom: 6px; background: rgba(0, 0, 0, .45); }
#|.mx-nm { font-size: 13.5px; padding: 0 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#|.mx-pr { display: flex; align-items: baseline; gap: 6px; padding: 0 3px; } .mx-pr b { font-family: var(--display); font-size: 15px; color: var(--gold1); } .mx-pr s { font-size: 11px; color: var(--text-2); }
#|.mx-sl { display: flex; align-items: center; gap: 6px; padding: 2px 3px 2px; font-size: 11.5px; color: var(--text-2); min-width: 0; } .mx-sl span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .mx-sl u { text-decoration: none; color: var(--good); font-weight: 800; }
#|.mx-ava { flex: none; font-style: normal; width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center; font-size: 11px; font-weight: 800; color: #fff; background: linear-gradient(135deg, var(--accent2), #7c3aed); }
#|.mx-foot { text-align: center; color: var(--text-2); font-size: 12px; margin: 12px 0 4px; }
#|.mx-empty { text-align: center; padding: 34px 14px; border-radius: 24px; border: 1px dashed var(--stroke-hi); background: var(--glass); } .mx-empty span { display: block; font-size: 44px; margin-bottom: 6px; } .mx-empty b { display: block; } .mx-empty small { display: block; color: var(--text-2); margin-top: 4px; font-size: 12.5px; }
#|.mx-skel { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; } .mx-skel i { height: 190px; border-radius: 22px; background: linear-gradient(110deg, var(--glass) 30%, var(--glass-3) 50%, var(--glass) 70%); background-size: 200% 100%; animation: mxSk 1.2s linear infinite; } @keyframes mxSk { to { background-position: -200% 0; } }
#|.mx-sec { display: flex; align-items: center; gap: 8px; margin: 18px 2px 8px; font-weight: 800; font-family: var(--display); font-size: 15px; } .mx-sec small { color: var(--text-2); font-family: inherit; }
#|
#|/* картка / аркуші */
#|.mx-sheet { --rc: var(--accent); } .mx-sheet h2 { text-align: center; margin: 4px 0 8px; }
#|.mx-hero-img { position: relative; height: 190px; border-radius: 24px; display: grid; place-items: center; overflow: hidden; background: radial-gradient(circle at 50% 45%, color-mix(in srgb, var(--rc) 45%, transparent), rgba(0, 0, 0, .3) 75%); border: 1px solid color-mix(in srgb, var(--rc) 55%, var(--stroke)); } .mx-hero-img.sm { height: 120px; }
#|.mx-hero-img img { position: relative; max-width: 80%; max-height: 86%; object-fit: contain; filter: drop-shadow(0 14px 16px rgba(0, 0, 0, .5)); } .mx-hero-img .mx-emo { position: relative; font-size: 84px; }
#|.mx-glow { position: absolute; inset: -30%; background: conic-gradient(from 0deg, transparent, color-mix(in srgb, var(--rc) 55%, transparent), transparent 40%, color-mix(in srgb, var(--rc) 40%, transparent), transparent 80%); } body.anim .mx-glow { animation: arSpin 9s linear infinite; }
#|.mx-tags { display: flex; gap: 6px; flex-wrap: wrap; justify-content: center; margin-bottom: 10px; } .mx-tags span { display: inline-flex; gap: 3px; align-items: center; padding: 5px 11px; border-radius: 999px; font-size: 12px; font-weight: 800; background: var(--glass-2); border: 1px solid var(--stroke); text-transform: capitalize; } .mx-tags .r { color: #fff; background: color-mix(in srgb, var(--rc) 60%, var(--glass)); border-color: transparent; }
#|.mx-price { display: flex; flex-direction: column; align-items: center; gap: 6px; margin: 4px 0 10px; } .mx-price > b { font-family: var(--display); font-size: 34px; background: linear-gradient(180deg, var(--gold1), var(--gold2) 60%, var(--gold3)); -webkit-background-clip: text; background-clip: text; color: transparent; }
#|.mx-chip { padding: 4px 11px; border-radius: 999px; font-size: 12px; font-weight: 800; background: var(--glass-2); border: 1px solid var(--stroke); } .mx-chip.good { color: #4ade80; border-color: rgba(74, 222, 128, .5); } .mx-chip.warn { color: #fb923c; border-color: rgba(251, 146, 60, .5); }
#|.mx-ref, .mx-line { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 10px 12px; margin-bottom: 6px; border-radius: 14px; background: var(--glass-2); border: 1px solid var(--stroke); font-size: 13.5px; } .mx-line b.ok { color: var(--good); } .mx-line b.bad { color: var(--bad); }
#|.mx-seller { display: flex; align-items: center; gap: 10px; padding: 10px 12px; margin: 8px 0; border-radius: 16px; background: var(--glass-2); border: 1px solid var(--stroke); } .mx-seller .mx-ava { width: 38px; height: 38px; font-size: 16px; } .mx-seller b { display: block; } .mx-seller span { font-size: 12px; color: var(--text-2); }
#|.mx-desc { padding: 10px 12px; border-radius: 14px; background: var(--glass); font-size: 13px; color: var(--text-2); margin-bottom: 8px; }
#|.mx-need { margin: 10px 0 8px; padding: 10px; text-align: center; border-radius: 14px; font-weight: 700; background: color-mix(in srgb, var(--bad) 16%, transparent); border: 1px solid color-mix(in srgb, var(--bad) 40%, transparent); }
#|.mx-safe, .mx-muted { text-align: center; font-size: 12px; color: var(--text-2); margin: 8px 0; } .mx-muted { text-align: left; }
#|.mx-steps { display: grid; gap: 6px; margin: 8px 0 10px; } .mx-steps div { display: flex; align-items: center; gap: 10px; font-size: 12.5px; color: var(--text-2); } .mx-steps i { flex: none; width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center; font-style: normal; font-weight: 800; font-size: 12px; color: var(--ink); background: linear-gradient(135deg, var(--accent), var(--accent2)); }
#|.mx-opt { display: flex; align-items: center; gap: 12px; width: 100%; padding: 14px; margin-bottom: 10px; text-align: left; border-radius: 20px; color: var(--text); border: 1px solid var(--stroke-hi); background: linear-gradient(160deg, var(--glass-3), var(--glass)); transition: transform .2s var(--spring); } .mx-opt:active { transform: scale(.97); }
#|.mx-opt i { flex: none; width: 48px; height: 48px; border-radius: 16px; display: grid; place-items: center; font-style: normal; font-size: 26px; background: linear-gradient(135deg, var(--accent), var(--accent2)); } .mx-opt div { flex: 1; } .mx-opt b { display: block; } .mx-opt span { font-size: 12px; color: var(--text-2); } .mx-opt em { font-style: normal; font-size: 22px; color: var(--text-2); }
#|.mx-field { margin-bottom: 10px; flex: 1; } .mx-field label { display: block; font-size: 12px; font-weight: 800; color: var(--text-2); margin-bottom: 5px; } .mx-row { display: flex; gap: 8px; }
#|.mx-net { min-height: 20px; text-align: center; margin: 4px 0 10px; font-size: 13px; color: var(--text-2); } .mx-net b { color: var(--gold1); }
#|.mx-photo { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; } .mx-photo img { width: 48px; height: 48px; border-radius: 12px; object-fit: cover; }
#|
#|/* мої / угоди */
#|.mx-row2 { display: flex; align-items: center; gap: 10px; width: 100%; padding: 9px; margin-bottom: 8px; text-align: left; color: var(--text); border-radius: 18px; border: 1px solid var(--stroke); background: linear-gradient(160deg, var(--glass-3), var(--glass)); } .mx-row2 .g { flex: 1; min-width: 0; } .mx-row2 .g b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .mx-row2 small { color: var(--text-2); font-size: 11.5px; }
#|.mx-th { flex: none; width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center; overflow: hidden; background: color-mix(in srgb, var(--rc, var(--accent)) 25%, rgba(0, 0, 0, .25)); } .mx-th img { width: 100%; height: 100%; object-fit: contain; } .mx-th .mx-emo { font-size: 24px; }
#|.mx-x { flex: none; width: 34px; height: 34px; border-radius: 50%; background: color-mix(in srgb, var(--bad) 22%, transparent); color: var(--text); } .mx-pos { color: var(--good); } .mx-neg { color: var(--bad); }
#|.mx-st { flex: none; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 800; background: var(--glass-2); border: 1px solid var(--stroke); } .mx-st.s-active, .mx-st.s-done, .mx-st.s-sold { color: var(--good); } .mx-st.s-pending, .mx-st.s-paid, .mx-st.s-sent, .mx-st.s-reserved { color: var(--warn); } .mx-st.s-dispute, .mx-st.s-cancelled, .mx-st.s-rejected { color: var(--bad); }
#|.mx-deal-card { padding: 12px; margin-bottom: 10px; border-radius: 20px; border: 1px solid var(--stroke-hi); background: linear-gradient(160deg, var(--glass-3), var(--glass)); } .mx-deal-card .top { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 4px; } .mx-deal-card small { display: block; color: var(--text-2); font-size: 12px; }
#|.mx-deal-card .tl { display: flex; gap: 4px; margin: 10px 0 4px; } .mx-deal-card .tl i { flex: 1; font-style: normal; text-align: center; font-size: 10.5px; font-weight: 800; padding: 6px 2px; border-radius: 10px; color: var(--text-2); background: var(--glass-2); } .mx-deal-card .tl i.on { color: var(--ink); background: linear-gradient(135deg, var(--accent), var(--accent2)); }
#|.mx-acts { display: flex; gap: 8px; margin-top: 8px; flex-wrap: wrap; } .mx-acts .btn { flex: 1; }
#|.mx-qh { display: flex; gap: 12px; align-items: center; padding: 12px; margin-bottom: 12px; border-radius: 20px; border: 1px solid rgba(255, 201, 51, .4); background: linear-gradient(135deg, rgba(255, 201, 51, .16), var(--glass)); } .mx-qh i { font-style: normal; font-size: 30px; } .mx-qh span { display: block; font-size: 12px; color: var(--text-2); margin-top: 2px; }
#|.mx-qf { padding: 12px; margin-top: 8px; border-radius: 20px; border: 1px solid var(--stroke-hi); background: var(--glass); } .btnrow { cursor: pointer; }
#|@media (prefers-reduced-motion: reduce) { .mx-card, .mx-glow, .mx-skel i { animation: none !important; } }
#|@@END
#|@@FILE shopbot/webapp/polish.js
#|/* RKIFY polish: золота монета замість 🪙, живий баланс угорі (кеш + повтори + автооновлення) */
#|(() => {
#|  'use strict';
#|  const $ = (s, el = document) => el.querySelector(s);
#|  const sleep = ms => new Promise(r => setTimeout(r, ms));
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|
#|  // ───────────── золота монета ─────────────
#|  const COIN = '\u{1FA99}';
#|  const SKIP = new Set(['SCRIPT', 'STYLE', 'TEXTAREA', 'INPUT', 'OPTION', 'SELECT', 'TITLE', 'NOSCRIPT', 'RK-COIN']);
#|  const coinEl = () => { const c = document.createElement('rk-coin'); c.className = 'cn'; c.setAttribute('role', 'img'); c.setAttribute('aria-label', 'coin'); return c; };
#|  function convText(n) {
#|    const p = n.parentNode; if (!p || SKIP.has(p.nodeName) || !n.nodeValue.includes(COIN)) return;
#|    const parts = n.nodeValue.split(COIN), f = document.createDocumentFragment();
#|    parts.forEach((s, i) => { if (s) f.appendChild(document.createTextNode(s)); if (i < parts.length - 1) f.appendChild(coinEl()); });
#|    p.replaceChild(f, n);
#|  }
#|  function conv(root) {
#|    if (root.nodeType === 3) return convText(root);
#|    if (root.nodeType !== 1 || SKIP.has(root.nodeName)) return;
#|    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: n => (n.nodeValue.includes(COIN) && n.parentNode && !SKIP.has(n.parentNode.nodeName)) ? 1 : 2 });
#|    const list = []; while (w.nextNode()) list.push(w.currentNode);
#|    list.forEach(convText);
#|  }
#|  const mo = new MutationObserver(ms => {
#|    for (const m of ms) {
#|      if (m.type === 'characterData') { if (m.target.nodeValue && m.target.nodeValue.includes(COIN)) convText(m.target); continue; }
#|      m.addedNodes.forEach(conv);
#|    }
#|  });
#|  const startCoins = () => { conv(document.body); mo.observe(document.body, { childList: true, subtree: true, characterData: true }); };
#|  if (document.body) startCoins(); else document.addEventListener('DOMContentLoaded', startCoins);
#|
#|  // ───────────── баланс ─────────────
#|  const uid = () => { try { return Telegram.WebApp.initDataUnsafe.user.id; } catch (e) { return 'x'; } };
#|  const KEY = () => 'rk_bal_' + uid();
#|  let BAL = null, shown = null, anim = 0;
#|
#|  function paint(animate) {
#|    const el = $('#walBal'); if (!el || !BAL) return;
#|    const to = BAL.balance, from = shown == null ? to : shown;
#|    shown = to;
#|    if (!animate || from === to || (window.RK && window.RK.reduceMotion && window.RK.reduceMotion())) { el.textContent = fmt(to); return; }
#|    cancelAnimationFrame(anim);
#|    const t0 = performance.now(), dur = 800, chip = $('#walletBtn');
#|    if (chip && to > from) { chip.classList.remove('bump'); void chip.offsetWidth; chip.classList.add('bump'); }
#|    const step = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3); el.textContent = fmt(from + (to - from) * e); if (k < 1) anim = requestAnimationFrame(step); else el.textContent = fmt(to); };
#|    anim = requestAnimationFrame(step);
#|  }
#|
#|  const RKBAL = window.RKBAL = {
#|    get: () => BAL,
#|    set(b, animate = true) {
#|      if (!b || b.balance == null || isNaN(+b.balance)) return;
#|      BAL = { balance: +b.balance, cur: b.cur || (BAL && BAL.cur) || '₴' };
#|      paint(animate);
#|      try { localStorage.setItem(KEY(), JSON.stringify(BAL)); } catch (e) {}
#|      document.dispatchEvent(new CustomEvent('rk:balance', { detail: BAL }));
#|    },
#|    // кілька спроб: перший запит на старті може впасти, коли паралельно вантажаться пети/арена
#|    async refresh() {
#|      const R = window.RK; if (!R) return null;
#|      for (let i = 0; i < 4; i++) {
#|        try {
#|          const r = await R.api('/vault/state');
#|          if (r && r.ok) { this.set({ balance: r.balance, cur: r.cur }); try { window.__AR && window.__AR.setW && window.__AR.setW(r); } catch (e) {} return r; }
#|          if (r && (r.error === 'auth' || r.error === 'banned')) return null;
#|        } catch (e) {}
#|        await sleep(450 * (i + 1));
#|      }
#|      return null;
#|    },
#|  };
#|
#|  // 1) миттєво з кешу, ще до відповіді сервера
#|  try { const c = JSON.parse(localStorage.getItem(KEY()) || 'null'); if (c && c.balance != null) { BAL = c; paint(false); } } catch (e) {}
#|
#|  // 2) після старту апки, при поверненні в апку, періодично і при зміні вкладки
#|  const hookInit = () => {
#|    const X = window.RKX; if (!X || X.__balHook) return; X.__balHook = 1;
#|    const oi = X.init; X.init = function (rk) { const r = oi.apply(this, arguments); RKBAL.refresh(); return r; };
#|  };
#|  hookInit();
#|  document.addEventListener('visibilitychange', () => { if (!document.hidden) RKBAL.refresh(); });
#|  window.addEventListener('focus', () => RKBAL.refresh());
#|  setInterval(() => { if (!document.hidden && window.RK && window.RK.S && window.RK.S.me) RKBAL.refresh(); }, 25000);
#|  document.addEventListener('click', e => { if (e.target.closest('#tabbar [data-tab]')) setTimeout(() => RKBAL.refresh(), 700); }, true);
#|
#|  // 3) страховка: якщо стара логіка скинула шапку в «0», повертаємо актуальний баланс
#|  const walBal = $('#walBal');
#|  if (walBal) new MutationObserver(() => { if (BAL && walBal.textContent === '0' && BAL.balance !== 0) walBal.textContent = fmt(BAL.balance); }).observe(walBal, { childList: true, characterData: true, subtree: true });
#|})();
#|@@END
#|@@FILE shopbot/webapp/arena2.js
#|/* Арена 2.0 — нова вкладка «Ігри»: герой-картка, бонуси, гарячі ігри, категорії.
#|   Працює поверх arcade.js: беремо його стан (A.ST()), а малюємо по-новому. Всі data-ar обробники лишаються старі. */
#|(() => {
#|  'use strict';
#|  const X = window.RKX, A = window.__AR;
#|  if (!X || !A || X.__ax2) return; X.__ax2 = 1;
#|  const R = () => window.RK;
#|  const { esc, fmt, mmss } = A;
#|  const Lg = (uk, ru) => (R().S.lang === 'ru' ? ru : uk);
#|  const clamp = (v, a = 0, b = 100) => Math.max(a, Math.min(b, v));
#|  const rm = () => R().reduceMotion && R().reduceMotion();
#|
#|  // [ключ, емодзі, uk, ru, вартість, колір, опис uk, опис ru, категорія]
#|  const G = [
#|    ['chests', '📦', 'Скрині', 'Сундуки', 'energy', '#f59e0b', '3 раунди — ризикуй або забирай', '3 раунда — рискуй или забирай', 'quick'],
#|    ['hilo', '🃏', 'Hi-Lo', 'Hi-Lo', 'energy', '#38bdf8', 'Вище чи нижче? Серія множить приз', 'Выше или ниже? Серия умножает приз', 'quick'],
#|    ['flip', '🪙', 'Монетка', 'Монетка', 'coins', '#fbbf24', 'Орел чи решка ×1.9', 'Орёл или решка ×1.9', 'quick'],
#|    ['tap', '⚡', 'Тап-гонка', 'Тап-гонка', 'energy', '#fb923c', 'Тапай швидше за всіх', 'Тапай быстрее всех', 'quick'],
#|    ['trivia', '❓', 'Вікторина', 'Викторина', 'free', '#60a5fa', 'Знання = монети', 'Знания = монеты', 'quick'],
#|    ['memory', '🧠', 'Memory', 'Memory', 'coins', '#4ade80', 'Знайди всі пари', 'Найди все пары', 'quick'],
#|    ['mines', '💣', 'Міни', 'Мины', 'coins', '#ef4444', 'Обходь міни, множ виграш', 'Обходи мины, умножай выигрыш', 'risk'],
#|    ['crash', '🚀', 'Краш', 'Краш', 'coins', '#a78bfa', 'Забери до того, як злетить', 'Забери, пока не улетело', 'risk'],
#|    ['plinko', '🎯', 'Плінко', 'Плинко', 'coins', '#22d3ee', 'Кулька падає — множник росте', 'Шарик падает — множитель растёт', 'risk'],
#|    ['slots', '🎰', 'Слоти', 'Слоты', 'coins', '#f472b6', 'Збери три в ряд', 'Собери три в ряд', 'risk'],
#|    ['jackpot', '💰', 'Джекпот', 'Джекпот', 'live', '#fde047', 'Спільний банк, один переможець', 'Общий банк, один победитель', 'risk'],
#|    ['raffle', '🎟', 'Лотерея', 'Лотерея', 'prize', '#e879f9', 'Квитки → великий приз', 'Билеты → большой приз', 'risk'],
#|    ['duel', '⚔️', 'Дуелі', 'Дуэли', 'pvp', '#fb7185', '1 на 1 проти гравців', '1 на 1 против игроков', 'pvp'],
#|    ['upg', '🔼', 'Апгрейдер', 'Апгрейдер', 'hard', '#f97316', 'Апгрейдни предмет, якщо пощастить', 'Апгрейдни предмет, если повезёт', 'pvp'],
#|    ['zoo', '🐾', 'Зоопарк', 'Зоопарк', 'passive', '#34d399', 'Пети приносять дохід самі', 'Петы приносят доход сами', 'prog'],
#|    ['pass', '🎫', 'Батл-пас', 'Батл-пасс', 'lvl', '#c084fc', '30 рівнів нагород', '30 уровней наград', 'prog'],
#|    ['lb', '🏆', 'Рейтинг', 'Рейтинг', 'top', '#facc15', 'Топ найкращих гравців', 'Топ лучших игроков', 'prog'],
#|    ['gift', '🎁', 'Подарунок', 'Подарок', 'gift', '#86efac', 'Безкоштовний бонус', 'Бесплатный бонус', 'prog'],
#|    ['cos', '🎨', 'Стиль', 'Стиль', 'style', '#f9a8d4', 'Аватари та рамки', 'Аватары и рамки', 'prog'],
#|    ['stats', '📊', 'Статистика', 'Статистика', 'stats', '#94a3b8', 'Твої рекорди та історія', 'Твои рекорды и история', 'prog'],
#|  ];
#|  const BY = Object.fromEntries(G.map(g => [g[0], g]));
#|  const SECS = [
#|    ['quick', '⚡', 'Швидкі ігри', 'Быстрые игры', 'на пару хвилин', 'на пару минут'],
#|    ['risk', '🎲', 'Азарт і множники', 'Азарт и множители', 'великі виграші', 'большие выигрыши'],
#|    ['pvp', '⚔️', 'PvP та апгрейди', 'PvP и апгрейды', 'проти гравців', 'против игроков'],
#|    ['prog', '🏆', 'Прогрес і бонуси', 'Прогресс и бонусы', 'рівні, топ, стиль', 'уровни, топ, стиль'],
#|  ];
#|  const FEAT = ['crash', 'mines', 'jackpot', 'duel'];
#|
#|  const costBadge = k => {
#|    switch (k) {
#|      case 'energy': return `<span class="ax-cost">⚡ ${Lg('енергія', 'энергия')}</span>`;
#|      case 'coins': return `<span class="ax-cost">🪙 ${Lg('ставка', 'ставка')}</span>`;
#|      case 'free': return `<span class="ax-cost free">${Lg('безкоштовно', 'бесплатно')}</span>`;
#|      case 'passive': return `<span class="ax-cost">💤 ${Lg('дохід', 'доход')}</span>`;
#|      case 'live': return `<span class="ax-cost live">● LIVE</span>`;
#|      case 'pvp': return `<span class="ax-cost pvp">PvP</span>`;
#|      case 'prize': return `<span class="ax-cost">🎁 ${Lg('приз', 'приз')}</span>`;
#|      case 'lvl': return `<span class="ax-cost">30 ${Lg('рів.', 'ур.')}</span>`;
#|      case 'hard': return `<span class="ax-cost live">🔥 hard</span>`;
#|      case 'top': return `<span class="ax-cost">TOP</span>`;
#|      default: return '';
#|    }
#|  };
#|  const tile = (g, i) => `<button class="ax-t" style="--c:${g[5]};--i:${i}" data-ar="open" data-g="${g[0]}">${costBadge(g[4])}<div class="ax-orb">${g[1]}</div><b>${esc(Lg(g[2], g[3]))}</b><small>${esc(Lg(g[6], g[7]))}</small></button>`;
#|  const feat = k => { const g = BY[k]; return `<button class="ax-fc" style="--c:${g[5]}" data-ar="open" data-g="${g[0]}">${g[4] === 'live' ? '<i class="hot">LIVE</i>' : (k === 'crash' || k === 'mines') ? '<i class="hot">HOT</i>' : ''}<b>${esc(Lg(g[2], g[3]))}</b><span>${esc(Lg(g[6], g[7]))}</span><u>${Lg('Грати', 'Играть')} ▶</u><em>${g[1]}</em></button>`; };
#|
#|  const floaters = () => rm() ? '' : Array.from({ length: 7 }, (_, i) => `<rk-coin class="cn" style="left:${8 + i * 13 + Math.random() * 6}%;animation-duration:${5 + Math.random() * 4}s;animation-delay:${-Math.random() * 6}s;font-size:${14 + Math.random() * 14}px"></rk-coin>`).join('');
#|
#|  function hub(r) {
#|    const me = A.ME(), l = r.lvl, b = r.bonus, bal = window.RKBAL && window.RKBAL.get();
#|    const xp = clamp((l.xp - l.xp_base) / Math.max(1, l.xp_need - l.xp_base) * 100), cap = clamp(r.stats.today / Math.max(1, r.cfg.cap) * 100);
#|    const pips = Array.from({ length: Math.max(1, me.emax || 5) }, (_, i) => `<i class="${i < me.energy ? 'on' : ''}"></i>`).join('');
#|    const hr = b.hourly, vip = b.vip;
#|    return `<div class="ax">
#|      <div class="ax-hero"><div class="ax-fl">${floaters()}</div>
#|        <div class="ax-top">
#|          <button class="ax-av" style="--p:${xp}" data-ar="avatar" aria-label="avatar"><span>${esc(r.eq.avatar)}</span><em>${l.level}</em></button>
#|          <div class="ax-who"><b>${esc(l.title)}</b><span>${Lg('Рівень', 'Уровень')} ${l.level} · ${l.xp}/${l.xp_need} XP</span></div>
#|          <span class="ax-streak">🔥 ${l.streak}</span>
#|        </div>
#|        <div class="ax-coins"><rk-coin class="cn spin"></rk-coin><b id="axCoins" data-to="${me.coins}">${fmt(me.coins)}</b><span>${Lg('монет', 'монет')}</span></div>
#|        <div class="ax-pills">
#|          <span class="ax-pill">🎟 ${me.tickets}</span>
#|          <span class="ax-pill">⚡ <span class="ax-pips">${pips}</span> ${me.energy}/${me.emax}</span>
#|          <button class="ax-pill" data-go="wallet">💳 <b id="axBal">${bal ? fmt(bal.balance) : '…'}</b> ${esc((bal && bal.cur) || '₴')}</button>
#|        </div>
#|        <div class="ax-xp"><i style="width:${xp}%"></i></div>
#|        <div class="ax-xp cap"><i style="width:${cap}%"></i></div>
#|        <div class="ax-sub"><span>${Lg('Досвід до наступного рівня', 'Опыт до следующего уровня')}</span><span>${Lg('Виграно сьогодні', 'Выиграно сегодня')} ${r.stats.today}/${r.cfg.cap}</span></div>
#|      </div>
#|      <div class="ax-bonus">
#|        <button class="ax-bn ${hr.ready ? 'ready' : ''}" data-ar="bonus" data-k="hourly" ${hr.ready ? '' : 'disabled'}><i>⏰</i><span>${hr.ready ? Lg('Забрати бонус', 'Забрать бонус') : Lg('Наступний бонус', 'Следующий бонус')}<small id="axHr">${hr.ready ? Lg('готовий!', 'готов!') : mmss(hr.left)}</small></span></button>
#|        ${vip.coins > 0 ? `<button class="ax-bn ${vip.ready ? 'ready' : ''}" data-ar="bonus" data-k="vip" ${vip.ready ? '' : 'disabled'}><i>${esc(vip.icon)}</i><span>VIP +${vip.coins}<small>${vip.ready ? Lg('забрати зараз', 'забрать сейчас') : Lg('вже забрано', 'уже забрано')}</small></span></button>` : ''}
#|      </div>
#|      <div class="ax-sec">🔥 ${Lg('Гарячі ігри', 'Горячие игры')}</div>
#|      <div class="ax-feat">${FEAT.map(feat).join('')}</div>
#|      ${SECS.map(s => `<div class="ax-sec">${s[1]} ${Lg(s[2], s[3])} <small>${Lg(s[4], s[5])}</small></div><div class="ax-g">${G.filter(g => g[8] === s[0]).map(tile).join('')}</div>`).join('')}
#|    </div>`;
#|  }
#|
#|  function after(r) {
#|    // лічильник монет у герої
#|    const c = document.getElementById('axCoins');
#|    if (c && !rm()) {
#|      const to = +c.dataset.to || 0, t0 = performance.now(), dur = 900;
#|      const step = t => { const k = Math.min(1, (t - t0) / dur); c.textContent = fmt(Math.round(to * (1 - Math.pow(1 - k, 3)))); if (k < 1 && document.body.contains(c)) requestAnimationFrame(step); };
#|      requestAnimationFrame(step);
#|    }
#|    // зворотний відлік погодинного бонуса
#|    const hr = r.bonus.hourly;
#|    if (!hr.ready) {
#|      let s = hr.left; const id = setInterval(() => {
#|        const el = document.getElementById('axHr'); if (!el) { clearInterval(id); return; }
#|        s -= 1; if (s <= 0) { clearInterval(id); X.tabs.arena(); return; } el.textContent = mmss(s);
#|      }, 1000);
#|    }
#|  }
#|
#|  document.addEventListener('rk:balance', e => { const el = document.getElementById('axBal'); if (el) el.textContent = fmt(e.detail.balance); });
#|
#|  const orig = X.tabs.arena;
#|  X.tabs.arena = async function renderArena2() {
#|    const rk = R(), sv = rk.setView; let last = '';
#|    sv.call(rk, `<div class="ar-h"><h2>🎮 ${Lg('Арена', 'Арена')}</h2></div><div class="ar-stage pt-skel"><i></i><i></i><i></i></div>`);
#|    rk.setView = h => { last = h; };                     // перехоплюємо старий малюнок, але стан (ST) оригінал виставляє
#|    try { await orig.apply(this, arguments); } finally { rk.setView = sv; }
#|    if (rk.S.tab !== 'arena') return;                    // користувач уже пішов з вкладки
#|    if (!last.includes('ar-grid')) { sv.call(rk, last); return; }   // «Арену вимкнено» / помилка — як було
#|    const r = A.ST(); if (!r) { sv.call(rk, last); return; }
#|    try { sv.call(rk, hub(r)); after(r); } catch (e) { console.warn('arena2', e); sv.call(rk, last); }
#|  };
#|})();
#|@@END
#|@@FILE shopbot/webapp/market2.js
#|/* Маркет 2.0 — єдиний маркетплейс: пети (миттєво) + предмети з гри (ескроу-угоди) + мої лоти/угоди + викуп.
#|   Працює поверх існуючих API: /pets/*, /market/*, /vault/*. Замінює window.__marketTab після ініціалізації. */
#|(() => {
#|  'use strict';
#|  const X = window.RKX; if (!X || X.__mx) return; X.__mx = 1;
#|  const R = () => window.RK;
#|  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const Lg = (uk, ru) => (R().S.lang === 'ru' ? ru : uk);
#|  const sleep = ms => new Promise(r => setTimeout(r, ms));
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA').replace(/,/g, '.');
#|  const cur = () => (R().S.settings && R().S.settings.currency) || '₴';
#|  const mny = v => `${fmt(v)} ${cur()}`;
#|  const api = (p, b) => R().api(p, b);
#|  const vpost = (a, b = {}) => api('/vault/do', { a, ...b });
#|  const pdo = (a, b = {}) => api('/pets/do', { a, ...b });
#|  const hap = k => { try { R().hap(k); } catch (e) {} };
#|  const hapN = k => { try { R().hapN(k); } catch (e) {} };
#|  const toast = (m, t) => R().toast(m, t);
#|  const view = html => R().setView(html);
#|  const burst = (n = 60) => { try { window.Effects && Effects.burst && Effects.burst(innerWidth / 2, innerHeight * .45, { count: n, spread: 1.5 }); } catch (e) {} };
#|  const ago = ts => { const d = Math.floor(Date.now() / 1000 - ts); return d < 90 ? Lg('щойно', 'только что') : d < 5400 ? `${Math.round(d / 60)} ${Lg('хв', 'мин')}` : d < 129600 ? `${Math.round(d / 3600)} ${Lg('год', 'ч')}` : `${Math.round(d / 86400)} ${Lg('дн', 'дн')}`; };
#|  const ph = s => (s && (String(s).startsWith('/') || String(s).startsWith('http'))) ? s : '';
#|  const bal = () => (window.RKBAL && window.RKBAL.get() ? window.RKBAL.get().balance : 0);
#|
#|  const RAR = { common: '#9aa3b2', uncommon: '#5ad17a', rare: '#4aa3ff', ultra_rare: '#b46bff', legendary: '#ffb020', godly: '#ff4d6d', ancient: '#22e6c8', unique: '#ff7ad9', vintage: '#d9b38c', chroma: '#ff7ad9' };
#|  const rcol = r => RAR[r] || RAR.common;
#|  const rname = r => String(r || 'common').replace('_', ' ');
#|  const RLIST = ['common', 'uncommon', 'rare', 'ultra_rare', 'legendary', 'godly', 'ancient', 'unique', 'vintage'];
#|
#|  const ERR = {
#|    no_funds: ['Недостатньо коштів на балансі', 'Недостаточно средств на балансе'], frozen: ['Картку заморожено', 'Карта заморожена'], reg_required: ['Спершу зареєструйся', 'Сначала зарегистрируйся'],
#|    muted: ['Ти в муті — торгівля недоступна', 'Ты в муте — торговля недоступна'], item_busy: ['Цей пет зараз зайнятий', 'Этот пет сейчас занят'], mk_gone: ['Лот вже недоступний', 'Лот уже недоступен'],
#|    mk_own: ['Це твій лот', 'Это твой лот'], mk_price: ['Ціна поза лімітами', 'Цена вне лимитов'], mk_limit: ['Забагато активних лотів', 'Слишком много активных лотов'], mk_bad: ['Заповни назву, гру та нік', 'Заполни название, игру и ник'],
#|    mk_off: ['Маркет вимкнено', 'Маркет выключен'], off: ['Розділ вимкнено', 'Раздел выключен'], slow: ['Не так швидко 🙂', 'Не так быстро 🙂'], nick_required: ['Вкажи нік у Roblox', 'Укажи ник в Roblox'],
#|    qs_off: ['Викуп вимкнено', 'Выкуп выключен'], qs_limit: ['Забагато відкритих заявок', 'Слишком много открытых заявок'], qs_bad: ['Перевір дані', 'Проверь данные'], banned: ['Доступ обмежено', 'Доступ ограничен'],
#|  };
#|  const errText = r => { const e = ERR[r && r.error]; return e ? Lg(e[0], e[1]) : ((r && r.message) || Lg('Помилка', 'Ошибка')); };
#|  const fail = r => { toast(errText(r), 'error'); hapN('error'); return false; };
#|  const needFunds = () => { R().closeSheet(); toast(Lg('Поповни баланс — і купуй 💳', 'Пополни баланс — и покупай 💳'), 'warn'); setTimeout(() => R().go('wallet'), 350); };
#|
#|  // ───────────── стан ─────────────
#|  const M = { tab: 'pets', game: '', q: '', sort: 'new', rarity: '', pmax: 0, mineSub: 'all',
#|    pets: [], petMine: [], petHist: [], items: [], itemsAll: [], mine: { deals: [], listings: [], quick: [] }, st: null, cfg: null, cnt: { pets: 0, items: 0 }, photo: '' };
#|  const fees = () => (M.st && M.st.fees) || {};
#|  const mkOn = () => !M.cfg || M.cfg.mk_on === '1';
#|
#|  async function loadState() { const r = await api('/pets/state'); if (r && r.ok) M.st = r; return M.st; }
#|  async function loadCfg() { const w = await (window.RKBAL ? window.RKBAL.refresh() : null); if (w && w.cfg) M.cfg = w.cfg; return M.cfg; }
#|  async function loadPets() {
#|    const q = new URLSearchParams({ game: M.game, q: M.q, sort: M.sort === 'deal' ? 'new' : M.sort, rarity: M.rarity, pmax: M.pmax || '', limit: 80 });
#|    const r = await api('/pets/market?' + q);
#|    if (r && r.ok) {
#|      M.pets = r.items || []; M.petMine = r.mine || []; M.petHist = r.history || [];
#|      if (M.sort === 'deal') M.pets.sort((a, b) => ((a.value ? a.price / a.value : 9) - (b.value ? b.price / b.value : 9)));
#|      if (!M.game && !M.q && !M.rarity && !M.pmax) M.cnt.pets = M.pets.length;
#|    } else if (r) { M.pets = []; M.petsErr = r; }
#|    return r;
#|  }
#|  async function loadItems() {
#|    if (!mkOn()) { M.items = []; return null; }
#|    const sort = ['new', 'cheap', 'exp', 'hot'].includes(M.sort) ? M.sort : 'new';
#|    const r = await api(`/market/list?game=${M.game}&q=${encodeURIComponent(M.q)}&sort=${sort}`);
#|    if (r && r.items) {
#|      let it = r.items;
#|      if (!M.game && !M.q && !M.rarity && !M.pmax) M.cnt.items = it.length;
#|      if (M.rarity) it = it.filter(x => x.rarity === M.rarity);
#|      if (M.pmax) it = it.filter(x => x.price <= M.pmax);
#|      M.items = it;
#|    }
#|    return r;
#|  }
#|  async function loadMine() { const r = await api('/market/mine'); if (r && r.deals) M.mine = r; return r; }
#|
#|  // ───────────── шматочки UI ─────────────
#|  const flags = p => `${p.mega || p.variant === 'mega' ? '<i class="mx-f m">M</i>' : ''}${p.neon || p.variant === 'neon' ? '<i class="mx-f n">N</i>' : ''}${p.fly ? '<i class="mx-f f">F</i>' : ''}${p.ride ? '<i class="mx-f r">R</i>' : ''}`;
#|  const gameIco = g => g === 'mm2' ? '🔪' : '🐾';
#|  const imgTag = p => ph(p.photo) ? `<img loading="lazy" decoding="async" alt="" src="${esc(ph(p.photo))}">` : `<span class="mx-emo">${gameIco(p.game)}</span>`;
#|  const ava = n => `<i class="mx-ava">${esc(String(n || '?').trim().charAt(0).toUpperCase() || '?')}</i>`;
#|  const skel = () => `<div class="mx-skel"><i></i><i></i><i></i><i></i></div>`;
#|  const empty = (e, t, s = '') => `<div class="mx-empty"><span>${e}</span><b>${esc(t)}</b>${s ? `<small>${esc(s)}</small>` : ''}</div>`;
#|  const diffOf = l => (l.value > 0 ? Math.round((l.price - l.value) / l.value * 100) : null);
#|
#|  function petCard(l, i) {
#|    const d = diffOf(l), deal = d != null && d <= -5 ? `<i class="mx-deal">${d}%</i>` : '';
#|    return `<button class="mx-card" style="--rc:${rcol(l.rarity)};--i:${Math.min(i, 12)}" data-mx="open" data-k="pet" data-id="${l.id}">
#|      <div class="mx-img">${imgTag(l)}${deal}<div class="mx-fl">${flags(l)}</div>${l.mine ? `<em class="mx-mine">${Lg('твій', 'твой')}</em>` : ''}</div>
#|      <b class="mx-nm">${esc(l.name)}</b><div class="mx-pr"><b>${mny(l.price)}</b>${l.value ? `<s>${mny(l.value)}</s>` : ''}</div>
#|      <div class="mx-sl">${ava(l.seller)}<span>@${esc(l.seller)}</span></div></button>`;
#|  }
#|  function itemCard(l, i) {
#|    return `<button class="mx-card item" style="--rc:${rcol(l.rarity)};--i:${Math.min(i, 12)}" data-mx="open" data-k="item" data-id="${l.id}">
#|      <div class="mx-img">${imgTag(l)}<div class="mx-fl">${flags(l)}</div>${l.mine ? `<em class="mx-mine">${Lg('твій', 'твой')}</em>` : ''}<em class="mx-gm">${l.game === 'mm2' ? 'MM2' : 'ADOPT'}</em></div>
#|      <b class="mx-nm">${esc(l.name)}</b><div class="mx-pr"><b>${mny(l.price)}</b></div>
#|      <div class="mx-sl">${ava(l.seller)}<span>@${esc(l.seller)}</span><u>✔ ${l.sdeals || 0}</u></div></button>`;
#|  }
#|
#|  // ───────────── каркас ─────────────
#|  const TABS = () => [['pets', '🐾', Lg('Пети', 'Петы')], ['items', '🎁', Lg('Предмети', 'Предметы')], ['mine', '💼', Lg('Мої', 'Мои')], ['quick', '⚡', Lg('Викуп', 'Выкуп')]];
#|  function shell() {
#|    const myN = (M.petMine || []).length + (M.mine.listings || []).filter(l => ['pending', 'active'].includes(l.status)).length;
#|    return `<div class="mx">
#|      <div class="mx-top"><div><h2>🏪 ${Lg('Маркет', 'Маркет')}</h2><p>${Lg('Гравці продають — ти купуєш безпечно', 'Игроки продают — ты покупаешь безопасно')}</p></div>
#|        <button class="mx-bal" data-go="wallet">💳 <b id="mxBal">${fmt(bal())}</b></button></div>
#|      <div class="mx-hero">
#|        <div class="mx-stat"><b id="mxS1">${M.cnt.pets}</b><span>🐾 ${Lg('петів', 'петов')}</span></div>
#|        <div class="mx-stat"><b id="mxS2">${M.cnt.items}</b><span>🎁 ${Lg('предметів', 'предметов')}</span></div>
#|        <div class="mx-stat"><b id="mxS3">${myN}</b><span>💼 ${Lg('твоїх', 'твоих')}</span></div>
#|        <button class="mx-sell" data-mx="sell">➕<span>${Lg('Продати', 'Продать')}</span></button></div>
#|      <div class="mx-tabs" id="mxTabs">${TABS().map(([k, e, n]) => `<button data-mx="tab" data-k="${k}" class="${M.tab === k ? 'on' : ''}">${e} ${n}</button>`).join('')}</div>
#|      <div id="mxBody">${skel()}</div></div>`;
#|  }
#|  const stats = () => {
#|    const a = $('#mxS1'), b = $('#mxS2'), c = $('#mxS3'); if (!a) return;
#|    a.textContent = M.cnt.pets; b.textContent = M.cnt.items;
#|    c.textContent = (M.petMine || []).length + (M.mine.listings || []).filter(l => ['pending', 'active'].includes(l.status)).length;
#|  };
#|  document.addEventListener('rk:balance', e => { const el = $('#mxBal'); if (el) el.textContent = fmt(e.detail.balance); });
#|
#|  let token = 0;
#|  async function hub() {
#|    const my = ++token;
#|    view(shell());
#|    const first = M.tab === 'pets' ? loadPets() : M.tab === 'items' ? loadItems() : Promise.resolve();
#|    await Promise.all([loadState(), loadCfg(), first, loadMine(), M.tab === 'items' ? loadPets() : M.tab === 'pets' ? loadItems() : Promise.all([loadPets(), loadItems()])]);
#|    if (my !== token || !$('#mxBody')) return;
#|    const b = $('#mxBal'); if (b) b.textContent = fmt(bal());
#|    stats(); body();
#|  }
#|  function body() {
#|    const b = $('#mxBody'); if (!b) return;
#|    $$('#mxTabs button').forEach(x => x.classList.toggle('on', x.dataset.k === M.tab));
#|    if (M.tab === 'pets' || M.tab === 'items') browse(b);
#|    else if (M.tab === 'mine') mineView(b);
#|    else quickView(b);
#|  }
#|
#|  // ───────────── каталог ─────────────
#|  const SORTS = () => M.tab === 'pets'
#|    ? [['new', Lg('Нові', 'Новые')], ['cheap', Lg('Дешевші', 'Дешевле')], ['exp', Lg('Дорожчі', 'Дороже')], ['deal', Lg('🔥 Вигідні', '🔥 Выгодные')]]
#|    : [['new', Lg('Нові', 'Новые')], ['cheap', Lg('Дешевші', 'Дешевле')], ['exp', Lg('Дорожчі', 'Дороже')], ['hot', '🔥 Hot']];
#|  const PRICES = [0, 50, 150, 500, 1500];
#|  function browse(b) {
#|    if (M.tab === 'items' && !mkOn()) { b.innerHTML = empty('🔒', Lg('Маркет предметів вимкнено', 'Маркет предметов выключен')); return; }
#|    if (!SORTS().some(s => s[0] === M.sort)) M.sort = 'new';
#|    b.innerHTML = `<div class="mx-search"><span>🔎</span><input id="mxQ" placeholder="${Lg('Пошук за назвою…', 'Поиск по названию…')}" value="${esc(M.q)}" autocomplete="off"><button class="${M.q ? '' : 'hidden'}" data-mx="qclr" id="mxQc">✕</button></div>
#|      <div class="mx-chips">${[['', '🌐 ' + Lg('Усі', 'Все')], ['adopt', '🐾 Adopt Me'], ['mm2', '🔪 MM2']].map(([k, n]) => `<button data-mx="game" data-k="${k}" class="${M.game === k ? 'on' : ''}">${n}</button>`).join('')}
#|        <span class="sep"></span>${SORTS().map(([k, n]) => `<button data-mx="sort" data-k="${k}" class="${M.sort === k ? 'on' : ''}">${n}</button>`).join('')}</div>
#|      <div class="mx-chips rar">${['', ...RLIST].map(k => `<button data-mx="rar" data-k="${k}" class="${M.rarity === k ? 'on' : ''}" style="--rc:${k ? rcol(k) : '#fff'}">${k ? `<i></i>${esc(rname(k))}` : Lg('Усі рідкості', 'Все редкости')}</button>`).join('')}</div>
#|      <div class="mx-chips">${PRICES.map(v => `<button data-mx="pmax" data-v="${v}" class="${M.pmax === v ? 'on' : ''}">${v ? Lg('до', 'до') + ' ' + v : Lg('Будь-яка ціна', 'Любая цена')}</button>`).join('')}</div>
#|      <div id="mxList">${listHTML()}</div>`;
#|    let tm; const q = $('#mxQ');
#|    q.addEventListener('input', e => { clearTimeout(tm); $('#mxQc').classList.toggle('hidden', !e.target.value); tm = setTimeout(async () => { M.q = e.target.value.trim(); await reload(); }, 320); });
#|  }
#|  const listHTML = () => {
#|    const list = M.tab === 'pets' ? M.pets : M.items;
#|    if (!list.length) return M.tab === 'pets'
#|      ? empty('🔍', Lg('Нічого не знайдено', 'Ничего не найдено'), Lg('Спробуй інші фільтри — або виставляй своїх петів першим!', 'Попробуй другие фильтры — или выставляй своих петов первым!'))
#|      : empty('🎁', Lg('Лотів поки немає', 'Лотов пока нет'), Lg('Стань першим продавцем предметів з гри!', 'Стань первым продавцом предметов из игры!'));
#|    return `<div class="mx-grid">${list.map(M.tab === 'pets' ? petCard : itemCard).join('')}</div><div class="mx-foot">${list.length} ${Lg('лотів', 'лотов')}</div>`;
#|  };
#|  async function reload() {
#|    const l = $('#mxList'); if (l) l.classList.add('busy');
#|    await (M.tab === 'pets' ? loadPets() : loadItems());
#|    const l2 = $('#mxList'); if (l2) { l2.classList.remove('busy'); l2.innerHTML = listHTML(); }
#|  }
#|
#|  // ───────────── картка лота ─────────────
#|  function petSheet(l) {
#|    const have = bal(), enough = have >= l.price, d = diffOf(l);
#|    const cmp = d == null ? '' : d <= -5 ? `<span class="mx-chip good">${d}% ${Lg('нижче орієнтиру', 'ниже ориентира')}</span>` : d >= 10 ? `<span class="mx-chip warn">+${d}% ${Lg('вище орієнтиру', 'выше ориентира')}</span>` : `<span class="mx-chip">≈ ${Lg('ринкова ціна', 'рыночная цена')}</span>`;
#|    R().openSheet(`<div class="mx-sheet" style="--rc:${rcol(l.rarity)}">
#|      <div class="mx-hero-img"><div class="mx-glow"></div>${imgTag(l)}</div><h2>${esc(l.name)}</h2>
#|      <div class="mx-tags"><span class="r">${esc(rname(l.rarity))}</span><span>${gameIco(l.game)} ${l.game === 'mm2' ? 'MM2' : 'Adopt Me'}</span>${flags(l) ? `<span class="fl">${flags(l)}</span>` : ''}</div>
#|      <div class="mx-price"><b>${mny(l.price)}</b>${cmp}</div>
#|      ${l.value ? `<div class="mx-ref"><span>${Lg('Орієнтир вартості', 'Ориентир стоимости')}</span><b>${mny(l.value)}</b></div>` : ''}
#|      <div class="mx-seller">${ava(l.seller)}<div><b>@${esc(l.seller)}</b><span>${Lg('виставлено', 'выставлено')} ${ago(l.created)}</span></div></div>
#|      ${l.mine ? `<button class="btn btn-ghost btn-block" data-mx="unlist" data-k="pet" data-id="${l.id}">✕ ${Lg('Зняти з маркету', 'Снять с маркета')}</button>` : `
#|        <div class="mx-line"><span>${Lg('Твій баланс', 'Твой баланс')}</span><b class="${enough ? 'ok' : 'bad'}">${mny(have)}</b></div>
#|        <div class="mx-line"><span>${Lg('Після покупки', 'После покупки')}</span><b>${mny(Math.max(0, have - l.price))}</b></div>
#|        ${enough ? `<button class="btn btn-buy btn-block" data-mx="buy" data-k="pet" data-id="${l.id}">🛒 ${Lg('Купити за', 'Купить за')} ${mny(l.price)}</button>`
#|          : `<div class="mx-need">${Lg('Не вистачає', 'Не хватает')} <b>${mny(l.price - have)}</b></div><button class="btn btn-bal btn-block" data-mx="topup">➕ ${Lg('Поповнити баланс', 'Пополнить баланс')}</button>`}
#|        <p class="mx-safe">🛡 ${Lg('Пет одразу потрапляє в твій інвентар після оплати.', 'Пет сразу попадает в твой инвентарь после оплаты.')}</p>`}</div>`);
#|  }
#|  async function itemSheet(id) {
#|    const r = await api('/market/item?id=' + id); if (!r || !r.ok) return toast(Lg('Лот недоступний', 'Лот недоступен'), 'warn');
#|    const it = r.item, have = bal(), enough = have >= it.price, can = it.status === 'active' && !it.mine;
#|    const nick = esc((R().S.me && R().S.me.roblox_nick) || '');
#|    R().openSheet(`<div class="mx-sheet" style="--rc:${rcol(it.rarity)}">
#|      <div class="mx-hero-img"><div class="mx-glow"></div>${imgTag(it)}</div><h2>${esc(it.name)}</h2>
#|      <div class="mx-tags"><span class="r">${esc(rname(it.rarity))}</span><span>${gameIco(it.game)} ${it.game === 'mm2' ? 'MM2' : 'Adopt Me'}</span>${flags(it) ? `<span class="fl">${flags(it)}</span>` : ''}${it.status !== 'active' ? `<span>${esc(it.status)}</span>` : ''}</div>
#|      <div class="mx-price"><b>${mny(it.price)}</b></div>
#|      ${it.descr ? `<div class="mx-desc">${esc(it.descr)}</div>` : ''}
#|      <div class="mx-seller">${ava(it.seller)}<div><b>@${esc(it.seller)}</b><span>✔ ${it.sdeals || 0} ${Lg('успішних угод', 'успешных сделок')}</span></div></div>
#|      ${it.mine ? `<button class="btn btn-ghost btn-block" data-mx="unlist" data-k="item" data-id="${it.id}">✕ ${Lg('Зняти з продажу', 'Снять с продажи')}</button>` : can ? `
#|        <div class="mx-steps"><div><i>1</i>${Lg('Оплата — гроші в ескроу', 'Оплата — деньги в эскроу')}</div><div><i>2</i>${Lg('Продавець передає в Roblox', 'Продавец передаёт в Roblox')}</div><div><i>3</i>${Lg('Ти підтверджуєш — гроші продавцю', 'Ты подтверждаешь — деньги продавцу')}</div></div>
#|        <div class="mx-field"><label>${Lg('Твій нік у Roblox (куди передати)', 'Твой ник в Roblox (куда передать)')}</label><input class="input" id="mxNick" maxlength="40" value="${nick}"></div>
#|        <div class="mx-line"><span>${Lg('Твій баланс', 'Твой баланс')}</span><b class="${enough ? 'ok' : 'bad'}">${mny(have)}</b></div>
#|        ${enough ? `<button class="btn btn-buy btn-block" data-mx="buy" data-k="item" data-id="${it.id}">🛒 ${Lg('Купити з балансу', 'Купить с баланса')} · ${mny(it.price)}</button>`
#|          : `<div class="mx-need">${Lg('Не вистачає', 'Не хватает')} <b>${mny(it.price - have)}</b></div><button class="btn btn-bal btn-block" data-mx="topup">➕ ${Lg('Поповнити баланс', 'Пополнить баланс')}</button>`}
#|        <p class="mx-safe">🛡 ${Lg('Якщо продавець не передав предмет — відкрий спір, і адмін поверне гроші.', 'Если продавец не передал предмет — открой спор, и админ вернёт деньги.')}</p>` : ''}</div>`);
#|  }
#|
#|  async function buy(el) {
#|    const k = el.dataset.k, id = +el.dataset.id; el.disabled = true;
#|    if (k === 'pet') {
#|      const r = await pdo('buy', { id });
#|      if (!r.ok) { el.disabled = false; if (r.error === 'no_funds') return needFunds(); return fail(r); }
#|      hapN('success'); R().closeSheet(); burst(70); toast(Lg(`Куплено: ${r.res.name} 🎉 Пет у твоєму інвентарі`, `Куплено: ${r.res.name} 🎉 Пет в твоём инвентаре`), 'success');
#|      if (window.RKBAL) window.RKBAL.refresh(); M.tab = 'mine'; M.mineSub = 'inv'; hub();
#|    } else {
#|      const nick = ($('#mxNick') || {}).value || '';
#|      if (!nick.trim()) { el.disabled = false; toast(Lg('Вкажи нік у Roblox', 'Укажи ник в Roblox'), 'warn'); return; }
#|      const r = await vpost('mk_buy', { id, nick });
#|      if (!r.ok) { el.disabled = false; if (r.error === 'no_funds') return needFunds(); return fail(r); }
#|      hapN('success'); R().closeSheet(); burst(60); toast(Lg('Куплено! Продавця сповіщено — чекай предмет у Roblox', 'Куплено! Продавец уведомлён — жди предмет в Roblox'), 'success');
#|      if (window.RKBAL) window.RKBAL.refresh(); M.tab = 'mine'; M.mineSub = 'deals'; hub();
#|    }
#|  }
#|
#|  // ───────────── продаж ─────────────
#|  function sellMenu() {
#|    const pf = fees().pm_fee, mf = M.cfg ? M.cfg.mk_fee : '';
#|    R().openSheet(`<div class="mx-sheet"><h2>➕ ${Lg('Що продаємо?', 'Что продаём?')}</h2>
#|      <button class="mx-opt" data-mx="sellpet"><i>🐾</i><div><b>${Lg('Пет з інвентаря', 'Пет из инвентаря')}</b><span>${Lg('Одразу на маркеті', 'Сразу на маркете')}${pf != null ? ` · ${Lg('комісія', 'комиссия')} ${pf}%` : ''}</span></div><em>›</em></button>
#|      <button class="mx-opt" data-mx="sellitem"><i>🎁</i><div><b>${Lg('Предмет з гри', 'Предмет из игры')}</b><span>${Lg('Модерація, передача в Roblox', 'Модерация, передача в Roblox')}${mf !== '' ? ` · ${Lg('комісія', 'комиссия')} ${mf}%` : ''}</span></div><em>›</em></button>
#|      <button class="mx-opt" data-mx="tab" data-k="quick"><i>⚡</i><div><b>${Lg('Швидкий викуп', 'Быстрый выкуп')}</b><span>${Lg('Магазин купує одразу — без очікування', 'Магазин покупает сразу — без ожидания')}</span></div><em>›</em></button></div>`);
#|  }
#|  async function sellPetPick() {
#|    await loadState();
#|    const own = ((M.st && M.st.inv) || []).filter(i => i.status === 'owned');
#|    R().openSheet(`<div class="mx-sheet"><h2>🐾 ${Lg('Обери пета', 'Выбери пета')}</h2>${own.length
#|      ? `<div class="mx-grid sm">${own.map(p => `<button class="mx-card" style="--rc:${rcol(p.rarity)}" data-mx="sellform" data-id="${p.id}"><div class="mx-img">${imgTag(p)}<div class="mx-fl">${flags(p)}</div></div><b class="mx-nm">${esc(p.name)}</b><div class="mx-pr"><b>${mny(p.value)}</b></div></button>`).join('')}</div>`
#|      : empty('🎒', Lg('Вільних петів немає', 'Свободных петов нет'), Lg('Віддай пета адміну в грі — він з’явиться тут. Або купи пета в магазині 🛍', 'Отдай пета админу в игре — он появится здесь. Или купи пета в магазине 🛍'))}
#|      <button class="btn btn-ghost btn-block" style="margin-top:10px" data-mx="sellmenu">←</button></div>`);
#|  }
#|  function sellForm(id) {
#|    const p = ((M.st && M.st.inv) || []).find(i => i.id === id); if (!p) return;
#|    const fee = +fees().pm_fee || 0, v = p.value || 0;
#|    const sug = [Math.round(v * .9), Math.round(v), Math.round(v * 1.1)].filter((x, i, a) => x > 0 && a.indexOf(x) === i);
#|    const same = (M.pets || []).filter(x => x.name === p.name && !x.mine).sort((a, b) => a.price - b.price)[0];
#|    R().openSheet(`<div class="mx-sheet" style="--rc:${rcol(p.rarity)}"><div class="mx-hero-img sm"><div class="mx-glow"></div>${imgTag(p)}</div><h2>${esc(p.name)}</h2>
#|      <div class="mx-ref"><span>${Lg('Орієнтир вартості', 'Ориентир стоимости')}</span><b>${mny(v)}</b></div>
#|      ${same ? `<div class="mx-ref"><span>${Lg('Найдешевший такий лот зараз', 'Самый дешёвый такой лот сейчас')}</span><b>${mny(same.price)}</b></div>` : ''}
#|      <div class="mx-field"><label>${Lg('Твоя ціна', 'Твоя цена')} (${cur()})</label><input class="input" id="mxPrice" type="number" inputmode="decimal" value="${v || ''}"></div>
#|      ${sug.length ? `<div class="mx-chips">${sug.map(x => `<button data-mx="pq" data-v="${x}">${fmt(x)}</button>`).join('')}</div>` : ''}
#|      <div class="mx-net" id="mxNet"></div>
#|      <button class="btn btn-buy btn-block" data-mx="sellgo" data-id="${p.id}">🏪 ${Lg('Виставити на маркет', 'Выставить на маркет')}</button>
#|      <button class="btn btn-ghost btn-block" style="margin-top:8px" data-mx="sellpet">←</button></div>`);
#|    const upd = () => { const e = $('#mxPrice'); if (!e) return; const x = parseFloat(e.value) || 0; $('#mxNet').innerHTML = x ? `${Lg('Комісія', 'Комиссия')} ${fee}% (−${mny(x * fee / 100)}) · ${Lg('ти отримаєш', 'ты получишь')} <b>${mny(x - x * fee / 100)}</b>` : ''; };
#|    $('#mxPrice').addEventListener('input', upd); upd(); M._fee = fee;
#|  }
#|
#|  let SG = 'adopt', SV = '';
#|  function sellItemForm() {
#|    M.photo = ''; SG = 'adopt'; SV = '';
#|    const c = M.cfg || {};
#|    R().openSheet(`<div class="mx-sheet"><h2>🎁 ${Lg('Новий лот', 'Новый лот')}</h2>
#|      <div class="mx-muted">${Lg(`Ціна ${c.mk_min_price || 10}–${c.mk_max_price || 50000} ${cur()} · комісія ${c.mk_fee || 0}% лише з продажу · оголошення перевіряє модератор`, `Цена ${c.mk_min_price || 10}–${c.mk_max_price || 50000} ${cur()} · комиссия ${c.mk_fee || 0}% только с продажи · объявление проверяет модератор`)}</div>
#|      <div class="mx-chips" id="sgBox"><button data-mx="sg" data-v="adopt" class="on">🐾 Adopt Me</button><button data-mx="sg" data-v="mm2">🔪 MM2</button></div>
#|      <div class="mx-field"><label>${Lg('Назва предмета', 'Название предмета')}</label><input class="input" id="sName" maxlength="60" placeholder="Neon Shadow Dragon"></div>
#|      <div class="mx-row"><div class="mx-field"><label>${Lg('Ціна', 'Цена')} (${cur()})</label><input class="input" id="sPrice" type="number" inputmode="decimal"></div>
#|        <div class="mx-field"><label>${Lg('Рідкість', 'Редкость')}</label><select class="select" id="sRar"><option value="">—</option>${[...RLIST, 'chroma'].map(x => `<option>${x}</option>`).join('')}</select></div></div>
#|      <div class="mx-chips" id="svBox"><button data-mx="sv" data-v="" class="on">${Lg('Звичайний', 'Обычный')}</button><button data-mx="sv" data-v="neon">Neon</button><button data-mx="sv" data-v="mega">Mega</button>
#|        <label class="mx-ck"><input type="checkbox" id="sFly"> Fly</label><label class="mx-ck"><input type="checkbox" id="sRide"> Ride</label></div>
#|      <div class="mx-field"><label>${Lg('Твій нік у Roblox', 'Твой ник в Roblox')}</label><input class="input" id="sNick" maxlength="40" value="${esc((R().S.me && R().S.me.roblox_nick) || '')}"></div>
#|      <div class="mx-field"><label>${Lg('Опис (необов’язково)', 'Описание (необязательно)')}</label><textarea class="textarea" id="sDesc" maxlength="300" style="min-height:60px"></textarea></div>
#|      <div class="mx-photo"><label class="btn btn-ghost btn-sm">📷 ${Lg('Додати фото', 'Добавить фото')}<input type="file" accept="image/*" id="sFile" hidden></label><span id="sPh" class="mx-muted"></span><img id="sPv" class="hidden" alt=""></div>
#|      <div class="mx-net" id="mxNet"></div>
#|      <button class="btn btn-buy btn-block" data-mx="itemgo">${Lg('Надіслати на модерацію', 'Отправить на модерацию')}</button>
#|      <button class="btn btn-ghost btn-block" style="margin-top:8px" data-mx="sellmenu">←</button></div>`);
#|    const fee = +c.mk_fee || 0;
#|    $('#sPrice').addEventListener('input', e => { const x = parseFloat(e.target.value) || 0; $('#mxNet').innerHTML = x ? `${Lg('Ти отримаєш', 'Ты получишь')} <b>${mny(x - x * fee / 100)}</b> ${Lg('після комісії', 'после комиссии')} ${fee}%` : ''; });
#|    $('#sFile').onchange = async e => {
#|      const f = e.target.files[0]; if (!f) return; const fd = new FormData(); fd.append('file', f); $('#sPh').textContent = '⏳';
#|      const rs = await fetch('/api/upload', { method: 'POST', headers: { 'X-Init-Data': R().tg ? R().tg.initData : '' }, body: fd }).then(x => x.json()).catch(() => ({}));
#|      if (rs.ok) { M.photo = rs.url; $('#sPh').textContent = '✅'; const pv = $('#sPv'); pv.src = rs.url; pv.classList.remove('hidden'); } else { $('#sPh').textContent = '❌'; toast(Lg('Не вдалося завантажити', 'Не удалось загрузить'), 'error'); }
#|    };
#|  }
#|
#|  // ───────────── мої лоти / угоди / історія ─────────────
#|  const STAT = { pending: ['⏳', Lg => Lg('На модерації', 'На модерации')], active: ['🟢', Lg => Lg('Активний', 'Активный')], reserved: ['🔒', Lg => Lg('Зарезервовано', 'Зарезервировано')], sold: ['✔', Lg => Lg('Продано', 'Продано')],
#|    cancelled: ['✕', Lg => Lg('Скасовано', 'Отменено')], paid: ['💳', Lg => Lg('Оплачено', 'Оплачено')], sent: ['📦', Lg => Lg('Передано', 'Передано')], done: ['✅', Lg => Lg('Завершено', 'Завершено')],
#|    dispute: ['⚠️', Lg => Lg('Спір', 'Спор')], refunded: ['↩️', Lg => Lg('Повернено', 'Возвращено')], new: ['⏳', Lg => Lg('Нова', 'Новая')], accepted: ['👍', Lg => Lg('Прийнято', 'Принято')], rejected: ['❌', Lg => Lg('Відхилено', 'Отклонено')] };
#|  const stat = s => { const x = STAT[s] || ['•', () => s]; return `<span class="mx-st s-${esc(s)}">${x[0]} ${esc(x[1](Lg))}</span>`; };
#|  const dealStep = s => ({ paid: 1, sent: 2, done: 3 }[s] || 0);
#|
#|  function mineView(b) {
#|    const subs = [['all', Lg('Усе', 'Всё')], ['inv', '🎒 ' + Lg('Інвентар', 'Инвентарь')], ['lots', '📋 ' + Lg('Лоти', 'Лоты')], ['deals', '🤝 ' + Lg('Угоди', 'Сделки')], ['hist', '🧾 ' + Lg('Історія', 'История')]];
#|    const sub = M.mineSub, show = k => sub === 'all' || sub === k;
#|    const own = ((M.st && M.st.inv) || []);
#|    const owned = own.filter(i => i.status === 'owned');
#|    let h = `<div class="mx-chips">${subs.map(([k, n]) => `<button data-mx="msub" data-k="${k}" class="${sub === k ? 'on' : ''}">${n}</button>`).join('')}</div>`;
#|    if (show('inv')) h += `<div class="mx-sec">🎒 ${Lg('Мої пети', 'Мои петы')} <small>${own.length}</small></div>` + (own.length
#|      ? `<div class="mx-grid sm">${own.map(p => `<button class="mx-card ${p.status !== 'owned' ? 'dim' : ''}" style="--rc:${rcol(p.rarity)}" ${p.status === 'owned' ? `data-mx="sellform" data-id="${p.id}"` : ''}><div class="mx-img">${imgTag(p)}<div class="mx-fl">${flags(p)}</div>${p.status !== 'owned' ? `<em class="mx-mine">${esc(p.status)}</em>` : ''}</div><b class="mx-nm">${esc(p.name)}</b><div class="mx-pr"><b>${mny(p.value)}</b></div></button>`).join('')}</div><div class="mx-foot">${Lg('Тапни пета, щоб виставити на продаж', 'Тапни пета, чтобы выставить на продажу')}</div>`
#|      : empty('🎒', Lg('Інвентар порожній', 'Инвентарь пуст'), Lg('Купи пета в магазині або віддай адміну в грі', 'Купи пета в магазине или отдай админу в игре')));
#|    if (show('lots')) {
#|      const ls = (M.mine.listings || []).filter(l => ['pending', 'active', 'reserved'].includes(l.status));
#|      h += `<div class="mx-sec">📋 ${Lg('Мої оголошення', 'Мои объявления')} <small>${(M.petMine || []).length + ls.length}</small></div>`;
#|      h += (M.petMine || []).map(l => `<div class="mx-row2" style="--rc:${rcol(l.rarity)}"><div class="mx-th">${imgTag(l)}</div><div class="g"><b>${esc(l.name)}</b><small>🐾 ${mny(l.price)} · ${ago(l.created)}</small></div>${stat('active')}<button class="mx-x" data-mx="unlist" data-k="pet" data-id="${l.id}">✕</button></div>`).join('');
#|      h += ls.map(l => `<div class="mx-row2"><div class="mx-th"><span class="mx-emo">🎁</span></div><div class="g"><b>${esc(l.name)}</b><small>🎁 ${mny(l.price)} · 👁 ${l.views || 0}</small></div>${stat(l.status)}${l.status !== 'reserved' ? `<button class="mx-x" data-mx="unlist" data-k="item" data-id="${l.id}">✕</button>` : ''}</div>`).join('');
#|      if (!(M.petMine || []).length && !ls.length) h += empty('📋', Lg('Активних лотів немає', 'Активных лотов нет'));
#|    }
#|    if (show('deals')) {
#|      const ds = M.mine.deals || [];
#|      h += `<div class="mx-sec">🤝 ${Lg('Угоди з предметами', 'Сделки с предметами')} <small>${ds.length}</small></div>`;
#|      h += ds.map(d => {
#|        const st = dealStep(d.status), seller = d.role === 'seller';
#|        const act = d.status === 'paid' && seller ? `<button class="btn btn-sm" data-mx="dl_sent" data-id="${d.id}">📦 ${Lg('Я передав предмет', 'Я передал предмет')}</button>` : d.status === 'sent' && !seller ? `<button class="btn btn-sm btn-buy" data-mx="dl_ok" data-id="${d.id}">✅ ${Lg('Отримав — підтвердити', 'Получил — подтвердить')}</button>` : '';
#|        const dis = ['paid', 'sent'].includes(d.status) ? `<button class="btn btn-sm btn-ghost" data-mx="dl_bad" data-id="${d.id}">⚠️ ${Lg('Спір', 'Спор')}</button>` : '';
#|        return `<div class="mx-deal-card"><div class="top"><b>${esc(d.name)}</b>${stat(d.status)}</div>
#|          <small>${seller ? Lg('Ти продаєш → ', 'Ты продаёшь → ') + esc(d.buyer_nick) + ' · ' + Lg('отримаєш', 'получишь') + ' ' + mny(d.get) : Lg('Ти купуєш', 'Ты покупаешь') + ' · ' + mny(d.price)} · ${ago(d.created)}</small>
#|          <div class="tl"><i class="${st >= 1 ? 'on' : ''}">${Lg('Оплата', 'Оплата')}</i><i class="${st >= 2 ? 'on' : ''}">${Lg('Передано', 'Передано')}</i><i class="${st >= 3 ? 'on' : ''}">${Lg('Готово', 'Готово')}</i></div>
#|          ${act || dis ? `<div class="mx-acts">${act}${dis}</div>` : ''}</div>`;
#|      }).join('') || empty('🤝', Lg('Угод ще немає', 'Сделок ещё нет'));
#|    }
#|    if (show('hist')) {
#|      h += `<div class="mx-sec">🧾 ${Lg('Історія петів', 'История петов')}</div>` + ((M.petHist || []).map(x => `<div class="mx-row2" style="--rc:${rcol(x.rarity)}"><div class="mx-th">${imgTag(x)}</div><div class="g"><b>${esc(x.name)}</b><small>${x.bought ? Lg('Куплено у', 'Куплено у') + ' @' + esc(x.seller) : Lg('Продано', 'Продано') + (x.fee ? ` · ${Lg('комісія', 'комиссия')} ${mny(x.fee)}` : '')} · ${ago(x.created)}</small></div><b class="${x.bought ? 'mx-neg' : 'mx-pos'}">${x.bought ? '−' : '+'}${mny(x.price)}</b></div>`).join('') || empty('🧾', Lg('Угод ще не було', 'Сделок ещё не было')));
#|      const q = M.mine.quick || [];
#|      if (q.length) h += `<div class="mx-sec">⚡ ${Lg('Викуп магазином', 'Выкуп магазином')}</div>` + q.map(x => `<div class="mx-row2"><div class="mx-th"><span class="mx-emo">⚡</span></div><div class="g"><b>${esc(x.name)}</b><small>${x.payout === 'coins' ? x.offer + ' 🪙' : mny(x.offer)} · ${ago(x.created)}</small></div>${stat(x.status)}</div>`).join('');
#|    }
#|    b.innerHTML = h;
#|  }
#|
#|  // ───────────── швидкий викуп ─────────────
#|  let QS = { pid: 0, payout: 'coins', t: 0 };
#|  function quickView(b) {
#|    const c = M.cfg || {};
#|    if (c.qs_on !== '1') { b.innerHTML = empty('🔒', Lg('Викуп вимкнено', 'Выкуп выключен')); return; }
#|    QS = { pid: 0, payout: 'coins', t: 0 };
#|    b.innerHTML = `<div class="mx-qs"><div class="mx-qh"><i>⚡</i><div><b>${Lg('Швидкий викуп', 'Быстрый выкуп')}</b><span>${Lg(`Магазин купує одразу: монетами 🪙 (${c.qs_rate_coins}% ціни) або на баланс (${c.qs_rate_wallet}%)`, `Магазин покупает сразу: монетами 🪙 (${c.qs_rate_coins}% цены) или на баланс (${c.qs_rate_wallet}%)`)}</span></div></div>
#|      <div class="mx-search"><span>🔎</span><input id="qsQ" placeholder="Shadow Dragon…" autocomplete="off"></div><div id="qsList"></div><div id="qsForm"></div></div>`;
#|    $('#qsQ').addEventListener('input', e => { clearTimeout(QS.t); QS.t = setTimeout(async () => {
#|      const v = e.target.value.trim(); const l = $('#qsList'); if (!l) return; if (!v) { l.innerHTML = ''; return; }
#|      const r = await api(`/products?q=${encodeURIComponent(v)}&limit=6`);
#|      l.innerHTML = (r.items || []).map(p => `<button class="mx-row2 btnrow" data-mx="qs_pick" data-id="${p.id}"><div class="g"><b>${esc(p.name)}</b></div><b class="mx-pos">${mny(p.price)}</b></button>`).join('') || `<button class="btn btn-ghost btn-block" data-mx="qs_custom">✍️ ${Lg('Немає в каталозі — вказати вручну', 'Нет в каталоге — указать вручную')}</button>`;
#|    }, 320); });
#|  }
#|  const nickVal = () => esc((R().S.me && R().S.me.roblox_nick) || '');
#|  const payChips = (o) => `<div class="mx-chips" id="qsPay"><button data-mx="qs_pay" data-v="coins" class="on">🪙 ${o ? o.coins.offer : Lg('монети', 'монеты')}</button><button data-mx="qs_pay" data-v="wallet">💳 ${o ? mny(o.wallet.offer) : cur()}</button></div>`;
#|
#|  // ───────────── обробники ─────────────
#|  const H = {
#|    tab: el => { R().closeSheet(); M.tab = el.dataset.k; hub(); },
#|    msub: el => { M.mineSub = el.dataset.k; mineView($('#mxBody')); },
#|    game: async el => { M.game = el.dataset.k; await refilter(); },
#|    sort: async el => { M.sort = el.dataset.k; await refilter(); },
#|    rar: async el => { M.rarity = el.dataset.k; await refilter(); },
#|    pmax: async el => { M.pmax = +el.dataset.v; await refilter(); },
#|    qclr: async () => { M.q = ''; await refilter(); },
#|    open: el => { const id = +el.dataset.id; hap('light'); if (el.dataset.k === 'pet') { const l = M.pets.find(x => x.id === id); if (l) petSheet(l); } else itemSheet(id); },
#|    buy,
#|    topup: () => needFunds(),
#|    unlist: async el => {
#|      const id = +el.dataset.id, ok = el.dataset.k === 'pet' ? (await pdo('unlist', { id })).ok : (await vpost('mk_cancel', { id })).ok;
#|      R().closeSheet(); toast(ok ? Lg('Лот знято', 'Лот снят') : Lg('Не вдалося', 'Не удалось'), ok ? 'success' : 'error'); hub();
#|    },
#|    sell: sellMenu, sellmenu: sellMenu, sellpet: sellPetPick, sellitem: sellItemForm,
#|    sellform: el => sellForm(+el.dataset.id),
#|    pq: el => { const e = $('#mxPrice'); e.value = el.dataset.v; e.dispatchEvent(new Event('input')); hap('light'); },
#|    sellgo: async el => {
#|      el.disabled = true; const r = await pdo('sell', { item: +el.dataset.id, price: ($('#mxPrice') || {}).value });
#|      if (!r.ok) { el.disabled = false; return fail(r); }
#|      hapN('success'); R().closeSheet(); burst(30); toast(Lg('Пета виставлено на маркет 🏪', 'Пет выставлен на маркет 🏪'), 'success'); M.tab = 'mine'; M.mineSub = 'lots'; hub();
#|    },
#|    sg: el => { SG = el.dataset.v; $$('#sgBox button').forEach(b => b.classList.toggle('on', b === el)); },
#|    sv: el => { SV = el.dataset.v; $$('#svBox button[data-mx=sv]').forEach(b => b.classList.toggle('on', b === el)); },
#|    itemgo: async el => {
#|      el.disabled = true;
#|      const r = await vpost('mk_create', { game: SG, name: $('#sName').value, price: $('#sPrice').value, rarity: $('#sRar').value, fly: $('#sFly').checked, ride: $('#sRide').checked, variant: SV, nick: $('#sNick').value, descr: $('#sDesc').value, photo: M.photo });
#|      if (!r.ok) { el.disabled = false; return fail(r); }
#|      hapN('success'); R().closeSheet(); burst(40);
#|      toast(r.item && r.item.status === 'pending' ? Lg('Надіслано на модерацію ✅', 'Отправлено на модерацию ✅') : Lg('Опубліковано! 🎉', 'Опубликовано! 🎉'), 'success'); M.tab = 'mine'; M.mineSub = 'lots'; hub();
#|    },
#|    dl_sent: el => deal('deal_sent', +el.dataset.id, Lg('Покупця сповіщено', 'Покупатель уведомлён')),
#|    dl_ok: el => deal('deal_confirm', +el.dataset.id, Lg('Угоду завершено 🎉', 'Сделка завершена 🎉')),
#|    dl_bad: el => deal('deal_dispute', +el.dataset.id, Lg('Спір відкрито — адмін розбереться', 'Спор открыт — админ разберётся')),
#|    qs_pick: async el => {
#|      QS.pid = +el.dataset.id; const r = await vpost('qs_quote', { product_id: QS.pid }); if (!r.ok) return fail(r);
#|      const o = r.q, nm = (o.coins || o.wallet).name; $('#qsList').innerHTML = '';
#|      $('#qsForm').innerHTML = `<div class="mx-qf"><b>${esc(nm)}</b>${payChips(o)}<div class="mx-field"><label>${Lg('Твій нік у Roblox', 'Твой ник в Roblox')}</label><input class="input" id="qsNick" maxlength="40" value="${nickVal()}"></div><button class="btn btn-buy btn-block" data-mx="qs_go">⚡ ${Lg('Продати магазину', 'Продать магазину')}</button></div>`;
#|    },
#|    qs_pay: el => { QS.payout = el.dataset.v; $$('#qsPay button').forEach(b => b.classList.toggle('on', b === el)); },
#|    qs_custom: () => {
#|      QS.pid = 0; $('#qsList').innerHTML = '';
#|      $('#qsForm').innerHTML = `<div class="mx-qf"><div class="mx-chips" id="sgBox"><button data-mx="sg" data-v="adopt" class="on">🐾 Adopt</button><button data-mx="sg" data-v="mm2">🔪 MM2</button></div><div class="mx-field"><label>${Lg('Назва', 'Название')}</label><input class="input" id="qsName" maxlength="60"></div>${payChips(null)}
#|        <div class="mx-field"><label>${Lg('Бажана ціна (адмін може змінити)', 'Желаемая цена (админ может изменить)')}</label><input class="input" id="qsAsk" type="number"></div><div class="mx-field"><label>Roblox</label><input class="input" id="qsNick" maxlength="40" value="${nickVal()}"></div><button class="btn btn-buy btn-block" data-mx="qs_go">⚡ ${Lg('Надіслати', 'Отправить')}</button></div>`;
#|      SG = 'adopt';
#|    },
#|    qs_go: async el => {
#|      el.disabled = true; const b = { product_id: QS.pid, payout: QS.payout, nick: ($('#qsNick') || {}).value || '' };
#|      if (!QS.pid) { b.name = ($('#qsName') || {}).value; b.ask = ($('#qsAsk') || {}).value; b.game = SG; }
#|      const r = await vpost('qs_create', b); if (!r.ok) { el.disabled = false; return fail(r); }
#|      hapN('success'); toast(Lg('Заявку надіслано адміну ⚡', 'Заявка отправлена админу ⚡'), 'success'); M.tab = 'mine'; M.mineSub = 'hist'; hub();
#|    },
#|  };
#|  async function refilter() {
#|    const b = $('#mxBody'); if (!b) return;
#|    const l = $('#mxList'); if (l) l.classList.add('busy');
#|    await (M.tab === 'pets' ? loadPets() : loadItems()); browse(b);
#|  }
#|  async function deal(a, id, okMsg) {
#|    const r = await vpost(a, { id }); toast(r.ok ? okMsg : Lg('Не вдалося', 'Не удалось'), r.ok ? 'success' : 'error');
#|    if (r.ok) { hapN('success'); if (a === 'deal_confirm') burst(40); } if (window.RKBAL) window.RKBAL.refresh(); hub();
#|  }
#|  document.addEventListener('click', async e => {
#|    const el = e.target.closest('[data-mx]'); if (!el || !H[el.dataset.mx]) return;
#|    e.preventDefault(); if (el.dataset.busy) return; el.dataset.busy = '1';
#|    try { await H[el.dataset.mx](el); } catch (err) { console.warn('market2', err); toast(Lg('Помилка', 'Ошибка'), 'error'); } finally { delete el.dataset.busy; }
#|  });
#|
#|  // ───────────── підключення (після ініціалізації пет-модуля, який ставить свій __marketTab) ─────────────
#|  const oi = X.init;
#|  X.init = function () { const r = oi.apply(this, arguments); window.__marketTab = hub; return r; };
#|  window.__marketHub = hub;
#|})();
#|@@END
