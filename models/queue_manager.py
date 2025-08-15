from db.database import get_db_connection
from datetime import datetime
import threading

class QueueManager:
    """
    Class: QueueManager
    Purpose: Manages customer queues and database interactions for service centers
    Attributes:
      - db_path: Path to SQLite database
      - allowed_centers: Valid service centers (MVP: single center)
      - locks: Per-center threading locks for concurrency control
    """

    def __init__(self, db_path):
        """
        Method: __init__
        Purpose: Initialize queue manager with database connection
        Params:
          - db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.allowed_centers = [f"center{i}" for i in range(1, 81)]
        self.locks = {center: threading.Lock() for center in self.allowed_centers}

    def is_valid_center(self, center):
        return center in self.allowed_centers
    
    def get_center_table(self, center):
        if not self.is_valid_center(center):
            raise ValueError("Invalid center")
        
        table_name = f"customers_{center}"
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f'''
            CREATE TABLE IF NOT EXISTS {table_name} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                service TEXT NOT NULL,
                health_issues BOOLEAN NOT NULL,
                checkin_time TEXT NOT NULL,
                ticket_number INTEGER NOT NULL,
                center TEXT NOT NULL,
                assigned_counter TEXT,
                status TEXT DEFAULT 'waiting'
            )
        ''')

        conn.commit()
        cursor.close()
        conn.close()
        return table_name

    def add_customer(self, name, age, service, health_issues, center):
        table_name = self.get_center_table(center)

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

            # Assign counter immediately if priority
            assigned_counter = None
            if health_issues or age >= 65:
                assigned_counter = "Counter 1"  # Placeholder — could be assigned dynamically later

            cursor.execute(f'''
                INSERT INTO {table_name} (
                    name, age, service, health_issues, checkin_time,
                    ticket_number, center, assigned_counter, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, age, service, health_issues, checkin_time,
                  ticket_number, center, assigned_counter, 'waiting'))

            conn.commit()
            cursor.close()
            conn.close()

        return ticket_number

    def get_queues(self, center):
        table_name = self.get_center_table(center)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f'''
            SELECT id, ticket_number AS ticket, name, age, service, health_issues, checkin_time
            FROM {table_name}
            ORDER BY checkin_time ASC
        ''')
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [dict(row) for row in rows]
    
    def mark_customer_as_served(self, ticket, center):
        table_name = self.get_center_table(center)
        conn = get_db_connection()
        cursor = conn.cursor()

        # Update status only if the customer is in progress
        cursor.execute(f'''
            UPDATE {table_name}
            SET status = 'served'
            WHERE ticket_number = ? AND center = ? AND status = 'in_progress'
        ''', (ticket, center))

        conn.commit()
        cursor.close()
        conn.close()

    def call_next_customer(self, counter_name, center):
        table_name = self.get_center_table(center)
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if this counter is already serving a customer
        cursor.execute(f'''
            SELECT ticket_number, name
            FROM {table_name}
            WHERE assigned_counter = ?
            AND center = ?
            AND status = 'in_progress'
            LIMIT 1
        ''', (counter_name, center))
        active_customer = cursor.fetchone()

        if active_customer:
            conn.close()
            return {"error": f"Counter {counter_name} is already serving customer {active_customer['name']} with ticket {active_customer['ticket_number']}"}

        # Only fetch customers who are waiting and not assigned to any counter
        cursor.execute(f'''
            SELECT id, ticket_number, name
            FROM {table_name}
            WHERE center = ?
            AND status = 'waiting'
            AND assigned_counter IS NULL
            ORDER BY checkin_time ASC
            LIMIT 1
        ''')
        customer = cursor.fetchone()

        if not customer:
            conn.close()
            return None
        
        # Assign the counter
        cursor.execute(f'''
            UPDATE {table_name}
            SET assigned_counter = ?, status = 'in_progress'
            WHERE id = ?
        ''', (counter_name, customer['id']))
        
        conn.commit()
        cursor.close()
        conn.close()

        return {
            "id": customer['id'],
            "ticket_number": customer['ticket_number'],
            "name": customer['name']
        }
    
    def check_current_customer(self, counter_name, center):
        table_name = self.get_center_table(center)
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(f'''
            SELECT ticket_number, name, status
            FROM {table_name}
            WHERE assigned_counter = ?
            AND center = ?
            AND status = 'in_progress'
            LIMIT 1
        ''', (counter_name, center))
        
        customer = cursor.fetchone()
        cursor.close()
        conn.close()

        if not customer:
            return None

        return {
            "ticket_number": customer["ticket_number"],
            "name": customer["name"],
            "status": customer["status"]
        }
