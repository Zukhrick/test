import sqlite3
import random


def init_db():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            threshold INTEGER,
            brightness INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    for _ in range(10):
        threshold = random.randint(0, 100)  # порог температуры
        brightness = random.randint(0, 100)  # яркость светодиода
        cursor.execute(
            "INSERT INTO settings (threshold, brightness) VALUES (?, ?)",
            (threshold, brightness)
        )

    conn.commit()
    conn.close()
    print("БД data.db создана и заполнена случайными числами.")


if __name__ == "__main__":
    init_db()