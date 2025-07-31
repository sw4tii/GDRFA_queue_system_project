from db.database import get_db_connection
from datetime import datetime

class QueueManager:

    def add_customer(self, name, age, service, health_issues=False):
        conn = get_db_connection()
        cursor = conn.cursor()
        checkin_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute('''
            INSERT INTO customers (name, age, service, health_issues, checkin_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, age, service, health_issues, checkin_time))

        ticket_number = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()

        return ticket_number

    def get_queues(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
                       SELECT id AS ticket, name, age, service, health_issues, checkin_time
                       FROM customers
                       ORDER BY checkin_time ASC
                   ''')
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [dict(row) for row in rows]
    
    def mark_customer_served(self, ticket):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM customers WHERE id = ?', (ticket,))
        conn.commit()
        cursor.close()
        conn.close()

