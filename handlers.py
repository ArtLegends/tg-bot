from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import aiosqlite

from database import db
from keyboards import *
from config import TEXTS, MANAGER_USERNAME, ADMIN_IDS, DATABASE_PATH

router = Router()

class AdminStates(StatesGroup):
    waiting_category_name = State()
    waiting_category_description = State()
    waiting_product_name = State()
    waiting_product_description = State()
    waiting_product_category = State()

@router.message(Command("start"))
async def start_command(message: Message):
    """Обработчик команды /start"""
    user = message.from_user
    
    # Добавляем пользователя в базу данных
    await db.add_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    # Приветственное сообщение
    username = user.username or user.first_name or "пользователь"
    welcome_text = TEXTS['welcome'].format(username=username)
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu()
    )

@router.message(Command("help"))
async def help_command(message: Message):
    """Обработчик команды /help"""
    help_text = """🤖 Помощь по использованию бота

/start - Запуск бота и главное меню
/help - Показать это сообщение

Используйте кнопки для навигации по боту.
Все товары предоставляются бесплатно!

По вопросам обращайтесь к @{manager}""".format(manager=MANAGER_USERNAME)
    
    await message.answer(help_text, reply_markup=get_back_to_main_keyboard())

@router.message(Command("admin"))
async def admin_command(message: Message):
    """Обработчик команды /admin"""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа к админ-панели")
        return
    
    admin_text = """🔧 Админ-панель

Выберите действие:"""
    
    await message.answer(admin_text, reply_markup=get_admin_keyboard())

@router.callback_query(F.data == "main_menu")
async def show_main_menu_callback(callback: CallbackQuery):
    """Показать главное меню через callback"""
    username = callback.from_user.username or callback.from_user.first_name or "пользователь"
    welcome_text = TEXTS['welcome'].format(username=username)
    
    await callback.message.answer(
        welcome_text,
        reply_markup=get_main_menu()
    )
    await callback.answer()

@router.message(F.text == "💬 Товары")
async def show_categories_message(message: Message):
    """Показать категории товаров"""
    categories = await db.get_categories()
    
    text = "📂 Выберите категорию товаров:"
    
    await message.answer(
        text,
        reply_markup=get_categories_keyboard(categories)
    )

@router.message(F.text == "📋 Список")
async def show_all_products_message(message: Message):
    """Показать все товары по категориям"""
    categories = await db.get_categories()
    all_products = await db.get_all_products()
    
    # Группируем товары по категориям
    products_by_category = {}
    for category in categories:
        category_products = [p for p in all_products if p[3] == category[0]]  # category_id
        if category_products:
            products_by_category[category[1]] = category_products  # category name
    
    text = "📋 Все доступные товары:\n\n"
    if not products_by_category:
        text += "Товары пока не добавлены"
    
    await message.answer(
        text,
        reply_markup=get_all_products_keyboard(products_by_category)
    )

@router.message(F.text == "ℹ️ Информация")
async def show_info_message(message: Message):
    """Показать информацию о магазине"""
    info_text = TEXTS['info'].format(manager=MANAGER_USERNAME)
    
    await message.answer(
        info_text,
        reply_markup=get_back_to_main_keyboard()
    )

@router.message(F.text == "📃 Правила")
async def show_rules_message(message: Message):
    """Показать правила"""
    rules_text = TEXTS['rules'].format(manager=MANAGER_USERNAME)
    
    await message.answer(
        rules_text,
        reply_markup=get_back_to_main_keyboard()
    )

@router.message(F.text == "👤 Профиль")
async def show_profile_message(message: Message):
    """Показать профиль пользователя"""
    user_id = message.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await message.answer("❌ Пользователь не найден")
        return
    
    username = user_data[2] or "Не указан"  # username
    first_name = user_data[3] or ""  # first_name
    last_name = user_data[4] or ""  # last_name
    full_name = f"{first_name} {last_name}".strip() or "Не указано"
    registration_date = user_data[5]  # registration_date
    orders_count = user_data[6]  # orders_count
    
    # Форматируем дату регистрации
    if registration_date:
        try:
            reg_date = datetime.fromisoformat(registration_date.replace('Z', '+00:00'))
            formatted_date = reg_date.strftime("%d.%m.%Y")
        except:
            formatted_date = "Неизвестно"
    else:
        formatted_date = "Неизвестно"
    
    profile_text = f"""👤 Ваш профиль

🏷 Имя: {full_name}
📱 Никнейм: @{username}
📅 Дата регистрации: {formatted_date}

📊 Статистика:
🛒 Количество заказов: {orders_count}
💰 Сумма заказов: 0₽

🔗 История заказов: В разработке
🎁 Реферальная система: В разработке"""
    
    await message.answer(
        profile_text,
        reply_markup=get_back_to_main_keyboard()
    )

@router.message(F.text == "👥 Поддержка")
async def show_support_message(message: Message):
    """Показать контакты поддержки"""
    support_text = f"""👥 Поддержка

По всем вопросам обращайтесь к нашему менеджеру:
@{MANAGER_USERNAME}

Мы поможем вам с:
• Получением товаров
• Техническими вопросами
• Предложениями и жалобами

Время ответа: обычно в течение 1-2 часов"""
    
    await message.answer(
        support_text,
        reply_markup=get_support_keyboard(MANAGER_USERNAME)
    )

@router.message(F.text == "🏠 Главное меню")
async def show_main_menu_message(message: Message):
    """Показать главное меню"""
    username = message.from_user.username or message.from_user.first_name or "пользователь"
    welcome_text = TEXTS['welcome'].format(username=username)
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu()
    )

@router.callback_query(F.data == "categories")
async def show_categories(callback: CallbackQuery):
    """Показать категории товаров"""
    categories = await db.get_categories()
    
    text = "📂 Выберите категорию товаров:"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_categories_keyboard(categories)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("category_"))
async def show_category_products(callback: CallbackQuery):
    """Показать товары категории"""
    category_id = int(callback.data.split("_")[1])
    
    category = await db.get_category(category_id)
    if not category:
        await callback.answer(TEXTS['category_not_found'], show_alert=True)
        return
    
    products = await db.get_products_by_category(category_id)
    
    if not products:
        text = f"{category[1]}\n\n{TEXTS['no_products']}"
    else:
        text = f"{category[1]}\n\n{category[2] or 'Выберите товар:'}"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_products_keyboard(products, category_id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("product_"))
async def show_product(callback: CallbackQuery):
    """Показать информацию о товаре"""
    product_id = int(callback.data.split("_")[1])
    
    product = await db.get_product(product_id)
    if not product:
        await callback.answer(TEXTS['product_not_found'], show_alert=True)
        return
    
    # Формируем текст товара
    text = f"🎁 {product[1]}\n\n"  # name
    text += f"📝 {product[2]}\n\n"  # description
    text += f"📂 Категория: {product[5]}\n"  # category_name
    text += f"💰 Цена: Бесплатно"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_product_keyboard(product_id, product[3])  # category_id
    )
    await callback.answer()

@router.callback_query(F.data.startswith("get_"))
async def get_product(callback: CallbackQuery):
    """Обработка получения товара"""
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    
    # Добавляем заказ в базу данных
    await db.add_order(user_id, product_id)
    
    # Отправляем сообщение пользователю
    message_text = TEXTS['get_product'].format(manager=MANAGER_USERNAME)
    
    await callback.answer(message_text, show_alert=True)

@router.callback_query(F.data == "all_products")
async def show_all_products(callback: CallbackQuery):
    """Показать все товары по категориям"""
    categories = await db.get_categories()
    all_products = await db.get_all_products()
    
    # Группируем товары по категориям
    products_by_category = {}
    for category in categories:
        category_products = [p for p in all_products if p[3] == category[0]]  # category_id
        if category_products:
            products_by_category[category[1]] = category_products  # category name
    
    text = "📋 Все доступные товары:\n\n"
    if not products_by_category:
        text += "Товары пока не добавлены"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_all_products_keyboard(products_by_category)
    )
    await callback.answer()

@router.callback_query(F.data == "info")
async def show_info(callback: CallbackQuery):
    """Показать информацию о магазине"""
    info_text = TEXTS['info'].format(manager=MANAGER_USERNAME)
    
    await callback.message.edit_text(
        info_text,
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "rules")
async def show_rules(callback: CallbackQuery):
    """Показать правила"""
    rules_text = TEXTS['rules'].format(manager=MANAGER_USERNAME)
    
    await callback.message.edit_text(
        rules_text,
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    """Показать профиль пользователя"""
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await callback.answer("❌ Пользователь не найден", show_alert=True)
        return
    
    username = user_data[2] or "Не указан"  # username
    first_name = user_data[3] or ""  # first_name
    last_name = user_data[4] or ""  # last_name
    full_name = f"{first_name} {last_name}".strip() or "Не указано"
    registration_date = user_data[5]  # registration_date
    orders_count = user_data[6]  # orders_count
    
    # Форматируем дату регистрации
    if registration_date:
        try:
            reg_date = datetime.fromisoformat(registration_date.replace('Z', '+00:00'))
            formatted_date = reg_date.strftime("%d.%m.%Y")
        except:
            formatted_date = "Неизвестно"
    else:
        formatted_date = "Неизвестно"
    
    profile_text = f"""👤 Ваш профиль

🏷 Имя: {full_name}
📱 Никнейм: @{username}
📅 Дата регистрации: {formatted_date}

📊 Статистика:
🛒 Количество заказов: {orders_count}
💰 Сумма заказов: 0₽

🔗 История заказов: В разработке
🎁 Реферальная система: В разработке"""
    
    await callback.message.edit_text(
        profile_text,
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "support")
async def show_support(callback: CallbackQuery):
    """Показать контакты поддержки"""
    support_text = f"""👥 Поддержка

По всем вопросам обращайтесь к нашему менеджеру:
@{MANAGER_USERNAME}

Мы поможем вам с:
• Получением товаров
• Техническими вопросами
• Предложениями и жалобами

Время ответа: обычно в течение 1-2 часов"""
    
    await callback.message.edit_text(
        support_text,
        reply_markup=get_support_keyboard(MANAGER_USERNAME)
    )
    await callback.answer()

@router.callback_query(F.data == "ignore")
async def ignore_callback(callback: CallbackQuery):
    """Игнорировать callback (для неактивных кнопок)"""
    await callback.answer()

# ===== АДМИН-ПАНЕЛЬ =====

@router.callback_query(F.data == "admin_stats")
async def show_admin_stats(callback: CallbackQuery):
    """Показать статистику бота"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        # Количество пользователей
        cursor = await db_conn.execute('SELECT COUNT(*) FROM users')
        users_count = (await cursor.fetchone())[0]
        
        # Количество категорий
        cursor = await db_conn.execute('SELECT COUNT(*) FROM categories')
        categories_count = (await cursor.fetchone())[0]
        
        # Количество товаров
        cursor = await db_conn.execute('SELECT COUNT(*) FROM products')
        products_count = (await cursor.fetchone())[0]
        
        # Количество заказов
        cursor = await db_conn.execute('SELECT COUNT(*) FROM orders')
        orders_count = (await cursor.fetchone())[0]
        
        # Топ товары
        cursor = await db_conn.execute('''
            SELECT p.name, COUNT(o.id) as order_count
            FROM products p
            LEFT JOIN orders o ON p.id = o.product_id
            GROUP BY p.id, p.name
            ORDER BY order_count DESC
            LIMIT 5
        ''')
        top_products = await cursor.fetchall()
    
    stats_text = f"""📊 Статистика бота

👥 Пользователей: {users_count}
📂 Категорий: {categories_count}
🎁 Товаров: {products_count}
🛒 Заказов: {orders_count}

🏆 Топ товары:"""
    
    for i, (product_name, order_count) in enumerate(top_products, 1):
        stats_text += f"\n{i}. {product_name} - {order_count} заказов"
    
    if not top_products:
        stats_text += "\nПока нет заказов"
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=get_admin_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_users")
async def show_admin_users(callback: CallbackQuery):
    """Показать информацию о пользователях"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        cursor = await db_conn.execute('''
            SELECT username, first_name, orders_count, registration_date
            FROM users
            ORDER BY registration_date DESC
            LIMIT 10
        ''')
        recent_users = await cursor.fetchall()
    
    users_text = "👥 Последние пользователи:\n\n"
    
    for username, first_name, orders_count, reg_date in recent_users:
        display_name = f"@{username}" if username else first_name or "Без имени"
        users_text += f"• {display_name} - {orders_count} заказов\n"
    
    if not recent_users:
        users_text += "Пользователей пока нет"
    
    await callback.message.edit_text(
        users_text,
        reply_markup=get_admin_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_add_category")
async def start_add_category(callback: CallbackQuery, state: FSMContext):
    """Начать добавление категории"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "➕ Добавление новой категории\n\nВведите название категории:",
        reply_markup=get_back_to_main_keyboard()
    )
    await state.set_state(AdminStates.waiting_category_name)
    await callback.answer()

@router.message(AdminStates.waiting_category_name)
async def process_category_name(message: Message, state: FSMContext):
    """Обработка названия категории"""
    await state.update_data(category_name=message.text)
    await message.answer(
        f"Название: {message.text}\n\nТеперь введите описание категории:",
        reply_markup=get_back_to_main_keyboard()
    )
    await state.set_state(AdminStates.waiting_category_description)

@router.message(AdminStates.waiting_category_description)
async def process_category_description(message: Message, state: FSMContext):
    """Обработка описания категории"""
    data = await state.get_data()
    category_name = data['category_name']
    category_description = message.text
    
    # Добавляем категорию в базу данных
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        await db_conn.execute(
            'INSERT INTO categories (name, description) VALUES (?, ?)',
            (category_name, category_description)
        )
        await db_conn.commit()
    
    await message.answer(
        f"✅ Категория добавлена!\n\nНазвание: {category_name}\nОписание: {category_description}",
        reply_markup=get_admin_keyboard()
    )
    await state.clear()

@router.callback_query(F.data == "admin_add_product")
async def start_add_product(callback: CallbackQuery, state: FSMContext):
    """Начать добавление товара"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "➕ Добавление нового товара\n\nВведите название товара:",
        reply_markup=get_back_to_main_keyboard()
    )
    await state.set_state(AdminStates.waiting_product_name)
    await callback.answer()

@router.message(AdminStates.waiting_product_name)
async def process_product_name(message: Message, state: FSMContext):
    """Обработка названия товара"""
    await state.update_data(product_name=message.text)
    await message.answer(
        f"Название: {message.text}\n\nТеперь введите описание товара:",
        reply_markup=get_back_to_main_keyboard()
    )
    await state.set_state(AdminStates.waiting_product_description)

@router.message(AdminStates.waiting_product_description)
async def process_product_description(message: Message, state: FSMContext):
    """Обработка описания товара"""
    await state.update_data(product_description=message.text)
    
    # Получаем список категорий
    categories = await db.get_categories()
    
    categories_text = "Выберите категорию для товара:\n\n"
    for i, category in enumerate(categories, 1):
        categories_text += f"{i}. {category[1]}\n"
    
    categories_text += "\nВведите номер категории:"
    
    await state.update_data(categories=categories)
    await message.answer(categories_text, reply_markup=get_back_to_main_keyboard())
    await state.set_state(AdminStates.waiting_product_category)

@router.message(AdminStates.waiting_product_category)
async def process_product_category(message: Message, state: FSMContext):
    """Обработка выбора категории товара"""
    try:
        category_index = int(message.text) - 1
        data = await state.get_data()
        categories = data['categories']
        
        if 0 <= category_index < len(categories):
            selected_category = categories[category_index]
            
            # Добавляем товар в базу данных
            async with aiosqlite.connect(DATABASE_PATH) as db_conn:
                await db_conn.execute(
                    'INSERT INTO products (name, description, category_id) VALUES (?, ?, ?)',
                    (data['product_name'], data['product_description'], selected_category[0])
                )
                await db_conn.commit()
            
            await message.answer(
                f"✅ Товар добавлен!\n\n"
                f"Название: {data['product_name']}\n"
                f"Описание: {data['product_description']}\n"
                f"Категория: {selected_category[1]}",
                reply_markup=get_admin_keyboard()
            )
            await state.clear()
        else:
            await message.answer(
                "❌ Неверный номер категории. Попробуйте еще раз:",
                reply_markup=get_back_to_main_keyboard()
            )
    except ValueError:
        await message.answer(
            "❌ Введите номер категории (число):",
            reply_markup=get_back_to_main_keyboard()
        )

@router.callback_query(F.data == "admin_delete_product")
async def show_delete_products(callback: CallbackQuery):
    """Показать список товаров для удаления"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    # Получаем все товары
    products = await db.get_all_products()
    
    if not products:
        await callback.message.edit_text(
            "📦 Товаров для удаления нет",
            reply_markup=get_admin_keyboard()
        )
        await callback.answer()
        return
    
    text = "🗑️ Выберите товар для удаления:\n\n"
    text += "⚠️ Внимание: удаление товара необратимо!"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_delete_products_keyboard(products)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("delete_product_"))
async def confirm_delete_product(callback: CallbackQuery):
    """Подтверждение удаления товара"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[2])
    
    # Получаем информацию о товаре
    product = await db.get_product(product_id)
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    # Создаем клавиатуру подтверждения
    keyboard = InlineKeyboardBuilder()
    keyboard.row(
        InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_delete_{product_id}"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="admin_delete_product")
    )
    
    text = f"⚠️ Подтвердите удаление товара:\n\n"
    text += f"📦 Товар: {product[1]}\n"
    text += f"📂 Категория: {product[5]}\n\n"
    text += f"Это действие нельзя отменить!"
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("confirm_delete_"))
async def delete_product_confirmed(callback: CallbackQuery):
    """Окончательное удаление товара"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[2])
    
    # Получаем информацию о товаре перед удалением
    product = await db.get_product(product_id)
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    product_name = product[1]
    
    # Удаляем товар из базы данных
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        # Удаляем связанные заказы
        await db_conn.execute('DELETE FROM orders WHERE product_id = ?', (product_id,))
        # Удаляем товар
        await db_conn.execute('DELETE FROM products WHERE id = ?', (product_id,))
        await db_conn.commit()
    
    await callback.message.edit_text(
        f"✅ Товар '{product_name}' успешно удален!",
        reply_markup=get_admin_keyboard()
    )
    await callback.answer()

# Обработчик для неизвестных callback'ов
@router.callback_query()
async def unknown_callback(callback: CallbackQuery):
    """Обработчик неизвестных callback'ов"""
    await callback.answer("❌ Неизвестная команда", show_alert=True)
