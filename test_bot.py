"""
Простой тест для проверки работы бота
"""
import asyncio
from database import db

async def test_database():
    """Тестируем подключение к базе данных"""
    print("🔍 Тестируем базу данных...")
    
    try:
        await db.init_db()
        print("✅ База данных инициализирована")
        
        # Проверяем категории
        categories = await db.get_categories()
        print(f"📂 Найдено категорий: {len(categories)}")
        
        # Проверяем товары
        products = await db.get_all_products()
        print(f"🎁 Найдено товаров: {len(products)}")
        
        print("✅ База данных работает корректно!")
        
    except Exception as e:
        print(f"❌ Ошибка базы данных: {e}")

async def test_config():
    """Тестируем конфигурацию"""
    print("🔍 Тестируем конфигурацию...")
    
    from config import BOT_TOKEN, MANAGER_USERNAME, ADMIN_IDS
    
    if BOT_TOKEN and len(BOT_TOKEN) > 10:
        print("✅ BOT_TOKEN настроен")
    else:
        print("❌ BOT_TOKEN не настроен или неверный")
    
    if MANAGER_USERNAME:
        print(f"✅ MANAGER_USERNAME: @{MANAGER_USERNAME}")
    else:
        print("❌ MANAGER_USERNAME не настроен")
    
    if ADMIN_IDS and len(ADMIN_IDS) > 0:
        print(f"✅ ADMIN_IDS: {ADMIN_IDS}")
    else:
        print("❌ ADMIN_IDS не настроены")

async def main():
    print("🤖 Тестирование бота...\n")
    
    await test_config()
    print()
    await test_database()
    
    print("\n🎉 Тестирование завершено!")
    print("Теперь можете запускать бота командой: python main.py")

if __name__ == "__main__":
    asyncio.run(main())
