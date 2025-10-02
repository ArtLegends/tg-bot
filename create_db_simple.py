"""
Простой скрипт для создания базы данных без async
"""
import sqlite3
import os

DATABASE_PATH = 'bot_database.db'

def create_database():
    """Создать базу данных с начальными данными"""
    print("Создание базы данных...")
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Создаем таблицы
        cursor.execute('''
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                emoji TEXT DEFAULT '📦',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                category_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_id INTEGER,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # Проверяем, есть ли уже данные
        cursor.execute('SELECT COUNT(*) FROM categories')
        count = cursor.fetchone()[0]
        
        if count == 0:
            print("Добавление начальных данных...")
            
            # Добавляем категории с новыми описаниями
            categories = [
                ('🎮 Игры', 'В эту категорию входят: RTS, Actions, MOBA, Roguelike, песочницы, симуляторы и т.д.\n\nДля полного просмотра списка всех игр, которые есть в наличии в боте, нажмите в меню бота: "Список"\n\nЕсли нету игры, которую ты хочешь, пиши в лс - @Piratex_Manager'),
                ('📱 Приложения', 'В эту категорию входят: Фоторедакторы, видеоредакторы, инструменты для создания музыки, самообразования и т.д.\n\nДля полного просмотра списка всех игр, которые есть в наличии в боте, нажмите в меню бота: "Список"\n\nЕсли нету игры, которую ты хочешь, пиши в лс - @Piratex_Manager'),
                ('🍎 Личный Apple ID', 'В этой категории вы можете приобрести свой личный аккаунт Apple ID\n\nВы покупаете доступ навсегда и сможете им пользоваться в любое удобное время\n\nЕсли возникли сложности, то напиши нам - @Piratex_Manager')
            ]
            
            for name, description in categories:
                cursor.execute(
                    'INSERT INTO categories (name, description) VALUES (?, ?)',
                    (name, description)
                )
            
            # Добавляем товары с новыми описаниями
            game_description = 'После покупки вы получите:\n\nApple ID + Пароль\nИнструкцию по входу и установке игр\nБонус в виде дополнительных платных игр\n\nИнформация:\n\nПродаём только лицензионные версии игр\nДля установки игр НЕ требуется менять регион аккаунта или IP\nАккаунт передаётся в пользование на 24 часа, игры остаются навсегда\n\nЕсли возникнут сложности, то вы всегда можете обратиться к нам в поддержку'
            
            app_description = 'После покупки вы получите:\n\nApple ID + Пароль\nИнструкцию по входу и установке приложений\nБонус в виде дополнительных платных приложений\n\nИнформация:\n\nПродаём только лицензионные версии приложений\nДля установки приложений НЕ требуется менять регион аккаунта или IP\nАккаунт передаётся в пользование на 24 часа, приложения остаются навсегда\n\nЕсли возникнут сложности, то вы всегда можете обратиться к нам в поддержку'
            
            products = [
                # Игры (category_id = 1)
                ('Minecraft', game_description, 1),
                ('Among Us', game_description, 1),
                ('Roblox', game_description, 1),
                ('Call of Duty Mobile', game_description, 1),
                
                # Приложения (category_id = 2)
                ('Spotify Premium', app_description, 2),
                ('Netflix', app_description, 2),
                ('Adobe Photoshop', app_description, 2),
                ('Microsoft Office', app_description, 2),
                
                # Личный Apple ID (category_id = 3)
                ('Apple ID США', 'После покупки вы получите:\n\nApple ID (регион США) + Пароль + Контрольные вопросы + Дата рождения\nИнструкцию по использованию данного аккаунта\nПолный доступ к аккаунту навсегда\n\nИнформация:\nАккаунт активирован в iCloud и полностью безопасен для использования App Store\nВы можете сменить на аккаунте регион на любую страну мира\nАккаунт передаётся к вам в пользование навсегда\n\nЕсли возникнут сложности, то вы всегда можете обратиться к нам в поддержку', 3),
                ('Apple ID Россия', 'После покупки вы получите:\n\nApple ID (регион Россия) + Пароль + Контрольные вопросы + Дата рождения\nИнструкцию по использованию данного аккаунта\nПолный доступ к аккаунту навсегда\n\nИнформация:\nАккаунт активирован в iCloud и полностью безопасен для использования App Store\nВы можете сменить на аккаунте регион на любую страну мира\nАккаунт передаётся к вам в пользование навсегда\n\nЕсли возникнут сложности, то вы всегда можете обратиться к нам в поддержку', 3),
                ('Apple ID Турция', 'После покупки вы получите:\n\nApple ID (регион Турция) + Пароль + Контрольные вопросы + Дата рождения\nИнструкцию по использованию данного аккаунта\nПолный доступ к аккаунту навсегда\n\nИнформация:\nАккаунт активирован в iCloud и полностью безопасен для использования App Store\nВы можете сменить на аккаунте регион на любую страну мира\nАккаунт передаётся к вам в пользование навсегда\n\nЕсли возникнут сложности, то вы всегда можете обратиться к нам в поддержку', 3)
            ]
            
            for name, description, category_id in products:
                cursor.execute(
                    'INSERT INTO products (name, description, category_id) VALUES (?, ?, ?)',
                    (name, description, category_id)
                )
            
            conn.commit()
            print("База данных создана с обновленными описаниями!")
        else:
            print("База данных уже существует")
        
    except Exception as e:
        print(f"Ошибка при создании базы данных: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    create_database()
