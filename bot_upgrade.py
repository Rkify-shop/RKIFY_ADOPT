# -*- coding: utf-8 -*-
"""
Adopt Me & MM2 Shop — UPGRADE-пакет v2 (накладається на твій поточний проєкт, нічого старого не ламає).

Що додає: Upgrade-колесо з автоматичним чесним шансом (provably fair), геми, інвентар, trade-in (здати пета),
поповнення гемів, реєстрацію, вимикачі кожної функції та нові розділи адмінки.

Як користуватись: поклади цей файл (як bot_upgrade.py) ПОРУЧ зі старим bot.py і запускай  python bot_upgrade.py
(замість bot.py). Якщо папки shopbot/ ще нема — він сам розпакує старий проєкт зі старого bot.py.
Твої правки та база data/ не перезаписуються. Нові файли: shopbot/shop_ext.py, webapp/ext.js, ext.css, ext_admin.js.
"""
import importlib.util
import os
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "shopbot"
P = "#|"
VERSION = "2.0"


def extract():
    stamp = APP / ".ext_version"
    if stamp.exists() and stamp.read_text().strip() == VERSION:
        return 0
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
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("\n".join(buf) + "\n", encoding="utf-8")
            n += 1
            cur = None
        elif cur is not None:
            buf.append(body)
    APP.mkdir(exist_ok=True)
    stamp.write_text(VERSION)
    return n


def ensure_base():
    if (APP / "bot.py").exists():
        return
    old = ROOT / "bot.py"
    if not old.exists() or old.resolve() == Path(__file__).resolve():
        raise SystemExit("Не знайдено старий проєкт: поклади старий bot.py поруч або папку shopbot/")
    spec = importlib.util.spec_from_file_location("old_bot_pack", old)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print("Розпаковую старий проєкт:", mod.extract(), "файлів")


def main():
    ensure_base()
    n = extract()
    if n:
        print("Оновлено файлів Upgrade-пакета:", n)
    os.chdir(APP)
    sys.path.insert(0, str(APP))
    import shop_ext
    shop_ext.install()
    runpy.run_path(str(APP / "bot.py"), run_name="__main__")


if __name__ == "__main__":
    main()

#|@@FILE shopbot/shop_ext.py
#|# -*- coding: utf-8 -*-
#|"""Розширення v2: Upgrade-гра (чесний шанс + provably fair), геми, інвентар, trade-in,
#|реєстрація, вимикачі функцій. Підключається без правок старих файлів проєкту."""
#|import asyncio
#|import hashlib
#|import hmac
#|import logging
#|import re
#|import secrets
#|from collections import defaultdict
#|
#|from aiohttp import web
#|
#|import config
#|import db
#|import seed
#|import server
#|import services
#|from server import j, body, to_int
#|
#|log = logging.getLogger("ext")
#|BOT = None
#|_locks = defaultdict(asyncio.Lock)
#|
#|FEATURES = [
#|    ("f_register", "📝 Реєстрація відкрита (нові користувачі можуть реєструватись)"),
#|    ("f_require_reg", "🔐 Обовʼязкова реєстрація для користування магазином"),
#|    ("f_upgrade", "🎰 Upgrade-гра та інвентар"),
#|    ("f_tradein", "🔁 Trade-in (здати пета)"),
#|    ("f_topup", "💎 Поповнення гемів"),
#|    ("f_sell", "💱 Продаж предмета за геми"),
#|    ("f_withdraw", "📤 Виведення предмета в Roblox"),
#|    ("f_catalog", "📚 Каталоги Adopt Me / MM2"),
#|    ("f_cart", "🛒 Кошик та замовлення"),
#|    ("f_promo", "🏷 Промокоди"),
#|    ("f_favs", "💛 Обране"),
#|    ("f_reviews", "⭐ Відгуки"),
#|    ("f_hot", "🔥 Гарячі пропозиції"),
#|    ("f_banners", "🖼 Банери"),
#|    ("f_faq", "❓ FAQ"),
#|    ("f_stats", "📈 Лічильники на головній"),
#|    ("f_support", "💬 Підтримка"),
#|    ("f_lang", "🌐 Перемикач мови"),
#|    ("f_profile", "👤 Вкладка «Профіль»"),
#|]
#|UP_FIELDS = [
#|    ("up_house_edge", "Маржа магазину, % (гравці бачать її в розділі «Чесна гра»)"),
#|    ("up_min_chance", "Мінімальний шанс, % (нижче — ставку не приймаємо)"),
#|    ("up_max_chance", "Максимальний шанс, %"),
#|    ("up_pity_step", "Повернення маржі за кожен програш підряд, % від маржі"),
#|    ("up_pity_cap", "Макс. повернення маржі, % (100 = до чесного шансу)"),
#|    ("up_sell_rate", "Викуп предмета за геми, % від ціни"),
#|    ("up_spins_day", "Ліміт спроб на добу (0 = без ліміту)"),
#|    ("gem_rate", "Ціна 1 гема у валюті магазину"),
#|    ("topup_min", "Мінімальне поповнення, гемів"),
#|]
#|DEFAULTS = {k: "1" for k, _ in FEATURES}
#|DEFAULTS.update({
#|    "up_house_edge": "8", "up_min_chance": "2", "up_max_chance": "90", "up_pity_step": "12.5",
#|    "up_pity_cap": "100", "up_sell_rate": "70", "up_spins_day": "300", "gem_rate": "1", "topup_min": "10",
#|})
#|
#|SCHEMA = """
#|CREATE TABLE IF NOT EXISTS profiles (
#|    user_id INTEGER PRIMARY KEY, nick TEXT, roblox_nick TEXT, reg_at INTEGER, age_ok INTEGER DEFAULT 0,
#|    gems REAL DEFAULT 0, loss_streak INTEGER DEFAULT 0, nonce INTEGER DEFAULT 0,
#|    client_seed TEXT DEFAULT '', server_seed TEXT DEFAULT '', spins INTEGER DEFAULT 0, wins INTEGER DEFAULT 0,
#|    wagered REAL DEFAULT 0, won REAL DEFAULT 0, blocked INTEGER DEFAULT 0
#|);
#|CREATE TABLE IF NOT EXISTS up_pets (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, photo TEXT DEFAULT '', value REAL DEFAULT 0, rarity TEXT DEFAULT '',
#|    as_stake INTEGER DEFAULT 1, as_target INTEGER DEFAULT 1, active INTEGER DEFAULT 1, sort INTEGER DEFAULT 0
#|);
#|CREATE TABLE IF NOT EXISTS up_inv (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, pet_id INTEGER, source TEXT DEFAULT '', created INTEGER, locked INTEGER DEFAULT 0
#|);
#|CREATE TABLE IF NOT EXISTS up_games (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, ts INTEGER, stake TEXT, stake_value REAL, gems_in REAL,
#|    target_id INTEGER, target_name TEXT, target_value REAL, base_chance REAL, bonus REAL, chance REAL, roll REAL,
#|    win INTEGER, seed_hash TEXT, client_seed TEXT, nonce INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS up_requests (
#|    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, kind TEXT, amount REAL DEFAULT 0, price REAL DEFAULT 0,
#|    pet_id INTEGER DEFAULT 0, item_id INTEGER DEFAULT 0, text TEXT DEFAULT '', status TEXT DEFAULT 'new',
#|    note TEXT DEFAULT '', created INTEGER, updated INTEGER
#|);
#|CREATE TABLE IF NOT EXISTS gem_log (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, ts INTEGER, delta REAL, reason TEXT);
#|CREATE INDEX IF NOT EXISTS idx_inv_user ON up_inv(user_id);
#|CREATE INDEX IF NOT EXISTS idx_games_user ON up_games(user_id);
#|CREATE INDEX IF NOT EXISTS idx_req_status ON up_requests(status);
#|"""
#|
#|
#|# ───────────── допоміжне ─────────────
#|def fn(v, d=0.0):
#|    try:
#|        return float(v)
#|    except (TypeError, ValueError):
#|        return d
#|
#|
#|def sha(x: str) -> str:
#|    return hashlib.sha256(x.encode()).hexdigest()
#|
#|
#|def roll_value(server_seed: str, client_seed: str, nonce: int) -> float:
#|    h = hmac.new(server_seed.encode(), f"{client_seed}:{nonce}".encode(), hashlib.sha256).hexdigest()
#|    return int(h[:13], 16) / float(16 ** 13)
#|
#|
#|async def get_profile(uid):
#|    return await db.fetchone("SELECT * FROM profiles WHERE user_id=?", (uid,))
#|
#|
#|def pub_profile(p):
#|    if not p:
#|        return None
#|    q = {k: v for k, v in p.items() if k != "server_seed"}
#|    q["seed_hash"] = sha(p["server_seed"]) if p.get("server_seed") else ""
#|    return q
#|
#|
#|async def need_profile(request):
#|    p = await get_profile(request["user"]["id"])
#|    if not p:
#|        return None, j({"ok": False, "error": "not_registered"}, 403)
#|    if p["blocked"]:
#|        return None, j({"ok": False, "error": "blocked"}, 403)
#|    return p, None
#|
#|
#|async def credit(uid, delta, reason, commit=True):
#|    D = db._db
#|    await D.execute("UPDATE profiles SET gems=MAX(0, ROUND(gems+?,2)) WHERE user_id=?", (delta, uid))
#|    await D.execute("INSERT INTO gem_log(user_id,ts,delta,reason) VALUES(?,?,?,?)", (uid, db.now(), delta, reason[:100]))
#|    if commit:
#|        await D.commit()
#|
#|
#|async def notify_admin(text):
#|    if not (BOT and config.ADMIN_ID):
#|        return
#|    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
#|    kb = None
#|    if config.WEBAPP_URL:
#|        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
#|            text="🛠 Адмін-панель", web_app=WebAppInfo(url=config.WEBAPP_URL + "/admin.html"))]])
#|    try:
#|        await BOT.send_message(config.ADMIN_ID, text, reply_markup=kb)
#|    except Exception as e:
#|        log.warning("notify_admin: %s", e)
#|
#|
#|async def tell_user(uid, uk, ru):
#|    if not BOT:
#|        return
#|    u = await db.get_user(uid)
#|    try:
#|        await BOT.send_message(uid, ru if (u and u["lang"] == "ru") else uk)
#|    except Exception as e:
#|        log.warning("tell_user: %s", e)
#|
#|
#|# ───────────── розрахунок шансу ─────────────
#|def compute(prof, stake_value, target_value, s):
#|    """Чесний шанс = ставка/ціна. Від нього віднімається маржа. За серію програшів частина маржі
#|    повертається (але шанс ніколи не стає вищим за чесний — тому серію неможливо «фармити»)."""
#|    edge = fn(s.get("up_house_edge"), 8) / 100
#|    hi = fn(s.get("up_max_chance"), 90) / 100
#|    step = fn(s.get("up_pity_step"), 12.5) / 100
#|    cap = fn(s.get("up_pity_cap"), 100) / 100
#|    fair = stake_value / target_value
#|    rebate = min(cap, prof["loss_streak"] * step, 1.0)
#|    base = fair * (1 - edge)
#|    chance = min(fair * (1 - edge * (1 - rebate)), hi)
#|    return {"fair": round(fair, 6), "base": round(base, 4), "chance": round(chance, 4),
#|            "bonus": round(max(0.0, chance - base), 4), "rebate": round(rebate, 4)}
#|
#|
#|async def resolve_stake(uid, prof, b):
#|    ids = sorted({to_int(i) for i in (b.get("item_ids") or []) if to_int(i)})
#|    if len(ids) > 12:
#|        return None, "too_many"
#|    items = []
#|    if ids:
#|        ph = ",".join("?" * len(ids))
#|        items = await db.fetchall(
#|            f"SELECT i.id, p.id pet_id, p.name, p.value, p.as_stake FROM up_inv i JOIN up_pets p ON p.id=i.pet_id "
#|            f"WHERE i.user_id=? AND i.locked=0 AND i.id IN ({ph})", (uid, *ids))
#|        if len(items) != len(ids) or any(not it["as_stake"] for it in items):
#|            return None, "bad_items"
#|    gems = round(max(0.0, fn(b.get("gems"))), 2)
#|    if gems > prof["gems"] + 1e-9:
#|        return None, "no_gems"
#|    value = round(sum(it["value"] for it in items) + gems, 2)
#|    if value <= 0:
#|        return None, "empty"
#|    target = await db.fetchone("SELECT * FROM up_pets WHERE id=? AND active=1 AND as_target=1", (to_int(b.get("target_id")),))
#|    if not target:
#|        return None, "bad_target"
#|    if target["value"] <= value:
#|        return None, "target_low"
#|    return {"items": items, "gems": gems, "value": value, "target": target}, None
#|
#|
#|# ───────────── публічне API ─────────────
#|async def api_state(request):
#|    u, s = request["user"], await db.settings()
#|    prof = await get_profile(u["id"])
#|    flags = {k: s.get(k, "1") == "1" for k, _ in FEATURES}
#|    cfg = {"edge": fn(s.get("up_house_edge"), 8) / 100, "min": fn(s.get("up_min_chance"), 2) / 100,
#|           "max": fn(s.get("up_max_chance"), 90) / 100, "pity_step": fn(s.get("up_pity_step"), 12.5) / 100,
#|           "pity_cap": fn(s.get("up_pity_cap"), 100) / 100, "sell": fn(s.get("up_sell_rate"), 70) / 100,
#|           "gem_rate": fn(s.get("gem_rate"), 1), "topup_min": fn(s.get("topup_min"), 10), "currency": s.get("currency", "₴")}
#|    return j({"flags": flags, "cfg": cfg, "registered": bool(prof), "profile": pub_profile(prof),
#|              "is_admin": request["is_admin"], "roblox_nick": u.get("roblox_nick") or "", "support": s.get("support_username", "")})
#|
#|
#|async def api_register(request):
#|    u, b = request["user"], await body(request)
#|    if await get_profile(u["id"]):
#|        return j({"ok": True})
#|    if (await db.setting("f_register", "1")) != "1":
#|        return j({"ok": False, "error": "closed"}, 403)
#|    nick = (b.get("nick") or "").strip()
#|    rb = (b.get("roblox_nick") or "").strip()[:40]
#|    if not re.fullmatch(r"[\w .\-]{3,24}", nick) or len(rb) < 2:
#|        return j({"ok": False, "error": "bad_nick"}, 400)
#|    if not (b.get("age_ok") and b.get("terms_ok")):
#|        return j({"ok": False, "error": "need_age"}, 400)
#|    if await db.fetchone("SELECT 1 FROM profiles WHERE nick=? COLLATE NOCASE", (nick,)):
#|        return j({"ok": False, "error": "nick_taken"}, 400)
#|    await db.execute(
#|        "INSERT INTO profiles(user_id,nick,roblox_nick,reg_at,age_ok,server_seed,client_seed) VALUES(?,?,?,?,1,?,?)",
#|        (u["id"], nick, rb, db.now(), secrets.token_hex(32), secrets.token_hex(8)))
#|    await db.set_nick(u["id"], rb)
#|    await db.log(u["id"], "register", nick)
#|    await notify_admin(f"🆕 <b>Нова реєстрація</b>\n{services.user_link(u)}\nНік: <b>{services.esc(nick)}</b> · Roblox: <code>{services.esc(rb)}</code>")
#|    return j({"ok": True})
#|
#|
#|async def api_pets(request):
#|    rows = await db.fetchall("SELECT id,name,photo,value,rarity,as_stake,as_target FROM up_pets WHERE active=1 ORDER BY value, id")
#|    return j(rows)
#|
#|
#|async def inv_rows(uid):
#|    return await db.fetchall(
#|        "SELECT i.id item_id, i.locked, i.source, i.created, p.id pet_id, p.name, p.photo, p.value, p.rarity, p.as_stake "
#|        "FROM up_inv i JOIN up_pets p ON p.id=i.pet_id WHERE i.user_id=? ORDER BY i.id DESC", (uid,))
#|
#|
#|async def api_inventory(request):
#|    return j(await inv_rows(request["user"]["id"]))
#|
#|
#|async def api_spin(request):
#|    u, b = request["user"], await body(request)
#|    async with _locks[u["id"]]:
#|        prof, err = await need_profile(request)
#|        if err:
#|            return err
#|        s = await db.settings()
#|        lim = to_int(fn(s.get("up_spins_day"), 0))
#|        if lim > 0:
#|            n = (await db.fetchone("SELECT COUNT(*) c FROM up_games WHERE user_id=? AND ts>?", (u["id"], db.now() - 86400)))["c"]
#|            if n >= lim:
#|                return j({"ok": False, "error": "day_limit"}, 400)
#|        st, e = await resolve_stake(u["id"], prof, b)
#|        if e:
#|            return j({"ok": False, "error": e}, 400)
#|        target = st["target"]
#|        c = compute(prof, st["value"], target["value"], s)
#|        if c["chance"] < fn(s.get("up_min_chance"), 2) / 100:
#|            return j({"ok": False, "error": "too_small", "chance": c["chance"]}, 400)
#|        server_seed = prof["server_seed"] or secrets.token_hex(32)
#|        client_seed = prof["client_seed"] or secrets.token_hex(8)
#|        nonce = prof["nonce"]
#|        roll = roll_value(server_seed, client_seed, nonce)
#|        win = roll < c["chance"]
#|        D = db._db
#|        new_item = None
#|        try:
#|            for it in st["items"]:
#|                await D.execute("DELETE FROM up_inv WHERE id=? AND user_id=?", (it["id"], u["id"]))
#|            if win:
#|                cur = await D.execute("INSERT INTO up_inv(user_id,pet_id,source,created) VALUES(?,?,'upgrade',?)",
#|                                      (u["id"], target["id"], db.now()))
#|                new_item = cur.lastrowid
#|            await D.execute(
#|                "UPDATE profiles SET gems=ROUND(gems-?,2), loss_streak=?, nonce=nonce+1, spins=spins+1, wins=wins+?, "
#|                "wagered=wagered+?, won=won+?, server_seed=?, client_seed=? WHERE user_id=?",
#|                (st["gems"], 0 if win else prof["loss_streak"] + 1, 1 if win else 0, st["value"],
#|                 target["value"] if win else 0, server_seed, client_seed, u["id"]))
#|            if st["gems"] > 0:
#|                await D.execute("INSERT INTO gem_log(user_id,ts,delta,reason) VALUES(?,?,?,?)",
#|                                (u["id"], db.now(), -st["gems"], "upgrade stake"))
#|            stake_txt = ", ".join(it["name"] for it in st["items"])
#|            cur = await D.execute(
#|                "INSERT INTO up_games(user_id,ts,stake,stake_value,gems_in,target_id,target_name,target_value,base_chance,bonus,"
#|                "chance,roll,win,seed_hash,client_seed,nonce) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
#|                (u["id"], db.now(), stake_txt, st["value"], st["gems"], target["id"], target["name"], target["value"],
#|                 c["base"], c["bonus"], c["chance"], roll, 1 if win else 0, sha(server_seed), client_seed, nonce))
#|            game_id = cur.lastrowid
#|            await D.commit()
#|        except Exception:
#|            await D.rollback()
#|            raise
#|        p2 = await get_profile(u["id"])
#|        return j({"ok": True, "win": win, "roll": roll, "angle": roll * 360, "chance": c["chance"], "base": c["base"],
#|                  "bonus": c["bonus"], "stake_value": st["value"], "nonce": nonce, "game_id": game_id,
#|                  "target": {"id": target["id"], "name": target["name"], "photo": target["photo"], "value": target["value"]},
#|                  "profile": pub_profile(p2)})
#|
#|
#|async def api_sell(request):
#|    u, b = request["user"], await body(request)
#|    async with _locks[u["id"]]:
#|        prof, err = await need_profile(request)
#|        if err:
#|            return err
#|        it = await db.fetchone("SELECT i.id, p.value, p.name FROM up_inv i JOIN up_pets p ON p.id=i.pet_id "
#|                               "WHERE i.id=? AND i.user_id=? AND i.locked=0", (to_int(b.get("item_id")), u["id"]))
#|        if not it:
#|            return j({"ok": False, "error": "bad_items"}, 400)
#|        amount = round(it["value"] * fn(await db.setting("up_sell_rate", "70"), 70) / 100, 2)
#|        await db._db.execute("DELETE FROM up_inv WHERE id=?", (it["id"],))
#|        await credit(u["id"], amount, "sell " + it["name"])
#|        return j({"ok": True, "amount": amount, "profile": pub_profile(await get_profile(u["id"]))})
#|
#|
#|async def api_withdraw(request):
#|    u, b = request["user"], await body(request)
#|    async with _locks[u["id"]]:
#|        prof, err = await need_profile(request)
#|        if err:
#|            return err
#|        it = await db.fetchone("SELECT i.id, p.name, p.value FROM up_inv i JOIN up_pets p ON p.id=i.pet_id "
#|                               "WHERE i.id=? AND i.user_id=? AND i.locked=0", (to_int(b.get("item_id")), u["id"]))
#|        if not it:
#|            return j({"ok": False, "error": "bad_items"}, 400)
#|        await db._db.execute("UPDATE up_inv SET locked=1 WHERE id=?", (it["id"],))
#|        ts = db.now()
#|        cur = await db._db.execute(
#|            "INSERT INTO up_requests(user_id,kind,item_id,amount,text,created,updated) VALUES(?,'withdraw',?,?,?,?,?)",
#|            (u["id"], it["id"], it["value"], prof["roblox_nick"], ts, ts))
#|        await db._db.commit()
#|    await notify_admin(f"📤 <b>Заявка на видачу #{cur.lastrowid}</b>\n{services.user_link(u)}\nПет: <b>{services.esc(it['name'])}</b>\nRoblox: <code>{services.esc(prof['roblox_nick'])}</code>")
#|    return j({"ok": True})
#|
#|
#|async def open_requests(uid, kind):
#|    return (await db.fetchone("SELECT COUNT(*) c FROM up_requests WHERE user_id=? AND kind=? AND status IN ('new','checking')", (uid, kind)))["c"]
#|
#|
#|async def api_tradein(request):
#|    u, b = request["user"], await body(request)
#|    prof, err = await need_profile(request)
#|    if err:
#|        return err
#|    if await open_requests(u["id"], "tradein") >= 5:
#|        return j({"ok": False, "error": "limit_req"}, 400)
#|    pet_id = to_int(b.get("pet_id"))
#|    text = (b.get("text") or "").strip()[:300]
#|    pet = await db.fetchone("SELECT * FROM up_pets WHERE id=?", (pet_id,)) if pet_id else None
#|    if not pet and len(text) < 2:
#|        return j({"ok": False, "error": "empty"}, 400)
#|    ts = db.now()
#|    rid = await db.execute("INSERT INTO up_requests(user_id,kind,pet_id,text,created,updated) VALUES(?,'tradein',?,?,?,?)",
#|                           (u["id"], pet["id"] if pet else 0, text, ts, ts))
#|    await notify_admin(f"🔁 <b>Trade-in #{rid}</b>\n{services.user_link(u)}\nRoblox: <code>{services.esc(prof['roblox_nick'])}</code>\n"
#|                       f"Пет: <b>{services.esc(pet['name'] if pet else '—')}</b>\n{services.esc(text)}")
#|    return j({"ok": True, "id": rid})
#|
#|
#|async def pay_list():
#|    return [{"title": p["title"], "details": p["details"], "note": p["note"]} for p in await db.payments()]
#|
#|
#|async def api_payments(request):
#|    return j(await pay_list())
#|
#|
#|async def api_topup(request):
#|    u, b = request["user"], await body(request)
#|    prof, err = await need_profile(request)
#|    if err:
#|        return err
#|    s = await db.settings()
#|    amount = round(fn(b.get("gems")), 2)
#|    if amount < fn(s.get("topup_min"), 10):
#|        return j({"ok": False, "error": "min_topup", "min": fn(s.get("topup_min"), 10)}, 400)
#|    if await open_requests(u["id"], "topup") >= 5:
#|        return j({"ok": False, "error": "limit_req"}, 400)
#|    price = round(amount * fn(s.get("gem_rate"), 1), 2)
#|    ts = db.now()
#|    rid = await db.execute("INSERT INTO up_requests(user_id,kind,amount,price,created,updated) VALUES(?,'topup',?,?,?,?)",
#|                           (u["id"], amount, price, ts, ts))
#|    await notify_admin(f"💎 <b>Поповнення #{rid}</b>\n{services.user_link(u)}\n{amount:g} гемів · {services.money(price, s.get('currency', '₴'))}")
#|    return j({"ok": True, "id": rid, "price": price, "payments": await pay_list()})
#|
#|
#|async def api_req_paid(request):
#|    u, b = request["user"], await body(request)
#|    r = await db.fetchone("SELECT * FROM up_requests WHERE id=? AND user_id=? AND kind='topup' AND status='new'", (to_int(b.get("id")), u["id"]))
#|    if not r:
#|        return j({"ok": False}, 400)
#|    await db.execute("UPDATE up_requests SET status='checking', updated=? WHERE id=?", (db.now(), r["id"]))
#|    await notify_admin(f"💳 Користувач натиснув «Я оплатив» по заявці #{r['id']} ({r['amount']:g} 💎, {r['price']:g}). Чек він надішле в підтримку.\n{services.user_link(u)}")
#|    return j({"ok": True})
#|
#|
#|async def api_requests(request):
#|    rows = await db.fetchall(
#|        "SELECT r.id,r.kind,r.amount,r.price,r.text,r.status,r.note,r.created,pt.name pet_name,ip.name item_name "
#|        "FROM up_requests r LEFT JOIN up_pets pt ON pt.id=r.pet_id LEFT JOIN up_inv ii ON ii.id=r.item_id "
#|        "LEFT JOIN up_pets ip ON ip.id=ii.pet_id WHERE r.user_id=? ORDER BY r.id DESC LIMIT 30", (request["user"]["id"],))
#|    return j(rows)
#|
#|
#|async def api_history(request):
#|    return j(await db.fetchall(
#|        "SELECT id,ts,stake,stake_value,target_name,target_value,chance,roll,win,seed_hash,client_seed,nonce FROM up_games "
#|        "WHERE user_id=? ORDER BY id DESC LIMIT 30", (request["user"]["id"],)))
#|
#|
#|async def api_fair(request):
#|    prof, err = await need_profile(request)
#|    if err:
#|        return err
#|    return j({"ok": True, "seed_hash": sha(prof["server_seed"]), "client_seed": prof["client_seed"], "nonce": prof["nonce"]})
#|
#|
#|async def api_fair_seed(request):
#|    u, b = request["user"], await body(request)
#|    cs = re.sub(r"[^\w\-]", "", (b.get("client_seed") or ""))[:32]
#|    async with _locks[u["id"]]:
#|        prof, err = await need_profile(request)
#|        if err:
#|            return err
#|        if not cs:
#|            return j({"ok": False, "error": "empty"}, 400)
#|        await db.execute("UPDATE profiles SET client_seed=? WHERE user_id=?", (cs, u["id"]))
#|    return j({"ok": True, "client_seed": cs})
#|
#|
#|async def api_fair_rotate(request):
#|    u = request["user"]
#|    async with _locks[u["id"]]:
#|        prof, err = await need_profile(request)
#|        if err:
#|            return err
#|        old, new = prof["server_seed"], secrets.token_hex(32)
#|        await db.execute("UPDATE profiles SET server_seed=?, nonce=0 WHERE user_id=?", (new, u["id"]))
#|    return j({"ok": True, "revealed": old, "old_hash": sha(old), "seed_hash": sha(new), "nonce": 0})
#|
#|
#|# ───────────── адмін API ─────────────
#|async def adm_meta(request):
#|    return j({"features": FEATURES, "up": UP_FIELDS})
#|
#|
#|async def adm_pets(request):
#|    return j(await db.fetchall("SELECT p.*, (SELECT COUNT(*) FROM up_inv i WHERE i.pet_id=p.id) held FROM up_pets p ORDER BY p.sort, p.id"))
#|
#|
#|async def adm_pet_save(request):
#|    b = await body(request)
#|    name = (b.get("name") or "").strip()
#|    if not name:
#|        return j({"ok": False}, 400)
#|    vals = (name, (b.get("photo") or "").strip(), max(0.0, fn(b.get("value"))), (b.get("rarity") or "").strip()[:30],
#|            1 if to_int(b.get("as_stake"), 1) else 0, 1 if to_int(b.get("as_target"), 1) else 0,
#|            1 if to_int(b.get("active"), 1) else 0, to_int(b.get("sort")))
#|    if b.get("id"):
#|        await db.execute("UPDATE up_pets SET name=?,photo=?,value=?,rarity=?,as_stake=?,as_target=?,active=?,sort=? WHERE id=?", (*vals, to_int(b["id"])))
#|    else:
#|        await db.execute("INSERT INTO up_pets(name,photo,value,rarity,as_stake,as_target,active,sort) VALUES(?,?,?,?,?,?,?,?)", vals)
#|    return j({"ok": True})
#|
#|
#|async def adm_pet_delete(request):
#|    pid = to_int((await body(request)).get("id"))
#|    if (await db.fetchone("SELECT COUNT(*) c FROM up_inv WHERE pet_id=?", (pid,)))["c"]:
#|        return j({"ok": False, "error": "in_use"}, 400)
#|    await db.execute("DELETE FROM up_pets WHERE id=?", (pid,))
#|    return j({"ok": True})
#|
#|
#|async def adm_members(request):
#|    q = request.query.get("q", "")
#|    sql = ("SELECT p.*, u.username, u.first_name, u.banned, (SELECT COUNT(*) FROM up_inv i WHERE i.user_id=p.user_id) inv "
#|           "FROM profiles p LEFT JOIN users u ON u.id=p.user_id")
#|    args = ()
#|    if q:
#|        sql += " WHERE p.nick LIKE ? OR p.roblox_nick LIKE ? OR u.username LIKE ? OR CAST(p.user_id AS TEXT)=?"
#|        args = (f"%{q}%", f"%{q}%", f"%{q}%", q)
#|    rows = await db.fetchall(sql + " ORDER BY p.reg_at DESC LIMIT 300", args)
#|    for r in rows:
#|        r.pop("server_seed", None)
#|    total = (await db.fetchone("SELECT COUNT(*) c FROM profiles"))["c"]
#|    return j({"items": rows, "total": total})
#|
#|
#|async def adm_member_gems(request):
#|    b = await body(request)
#|    uid = to_int(b.get("id"))
#|    if not await get_profile(uid):
#|        return j({"ok": False}, 404)
#|    await credit(uid, fn(b.get("delta")), "admin")
#|    await db.log(request["user"]["id"], "gems", f"{uid} {b.get('delta')}")
#|    return j({"ok": True})
#|
#|
#|async def adm_member_block(request):
#|    b = await body(request)
#|    await db.execute("UPDATE profiles SET blocked=? WHERE user_id=?", (1 if b.get("blocked") else 0, to_int(b.get("id"))))
#|    return j({"ok": True})
#|
#|
#|async def adm_member_delete(request):
#|    uid = to_int((await body(request)).get("id"))
#|    await db.execute("DELETE FROM profiles WHERE user_id=?", (uid,))
#|    await db.execute("DELETE FROM up_inv WHERE user_id=?", (uid,))
#|    await db.log(request["user"]["id"], "unregister", str(uid))
#|    return j({"ok": True})
#|
#|
#|async def adm_inv(request):
#|    return j(await inv_rows(to_int(request.query.get("user_id"))))
#|
#|
#|async def adm_inv_add(request):
#|    b = await body(request)
#|    uid, pid = to_int(b.get("user_id")), to_int(b.get("pet_id"))
#|    if not await get_profile(uid) or not await db.fetchone("SELECT 1 FROM up_pets WHERE id=?", (pid,)):
#|        return j({"ok": False}, 400)
#|    await db.execute("INSERT INTO up_inv(user_id,pet_id,source,created) VALUES(?,?,'admin',?)", (uid, pid, db.now()))
#|    await db.log(request["user"]["id"], "inv_add", f"{uid} pet{pid}")
#|    return j({"ok": True})
#|
#|
#|async def adm_inv_remove(request):
#|    await db.execute("DELETE FROM up_inv WHERE id=?", (to_int((await body(request)).get("item_id")),))
#|    return j({"ok": True})
#|
#|
#|async def adm_requests(request):
#|    st = request.query.get("status") or ""
#|    sql = ("SELECT r.*, p.nick, p.roblox_nick, u.username, u.first_name, pt.name pet_name, pt.value pet_value, ip.name item_name "
#|           "FROM up_requests r LEFT JOIN profiles p ON p.user_id=r.user_id LEFT JOIN users u ON u.id=r.user_id "
#|           "LEFT JOIN up_pets pt ON pt.id=r.pet_id LEFT JOIN up_inv ii ON ii.id=r.item_id LEFT JOIN up_pets ip ON ip.id=ii.pet_id")
#|    args = ()
#|    if st:
#|        sql += " WHERE r.status=?"
#|        args = (st,)
#|    return j(await db.fetchall(sql + " ORDER BY r.id DESC LIMIT 150", args))
#|
#|
#|async def adm_req_resolve(request):
#|    b = await body(request)
#|    r = await db.fetchone("SELECT * FROM up_requests WHERE id=?", (to_int(b.get("id")),))
#|    if not r or r["status"] not in ("new", "checking"):
#|        return j({"ok": False, "error": "state"}, 400)
#|    uid, kind, note = r["user_id"], r["kind"], (b.get("note") or "")[:200]
#|    D = db._db
#|    if b.get("action") == "reject":
#|        if kind == "withdraw":
#|            await D.execute("UPDATE up_inv SET locked=0 WHERE id=?", (r["item_id"],))
#|        status = "rejected"
#|        await tell_user(uid, f"❌ Заявку #{r['id']} відхилено. {note}", f"❌ Заявка #{r['id']} отклонена. {note}")
#|    else:
#|        status = "done"
#|        if kind == "topup":
#|            await credit(uid, r["amount"], f"topup #{r['id']}", commit=False)
#|            await tell_user(uid, f"💎 Поповнення #{r['id']} зараховано: +{r['amount']:g} гемів", f"💎 Пополнение #{r['id']} зачислено: +{r['amount']:g} гемов")
#|        elif kind == "tradein":
#|            pid, extra = to_int(b.get("pet_id")), fn(b.get("gems"))
#|            pet = await db.fetchone("SELECT * FROM up_pets WHERE id=?", (pid,)) if pid else None
#|            if not pet and extra <= 0:
#|                return j({"ok": False, "error": "need_pet"}, 400)
#|            if pet:
#|                await D.execute("INSERT INTO up_inv(user_id,pet_id,source,created) VALUES(?,?,'tradein',?)", (uid, pet["id"], db.now()))
#|            if extra > 0:
#|                await credit(uid, extra, f"tradein #{r['id']}", commit=False)
#|            what = (pet["name"] if pet else "") + (f" +{extra:g} 💎" if extra > 0 else "")
#|            await tell_user(uid, f"✅ Trade-in #{r['id']} прийнято: {what} в твоєму інвентарі/балансі!", f"✅ Trade-in #{r['id']} принят: {what} в твоём инвентаре/балансе!")
#|        elif kind == "withdraw":
#|            await D.execute("DELETE FROM up_inv WHERE id=?", (r["item_id"],))
#|            await tell_user(uid, f"📦 Заявку на видачу #{r['id']} виконано. Дякуємо!", f"📦 Заявка на выдачу #{r['id']} выполнена. Спасибо!")
#|    await D.execute("UPDATE up_requests SET status=?, note=?, updated=? WHERE id=?", (status, note, db.now(), r["id"]))
#|    await D.commit()
#|    await db.log(request["user"]["id"], "req_" + status, f"#{r['id']} {kind}")
#|    return j({"ok": True})
#|
#|
#|async def adm_games(request):
#|    rows = await db.fetchall("SELECT g.*, p.nick FROM up_games g LEFT JOIN profiles p ON p.user_id=g.user_id ORDER BY g.id DESC LIMIT 100")
#|    tot = await db.fetchone("SELECT COUNT(*) n, COALESCE(SUM(stake_value),0) staked, "
#|                            "COALESCE(SUM(CASE WHEN win=1 THEN target_value ELSE 0 END),0) paid, COALESCE(SUM(win),0) wins FROM up_games")
#|    return j({"items": rows, "totals": tot})
#|
#|
#|# ───────────── middleware: вимкнені функції, обовʼязкова реєстрація, підключення скриптів ─────────────
#|GATES = [("/api/cart", "f_cart"), ("/api/order", "f_cart"), ("/api/payments", "f_cart"), ("/api/promo", "f_promo"),
#|         ("/api/fav", "f_favs"), ("/api/review", "f_reviews"), ("/api/product", "f_catalog")]
#|EXT_GATES = {"pets": "f_upgrade", "inventory": "f_upgrade", "spin": "f_upgrade", "history": "f_upgrade", "fair": "f_upgrade",
#|             "tradein": "f_tradein", "topup": "f_topup", "payments": "f_topup", "sell": "f_sell", "withdraw": "f_withdraw"}
#|PAGES = {"/": ("index.html", ["/ext.js"]), "/index.html": ("index.html", ["/ext.js"]),
#|         "/admin": ("admin.html", ["/ext_admin.js"]), "/admin.html": ("admin.html", ["/ext_admin.js"])}
#|
#|
#|def page(name, scripts):
#|    html = (config.WEBAPP_DIR / name).read_text(encoding="utf-8")
#|    tag = '<link rel="stylesheet" href="/ext.css">' + "".join(f'<script src="{s}"></script>' for s in scripts)
#|    return web.Response(text=html.replace("</body>", tag + "</body>", 1), content_type="text/html", headers={"Cache-Control": "no-cache"})
#|
#|
#|@web.middleware
#|async def ext_mw(request, handler):
#|    path = request.path
#|    if request.method == "GET" and path in PAGES:
#|        return page(*PAGES[path])
#|    if path.startswith("/api/") and "user" in request and not path.startswith("/api/admin/"):
#|        s, lang = await db.settings(), request["user"]["lang"]
#|        off = {"uk": "Цю функцію тимчасово вимкнено.", "ru": "Эта функция временно отключена."}[lang if lang in ("uk", "ru") else "uk"]
#|        seg = path.split("/")
#|        key = next((k for pre, k in GATES if path.startswith(pre)), None)
#|        if not key and len(seg) > 3 and seg[2] == "ext":
#|            key = EXT_GATES.get(seg[3])
#|        if key and s.get(key, "1") != "1":
#|            return j({"ok": False, "error": "feature_off", "message": off}, 403)
#|        if path == "/api/order" and request.method == "POST" and s.get("f_require_reg") == "1" and not request["is_admin"]:
#|            if not await get_profile(request["user"]["id"]):
#|                return j({"ok": False, "error": "not_registered", "message": "Спершу зареєструйся / Сначала зарегистрируйся"}, 403)
#|    return await handler(request)
#|
#|
#|def register_routes(r):
#|    g, p, e, a = r.add_get, r.add_post, "/api/ext/", "/api/admin/x/"
#|    g(e + "state", api_state); p(e + "register", api_register); g(e + "pets", api_pets); g(e + "inventory", api_inventory)
#|    p(e + "spin", api_spin); p(e + "sell", api_sell); p(e + "withdraw", api_withdraw); p(e + "tradein", api_tradein)
#|    g(e + "payments", api_payments); p(e + "topup", api_topup); p(e + "request/paid", api_req_paid); g(e + "requests", api_requests)
#|    g(e + "history", api_history); g(e + "fair", api_fair); p(e + "fair/seed", api_fair_seed); p(e + "fair/rotate", api_fair_rotate)
#|    g(a + "meta", adm_meta); g(a + "pets", adm_pets); p(a + "pet", adm_pet_save); p(a + "pet/delete", adm_pet_delete)
#|    g(a + "members", adm_members); p(a + "member/gems", adm_member_gems); p(a + "member/block", adm_member_block)
#|    p(a + "member/delete", adm_member_delete); g(a + "inv", adm_inv); p(a + "inv/add", adm_inv_add); p(a + "inv/remove", adm_inv_remove)
#|    g(a + "requests", adm_requests); p(a + "request/resolve", adm_req_resolve); g(a + "games", adm_games)
#|
#|
#|def install():
#|    """Викликається один раз перед запуском бота: додає налаштування, таблиці та маршрути."""
#|    seed.DEFAULT_SETTINGS.update({k: v for k, v in DEFAULTS.items() if k not in seed.DEFAULT_SETTINGS})
#|    db.SCHEMA += SCHEMA
#|    orig = server.make_app
#|
#|    def make_app(bot):
#|        global BOT
#|        BOT = bot
#|        orig_static = web.UrlDispatcher.add_static
#|        done = {"v": False}
#|
#|        def patched(self, prefix, path, **kw):
#|            if not done["v"]:          # маршрути треба додати до статичної папки "/"
#|                done["v"] = True
#|                register_routes(self)
#|            return orig_static(self, prefix, path, **kw)
#|
#|        web.UrlDispatcher.add_static = patched
#|        try:
#|            app = orig(bot)
#|        finally:
#|            web.UrlDispatcher.add_static = orig_static
#|        app.middlewares.append(ext_mw)
#|        return app
#|
#|    server.make_app = make_app
#|@@END
#|@@FILE shopbot/webapp/ext.js
#|/* Upgrade-гра, інвентар, trade-in, реєстрація та вимикачі функцій для міні-апки */
#|(() => {
#|  'use strict';
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  const $ = (s, e = document) => e.querySelector(s);
#|  const $$ = (s, e = document) => [...e.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const fmt = n => (Math.round(Number(n || 0) * 100) / 100).toLocaleString('uk-UA');
#|  const pct = c => `${+(c * 100).toFixed(c < 0.1 ? 2 : 1)}%`;
#|  const LANG = () => (document.documentElement.lang === 'ru' ? 'ru' : 'uk');
#|
#|  const I = {
#|    uk: {
#|      tab: 'Upgrade', t_up: 'Апгрейд', t_inv: 'Інвентар', t_trade: 'Здати пета', t_req: 'Заявки', t_fair: 'Чесна гра',
#|      your_items: 'Ваші предмети', target_h: 'Предмет для апгрейду', tap_items: 'Обери предмети', tap_target: 'Обери пета',
#|      chance: 'Шанс', mult: 'Множник', streak: 'Бонус за серію невдач', stake: 'Ставка', go: 'UPGRADE',
#|      need_pick: 'Обери ставку (предмети/геми) і пета для апгрейду', win: 'Перемога!', lose: 'Не пощастило',
#|      won_item: 'Пета додано в інвентар', lost_item: 'Ставку втрачено', roll: 'Випало', zone: 'Зона перемоги', again: 'Ще раз',
#|      add_gems: 'Додати геми до ставки', inv_empty: 'Інвентар порожній. Здай пета (Trade-in) або поповни геми.', ok: 'OK',
#|      sell: 'Продати', withdraw: 'Вивести в Roblox', locked: 'Очікує видачі', use: 'У ставку', fast: 'Швидко',
#|      fair_line: 'Чесна гра: шанс рахується автоматично з цін', max_info: 'Макс. шанс {m}', topup: 'Поповнити геми',
#|      topup_amount: 'Скільки гемів', topup_price: 'До сплати', create: 'Створити заявку', paid: 'Я оплатив(ла)',
#|      pay_hint: 'Оплати за реквізитами та надішли чек у підтримку', copy: 'Скопійовано',
#|      trade_h: 'Здати пета (Trade-in)', trade_desc: 'Обери пета, якого віддаси, або опиши. Ми отримаємо його в Roblox і додамо в твій інвентар або на баланс.',
#|      other: 'Інший (опишу нижче)', trade_text: 'Деталі: який пет, Neon/Mega, Fly/Ride, твій нік для трейду…', send: 'Надіслати заявку', sent: 'Заявку надіслано',
#|      reqs_empty: 'Заявок ще немає', st_new: 'Нова', st_checking: 'Перевіряємо', st_done: 'Виконано', st_rejected: 'Відхилено',
#|      k_topup: 'Поповнення', k_tradein: 'Trade-in', k_withdraw: 'Видача', details: 'Реквізити',
#|      seed_hash: 'Хеш серверного сіду (до гри)', client_seed: 'Твій client seed', nonce: 'Номер спроби (nonce)', save: 'Зберегти',
#|      rotate: 'Розкрити та змінити server seed', revealed: 'Розкритий старий seed', verify: 'Перевірка', calc: 'Порахувати',
#|      rules: 'Шанс = ціна ставки ÷ ціна пета × (1 − маржа {e}%). За кожен програш поспіль повертається {s}% маржі (максимум до чесного шансу). Результат = HMAC-SHA256(server seed, client seed:nonce) — сервер заздалегідь фіксує хеш, тож підмінити не може.',
#|      hist: 'Останні ігри', balance: 'Баланс', sold: 'Продано за', reg_title: 'Реєстрація', reg_nick: 'Імʼя в магазині (3–24 символи)',
#|      reg_rb: 'Нік у Roblox', reg_age: 'Мені виповнилось 18 років', reg_terms: 'Я розумію: Upgrade — гра на ризик, програш ставки безповоротний, шанс показується до кожної гри',
#|      reg_go: 'Зареєструватись', reg_closed: 'Реєстрація тимчасово закрита.', welcome_bonus: '', close: 'Закрити',
#|      err_not_registered: 'Спершу зареєструйся', err_blocked: 'Акаунт заблоковано', err_bad_items: 'Цих предметів вже немає або їх не можна використати',
#|      err_no_gems: 'Недостатньо гемів', err_too_many: 'Забагато предметів у ставці', err_empty: 'Заповни поле', err_bad_target: 'Цього пета не можна виграти',
#|      err_target_low: 'Пет має бути дорожчим за ставку', err_too_small: 'Шанс занадто малий — збільш ставку', err_day_limit: 'Досягнуто ліміт спроб на добу',
#|      err_feature_off: 'Функцію тимчасово вимкнено', err_bad_nick: 'Некоректний нік', err_nick_taken: 'Цей нік зайнято', err_need_age: 'Підтверди обидва пункти',
#|      err_closed: 'Реєстрація закрита', err_min_topup: 'Менше мінімального поповнення', err_limit_req: 'Забагато відкритих заявок', err_net: 'Помилка мережі',
#|    },
#|    ru: {
#|      tab: 'Upgrade', t_up: 'Апгрейд', t_inv: 'Инвентарь', t_trade: 'Сдать пета', t_req: 'Заявки', t_fair: 'Честная игра',
#|      your_items: 'Ваши предметы', target_h: 'Предмет для апгрейда', tap_items: 'Выбери предметы', tap_target: 'Выбери пета',
#|      chance: 'Шанс', mult: 'Множитель', streak: 'Бонус за серию неудач', stake: 'Ставка', go: 'UPGRADE',
#|      need_pick: 'Выбери ставку (предметы/гемы) и пета для апгрейда', win: 'Победа!', lose: 'Не повезло', won_item: 'Пет добавлен в инвентарь', lost_item: 'Ставка потеряна',
#|      roll: 'Выпало', zone: 'Зона победы', again: 'Ещё раз', add_gems: 'Добавить гемы к ставке', inv_empty: 'Инвентарь пуст. Сдай пета (Trade-in) или пополни гемы.', ok: 'OK',
#|      sell: 'Продать', withdraw: 'Вывести в Roblox', locked: 'Ожидает выдачи', use: 'В ставку', fast: 'Быстро',
#|      fair_line: 'Честная игра: шанс считается автоматически по ценам', max_info: 'Макс. шанс {m}', topup: 'Пополнить гемы',
#|      topup_amount: 'Сколько гемов', topup_price: 'К оплате', create: 'Создать заявку', paid: 'Я оплатил(а)',
#|      pay_hint: 'Оплати по реквизитам и отправь чек в поддержку', copy: 'Скопировано',
#|      trade_h: 'Сдать пета (Trade-in)', trade_desc: 'Выбери пета, которого отдашь, или опиши. Мы получим его в Roblox и добавим в твой инвентарь или на баланс.',
#|      other: 'Другой (опишу ниже)', trade_text: 'Детали: какой пет, Neon/Mega, Fly/Ride, твой ник для трейда…', send: 'Отправить заявку', sent: 'Заявка отправлена',
#|      reqs_empty: 'Заявок пока нет', st_new: 'Новая', st_checking: 'Проверяем', st_done: 'Выполнено', st_rejected: 'Отклонено',
#|      k_topup: 'Пополнение', k_tradein: 'Trade-in', k_withdraw: 'Выдача', details: 'Реквизиты',
#|      seed_hash: 'Хеш серверного сида (до игры)', client_seed: 'Твой client seed', nonce: 'Номер попытки (nonce)', save: 'Сохранить',
#|      rotate: 'Раскрыть и сменить server seed', revealed: 'Раскрытый старый seed', verify: 'Проверка', calc: 'Посчитать',
#|      rules: 'Шанс = цена ставки ÷ цена пета × (1 − маржа {e}%). За каждый проигрыш подряд возвращается {s}% маржи (максимум до честного шанса). Результат = HMAC-SHA256(server seed, client seed:nonce) — сервер заранее фиксирует хеш, подменить результат нельзя.',
#|      hist: 'Последние игры', balance: 'Баланс', sold: 'Продано за', reg_title: 'Регистрация', reg_nick: 'Имя в магазине (3–24 символа)',
#|      reg_rb: 'Ник в Roblox', reg_age: 'Мне исполнилось 18 лет', reg_terms: 'Я понимаю: Upgrade — игра на риск, проигрыш ставки безвозвратен, шанс показывается перед каждой игрой',
#|      reg_go: 'Зарегистрироваться', reg_closed: 'Регистрация временно закрыта.', close: 'Закрыть',
#|      err_not_registered: 'Сначала зарегистрируйся', err_blocked: 'Аккаунт заблокирован', err_bad_items: 'Этих предметов уже нет или их нельзя использовать',
#|      err_no_gems: 'Недостаточно гемов', err_too_many: 'Слишком много предметов в ставке', err_empty: 'Заполни поле', err_bad_target: 'Этого пета нельзя выиграть',
#|      err_target_low: 'Пет должен быть дороже ставки', err_too_small: 'Шанс слишком мал — увеличь ставку', err_day_limit: 'Достигнут лимит попыток в сутки',
#|      err_feature_off: 'Функция временно отключена', err_bad_nick: 'Некорректный ник', err_nick_taken: 'Этот ник занят', err_need_age: 'Подтверди оба пункта',
#|      err_closed: 'Регистрация закрыта', err_min_topup: 'Меньше минимального пополнения', err_limit_req: 'Слишком много открытых заявок', err_net: 'Ошибка сети',
#|    },
#|  };
#|  const tr = (k, v) => {
#|    let s = (I[LANG()][k] ?? I.uk[k] ?? k);
#|    if (v) for (const [a, b] of Object.entries(v)) s = s.replaceAll('{' + a + '}', b);
#|    return s;
#|  };
#|  const errText = e => tr('err_' + e) !== 'err_' + e ? tr('err_' + e) : (e || 'Error');
#|
#|  let ST = null;
#|  const U = { inv: [], pets: [], sel: new Set(), gems: 0, target: null, tab: 'up', rot: 0, busy: false, fast: false };
#|
#|  async function api(p, body) {
#|    const o = { headers: { 'X-Init-Data': tg ? tg.initData : '' } };
#|    if (body !== undefined) { o.method = 'POST'; o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
#|    try { const r = await fetch('/api/ext/' + p, o); const d = await r.json().catch(() => ({})); d._s = r.status; return d; } catch (e) { return { ok: false, error: 'net' }; }
#|  }
#|  const hap = k => { try { tg && tg.HapticFeedback.notificationOccurred(k); } catch (e) {} };
#|
#|  const root = document.createElement('div');
#|  root.id = 'xo'; root.className = 'hidden';
#|  document.body.appendChild(root);
#|
#|  function toast(m) {
#|    let el = $('#xtoast'); if (!el) { el = document.createElement('div'); el.id = 'xtoast'; root.appendChild(el); }
#|    el.textContent = m; el.classList.add('show'); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.remove('show'), 2400);
#|  }
#|
#|  // ───────────── вимикачі функцій + вкладка ─────────────
#|  function removeWithTitle(sel) {
#|    $$(sel).forEach(el => { const p = el.previousElementSibling; if (p && p.classList.contains('section-title')) p.remove(); el.remove(); });
#|  }
#|  function enforce() {
#|    if (!ST) return;
#|    const f = ST.flags;
#|    Object.keys(f).forEach(k => document.body.classList.toggle('off-' + k.slice(2), !f[k]));
#|    if (!f.f_hot) removeWithTitle('#hotBox');
#|    if (!f.f_reviews) { removeWithTitle('#revBox'); $$('[data-act=reviewform]').forEach(e => e.remove()); $$('#sheetBody .review, #sheetBody .section-title').forEach(e => e.remove()); }
#|    if (!f.f_faq) removeWithTitle('.faq');
#|    if (!f.f_banners) removeWithTitle('.banners');
#|    if (!f.f_stats) $$('.stats').forEach(e => e.remove());
#|    if (!f.f_support) $$('[data-act=support]').forEach(b => { const p = b.closest('.panel'); p && p.remove(); });
#|    if (!f.f_lang) $$('[data-act=lang]').forEach(b => { const p = b.closest('.panel'); p && p.remove(); });
#|    if (!f.f_promo) $$('#promo').forEach(b => { const p = b.closest('.promo-row'); p && p.remove(); });
#|    const tab = $('#tabbar [data-ext=up]');
#|    if (tab) { tab.classList.toggle('hidden', !f.f_upgrade); $('em', tab).textContent = tr('tab'); }
#|  }
#|  let raf = 0;
#|  const schedule = () => { if (raf) return; raf = requestAnimationFrame(() => { raf = 0; enforce(); }); };
#|
#|  function injectTab() {
#|    const bar = $('#tabbar'); if (!bar || $('[data-ext=up]', bar)) return;
#|    const b = document.createElement('button');
#|    b.dataset.ext = 'up'; b.innerHTML = '<span>🎰</span><em>Upgrade</em>';
#|    bar.insertBefore(b, $('[data-tab=cart]', bar) || null);
#|  }
#|
#|  // ───────────── реєстрація ─────────────
#|  function showReg(blocking) {
#|    root.classList.remove('hidden'); document.body.style.overflow = 'hidden';
#|    const closed = !ST.flags.f_register;
#|    root.innerHTML = `<div class="xreg">${blocking ? '' : '<button class="xback" data-x="close">‹</button>'}
#|      <div class="xlogo">🎰</div><h2>${tr('reg_title')}</h2>
#|      ${closed ? `<p class="xmuted">${tr('reg_closed')}</p>` : `
#|      <div class="xfield"><label>${tr('reg_nick')}</label><input class="xin" id="rnick" maxlength="24" autocomplete="off"></div>
#|      <div class="xfield"><label>${tr('reg_rb')}</label><input class="xin" id="rrb" maxlength="40" value="${esc(ST.roblox_nick)}" autocomplete="off"></div>
#|      <label class="xchk"><input type="checkbox" id="rage"><span>${tr('reg_age')}</span></label>
#|      <label class="xchk"><input type="checkbox" id="rterms"><span>${tr('reg_terms')}</span></label>
#|      <button class="xbtn" data-x="register">${tr('reg_go')}</button>`}
#|      <div id="xtoast"></div></div>`;
#|  }
#|  async function doRegister() {
#|    const r = await api('register', { nick: $('#rnick').value, roblox_nick: $('#rrb').value, age_ok: $('#rage').checked, terms_ok: $('#rterms').checked });
#|    if (!r.ok) return toast(errText(r.error));
#|    await loadState(); hap('success');
#|    if (ST.flags.f_upgrade && U.openAfterReg) openUp(); else close();
#|  }
#|
#|  // ───────────── основний екран ─────────────
#|  async function loadState() { const s = await api('state'); if (s.flags) { ST = s; enforce(); } return s; }
#|  async function refresh() {
#|    const [inv, pets, st] = await Promise.all([api('inventory'), api('pets'), api('state')]);
#|    if (st.flags) { ST = st; enforce(); }
#|    U.inv = Array.isArray(inv) ? inv : []; U.pets = Array.isArray(pets) ? pets : [];
#|    U.sel = new Set([...U.sel].filter(id => U.inv.some(i => i.item_id === id && !i.locked)));
#|    if (U.target && !U.pets.some(p => p.id === U.target.id)) U.target = null;
#|    U.gems = Math.min(U.gems, ST.profile ? ST.profile.gems : 0);
#|  }
#|  function close() { root.classList.add('hidden'); root.innerHTML = ''; document.body.style.overflow = ''; }
#|  async function openUp() {
#|    if (!ST) await loadState(); if (!ST) return;
#|    if (!ST.registered) { U.openAfterReg = true; return showReg(false); }
#|    if (ST.profile.blocked) return;
#|    root.classList.remove('hidden'); document.body.style.overflow = 'hidden';
#|    await refresh(); shell(); await draw();
#|  }
#|  function shell() {
#|    root.innerHTML = `<div class="xtop"><button class="xback" data-x="close">‹</button><b>🎰 Upgrade</b>
#|      <div class="xbal">💎 <span id="xgems"></span>${ST.flags.f_topup ? '<button class="xplus" data-x="topup">+</button>' : ''}</div></div>
#|      <div class="xtabs" id="xtabs"></div><div id="xbody"></div><div id="xtoast"></div>`;
#|  }
#|  function tabs() {
#|    const f = ST.flags;
#|    const list = [['up', f.f_upgrade], ['inv', f.f_upgrade], ['trade', f.f_tradein], ['req', true], ['fair', f.f_upgrade]].filter(t => t[1]);
#|    if (!list.some(t => t[0] === U.tab)) U.tab = list[0][0];
#|    $('#xtabs').innerHTML = list.map(([k]) => `<button class="${U.tab === k ? 'on' : ''}" data-x="tab" data-t="${k}">${tr('t_' + k)}</button>`).join('');
#|    $('#xgems').textContent = fmt(ST.profile.gems);
#|  }
#|  async function draw() {
#|    tabs();
#|    const b = $('#xbody'); if (!b) return;
#|    ({ up: drawUp, inv: drawInv, trade: drawTrade, req: drawReq, fair: drawFair }[U.tab])(b);
#|  }
#|
#|  const img = p => p && p.photo ? `<img src="${esc(p.photo)}" alt="">` : '<i>🐾</i>';
#|  const stakeVal = () => U.inv.filter(i => U.sel.has(i.item_id)).reduce((a, i) => a + i.value, 0) + U.gems;
#|  function calc(S, T) {
#|    const c = ST.cfg, streak = ST.profile.loss_streak;
#|    const fair = S / T, rebate = Math.min(c.pity_cap, streak * c.pity_step, 1);
#|    const base = fair * (1 - c.edge), ch = Math.min(fair * (1 - c.edge * (1 - rebate)), c.max);
#|    return { fair, base, ch, bonus: Math.max(0, ch - base) };
#|  }
#|
#|  // ───────────── Upgrade ─────────────
#|  function ringSet(ch) {
#|    const r = $('#xring'); if (!r) return;
#|    r.style.setProperty('--c', (ch * 360) + 'deg');
#|    $('#xpct').textContent = ch > 0 ? pct(ch) : '—';
#|  }
#|  function drawUp(b) {
#|    const S = stakeVal(), T = U.target ? U.target.value : 0;
#|    const ok = S > 0 && T > S;
#|    const c = ok ? calc(S, T) : null;
#|    const itemsTxt = U.sel.size || U.gems
#|      ? `<div class="xmini">${U.inv.filter(i => U.sel.has(i.item_id)).slice(0, 3).map(img).join('')}</div><b>💎 ${fmt(S)}</b><span>${U.sel.size ? U.sel.size + ' 🐾' : ''}${U.gems ? ' + ' + fmt(U.gems) + ' 💎' : ''}</span>`
#|      : `<div class="xph">📦</div><span>${tr('tap_items')}</span>`;
#|    const tgtTxt = U.target
#|      ? `<div class="xmini">${img(U.target)}</div><b>${esc(U.target.name)}</b><span>💎 ${fmt(U.target.value)}</span>`
#|      : `<div class="xph">⭐</div><span>${tr('tap_target')}</span>`;
#|    b.innerHTML = `<div class="xwheel"><div class="xptr"></div>
#|      <div class="xring" id="xring" style="--c:${c ? c.ch * 360 : 0}deg;transform:rotate(${U.rot}deg)"></div>
#|      <button class="xcenter" id="xgo" data-x="go"><b id="xpct">${c ? pct(c.ch) : '—'}</b><span>${tr('go')}</span></button></div>
#|      <div class="xinfo"><div><span>${tr('mult')}</span><b>${ok ? '×' + (T / S).toFixed(2) : '—'}</b></div>
#|      <div><span>${tr('chance')}</span><b>${c ? pct(c.ch) : '—'}</b></div>
#|      <div><span>${tr('streak')}</span><b>${c && c.bonus > 0 ? '+' + pct(c.bonus) : '0%'}</b></div></div>
#|      <div class="xcards"><button class="xcard" data-x="pickstake"><h4>${tr('your_items')}</h4>${itemsTxt}</button>
#|      <button class="xcard" data-x="picktarget"><h4>${tr('target_h')}</h4>${tgtTxt}</button></div>
#|      <div class="xrow"><label class="xchk sm"><input type="checkbox" id="xfast" ${U.fast ? 'checked' : ''}><span>⚡ ${tr('fast')}</span></label>
#|      <button class="xlink" data-x="tab" data-t="fair">🛡 ${tr('fair_line')}</button></div>`;
#|  }
#|  function sheet(html) {
#|    closeSheet(); const s = document.createElement('div'); s.className = 'xsheet';
#|    s.innerHTML = `<div class="xsheet-bg" data-x="sheetclose"></div><div class="xsheet-body">${html}</div>`; root.appendChild(s);
#|  }
#|  const closeSheet = () => { const s = $('.xsheet', root); s && s.remove(); };
#|
#|  function pickStake() {
#|    const items = U.inv.filter(i => !i.locked && i.as_stake);
#|    sheet(`<h3>${tr('your_items')}</h3><div class="xgrid">${items.map(i => `<button class="xitem ${U.sel.has(i.item_id) ? 'on' : ''}" data-x="tog" data-id="${i.item_id}">${img(i)}<b>${esc(i.name)}</b><span>💎 ${fmt(i.value)}</span></button>`).join('') || `<div class="xempty">${tr('inv_empty')}</div>`}</div>
#|      <div class="xfield"><label>${tr('add_gems')} (max ${fmt(ST.profile.gems)})</label><input class="xin" id="xg" type="number" min="0" step="1" max="${ST.profile.gems}" value="${U.gems || ''}"></div>
#|      <button class="xbtn" data-x="stakeok">${tr('ok')}</button>`);
#|  }
#|  function pickTarget() {
#|    const S = stakeVal();
#|    const list = U.pets.filter(p => p.as_target).sort((a, b) => a.value - b.value);
#|    sheet(`<h3>${tr('target_h')}</h3><div class="xgrid">${list.map(p => {
#|      const okT = S > 0 && p.value > S; const ch = okT ? calc(S, p.value).ch : 0; const small = okT && ch < ST.cfg.min;
#|      return `<button class="xitem ${U.target && U.target.id === p.id ? 'on' : ''} ${S > 0 && (!okT || small) ? 'dis' : ''}" data-x="tgt" data-id="${p.id}">${img(p)}<b>${esc(p.name)}</b><span>💎 ${fmt(p.value)}</span>${okT ? `<em>${pct(ch)}</em>` : ''}</button>`;
#|    }).join('')}</div>`);
#|  }
#|
#|  async function doSpin() {
#|    if (U.busy) return;
#|    const S = stakeVal();
#|    if (!U.target || S <= 0) return toast(tr('need_pick'));
#|    U.busy = true; $('#xgo').classList.add('busy');
#|    const r = await api('spin', { item_ids: [...U.sel], gems: U.gems, target_id: U.target.id });
#|    if (!r.ok) { U.busy = false; const g = $('#xgo'); g && g.classList.remove('busy'); return toast(errText(r.error)); }
#|    ringSet(r.chance);
#|    const ring = $('#xring'), dur = U.fast ? 1.4 : 5.2;
#|    const need = (((-r.angle - U.rot) % 360) + 360) % 360;
#|    U.rot = U.rot + 360 * (U.fast ? 2 : 6) + need;
#|    ring.style.transition = `transform ${dur}s cubic-bezier(.08,.75,.12,1)`;
#|    requestAnimationFrame(() => { ring.style.transform = `rotate(${U.rot}deg)`; });
#|    setTimeout(() => result(r), dur * 1000 + 150);
#|  }
#|  async function result(r) {
#|    hap(r.win ? 'success' : 'error');
#|    ST.profile = r.profile; U.sel.clear(); U.gems = 0; U.busy = false;
#|    const m = document.createElement('div'); m.className = 'xmodal ' + (r.win ? 'win' : 'lose');
#|    m.innerHTML = `<div class="xmodal-box"><div class="xbig">${r.win ? '🏆' : '💨'}</div><h2>${r.win ? tr('win') : tr('lose')}</h2>
#|      <div class="xmini big">${img(r.target)}</div><b>${esc(r.target.name)}</b>
#|      <p>${r.win ? tr('won_item') : tr('lost_item')}</p>
#|      <p class="xmuted">${tr('chance')} ${pct(r.chance)} · ${tr('roll')} ${(r.roll * 100).toFixed(3)}% · ${tr('zone')} 0–${(r.chance * 100).toFixed(2)}%</p>
#|      <button class="xbtn" data-x="modalok">${tr('again')}</button></div>`;
#|    root.appendChild(m);
#|    await refresh(); tabs();
#|  }
#|
#|  // ───────────── інвентар ─────────────
#|  function drawInv(b) {
#|    const sellOn = ST.flags.f_sell, wdOn = ST.flags.f_withdraw;
#|    b.innerHTML = `<div class="xgrid inv">${U.inv.map(i => `<div class="xitem static">${img(i)}<b>${esc(i.name)}</b><span>💎 ${fmt(i.value)}</span>
#|      ${i.locked ? `<em class="lk">🔒 ${tr('locked')}</em>` : `<div class="xacts">${i.as_stake ? `<button data-x="use" data-id="${i.item_id}">⚡ ${tr('use')}</button>` : ''}
#|      ${sellOn ? `<button data-x="sell" data-id="${i.item_id}">💱 ${fmt(i.value * ST.cfg.sell)}</button>` : ''}
#|      ${wdOn ? `<button data-x="wd" data-id="${i.item_id}">📤</button>` : ''}</div>`}</div>`).join('') || `<div class="xempty">${tr('inv_empty')}</div>`}</div>`;
#|  }
#|
#|  // ───────────── trade-in ─────────────
#|  function drawTrade(b) {
#|    b.innerHTML = `<div class="xpanel"><h3>${tr('trade_h')}</h3><p class="xmuted">${tr('trade_desc')}</p>
#|      <div class="xfield"><select class="xin" id="tpet"><option value="0">${tr('other')}</option>${U.pets.map(p => `<option value="${p.id}">${esc(p.name)} · 💎 ${fmt(p.value)}</option>`).join('')}</select></div>
#|      <div class="xfield"><textarea class="xin" id="ttext" rows="3" maxlength="300" placeholder="${esc(tr('trade_text'))}"></textarea></div>
#|      <button class="xbtn" data-x="tradein">${tr('send')}</button></div>`;
#|  }
#|
#|  // ───────────── заявки ─────────────
#|  async function drawReq(b) {
#|    b.innerHTML = '<div class="xempty">…</div>';
#|    const r = await api('requests'); if (U.tab !== 'req') return;
#|    const st = { new: tr('st_new'), checking: tr('st_checking'), done: tr('st_done'), rejected: tr('st_rejected') };
#|    b.innerHTML = (Array.isArray(r) && r.length ? r.map(q => `<div class="xpanel"><div class="xline"><b>#${q.id} · ${tr('k_' + q.kind)}</b><span class="xst ${q.status}">${st[q.status] || q.status}</span></div>
#|      <div class="xmuted">${q.kind === 'topup' ? `${fmt(q.amount)} 💎 · ${fmt(q.price)} ${esc(ST.cfg.currency)}` : esc(q.pet_name || q.item_name || q.text || '')}</div>${q.note ? `<div class="xmuted">${esc(q.note)}</div>` : ''}
#|      ${q.kind === 'topup' && ['new', 'checking'].includes(q.status) ? `<button class="xbtn sm" data-x="pay" data-id="${q.id}" data-price="${q.price}">💳 ${tr('details')}</button>` : ''}</div>`).join('') : `<div class="xempty">${tr('reqs_empty')}</div>`);
#|  }
#|  async function showPay(id, price) {
#|    const pays = await api('payments');
#|    sheet(`<h3>#${id} · ${fmt(price)} ${esc(ST.cfg.currency)}</h3><p class="xmuted">${tr('pay_hint')}</p>
#|      ${(Array.isArray(pays) ? pays : []).map(p => `<div class="xpanel"><b>${esc(p.title)}</b><code data-x="copy">${esc(p.details)}</code><div class="xmuted">${esc(p.note)}</div></div>`).join('')}
#|      <button class="xbtn" data-x="paid" data-id="${id}">${tr('paid')}</button>`);
#|  }
#|  function topupSheet() {
#|    sheet(`<h3>💎 ${tr('topup')}</h3><div class="xfield"><label>${tr('topup_amount')} (min ${fmt(ST.cfg.topup_min)})</label>
#|      <input class="xin" id="tamt" type="number" min="1" value="${ST.cfg.topup_min}"></div><p class="xmuted">${tr('topup_price')}: <b id="tprice"></b></p>
#|      <button class="xbtn" data-x="topupgo">${tr('create')}</button>`);
#|    const upd = () => { $('#tprice').textContent = fmt((+$('#tamt').value || 0) * ST.cfg.gem_rate) + ' ' + ST.cfg.currency; };
#|    $('#tamt').addEventListener('input', upd); upd();
#|  }
#|
#|  // ───────────── чесна гра ─────────────
#|  async function drawFair(b) {
#|    b.innerHTML = '<div class="xempty">…</div>';
#|    const [f, h] = await Promise.all([api('fair'), api('history')]); if (U.tab !== 'fair') return;
#|    b.innerHTML = `<div class="xpanel"><h3>🛡 ${tr('t_fair')}</h3><p class="xmuted">${tr('rules', { e: +(ST.cfg.edge * 100).toFixed(2), s: +(ST.cfg.pity_step * 100).toFixed(2) })}</p>
#|      <div class="xkv"><span>${tr('seed_hash')}</span><code>${esc(f.seed_hash)}</code></div>
#|      <div class="xfield"><label>${tr('client_seed')}</label><div class="xrow"><input class="xin" id="fcs" value="${esc(f.client_seed)}" maxlength="32"><button class="xbtn sm" data-x="fseed">${tr('save')}</button></div></div>
#|      <div class="xkv"><span>${tr('nonce')}</span><b>${f.nonce}</b></div>
#|      <button class="xbtn ghost" data-x="frot">${tr('rotate')}</button><div id="frev"></div></div>
#|      <div class="xpanel"><h3>${tr('verify')}</h3><div class="xfield"><input class="xin" id="vs" placeholder="server seed"></div><div class="xfield"><input class="xin" id="vc" placeholder="client seed"></div>
#|      <div class="xfield"><input class="xin" id="vn" type="number" placeholder="nonce"></div><button class="xbtn sm" data-x="verify">${tr('calc')}</button><div id="vout" class="xmuted"></div></div>
#|      <div class="xpanel"><h3>${tr('hist')}</h3>${(Array.isArray(h) ? h : []).map(g => `<div class="xhist ${g.win ? 'w' : 'l'}"><b>${g.win ? '✅' : '❌'} ${esc(g.target_name)}</b><span>${pct(g.chance)} · ${(g.roll * 100).toFixed(3)}% · #${g.nonce}</span></div>`).join('')}</div>`;
#|  }
#|  async function hmacRoll(ss, cs, n) {
#|    const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(ss), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
#|    const s = await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(`${cs}:${n}`));
#|    const hex = [...new Uint8Array(s)].map(x => x.toString(16).padStart(2, '0')).join('');
#|    return parseInt(hex.slice(0, 13), 16) / 2 ** 52;
#|  }
#|  async function sha256(t) { const s = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)); return [...new Uint8Array(s)].map(x => x.toString(16).padStart(2, '0')).join(''); }
#|
#|  // ───────────── події ─────────────
#|  root.addEventListener('change', e => { if (e.target.id === 'xfast') U.fast = e.target.checked; });
#|  root.addEventListener('click', async e => {
#|    const el = e.target.closest('[data-x]'); if (!el) return;
#|    const id = +el.dataset.id;
#|    switch (el.dataset.x) {
#|      case 'close': close(); break;
#|      case 'register': doRegister(); break;
#|      case 'tab': U.tab = el.dataset.t; draw(); break;
#|      case 'go': doSpin(); break;
#|      case 'pickstake': if (!U.busy) pickStake(); break;
#|      case 'picktarget': if (!U.busy) pickTarget(); break;
#|      case 'sheetclose': closeSheet(); break;
#|      case 'tog': U.sel.has(id) ? U.sel.delete(id) : U.sel.add(id); el.classList.toggle('on'); break;
#|      case 'stakeok': { const v = +($('#xg').value || 0); U.gems = Math.max(0, Math.min(ST.profile.gems, v)); closeSheet(); draw(); break; }
#|      case 'tgt': { if (el.classList.contains('dis')) return toast(tr('err_too_small')); U.target = U.pets.find(p => p.id === id); closeSheet(); draw(); break; }
#|      case 'modalok': { const m = $('.xmodal', root); m && m.remove(); draw(); break; }
#|      case 'use': U.sel.add(id); U.tab = 'up'; draw(); break;
#|      case 'sell': { const r = await api('sell', { item_id: id }); if (!r.ok) return toast(errText(r.error)); ST.profile = r.profile; toast(`+${fmt(r.amount)} 💎`); await refresh(); draw(); break; }
#|      case 'wd': { const r = await api('withdraw', { item_id: id }); if (!r.ok) return toast(errText(r.error)); toast(tr('sent')); await refresh(); draw(); break; }
#|      case 'tradein': { const r = await api('tradein', { pet_id: +$('#tpet').value, text: $('#ttext').value }); if (!r.ok) return toast(errText(r.error)); toast(tr('sent')); U.tab = 'req'; draw(); break; }
#|      case 'topup': topupSheet(); break;
#|      case 'topupgo': { const r = await api('topup', { gems: +$('#tamt').value }); if (!r.ok) return toast(errText(r.error)); closeSheet(); U.tab = 'req'; draw(); showPay(r.id, r.price); break; }
#|      case 'pay': showPay(id, el.dataset.price); break;
#|      case 'paid': { await api('request/paid', { id }); closeSheet(); toast(tr('sent')); draw(); break; }
#|      case 'copy': try { await navigator.clipboard.writeText(el.textContent); toast(tr('copy')); } catch (x) {} break;
#|      case 'fseed': { const r = await api('fair/seed', { client_seed: $('#fcs').value }); toast(r.ok ? '✓' : errText(r.error)); break; }
#|      case 'frot': { const r = await api('fair/rotate', {}); if (!r.ok) return toast(errText(r.error)); $('#frev').innerHTML = `<div class="xkv"><span>${tr('revealed')}</span><code>${esc(r.revealed)}</code></div>`; draw2fair(r); break; }
#|      case 'verify': { const r = await hmacRoll($('#vs').value, $('#vc').value, $('#vn').value); const h = await sha256($('#vs').value); $('#vout').innerHTML = `roll = <b>${(r * 100).toFixed(4)}%</b><br>sha256(server seed) = <code>${h}</code>`; break; }
#|    }
#|  });
#|  function draw2fair(r) { const hs = $('.xkv code'); if (hs) hs.textContent = r.seed_hash; }
#|
#|  document.addEventListener('click', e => {
#|    const t = e.target.closest('#tabbar [data-ext=up]'); if (!t) return;
#|    e.preventDefault(); e.stopPropagation(); openUp();
#|  }, true);
#|
#|  // ───────────── старт ─────────────
#|  async function boot() {
#|    injectTab();
#|    const s = await loadState(); if (!s.flags) return;
#|    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
#|    new MutationObserver(() => enforce()).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
#|    if (ST.flags.f_require_reg && !ST.registered && !ST.is_admin) { U.openAfterReg = false; showReg(true); }
#|  }
#|  boot();
#|})();
#|@@END
#|@@FILE shopbot/webapp/ext.css
#|/* Стилі розширення: вкладка Upgrade, вимикачі функцій */
#|#tabbar { grid-auto-flow: column; grid-auto-columns: 1fr; grid-template-columns: none !important; }
#|body.off-cart #tabbar [data-tab=cart], body.off-cart [data-act=add], body.off-cart [data-act=buynow], body.off-cart [data-act=qty] { display: none !important; }
#|body.off-catalog #tabbar [data-tab=adopt], body.off-catalog #tabbar [data-tab=mm2], body.off-catalog .game, body.off-catalog .hero .btn { display: none !important; }
#|body.off-favs .fav, body.off-favs [data-act=favs] { display: none !important; }
#|body.off-profile #tabbar [data-tab=profile] { display: none !important; }
#|body.off-lang #langBtn { display: none !important; }
#|
#|/* ───── оверлей Upgrade (темна тема як у GiftUpgrader) ───── */
#|#xo { --o1: #F5B83D; --o2: #E04A1D; --bg: #110b06; --pn: #1f1710; --ln: #3a2a14; position: fixed; inset: 0; z-index: 150; overflow-y: auto; background: radial-gradient(120% 60% at 50% 0, #2a1a0a, var(--bg) 60%); color: #fff1d6; font-family: var(--body); padding-bottom: calc(40px + var(--safe-bottom)); }
#|#xo * { box-sizing: border-box; }
#|.xtop { position: sticky; top: 0; z-index: 5; display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: calc(10px + var(--safe-top)) 14px 10px; background: #110b06ee; backdrop-filter: blur(10px); }
#|.xtop b { font-family: var(--display); font-size: 16px; }
#|.xback { width: 38px; height: 38px; border-radius: 50%; background: #000; border: 1px solid var(--ln); color: #fff; font-size: 22px; }
#|.xbal { display: flex; align-items: center; gap: 6px; padding: 6px 6px 6px 14px; border-radius: 14px; border: 1px solid var(--ln); background: var(--pn); font-weight: 800; }
#|.xplus { width: 30px; height: 30px; border-radius: 10px; background: linear-gradient(135deg, var(--o1), var(--o2)); color: #1b0f00; font-size: 20px; font-weight: 800; }
#|.xtabs { display: flex; gap: 8px; overflow-x: auto; padding: 4px 14px 12px; scrollbar-width: none; }
#|.xtabs button { flex: none; padding: 8px 14px; border-radius: 999px; background: var(--pn); border: 1px solid var(--ln); color: #d9c39a; font-weight: 800; font-size: 13px; }
#|.xtabs button.on { background: linear-gradient(135deg, var(--o1), var(--o2)); color: #1b0f00; border-color: transparent; }
#|#xbody { padding: 0 14px; max-width: 560px; margin: 0 auto; }
#|
#|.xwheel { position: relative; width: min(78vw, 320px); aspect-ratio: 1; margin: 22px auto 14px; }
#|.xptr { position: absolute; left: 50%; top: -14px; z-index: 3; width: 0; height: 0; transform: translateX(-50%); border-left: 13px solid transparent; border-right: 13px solid transparent; border-top: 24px solid var(--o1); filter: drop-shadow(0 4px 8px #e04a1d99); }
#|.xring { position: absolute; inset: 0; border-radius: 50%; background: conic-gradient(#35d07f 0 var(--c), #3b2412 var(--c) 360deg); -webkit-mask: radial-gradient(circle, transparent 62%, #000 63%); mask: radial-gradient(circle, transparent 62%, #000 63%); box-shadow: 0 0 40px #e04a1d33; }
#|.xwheel::before { content: ''; position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle, #1b1109 60%, #0c0703 100%); box-shadow: inset 0 0 0 2px var(--ln); }
#|.xcenter { position: absolute; inset: 24%; z-index: 2; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; background: radial-gradient(circle at 50% 30%, #3a2410, #1a0f06); border: 2px solid #6b4a1a; color: #fff1d6; transition: transform .15s, box-shadow .3s; box-shadow: 0 0 24px #f5b83d33; animation: xpulse 2.4s ease-in-out infinite; }
#|.xcenter:active { transform: scale(.95); }
#|.xcenter.busy { animation: none; opacity: .7; pointer-events: none; }
#|.xcenter b { font-family: var(--display); font-size: clamp(20px, 7vw, 30px); color: var(--o1); }
#|.xcenter span { font-size: 11px; font-weight: 800; letter-spacing: .12em; color: #d9c39a; }
#|@keyframes xpulse { 50% { box-shadow: 0 0 36px #f5b83d77; } }
#|
#|.xinfo { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 6px 0 14px; }
#|.xinfo div { padding: 9px 6px; text-align: center; border-radius: 14px; background: var(--pn); border: 1px solid var(--ln); }
#|.xinfo span { display: block; font-size: 10.5px; color: #b79d70; }
#|.xinfo b { font-family: var(--display); font-size: 14px; }
#|.xcards { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
#|.xcard { min-height: 170px; padding: 12px; border-radius: 20px; background: var(--pn); border: 1px solid var(--ln); color: inherit; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 6px; }
#|.xcard h4 { margin: 0 0 4px; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: .02em; }
#|.xcard span { font-size: 12px; color: #b79d70; }
#|.xph { font-size: 44px; opacity: .45; margin-top: 14px; }
#|.xmini { display: flex; justify-content: center; gap: 4px; }
#|.xmini img, .xmini i { width: 62px; height: 62px; border-radius: 14px; object-fit: cover; background: #2a1c0e; display: grid; place-items: center; font-style: normal; font-size: 30px; }
#|.xmini.big img, .xmini.big i { width: 96px; height: 96px; }
#|.xrow { display: flex; gap: 8px; align-items: center; justify-content: space-between; margin-top: 12px; }
#|.xlink { color: #35d07f; font-weight: 800; font-size: 12px; text-align: right; }
#|
#|.xbtn { width: 100%; min-height: 46px; margin-top: 10px; border-radius: 16px; background: linear-gradient(135deg, var(--o1), var(--o2)); color: #1b0f00; font-weight: 800; font-size: 15px; }
#|.xbtn.sm { width: auto; min-height: 38px; padding: 0 14px; margin: 6px 0 0; font-size: 13px; }
#|.xbtn.ghost { background: var(--pn); color: #fff1d6; border: 1px solid var(--ln); }
#|.xin { width: 100%; min-height: 44px; padding: 8px 12px; border-radius: 14px; border: 1.5px solid var(--ln); background: #150e07; color: #fff1d6; outline: none; font-size: 15px; }
#|.xin:focus { border-color: var(--o1); }
#|.xfield { margin: 10px 0; } .xfield label { display: block; margin-bottom: 5px; font-weight: 800; font-size: 13px; }
#|.xchk { display: flex; align-items: flex-start; gap: 10px; margin: 10px 0; font-size: 13px; line-height: 1.35; }
#|.xchk input { width: 22px; height: 22px; flex: none; accent-color: var(--o1); }
#|.xchk.sm { margin: 0; align-items: center; }
#|.xmuted { color: #b79d70; font-size: 12.5px; line-height: 1.4; }
#|.xpanel { padding: 14px; margin-bottom: 12px; border-radius: 20px; background: var(--pn); border: 1px solid var(--ln); }
#|.xpanel h3 { margin: 0 0 8px; font-size: 14px; }
#|.xpanel code, .xkv code { display: block; margin: 6px 0; padding: 8px; border-radius: 10px; background: #150e07; font-size: 11px; word-break: break-all; color: #f5b83d; }
#|.xline { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
#|.xkv { margin: 8px 0; font-size: 12px; } .xkv span { color: #b79d70; display: block; }
#|.xst { padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 800; background: #3b2a12; }
#|.xst.done { background: #1e9e57; } .xst.rejected { background: #7a2318; }
#|.xhist { display: flex; justify-content: space-between; gap: 8px; padding: 6px 0; border-bottom: 1px solid var(--ln); font-size: 12px; }
#|.xhist.w b { color: #35d07f; } .xhist.l b { color: #ff8b73; }
#|.xempty { padding: 36px 10px; text-align: center; color: #b79d70; font-weight: 700; grid-column: 1 / -1; }
#|
#|.xgrid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 10px 0; }
#|.xitem { position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 10px; border-radius: 18px; background: var(--pn); border: 2px solid var(--ln); color: inherit; text-align: center; }
#|.xitem img, .xitem > i { width: 70px; height: 70px; border-radius: 14px; object-fit: cover; background: #2a1c0e; display: grid; place-items: center; font-style: normal; font-size: 34px; }
#|.xitem b { font-size: 13px; } .xitem span { font-size: 12px; color: #f5b83d; font-weight: 800; }
#|.xitem em { position: absolute; top: 6px; right: 6px; padding: 2px 7px; border-radius: 8px; background: #35d07f; color: #052b16; font-size: 11px; font-weight: 800; font-style: normal; }
#|.xitem em.lk { position: static; background: #3b2a12; color: #f5b83d; }
#|.xitem.on { border-color: var(--o1); background: #2d1d0d; }
#|.xitem.dis { opacity: .4; }
#|.xitem.static { cursor: default; }
#|.xacts { display: flex; flex-wrap: wrap; gap: 4px; justify-content: center; }
#|.xacts button { padding: 5px 8px; border-radius: 9px; background: #2d1d0d; border: 1px solid var(--ln); color: #fff1d6; font-size: 12px; font-weight: 800; }
#|
#|.xsheet { position: fixed; inset: 0; z-index: 20; display: flex; align-items: flex-end; justify-content: center; }
#|.xsheet-bg { position: absolute; inset: 0; background: #000a; }
#|.xsheet-body { position: relative; width: 100%; max-width: 560px; max-height: 86vh; overflow-y: auto; padding: 18px 14px calc(22px + var(--safe-bottom)); border-radius: 26px 26px 0 0; background: #190f07; border-top: 1px solid var(--ln); animation: slideup .3s ease; }
#|.xsheet-body h3 { margin: 0 0 6px; }
#|.xmodal { position: fixed; inset: 0; z-index: 30; display: grid; place-items: center; padding: 20px; background: #000c; animation: fade .25s; }
#|.xmodal-box { width: 100%; max-width: 340px; padding: 22px; text-align: center; border-radius: 26px; background: #1f1710; border: 2px solid var(--ln); animation: pop .4s ease; }
#|.xmodal.win .xmodal-box { border-color: #35d07f; box-shadow: 0 0 50px #35d07f55; }
#|.xmodal.lose .xmodal-box { border-color: #7a2318; }
#|.xmodal h2 { margin: 6px 0 10px; font-family: var(--display); }
#|.xbig { font-size: 56px; }
#|.xmodal .xmini { margin: 8px 0; }
#|
#|.xreg { max-width: 460px; margin: 0 auto; padding: calc(30px + var(--safe-top)) 18px 30px; }
#|.xreg .xback { position: absolute; left: 14px; top: calc(12px + var(--safe-top)); }
#|.xlogo { font-size: 60px; text-align: center; } .xreg h2 { text-align: center; font-family: var(--display); }
#|#xtoast { position: fixed; left: 50%; bottom: calc(28px + var(--safe-bottom)); z-index: 60; transform: translate(-50%, 30px); opacity: 0; max-width: 90%; padding: 11px 18px; border-radius: 16px; background: linear-gradient(135deg, var(--o1), var(--o2)); color: #1b0f00; font-weight: 800; text-align: center; pointer-events: none; transition: .3s; }
#|#xtoast.show { opacity: 1; transform: translate(-50%, 0); }
#|@@END
#|@@FILE shopbot/webapp/ext_admin.js
#|/* Адмін-розширення: функції, Upgrade-пети, реєстрації, заявки, ігри */
#|(() => {
#|  const tg = window.Telegram && window.Telegram.WebApp;
#|  const $ = (s, e = document) => e.querySelector(s);
#|  const $$ = (s, e = document) => [...e.querySelectorAll(s)];
#|  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
#|  const fmtDate = ts => new Date(ts * 1000).toLocaleString('uk-UA', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
#|  const main = $('#main'), bar = $('#tabs');
#|  let tok = 0;
#|
#|  async function api(path, body) {
#|    const o = { headers: { 'X-Init-Data': tg ? tg.initData : '' } };
#|    if (body !== undefined) { o.method = 'POST'; o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
#|    const r = await fetch('/api/admin/' + path, o);
#|    return r.json().catch(() => ({}));
#|  }
#|  const toast = m => { const el = $('#toast'); el.textContent = m; el.classList.add('show'); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.remove('show'), 2000); };
#|  const open = h => { $('#sheetBody').innerHTML = '<div class="grab"></div>' + h; $('#sheet').classList.remove('hidden'); };
#|  const close = () => $('#sheet').classList.add('hidden');
#|  const ask = m => (tg && tg.showConfirm) ? new Promise(r => tg.showConfirm(m, r)) : Promise.resolve(confirm(m));
#|
#|  const TABS = [['feat', '🧩 Функції'], ['up', '🎰 Upgrade'], ['mem', '📋 Реєстрації'], ['req', '📥 Заявки'], ['game', '🎲 Ігри']];
#|  TABS.slice().reverse().forEach(([k, l]) => { const b = document.createElement('button'); b.className = 'pill'; b.dataset.xtab = k; b.textContent = l; bar.insertBefore(b, bar.firstChild); });
#|  bar.addEventListener('click', e => {
#|    if (e.target.closest('[data-tab]')) { tok++; return; }
#|    const b = e.target.closest('[data-xtab]'); if (!b) return;
#|    $$('#tabs .pill').forEach(x => x.classList.toggle('on', x === b));
#|    const my = ++tok; main.innerHTML = '<div class="skel"></div>';
#|    ({ feat, up, mem, req, game }[b.dataset.xtab])(my);
#|  });
#|  const stale = my => my !== tok;
#|
#|  // ───────────── функції ─────────────
#|  async function feat(my) {
#|    const [m, s] = await Promise.all([api('x/meta'), api('settings')]); if (stale(my)) return;
#|    window.Effects && window.Effects.stop();
#|    main.innerHTML = `<div class="panel"><h3>🧩 Функції сайту</h3><p class="muted">Вимкни перемикач — функція зникне в міні-апці у всіх користувачів і перестане працювати на сервері. Увімкнеш — зʼявиться знову.</p>
#|      ${m.features.map(([k, l]) => `<label class="switch"><span>${esc(l)}</span><input type="checkbox" data-xf="${k}" ${s[k] === '1' ? 'checked' : ''}></label>`).join('')}</div>`;
#|  }
#|  main.addEventListener('change', async e => {
#|    const f = e.target.closest('[data-xf]'); if (!f) return;
#|    const r = await api('settings', { values: { [f.dataset.xf]: f.checked ? '1' : '0' } });
#|    toast(r.ok ? (f.checked ? 'Увімкнено ✅' : 'Вимкнено ⛔') : 'Помилка');
#|  });
#|
#|  // ───────────── upgrade ─────────────
#|  let petCache = [];
#|  async function up(my) {
#|    const [m, s, pets] = await Promise.all([api('x/meta'), api('settings'), api('x/pets')]); if (stale(my)) return;
#|    petCache = Array.isArray(pets) ? pets : [];
#|    main.innerHTML = `<div class="panel"><h3>⚖️ Шанси та гроші</h3>
#|      ${m.up.map(([k, l]) => `<div class="field"><label>${esc(l)}</label><input class="input" type="number" step="any" data-xs="${k}" value="${esc(s[k])}"></div>`).join('')}
#|      <p class="muted">Шанс = ціна ставки ÷ ціна пета × (1 − маржа). Шанс розраховується автоматично за цінами в гемах, які ти вписуєш петам. За програші поспіль гравцю повертається частина маржі, але шанс ніколи не стає вищим за чесний.</p>
#|      <button class="btn btn-buy btn-block" id="xsaveUp">💾 Зберегти</button></div>
#|      <button class="btn btn-dark btn-block" id="xnewPet" style="margin-bottom:12px">＋ Пет для апгрейду</button>
#|      ${petCache.map(p => `<div class="arow" style="${p.active ? '' : 'opacity:.55'}"><div class="th">${p.photo ? `<img src="${esc(p.photo)}" alt="">` : '🐾'}</div>
#|        <div class="mid"><b>${esc(p.name)}</b><span class="muted">${esc(p.rarity)} · у гравців: ${p.held}</span>
#|        <div class="inline"><span>💎</span><input class="mini" type="number" step="any" value="${p.value}" data-xpv="${p.id}"><span class="muted">${p.as_stake ? 'ставка ' : ''}${p.as_target ? '· ціль' : ''}</span></div></div>
#|        <button class="ibtn" data-xpe="${p.id}">✏️</button><button class="ibtn red" data-xpd="${p.id}">🗑</button></div>`).join('') || '<div class="empty"><span class="big">🐾</span>Додай першого пета</div>'}`;
#|    $('#xsaveUp').onclick = async () => {
#|      const values = {}; $$('[data-xs]').forEach(i => { values[i.dataset.xs] = i.value; });
#|      const r = await api('settings', { values }); toast(r.ok ? 'Збережено ✅' : 'Помилка');
#|    };
#|    $('#xnewPet').onclick = () => petForm();
#|  }
#|  main.addEventListener('change', async e => {
#|    const v = e.target.closest('[data-xpv]'); if (!v) return;
#|    const p = petCache.find(x => x.id === +v.dataset.xpv); if (!p) return;
#|    const r = await api('x/pet', { ...p, value: v.value }); toast(r.ok ? 'Ціну збережено' : 'Помилка');
#|  });
#|  main.addEventListener('click', async e => {
#|    const ed = e.target.closest('[data-xpe]'); if (ed) return petForm(petCache.find(p => p.id === +ed.dataset.xpe));
#|    const dl = e.target.closest('[data-xpd]');
#|    if (dl && await ask('Видалити пета?')) {
#|      const r = await api('x/pet/delete', { id: +dl.dataset.xpd });
#|      if (!r.ok) return toast('Пет є в інвентарях гравців — краще вимкни «Активний»');
#|      up(tok);
#|    }
#|  });
#|  function petForm(p) {
#|    p = p || { name: '', photo: '', value: 0, rarity: '', as_stake: 1, as_target: 1, active: 1, sort: 0 };
#|    open(`<h2>${p.id ? 'Редагувати пета' : 'Новий пет'}</h2>
#|      <div class="field"><label>Назва</label><input class="input" id="xpn" value="${esc(p.name)}"></div>
#|      <div class="two"><div class="field"><label>Ціна в гемах 💎</label><input class="input" id="xpval" type="number" step="any" value="${p.value}"></div>
#|      <div class="field"><label>Рідкість (текст)</label><input class="input" id="xprar" value="${esc(p.rarity)}"></div></div>
#|      <div class="field"><label>Фото</label><div class="upl">${p.photo ? `<img id="xpprev" src="${esc(p.photo)}" alt="">` : '<img id="xpprev" hidden alt="">'}
#|        <input class="input" id="xpph" value="${esc(p.photo)}" placeholder="URL або завантаж"><label class="btn btn-sm btn-dark">⬆<input type="file" accept="image/*" id="xpf" hidden></label></div></div>
#|      <label class="switch"><span>Можна ставити в апгрейд (як ставку)</span><input type="checkbox" id="xps" ${p.as_stake ? 'checked' : ''}></label>
#|      <label class="switch"><span>Можна виграти (ціль апгрейду)</span><input type="checkbox" id="xpt" ${p.as_target ? 'checked' : ''}></label>
#|      <label class="switch"><span>Активний</span><input type="checkbox" id="xpa" ${p.active ? 'checked' : ''}></label>
#|      <div class="field" style="margin-top:10px"><label>Порядок</label><input class="input" id="xpso" type="number" value="${p.sort}"></div>
#|      <button class="btn btn-buy btn-block" id="xpsave">💾 Зберегти</button>`);
#|    $('#xpf').onchange = async ev => {
#|      const fd = new FormData(); fd.append('file', ev.target.files[0]);
#|      const r = await (await fetch('/api/admin/upload', { method: 'POST', headers: { 'X-Init-Data': tg ? tg.initData : '' }, body: fd })).json();
#|      if (r.ok) { $('#xpph').value = r.url; $('#xpprev').src = r.url; $('#xpprev').hidden = false; toast('Фото завантажено'); } else toast('Помилка завантаження');
#|    };
#|    $('#xpsave').onclick = async () => {
#|      const r = await api('x/pet', { id: p.id, name: $('#xpn').value, value: $('#xpval').value, rarity: $('#xprar').value, photo: $('#xpph').value,
#|        as_stake: $('#xps').checked ? 1 : 0, as_target: $('#xpt').checked ? 1 : 0, active: $('#xpa').checked ? 1 : 0, sort: $('#xpso').value });
#|      if (r.ok) { close(); toast('Збережено ✅'); up(tok); } else toast('Вкажи назву');
#|    };
#|  }
#|
#|  // ───────────── реєстрації ─────────────
#|  let mq = '', memCache = [];
#|  async function mem(my) {
#|    const r = await api('x/members?q=' + encodeURIComponent(mq)); if (stale(my)) return;
#|    memCache = r.items || [];
#|    main.innerHTML = `<div class="searchbar"><input class="input" id="xmq" placeholder="Нік, Roblox, @юзер, ID" value="${esc(mq)}"></div>
#|      <div class="muted" style="margin-bottom:8px">Зареєстровано: ${r.total}</div>
#|      ${memCache.map(u => `<div class="panel" style="${u.blocked ? 'opacity:.55' : ''}"><div style="display:flex;justify-content:space-between"><b>${esc(u.nick)}</b><b>💎 ${u.gems}</b></div>
#|        <div class="muted">Roblox: ${esc(u.roblox_nick)} · ${u.username ? '@' + esc(u.username) : 'ID ' + u.user_id} · ${fmtDate(u.reg_at)}</div>
#|        <div class="muted">Ігор: ${u.spins} (виграшів ${u.wins}) · поставлено ${u.wagered} · виграно ${u.won} · предметів: ${u.inv}</div>
#|        <div class="inline"><button class="ibtn" data-xmg="${u.user_id}">💎 ±</button><button class="ibtn" data-xmi="${u.user_id}">🎒</button>
#|        <button class="ibtn ${u.blocked ? 'on' : ''}" data-xmb="${u.user_id}" data-b="${u.blocked}">⛔</button><a class="ibtn" href="tg://user?id=${u.user_id}">✉️</a>
#|        <button class="ibtn red" data-xmd="${u.user_id}">🗑</button></div></div>`).join('') || '<div class="empty"><span class="big">📋</span>Ще ніхто не зареєструвався</div>'}`;
#|    $('#xmq').addEventListener('input', e => { mq = e.target.value; clearTimeout(mem.t); mem.t = setTimeout(() => mem(tok), 350); });
#|  }
#|  main.addEventListener('click', async e => {
#|    const g = e.target.closest('[data-xmg]');
#|    if (g) { const v = prompt('Скільки гемів додати? (мінус — забрати)'); if (v === null || isNaN(+v)) return; await api('x/member/gems', { id: +g.dataset.xmg, delta: +v }); toast('Готово'); return mem(tok); }
#|    const bl = e.target.closest('[data-xmb]');
#|    if (bl) { await api('x/member/block', { id: +bl.dataset.xmb, blocked: !+bl.dataset.b }); return mem(tok); }
#|    const dl = e.target.closest('[data-xmd]');
#|    if (dl) { if (await ask('Видалити реєстрацію та інвентар гравця?')) { await api('x/member/delete', { id: +dl.dataset.xmd }); mem(tok); } return; }
#|    const iv = e.target.closest('[data-xmi]'); if (iv) invSheet(+iv.dataset.xmi);
#|  });
#|  async function invSheet(uid) {
#|    const [inv, pets] = await Promise.all([api('x/inv?user_id=' + uid), api('x/pets')]);
#|    open(`<h2>🎒 Інвентар гравця</h2>${(inv.length ? inv : []).map(i => `<div class="kv"><span>${esc(i.name)} · 💎 ${i.value} ${i.locked ? '🔒' : ''}</span><button class="ibtn red" data-xir="${i.item_id}">✖</button></div>`).join('') || '<p class="muted">Порожньо</p>'}
#|      <div class="field" style="margin-top:12px"><label>Додати пета в інвентар</label><select class="select" id="xia">${pets.map(p => `<option value="${p.id}">${esc(p.name)} · 💎 ${p.value}</option>`).join('')}</select></div>
#|      <button class="btn btn-buy btn-block" id="xiadd">＋ Додати</button>`);
#|    $('#xiadd').onclick = async () => { await api('x/inv/add', { user_id: uid, pet_id: +$('#xia').value }); toast('Додано'); invSheet(uid); };
#|    $$('[data-xir]', $('#sheetBody')).forEach(b => b.onclick = async () => { if (await ask('Забрати предмет?')) { await api('x/inv/remove', { item_id: +b.dataset.xir }); invSheet(uid); } });
#|  }
#|
#|  // ───────────── заявки ─────────────
#|  let rst = 'new', reqCache = [], petsList = [];
#|  const KIND = { topup: '💎 Поповнення', tradein: '🔁 Trade-in', withdraw: '📤 Видача' };
#|  async function req(my) {
#|    const [r, pets] = await Promise.all([api('x/requests?status=' + rst), api('x/pets')]); if (stale(my)) return;
#|    reqCache = Array.isArray(r) ? r : []; petsList = pets;
#|    main.innerHTML = `<div class="pills">${[['new', 'Нові'], ['checking', 'Перевірка'], ['done', 'Виконані'], ['rejected', 'Відхилені'], ['', 'Усі']].map(([k, l]) => `<button class="pill ${rst === k ? 'on' : ''}" data-xrs="${k}">${l}</button>`).join('')}</div>
#|      ${reqCache.map(q => `<div class="panel"><div style="display:flex;justify-content:space-between"><b>#${q.id} ${KIND[q.kind] || q.kind}</b><span class="status ${q.status === 'done' ? 'done' : q.status === 'rejected' ? 'rejected' : 'new'}">${q.status}</span></div>
#|        <div class="muted">${fmtDate(q.created)} · ${esc(q.nick || '')} · Roblox: ${esc(q.roblox_nick || '')} · <a href="tg://user?id=${q.user_id}">${q.username ? '@' + esc(q.username) : 'ID ' + q.user_id}</a></div>
#|        <div style="margin:6px 0">${q.kind === 'topup' ? `${q.amount} 💎 за ${q.price}` : q.kind === 'withdraw' ? `Пет: <b>${esc(q.item_name || '—')}</b>` : `Пет: <b>${esc(q.pet_name || '—')}</b> ${q.text ? '· ' + esc(q.text) : ''}`}</div>
#|        ${['new', 'checking'].includes(q.status) ? `<div class="inline">${q.kind === 'tradein' ? `<select class="select" style="width:auto;min-height:34px" id="xrp${q.id}"><option value="0">— пет —</option>${petsList.map(p => `<option value="${p.id}" ${p.id === q.pet_id ? 'selected' : ''}>${esc(p.name)} · 💎 ${p.value}</option>`).join('')}</select>
#|          <input class="mini" type="number" placeholder="+💎" id="xrg${q.id}">` : ''}
#|          <button class="ibtn on" data-xrr="done" data-id="${q.id}" data-k="${q.kind}">✅ ${q.kind === 'topup' ? 'Зарахувати' : q.kind === 'withdraw' ? 'Видано' : 'У інвентар'}</button>
#|          <button class="ibtn red" data-xrr="reject" data-id="${q.id}" data-k="${q.kind}">❌</button></div>` : ''}</div>`).join('') || '<div class="empty"><span class="big">📥</span>Заявок немає</div>'}`;
#|    $$('[data-xrs]').forEach(b => b.onclick = () => { rst = b.dataset.xrs; req(tok); });
#|  }
#|  main.addEventListener('click', async e => {
#|    const b = e.target.closest('[data-xrr]'); if (!b) return;
#|    const id = +b.dataset.id, act = b.dataset.xrr; let note = '';
#|    if (act === 'reject') note = prompt('Причина (побачить гравець):') || '';
#|    else if (!(await ask('Підтвердити? Гравцеві прийде повідомлення.'))) return;
#|    const body = { id, action: act, note };
#|    if (b.dataset.k === 'tradein' && act === 'done') { body.pet_id = +($(`#xrp${id}`).value || 0); body.gems = +($(`#xrg${id}`).value || 0); }
#|    const r = await api('x/request/resolve', body);
#|    toast(r.ok ? 'Готово' : (r.error === 'need_pet' ? 'Обери пета або впиши геми' : 'Помилка')); req(tok);
#|  });
#|
#|  // ───────────── ігри ─────────────
#|  async function game(my) {
#|    const r = await api('x/games'); if (stale(my)) return;
#|    const t = r.totals || {};
#|    main.innerHTML = `<div class="kpis"><div class="kpi"><b>${t.n || 0}</b><span>Ігор (виграшів ${t.wins || 0})</span></div><div class="kpi"><b>${Math.round(t.staked || 0)}</b><span>Поставлено 💎</span></div>
#|      <div class="kpi"><b>${Math.round(t.paid || 0)}</b><span>Виплачено в петах 💎</span></div><div class="kpi"><b>${Math.round((t.staked || 0) - (t.paid || 0))}</b><span>Різниця (маржа) 💎</span></div></div>
#|      <div class="panel" style="margin-top:12px"><h3>Останні ігри</h3>${(r.items || []).map(g => `<div class="log">${fmtDate(g.ts)} · <b>${esc(g.nick || g.user_id)}</b> ${g.win ? '✅' : '❌'} ${esc(g.stake || (g.gems_in + ' 💎'))} → ${esc(g.target_name)} · шанс ${(g.chance * 100).toFixed(2)}% · випало ${(g.roll * 100).toFixed(3)}%</div>`).join('') || '—'}</div>`;
#|  }
#|})();
#|@@END
