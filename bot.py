import asyncio
import csv
import io
import logging
import os
from datetime import datetime
from typing import Any, Optional

import aiosqlite
from aiohttp import web
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

# ======================== КОНФІГУРАЦІЯ ========================
BOT_TOKEN = os.getenv("BOT_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")
ADMIN_IDS = {
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "123456789").split(",")
    if x.strip().isdigit()
}
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://example.com").rstrip("/")
DB_PATH = os.getenv("DB_PATH", "dropship.db")
PORT = int(os.getenv("PORT", "8080"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dropship_bot")

# ======================== БАЗА ДАНИХ ========================
async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                role TEXT DEFAULT 'partner',
                balance INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT UNIQUE,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'Загальна',
                drop_price INTEGER NOT NULL,
                rrp_price INTEGER NOT NULL,
                stock INTEGER DEFAULT 0,
                description TEXT DEFAULT '',
                image_url TEXT DEFAULT '',
                is_active INTEGER DEFAULT 1
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partner_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                qty INTEGER NOT NULL,
                drop_total INTEGER NOT NULL,
                sale_price INTEGER NOT NULL,
                profit INTEGER NOT NULL,
                payment_type TEXT NOT NULL,
                recipient_name TEXT NOT NULL,
                recipient_phone TEXT NOT NULL,
                delivery_service TEXT NOT NULL,
                city_branch TEXT NOT NULL,
                comment TEXT DEFAULT '',
                ttn TEXT DEFAULT '',
                status TEXT DEFAULT 'new',
                created_at TEXT
            )
        """)
        await db.execute("SELECT COUNT(*) FROM products")
        cur = await db.execute("SELECT COUNT(*) FROM products")
        count = (await cur.fetchone())[0]
        if count == 0:
            await db.executemany(
                """
                INSERT INTO products (sku, title, category, drop_price, rrp_price, stock, description, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        "PB-N447",
                        "Power Bank N-447 20000mAh",
                        "Гаджети",
                        520,
                        890,
                        25,
                        "Швидка зарядка, компактний корпус, хіт продажів.",
                        "",
                    ),
                    (
                        "TWS-PRO",
                        "Бездротові навушники TWS Pro",
                        "Аудіо",
                        340,
                        690,
                        40,
                        "Чистий звук, сенсорне керування, зарядний кейс.",
                        "",
                    ),
                ],
            )
        await db.commit()


async def upsert_user(user_id: int, username: Optional[str], full_name: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO users (user_id, username, full_name, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, full_name=excluded.full_name
            """,
            (user_id, username or "", full_name, datetime.now().isoformat(timespec="seconds")),
        )
        await db.commit()


async def get_products(active_only: bool = True) -> list[dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        q = "SELECT * FROM products"
        if active_only:
            q += " WHERE is_active = 1 AND stock > 0"
        q += " ORDER BY id DESC"
        cur = await db.execute(q)
        rows = await cur.fetchall()
        return [dict(r) for r in rows]


async def get_product(product_id: int) -> Optional[dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = await cur.fetchone()
        return dict(row) if row else None


async def create_order_db(data: dict[str, Any]) -> tuple[bool, str, Optional[int]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM products WHERE id = ?", (data["product_id"],))
        product = await cur.fetchone()
        if not product:
            return False, "Товар не знайдено.", None
        if product["stock"] < data["qty"]:
            return False, f"Недостатньо на складі. Доступно: {product['stock']} шт.", None

        drop_total = product["drop_price"] * data["qty"]
        sale_price = int(data["sale_price"])
        profit = max(0, sale_price - drop_total)

        await db.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (data["qty"], data["product_id"]),
        )
        cur = await db.execute(
            """
            INSERT INTO orders (
                partner_id, product_id, qty, drop_total, sale_price, profit,
                payment_type, recipient_name, recipient_phone, delivery_service,
                city_branch, comment, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?)
            """,
            (
                data["partner_id"],
                data["product_id"],
                data["qty"],
                drop_total,
                sale_price,
                profit,
                data["payment_type"],
                data["recipient_name"],
                data["recipient_phone"],
                data["delivery_service"],
                data["city_branch"],
                data.get("comment", ""),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        await db.commit()
        return True, "OK", cur.lastrowid


# ======================== СТАНИ FSM ========================
class OrderForm(StatesGroup):
    qty = State()
    sale_price = State()
    payment_type = State()
    recipient_name = State()
    recipient_phone = State()
    delivery_service = State()
    city_branch = State()
    comment = State()


class AdminAddProduct(StatesGroup):
    sku = State()
    title = State()
    category = State()
    drop_price = State()
    rrp_price = State()
    stock = State()
    description = State()


class AdminSetTTN(StatesGroup):
    ttn = State()


# ======================== КЛАВІАТУРИ ========================
def main_menu_kb(is_admin: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="📦 Каталог товарів", callback_data="catalog")],
        [InlineKeyboardButton(text="🌐 Відкрити Mini App", web_app=WebAppInfo(url=WEBAPP_URL))],
        [InlineKeyboardButton(text="🧾 Мої замовлення", callback_data="my_orders")],
    ]
    if is_admin:
        rows.append([InlineKeyboardButton(text="🛠 Адмін-панель", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Додати товар", callback_data="admin_add_product")],
            [InlineKeyboardButton(text="📋 Нові замовлення", callback_data="admin_orders")],
            [InlineKeyboardButton(text="📥 Експорт замовлень (CSV)", callback_data="admin_export_csv")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_home")],
        ]
    )


# ======================== РОУТЕР БОТА ========================
router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


STATUS_LABELS = {
    "new": "🆕 Нове",
    "confirmed": "✅ Підтверджено",
    "shipped": "🚚 Відправлено (ТТН)",
    "done": "🏁 Виконано",
    "canceled": "❌ Скасовано",
}


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await upsert_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    text = (
        "👋 Вітаємо у порталі <b>дропшипінг-постачальника</b>!\n\n"
        "Тут ти можеш:\n"
        "• дивитися актуальні залишки, дроп-ціни та РРЦ;\n"
        "• оформлювати замовлення на своїх клієнтів (НП / Укрпошта);\n"
        "• отримувати номери ТТН і відстежувати свій профіт."
    )
    await message.answer(text, reply_markup=main_menu_kb(is_admin(message.from_user.id)))


@router.callback_query(F.data == "back_home")
async def cb_back_home(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await cb.message.edit_text(
        "Головне меню:", reply_markup=main_menu_kb(is_admin(cb.from_user.id))
    )
    await cb.answer()


@router.callback_query(F.data == "catalog")
async def cb_catalog(cb: CallbackQuery) -> None:
    products = await get_products(active_only=True)
    if not products:
        await cb.message.edit_text(
            "Наразі немає товарів у наявності.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад", callback_data="back_home")]]
            ),
        )
        await cb.answer()
        return

    buttons = []
    for p in products:
        margin = p["rrp_price"] - p["drop_price"]
        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"{p['title']} | Дроп: {p['drop_price']}₴ | Заробіток: {margin}₴ ({p['stock']} шт.)",
                    callback_data=f"prod_{p['id']}",
                )
            ]
        )
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="back_home")])
    await cb.message.edit_text(
        "📦 <b>Актуальний каталог:</b>\nОбери товар, щоб оформити замовлення:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )
    await cb.answer()


@router.callback_query(F.data.startswith("prod_"))
async def cb_product_card(cb: CallbackQuery) -> None:
    pid = int(cb.data.split("_")[1])
    p = await get_product(pid)
    if not p:
        await cb.answer("Товар не знайдено", show_alert=True)
        return
    margin = p["rrp_price"] - p["drop_price"]
    text = (
        f"<b>{p['title']}</b>\n"
        f"Артикул: <code>{p['sku']}</code>\n"
        f"Категорія: {p['category']}\n\n"
        f"💰 Дроп-ціна: <b>{p['drop_price']} ₴</b>\n"
        f"🏷 РРЦ: <b>{p['rrp_price']} ₴</b>\n"
        f"📈 Орієнтовна маржа: <b>{margin} ₴</b>\n"
        f"📦 В наявності: <b>{p['stock']} шт.</b>\n\n"
        f"{p['description'] or ''}"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Оформити замовлення", callback_data=f"order_{pid}")],
            [InlineKeyboardButton(text="⬅️ До каталогу", callback_data="catalog")],
        ]
    )
    await cb.message.edit_text(text, reply_markup=kb)
    await cb.answer()


@router.callback_query(F.data.startswith("order_"))
async def cb_start_order(cb: CallbackQuery, state: FSMContext) -> None:
    pid = int(cb.data.split("_")[1])
    p = await get_product(pid)
    if not p or p["stock"] <= 0:
        await cb.answer("Товару немає в наявності", show_alert=True)
        return
    await state.update_data(product_id=pid, product_title=p["title"], drop_price=p["drop_price"])
    await state.set_state(OrderForm.qty)
    await cb.message.answer(f"Введи кількість для <b>{p['title']}</b> (доступно {p['stock']} шт.):")
    await cb.answer()


@router.message(OrderForm.qty)
async def order_qty(message: Message, state: FSMContext) -> None:
    if not message.text or not message.text.isdigit() or int(message.text) <= 0:
        await message.answer("Введи коректне число (наприклад, 1).")
        return
    qty = int(message.text)
    data = await state.get_data()
    p = await get_product(data["product_id"])
    if not p or qty > p["stock"]:
        await message.answer(f"Недостатньо на складі. Доступно: {p['stock'] if p else 0} шт.")
        return
    await state.update_data(qty=qty)
    await state.set_state(OrderForm.sale_price)
    drop_total = data["drop_price"] * qty
    await message.answer(
        f"Сума до сплати за дропом: <b>{drop_total} ₴</b>.\n"
        f"Введи <b>суму продажу для клієнта</b> (у грн, наприклад {p['rrp_price'] * qty}):"
    )


@router.message(OrderForm.sale_price)
async def order_sale_price(message: Message, state: FSMContext) -> None:
    if not message.text or not message.text.isdigit():
        await message.answer("Введи суму числом у гривнях.")
        return
    await state.update_data(sale_price=int(message.text))
    await state.set_state(OrderForm.payment_type)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💵 Післяплата (наложка)", callback_data="pay_cod")],
            [InlineKeyboardButton(text="💳 Повна передоплата", callback_data="pay_prepaid")],
        ]
    )
    await message.answer("Обери тип оплати від клієнта:", reply_markup=kb)


@router.callback_query(OrderForm.payment_type, F.data.in_({"pay_cod", "pay_prepaid"}))
async def order_payment(cb: CallbackQuery, state: FSMContext) -> None:
    pt = "Післяплата" if cb.data == "pay_cod" else "Передоплата"
    await state.update_data(payment_type=pt)
    await state.set_state(OrderForm.recipient_name)
    await cb.message.answer("Введи <b>ПІБ отримувача</b>:")
    await cb.answer()


@router.message(OrderForm.recipient_name)
async def order_name(message: Message, state: FSMContext) -> None:
    await state.update_data(recipient_name=message.text.strip())
    await state.set_state(OrderForm.recipient_phone)
    await message.answer("Введи <b>номер телефону</b> отримувача:")


@router.message(OrderForm.recipient_phone)
async def order_phone(message: Message, state: FSMContext) -> None:
    await state.update_data(recipient_phone=message.text.strip())
    await state.set_state(OrderForm.delivery_service)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔴 Нова Пошта", callback_data="srv_np")],
            [InlineKeyboardButton(text="🟡 Укрпошта", callback_data="srv_up")],
        ]
    )
    await message.answer("Обери службу доставки:", reply_markup=kb)


@router.callback_query(OrderForm.delivery_service, F.data.in_({"srv_np", "srv_up"}))
async def order_service(cb: CallbackQuery, state: FSMContext) -> None:
    srv = "Нова Пошта" if cb.data == "srv_np" else "Укрпошта"
    await state.update_data(delivery_service=srv)
    await state.set_state(OrderForm.city_branch)
    await cb.message.answer(f"Введи <b>місто та номер відділення/поштомату</b> ({srv}):")
    await cb.answer()


@router.message(OrderForm.city_branch)
async def order_city(message: Message, state: FSMContext) -> None:
    await state.update_data(city_branch=message.text.strip())
    await state.set_state(OrderForm.comment)
    await message.answer("Коментар до пакування/замовлення (або напиши <code>-</code>):")


@router.message(OrderForm.comment)
async def order_finish(message: Message, state: FSMContext, bot: Bot) -> None:
    comment = "" if message.text.strip() == "-" else message.text.strip()
    data = await state.get_data()
    data["comment"] = comment
    data["partner_id"] = message.from_user.id

    ok, err, order_id = await create_order_db(data)
    await state.clear()
    if not ok:
        await message.answer(f"❌ Помилка: {err}", reply_markup=main_menu_kb(is_admin(message.from_user.id)))
        return

    drop_total = data["drop_price"] * data["qty"]
    profit = max(0, data["sale_price"] - drop_total)
    summary = (
        f"✅ <b>Замовлення #{order_id} створено!</b>\n\n"
        f"Товар: {data['product_title']} x{data['qty']}\n"
        f"Дроп-сума: {drop_total} ₴ | Продаж: {data['sale_price']} ₴ | Профіт: <b>{profit} ₴</b>\n"
        f"Оплата: {data['payment_type']}\n"
        f"Отримувач: {data['recipient_name']}, {data['recipient_phone']}\n"
        f"Доставка: {data['delivery_service']}, {data['city_branch']}\n"
        f"Коментар: {comment or '—'}"
    )
    await message.answer(summary, reply_markup=main_menu_kb(is_admin(message.from_user.id)))

    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚚 Внести ТТН", callback_data=f"setttn_{order_id}")],
            [InlineKeyboardButton(text="❌ Скасувати", callback_data=f"cancelord_{order_id}")],
        ]
    )
    for aid in ADMIN_IDS:
        try:
            await bot.send_message(aid, f"🔔 <b>Нове замовлення від @{message.from_user.username or message.from_user.id}</b>\n\n{summary}", reply_markup=admin_kb)
        except Exception as e:
            logger.warning("Не вдалося сповістити адміна %s: %s", aid, e)


@router.callback_query(F.data == "my_orders")
async def cb_my_orders(cb: CallbackQuery) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            SELECT o.*, p.title FROM orders o
            JOIN products p ON p.id = o.product_id
            WHERE o.partner_id = ?
            ORDER BY o.id DESC LIMIT 10
            """,
            (cb.from_user.id,),
        )
        rows = await cur.fetchall()
    if not rows:
        text = "У тебе ще немає замовлень."
    else:
        lines = []
        for r in rows:
            ttn_str = f" | ТТН: <code>{r['ttn']}</code>" if r["ttn"] else ""
            lines.append(
                f"<b>#{r['id']}</b> {r['title']} x{r['qty']} — {STATUS_LABELS.get(r['status'], r['status'])}{ttn_str}\n"
                f"   Отримувач: {r['recipient_name']} | Профіт: {r['profit']} ₴"
            )
        text = "🧾 <b>Останні 10 замовлень:</b>\n\n" + "\n\n".join(lines)
    await cb.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад", callback_data="back_home")]]
        ),
    )
    await cb.answer()


# ======================== АДМІН-ПАНЕЛЬ ========================
@router.callback_query(F.data == "admin_panel")
async def cb_admin_panel(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("Немає доступу", show_alert=True)
        return
    await cb.message.edit_text("🛠 <b>Адмін-панель постачальника</b>", reply_markup=admin_menu_kb())
    await cb.answer()


@router.callback_query(F.data == "admin_add_product")
async def cb_admin_add_product(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        return
    await state.set_state(AdminAddProduct.sku)
    await cb.message.answer("Введи <b>артикул (SKU)</b> товару (наприклад, <code>EAR-001</code>):")
    await cb.answer()


@router.message(AdminAddProduct.sku)
async def add_sku(message: Message, state: FSMContext) -> None:
    await state.update_data(sku=message.text.strip())
    await state.set_state(AdminAddProduct.title)
    await message.answer("Введи <b>назву товару</b>:")


@router.message(AdminAddProduct.title)
async def add_title(message: Message, state: FSMContext) -> None:
    await state.update_data(title=message.text.strip())
    await state.set_state(AdminAddProduct.category)
    await message.answer("Введи <b>категорію</b>:")


@router.message(AdminAddProduct.category)
async def add_cat(message: Message, state: FSMContext) -> None:
    await state.update_data(category=message.text.strip())
    await state.set_state(AdminAddProduct.drop_price)
    await message.answer("Введи <b>дроп-ціну</b> (грн):")


@router.message(AdminAddProduct.drop_price)
async def add_drop(message: Message, state: FSMContext) -> None:
    if not message.text.isdigit():
        await message.answer("Введи ціле число.")
        return
    await state.update_data(drop_price=int(message.text))
    await state.set_state(AdminAddProduct.rrp_price)
    await message.answer("Введи <b>РРЦ</b> (рекомендовану роздрібну ціну, грн):")


@router.message(AdminAddProduct.rrp_price)
async def add_rrp(message: Message, state: FSMContext) -> None:
    if not message.text.isdigit():
        await message.answer("Введи ціле число.")
        return
    await state.update_data(rrp_price=int(message.text))
    await state.set_state(AdminAddProduct.stock)
    await message.answer("Введи <b>кількість на складі</b>:")


@router.message(AdminAddProduct.stock)
async def add_stock(message: Message, state: FSMContext) -> None:
    if not message.text.isdigit():
        await message.answer("Введи ціле число.")
        return
    await state.update_data(stock=int(message.text))
    await state.set_state(AdminAddProduct.description)
    await message.answer("Введи короткий <b>опис товару</b>:")


@router.message(AdminAddProduct.description)
async def add_desc_finish(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    desc = message.text.strip()
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                """
                INSERT INTO products (sku, title, category, drop_price, rrp_price, stock, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (data["sku"], data["title"], data["category"], data["drop_price"], data["rrp_price"], data["stock"], desc),
            )
            await db.commit()
        await message.answer(f"✅ Товар <b>{data['title']}</b> додано!", reply_markup=admin_menu_kb())
    except aiosqlite.IntegrityError:
        await message.answer("❌ Товар із таким SKU вже існує.", reply_markup=admin_menu_kb())
    await state.clear()


@router.callback_query(F.data == "admin_orders")
async def cb_admin_orders(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        return
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            SELECT o.*, p.title FROM orders o
            JOIN products p ON p.id = o.product_id
            WHERE o.status IN ('new', 'confirmed')
            ORDER BY o.id DESC LIMIT 10
            """
        )
        rows = await cur.fetchall()
    if not rows:
        await cb.message.edit_text("Нових замовлень немає.", reply_markup=admin_menu_kb())
        await cb.answer()
        return

    for r in rows:
        text = (
            f"<b>Замовлення #{r['id']}</b> ({STATUS_LABELS.get(r['status'], r['status'])})\n"
            f"{r['title']} x{r['qty']} | Дроп: {r['drop_total']}₴ | Продаж: {r['sale_price']}₴\n"
            f"{r['payment_type']} | {r['recipient_name']} ({r['recipient_phone']})\n"
            f"{r['delivery_service']}: {r['city_branch']}"
        )
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="🚚 Внести ТТН", callback_data=f"setttn_{r['id']}"),
                    InlineKeyboardButton(text="❌ Скасувати", callback_data=f"cancelord_{r['id']}"),
                ]
            ]
        )
        await cb.message.answer(text, reply_markup=kb)
    await cb.answer()


@router.callback_query(F.data.startswith("setttn_"))
async def cb_set_ttn(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        return
    oid = int(cb.data.split("_")[1])
    await state.update_data(ttn_order_id=oid)
    await state.set_state(AdminSetTTN.ttn)
    await cb.message.answer(f"Введи номер <b>ТТН</b> для замовлення #{oid}:")
    await cb.answer()


@router.message(AdminSetTTN.ttn)
async def save_ttn(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    oid = data["ttn_order_id"]
    ttn = message.text.strip()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT partner_id FROM orders WHERE id = ?", (oid,))
        row = await cur.fetchone()
        if not row:
            await message.answer("Замовлення не знайдено.")
            await state.clear()
            return
        await db.execute(
            "UPDATE orders SET ttn = ?, status = 'shipped' WHERE id = ?",
            (ttn, oid),
        )
        await db.commit()
    await state.clear()
    await message.answer(f"✅ ТТН <code>{ttn}</code> збережено для замовлення #{oid}!", reply_markup=admin_menu_kb())
    try:
        await bot.send_message(
            row["partner_id"],
            f"🚚 Твоє замовлення <b>#{oid}</b> відправлено!\nНомер ТТН: <code>{ttn}</code>",
        )
    except Exception:
        pass


@router.callback_query(F.data.startswith("cancelord_"))
async def cb_cancel_order(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        return
    oid = int(cb.data.split("_")[1])
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT product_id, qty, status FROM orders WHERE id = ?", (oid,))
        row = await cur.fetchone()
        if row and row["status"] != "canceled":
            await db.execute("UPDATE orders SET status = 'canceled' WHERE id = ?", (oid,))
            await db.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (row["qty"], row["product_id"]))
            await db.commit()
    await cb.message.answer(f"❌ Замовлення #{oid} скасовано, товар повернуто на склад.")
    await cb.answer()


@router.callback_query(F.data == "admin_export_csv")
async def cb_export_csv(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        return
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM orders ORDER BY id DESC")
        rows = await cur.fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "PartnerID", "ProductID", "Qty", "DropTotal", "SalePrice", "Profit", "Payment", "Recipient", "Phone", "Service", "CityBranch", "TTN", "Status", "CreatedAt"])
    for r in rows:
        writer.writerow([r["id"], r["partner_id"], r["product_id"], r["qty"], r["drop_total"], r["sale_price"], r["profit"], r["payment_type"], r["recipient_name"], r["recipient_phone"], r["delivery_service"], r["city_branch"], r["ttn"], r["status"], r["created_at"]])
    doc = BufferedInputFile(output.getvalue().encode("utf-8-sig"), filename="orders_export.csv")
    await cb.message.answer_document(doc, caption="📥 Експорт усіх замовлень")
    await cb.answer()


# ======================== ВЕБ-СЕРВЕР + MINI APP ========================
MINI_APP_HTML = """<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>DropSupplier Mini App</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 0; padding: 14px; background: #0f172a; color: #f8fafc; }
  h1 { font-size: 20px; margin: 0 0 12px; }
  .card { background: #1e293b; border-radius: 12px; padding: 14px; margin-bottom: 12px; border: 1px solid #334155; }
  .title { font-weight: 700; font-size: 16px; margin-bottom: 4px; }
  .meta { color: #94a3b8; font-size: 13px; margin-bottom: 8px; }
  .prices { display: flex; gap: 12px; font-size: 14px; }
  .badge { background: #0ea5e9; color: #0f172a; font-weight: 700; padding: 2px 8px; border-radius: 6px; font-size: 12px; }
  .profit { color: #4ade80; font-weight: 700; }
</style>
</head>
<body>
  <h1>📦 Каталог постачальника</h1>
  <div id="list">Завантаження...</div>
<script>
  const tg = window.Telegram.WebApp;
  tg.ready();
  tg.expand();
  fetch('/api/products')
    .then(r => r.json())
    .then(items => {
      const el = document.getElementById('list');
      if (!items.length) { el.innerHTML = 'Товарів поки немає.'; return; }
      el.innerHTML = items.map(p => `
        <div class="card">
          <div class="title">${p.title}</div>
          <div class="meta">SKU: ${p.sku} · ${p.category} · Склад: ${p.stock} шт.</div>
          <div class="prices">
            <span>Дроп: <b>${p.drop_price} ₴</b></span>
            <span>РРЦ: <b>${p.rrp_price} ₴</b></span>
            <span class="profit">Маржа: +${p.rrp_price - p.drop_price} ₴</span>
          </div>
          <div class="meta" style="margin-top:8px">${p.description || ''}</div>
        </div>
      `).join('');
    });
</script>
</body>
</html>
"""


async def handle_index(request: web.Request) -> web.Response:
    return web.Response(text=MINI_APP_HTML, content_type="text/html")


async def handle_api_products(request: web.Request) -> web.Response:
    products = await get_products(active_only=True)
    return web.json_response(products)


async def handle_health(request: web.Request) -> web.Response:
    return web.Response(text="OK")


async def main() -> None:
    await init_db()
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)

    app = web.Application()
    app.router.add_get("/", handle_index)
    app.router.add_get("/health", handle_health)
    app.router.add_get("/api/products", handle_api_products)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info("Web server started on port %s", PORT)

    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
