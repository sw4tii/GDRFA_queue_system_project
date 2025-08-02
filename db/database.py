import sqlite3


def get_db_connection():
    conn = sqlite3.connect('queue.db')
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT NULL,
                   age INTEGER NOT NULL,
                   service TEXT NOT NULL,
                   health_issues BOOLEAN NOT NULL,
                   checkin_time TEXT NOT NULL,
                   ticket_number INTEGER NOT NULL,
                   center TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    cursor.close()
    conn.close()