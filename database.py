import aiosqlite
import asyncio
from datetime import datetime
from config import DATABASE_PATH

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH
    
    async def init_db(self):
        """Инициализация базы данных и создание таблиц"""
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    orders_count INTEGER DEFAULT 0
                )
            ''')
            
            # Таблица категорий
            await db.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    emoji TEXT DEFAULT '📦',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица товаров
            await db.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    category_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')
            
            # Таблица заказов (для статистики)
            await db.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    product_id INTEGER,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
            
            await db.commit()
            
            # Добавляем начальные данные
            await self._add_initial_data(db)
    
    async def _add_initial_data(self, db):
        """Добавление начальных категорий и товаров"""
        # Проверяем, есть ли уже данные
        cursor = await db.execute('SELECT COUNT(*) FROM categories')
        count = await cursor.fetchone()
        
        if count[0] == 0:  # Если категорий нет, добавляем начальные данные
            # Добавляем категории
            categories = [
                ('🎮 Игры', """🕹️ В эту категорию входят: RTS, Actions, MOBA, Roguelike, песочницы, симуляторы и т.д.

📄 Для полного просмотра списка всех игр, которые есть в наличии в боте, нажмите в меню бота: "📋 Список"

💬 Если нету игры, которую ты хочешь, пиши в лс - @Piratex_Manager"""),
                ('📱 Приложения', """📸 В эту категорию входят: Фоторедакторы, видеоредакторы, инструменты для создания музыки, самообразования и т.д.

📄 Для полного просмотра списка всех игр, которые есть в наличии в боте, нажмите в меню бота: "📋 Список"

💬 Если нету игры, которую ты хочешь, пиши в лс - @Piratex_Manager"""),
                ('🍎 Личный Apple ID', """❔ В этой категории вы можете приобрести свой личный аккаунт Apple ID

📄 Вы покупаете доступ навсегда и сможете им пользоваться в любое удобное время 

💬 Если возникли сложности, то напиши нам - @Piratex_Manager""")
            ]
            
            for name, description in categories:
                await db.execute(
                    'INSERT INTO categories (name, description) VALUES (?, ?)',
                    (name, description)
                )
            
            # Добавляем товары
            products = [
                # Игры (category_id = 1)
                ('Minecraft', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке игр
🎁 ┃ Бонус в виде дополнительных платных игр

┏ Информация:

🔰 ┃ Продаём только лицензионные версии игр
🌍 ┃ Для установки игр НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, игры остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 1),
                ('Among Us', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке игр
🎁 ┃ Бонус в виде дополнительных платных игр

┏ Информация:

🔰 ┃ Продаём только лицензионные версии игр
🌍 ┃ Для установки игр НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, игры остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 1),
                ('Roblox', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке игр
🎁 ┃ Бонус в виде дополнительных платных игр

┏ Информация:

🔰 ┃ Продаём только лицензионные версии игр
🌍 ┃ Для установки игр НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, игры остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 1),
                ('Call of Duty Mobile', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке игр
🎁 ┃ Бонус в виде дополнительных платных игр

┏ Информация:

🔰 ┃ Продаём только лицензионные версии игр
🌍 ┃ Для установки игр НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, игры остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 1),
                
                # Приложения (category_id = 2)
                ('Spotify Premium', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке приложений
🎁 ┃ Бонус в виде дополнительных платных приложений

┏ Информация:

🔰 ┃ Продаём только лицензионные версии приложений
🌍 ┃ Для установки приложений НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, приложения остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 2),
                ('Netflix', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке приложений
🎁 ┃ Бонус в виде дополнительных платных приложений

┏ Информация:

🔰 ┃ Продаём только лицензионные версии приложений
🌍 ┃ Для установки приложений НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, приложения остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 2),
                ('Adobe Photoshop', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке приложений
🎁 ┃ Бонус в виде дополнительных платных приложений

┏ Информация:

🔰 ┃ Продаём только лицензионные версии приложений
🌍 ┃ Для установки приложений НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, приложения остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 2),
                ('Microsoft Office', """┏ После покупки вы получите:

✏️ ┃ Apple ID + Пароль
📝 ┃ Инструкцию по входу и установке приложений
🎁 ┃ Бонус в виде дополнительных платных приложений

┏ Информация:

🔰 ┃ Продаём только лицензионные версии приложений
🌍 ┃ Для установки приложений НЕ требуется менять регион аккаунта или IP
👍 ┃ Аккаунт передаётся в пользование на 24 часа, приложения остаются навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 2),
                
                # Личный Apple ID (category_id = 3)
                ('Apple ID США 🇺🇸', """┏ После покупки вы получите:

✏️ ┃ Apple ID (регион США 🇺🇸) + Пароль + Контрольные вопросы + Дата рождения
📝 ┃ Инструкцию по использованию данного аккаунта
🗝️ ┃ Полный доступ к аккаунту навсегда

┏ Информация:
🔰 ┃ Аккаунт активирован в iCloud и полностью безопасен для использования App Store
🌍 ┃ Вы можете сменить на аккаунте регион на любую страну мира
👍 ┃ Аккаунт передаётся к вам в пользование навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 3),
                ('Apple ID Россия 🇷🇺', """┏ После покупки вы получите:

✏️ ┃ Apple ID (регион Россия 🇷🇺) + Пароль + Контрольные вопросы + Дата рождения
📝 ┃ Инструкцию по использованию данного аккаунта
🗝️ ┃ Полный доступ к аккаунту навсегда

┏ Информация:
🔰 ┃ Аккаунт активирован в iCloud и полностью безопасен для использования App Store
🌍 ┃ Вы можете сменить на аккаунте регион на любую страну мира
👍 ┃ Аккаунт передаётся к вам в пользование навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 3),
                ('Apple ID Турция 🇹🇷', """┏ После покупки вы получите:

✏️ ┃ Apple ID (регион Турция 🇹🇷) + Пароль + Контрольные вопросы + Дата рождения
📝 ┃ Инструкцию по использованию данного аккаунта
🗝️ ┃ Полный доступ к аккаунту навсегда

┏ Информация:
🔰 ┃ Аккаунт активирован в iCloud и полностью безопасен для использования App Store
🌍 ┃ Вы можете сменить на аккаунте регион на любую страну мира
👍 ┃ Аккаунт передаётся к вам в пользование навсегда

🛠️ Если возникнут сложности, то вы всегда можете обратиться к нам в поддержку""", 3)
            ]
            
            for name, description, category_id in products:
                await db.execute(
                    'INSERT INTO products (name, description, category_id) VALUES (?, ?, ?)',
                    (name, description, category_id)
                )
            
            await db.commit()
    
    async def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT OR IGNORE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name))
            await db.commit()
    
    async def get_user(self, user_id: int):
        """Получение информации о пользователе"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT * FROM users WHERE user_id = ?', (user_id,)
            )
            return await cursor.fetchone()
    
    async def get_categories(self):
        """Получение всех категорий"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('SELECT * FROM categories ORDER BY id')
            return await cursor.fetchall()
    
    async def get_category(self, category_id: int):
        """Получение категории по ID"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT * FROM categories WHERE id = ?', (category_id,)
            )
            return await cursor.fetchone()
    
    async def get_products_by_category(self, category_id: int):
        """Получение товаров по категории"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT * FROM products WHERE category_id = ? ORDER BY id',
                (category_id,)
            )
            return await cursor.fetchall()
    
    async def get_product(self, product_id: int):
        """Получение товара по ID"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT p.*, c.name as category_name FROM products p '
                'JOIN categories c ON p.category_id = c.id '
                'WHERE p.id = ?', (product_id,)
            )
            return await cursor.fetchone()
    
    async def get_all_products(self):
        """Получение всех товаров с категориями"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT p.*, c.name as category_name 
                FROM products p 
                JOIN categories c ON p.category_id = c.id 
                ORDER BY c.id, p.id
            ''')
            return await cursor.fetchall()
    
    async def add_order(self, user_id: int, product_id: int):
        """Добавление заказа и увеличение счетчика заказов пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            # Добавляем заказ
            await db.execute(
                'INSERT INTO orders (user_id, product_id) VALUES (?, ?)',
                (user_id, product_id)
            )
            
            # Увеличиваем счетчик заказов пользователя
            await db.execute(
                'UPDATE users SET orders_count = orders_count + 1 WHERE user_id = ?',
                (user_id,)
            )
            
            await db.commit()
    
    async def get_user_orders_count(self, user_id: int):
        """Получение количества заказов пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT orders_count FROM users WHERE user_id = ?', (user_id,)
            )
            result = await cursor.fetchone()
            return result[0] if result else 0

# Создаем экземпляр базы данных
db = Database()
