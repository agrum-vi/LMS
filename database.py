# -*- coding: utf-8 -*-
import sqlite3
from datetime import datetime

# Имя файла базы данных
DB_NAME = "eduguard.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        
        # Таблица студентов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                photo_path TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица логов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        ''')

def add_student(name, photo_path):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (name, photo_path) VALUES (?, ?)", (name, photo_path))
        conn.commit()
        print(f"[SUCCESS] Student {name} added.")

# Запуск инициализации при старте
if __name__ == "__main__":
    init_db()