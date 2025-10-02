"""
Примеры использования API базы данных для ручного управления товарами
"""

import asyncio
from database import db

async def add_sample_data():
    """Добавить примеры товаров в базу данных"""
    await db.init_db()
    
    # Добавляем дополнительные категории
    import aiosqlite
    from config import DATABASE_PATH
    
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        # Проверяем, есть ли уже дополнительные категории
        cursor = await db_conn.execute('SELECT COUNT(*) FROM categories WHERE id > 3')
        count = (await cursor.fetchone())[0]
        
        if count == 0:
            # Добавляем новые категории
            new_categories = [
                ('🎵 Музыка', 'Музыкальные сервисы и приложения'),
                ('🎬 Видео', 'Видео сервисы и редакторы'),
                ('📚 Образование', 'Образовательные приложения и курсы'),
                ('🏃 Здоровье', 'Фитнес и здоровье приложения')
            ]
            
            for name, description in new_categories:
                await db_conn.execute(
                    'INSERT INTO categories (name, description) VALUES (?, ?)',
                    (name, description)
                )
            
            # Добавляем товары для новых категорий
            new_products = [
                # Музыка (category_id = 4)
                ('Apple Music', 'Музыкальный стриминговый сервис от Apple', 4),
                ('YouTube Music', 'Музыкальный сервис от Google', 4),
                ('SoundCloud Pro', 'Платформа для музыкантов и подкастеров', 4),
                
                # Видео (category_id = 5)
                ('YouTube Premium', 'YouTube без рекламы с дополнительными функциями', 5),
                ('Disney+', 'Стриминговый сервис Disney', 5),
                ('HBO Max', 'Премиум контент от HBO', 5),
                
                # Образование (category_id = 6)
                ('Duolingo Plus', 'Изучение языков без ограничений', 6),
                ('Coursera Plus', 'Доступ к курсам ведущих университетов', 6),
                ('MasterClass', 'Курсы от экспертов мирового уровня', 6),
                
                # Здоровье (category_id = 7)
                ('Nike Training Club', 'Тренировки от Nike', 7),
                ('MyFitnessPal Premium', 'Трекер питания и тренировок', 7),
                ('Headspace', 'Медитация и осознанность', 7)
            ]
            
            for name, description, category_id in new_products:
                await db_conn.execute(
                    'INSERT INTO products (name, description, category_id) VALUES (?, ?, ?)',
                    (name, description, category_id)
                )
            
            await db_conn.commit()
            print("✅ Дополнительные данные добавлены!")
        else:
            print("ℹ️ Дополнительные данные уже существуют")

async def show_all_data():
    """Показать все данные из базы"""
    await db.init_db()
    
    print("📂 КАТЕГОРИИ:")
    categories = await db.get_categories()
    for cat in categories:
        print(f"  {cat[0]}. {cat[1]} - {cat[2]}")
    
    print("\n🎁 ТОВАРЫ:")
    products = await db.get_all_products()
    current_category = None
    for prod in products:
        if prod[5] != current_category:  # category_name
            current_category = prod[5]
            print(f"\n  📂 {current_category}:")
        print(f"    {prod[0]}. {prod[1]} - {prod[2]}")

async def clear_orders():
    """Очистить все заказы (для тестирования)"""
    import aiosqlite
    from config import DATABASE_PATH
    
    async with aiosqlite.connect(DATABASE_PATH) as db_conn:
        await db_conn.execute('DELETE FROM orders')
        await db_conn.execute('UPDATE users SET orders_count = 0')
        await db_conn.commit()
    
    print("✅ Все заказы очищены!")

async def add_test_user():
    """Добавить тестового пользователя"""
    await db.add_user(
        user_id=123456789,
        username="test_user",
        first_name="Тестовый",
        last_name="Пользователь"
    )
    print("✅ Тестовый пользователь добавлен!")

if __name__ == "__main__":
    print("Выберите действие:")
    print("1. Добавить дополнительные данные")
    print("2. Показать все данные")
    print("3. Очистить заказы")
    print("4. Добавить тестового пользователя")
    
    choice = input("Введите номер (1-4): ")
    
    if choice == "1":
        asyncio.run(add_sample_data())
    elif choice == "2":
        asyncio.run(show_all_data())
    elif choice == "3":
        asyncio.run(clear_orders())
    elif choice == "4":
        asyncio.run(add_test_user())
    else:
        print("❌ Неверный выбор!")
