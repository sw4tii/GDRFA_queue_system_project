from db.database import get_db_connection
from datetime import datetime
import threading

class QueueManager:

    def __init__(self, db_path):
        self.db_path = db_path
        self.allowed_centers = ["center1", "center2", "center3"]
        self.locks = {center: threading.Lock() for center in self.allowed_centers}

    def is_valid_center(self, center):
        return center in self.allowed_centers

    def add_customer(self, name, age, service, health_issues, center):
        if center not in self.locks:
            raise ValueError("Invalid center")

        with self.locks[center]:  # Lock per center
            conn = get_db_connection()
            cursor = conn.cursor()
            checkin_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Get max ticket number (safe inside the lock)
            cursor.execute('SELECT MAX(ticket_number) FROM customers WHERE center = ?', (center,))
            max_ticket = cursor.fetchone()[0]
            ticket_number = (max_ticket or 0) + 1

            cursor.execute('''
                INSERT INTO customers (name, age, service, health_issues, checkin_time, ticket_number, center)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, age, service, health_issues, checkin_time, ticket_number, center))

            conn.commit()
            cursor.close()
            conn.close()

        return ticket_number


    def get_queues(self, center):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ticket_number AS ticket, name, age, service, health_issues, checkin_time
            FROM customers
            WHERE center = ?
            ORDER BY checkin_time ASC
        ''', (center,))
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [dict(row) for row in rows]
    
    def mark_customer_served(self, ticket, center):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM customers WHERE ticket_number = ? AND center = ?',
            (ticket, center)
        )
        conn.commit()
        cursor.close()
        conn.close()
