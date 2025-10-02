"""
Скрипт для очистки только таблицы пользователей
"""
import sqlite3
import os

DATABASE_PATH = 'bot_database.db'

def clear_users():
    """Очистить только таблицу пользователей"""
    if not os.path.exists(DATABASE_PATH):
        print("База данных не найдена!")
        return
    
    print("Очистка таблицы пользователей...")
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Сначала очищаем таблицу заказов (так как она ссылается на пользователей)
        cursor.execute('DELETE FROM orders')
        print("Очищена таблица заказов")
        
        # Затем очищаем таблицу пользователей
        cursor.execute('DELETE FROM users')
        print("Очищена таблица пользователей")
        
        # Сбрасываем автоинкремент для пользователей
        cursor.execute('DELETE FROM sqlite_sequence WHERE name="users"')
        cursor.execute('DELETE FROM sqlite_sequence WHERE name="orders"')
        
        conn.commit()
        print("База пользователей успешно очищена!")
        
        # Показываем статистику
        cursor.execute('SELECT COUNT(*) FROM users')
        users_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM orders')
        orders_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM categories')
        categories_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM products')
        products_count = cursor.fetchone()[0]
        
        print(f"\nСтатистика после очистки:")
        print(f"Пользователей: {users_count}")
        print(f"Заказов: {orders_count}")
        print(f"Категорий: {categories_count}")
        print(f"Товаров: {products_count}")
        
    except Exception as e:
        print(f"Ошибка при очистке: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    clear_users()
