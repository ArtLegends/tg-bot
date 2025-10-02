from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

def get_main_menu():
    """Главное меню бота (обычные кнопки)"""
    keyboard = ReplyKeyboardBuilder()
    
    keyboard.row(
        KeyboardButton(text="💬 Товары"),
        KeyboardButton(text="📋 Список")
    )
    keyboard.row(
        KeyboardButton(text="ℹ️ Информация"),
        KeyboardButton(text="📃 Правила")
    )
    keyboard.row(
        KeyboardButton(text="👤 Профиль"),
        KeyboardButton(text="👥 Поддержка")
    )
    
    return keyboard.as_markup(resize_keyboard=True)

def get_categories_keyboard(categories):
    """Клавиатура с категориями"""
    keyboard = InlineKeyboardBuilder()
    
    for category in categories:
        keyboard.row(
            InlineKeyboardButton(
                text=category[1],  # name
                callback_data=f"category_{category[0]}"  # id
            )
        )
    
    keyboard.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_products_keyboard(products, category_id):
    """Клавиатура с товарами категории"""
    keyboard = InlineKeyboardBuilder()
    
    for product in products:
        keyboard.row(
            InlineKeyboardButton(
                text=product[1],  # name
                callback_data=f"product_{product[0]}"  # id
            )
        )
    
    keyboard.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="categories"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_product_keyboard(product_id, category_id):
    """Клавиатура для страницы товара"""
    keyboard = InlineKeyboardBuilder()
    
    keyboard.row(
        InlineKeyboardButton(text="🎁 Получить", callback_data=f"get_{product_id}")
    )
    keyboard.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data=f"category_{category_id}"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_all_products_keyboard(products_by_category):
    """Клавиатура для страницы всех товаров"""
    keyboard = InlineKeyboardBuilder()
    
    for category_name, products in products_by_category.items():
        # Добавляем заголовок категории (неактивная кнопка)
        keyboard.row(
            InlineKeyboardButton(text=f"📂 {category_name}", callback_data="ignore")
        )
        
        # Добавляем товары категории
        for product in products:
            keyboard.row(
                InlineKeyboardButton(
                    text=f"  • {product[1]}",  # name с отступом
                    callback_data=f"product_{product[0]}"  # id
                )
            )
    
    keyboard.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_back_to_main_keyboard():
    """Простая клавиатура с кнопкой возврата в главное меню"""
    keyboard = InlineKeyboardBuilder()
    keyboard.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    return keyboard.as_markup()

def get_main_menu_reply_button():
    """Кнопка главного меню для ReplyKeyboard"""
    keyboard = ReplyKeyboardBuilder()
    keyboard.row(KeyboardButton(text="🏠 Главное меню"))
    return keyboard.as_markup(resize_keyboard=True)

def get_support_keyboard(manager_username):
    """Клавиатура для страницы поддержки"""
    keyboard = InlineKeyboardBuilder()
    
    keyboard.row(
        InlineKeyboardButton(
            text="💬 Написать менеджеру", 
            url=f"https://t.me/{manager_username}"
        )
    )
    keyboard.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_admin_keyboard():
    """Клавиатура для админ-панели"""
    keyboard = InlineKeyboardBuilder()
    
    keyboard.row(
        InlineKeyboardButton(text="➕ Добавить категорию", callback_data="admin_add_category"),
        InlineKeyboardButton(text="➕ Добавить товар", callback_data="admin_add_product")
    )
    keyboard.row(
        InlineKeyboardButton(text="🗑️ Удалить товар", callback_data="admin_delete_product"),
        InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")
    )
    keyboard.row(
        InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()

def get_delete_products_keyboard(products):
    """Клавиатура для выбора товара для удаления"""
    keyboard = InlineKeyboardBuilder()
    
    for product in products:
        keyboard.row(
            InlineKeyboardButton(
                text=f"🗑️ {product[1]}",  # name
                callback_data=f"delete_product_{product[0]}"  # id
            )
        )
    
    keyboard.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="admin_stats"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return keyboard.as_markup()
