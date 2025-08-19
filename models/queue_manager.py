import sqlite3
from datetime import datetime

class QueueManager:
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_table()

    def create_table(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_number INTEGER,
                name TEXT,
                age INTEGER,
                service TEXT,
                health_issues INTEGER,
                center TEXT,
                checkin_time TEXT,
                status TEXT DEFAULT 'waiting'
            )
        """)
        self.conn.commit()

    def add_person(self, name, age, service, health_issues, center):
        cur = self.conn.cursor()
        # Get last ticket number for this center
        cur.execute("SELECT MAX(ticket_number) FROM queue WHERE center=?", (center,))
        last_ticket = cur.fetchone()[0] or 0
        ticket_number = last_ticket + 1

        checkin_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur.execute("""
            INSERT INTO queue (ticket_number, name, age, service, health_issues, center, checkin_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (ticket_number, name, age, service, int(health_issues), center, checkin_time))

        self.conn.commit()
        return ticket_number

    def get_queues(self, center):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT ticket_number, name, age, service, health_issues, checkin_time
            FROM queue
            WHERE center=? AND status='waiting'
            ORDER BY checkin_time
        """, (center,))
        rows = cur.fetchall()
        return [
            {
                "ticket_number": r[0],
                "name": r[1],
                "age": r[2],
                "service": r[3],
                "health_issues": bool(r[4]),
                "checkin_time": r[5]
            }
            for r in rows
        ]

    def serve_person(self, center, ticket_number):
        cur = self.conn.cursor()
        cur.execute("""
            UPDATE queue
            SET status='served'
            WHERE center=? AND ticket_number=? AND status='waiting'
        """, (center, ticket_number))
        self.conn.commit()
        return cur.rowcount > 0
