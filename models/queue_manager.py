import sqlite3
from datetime import datetime
from flask_babel import gettext as _

class QueueManager:
    # Define your valid centers here
    # Internal names are snake_case for consistency.
    VALID_CENTERS = [
        "al_barsha", "amer_center_-_al_twar", "airport_t3", "dubai_festival_city", "al_twar_2"
    ]

    # Map services to the centers that offer them
    SERVICE_CENTERS = {
        # Services and their center lists are in alphabetical order for clarity.
        "Cross-Agency Assistance": ["al_barsha", "amer_center_-_al_twar", "al_twar_2"],
        "Document Typing": ["amer_center_-_al_twar", "al_twar_2"],
        "Emirates ID Guidance": ["al_barsha", "amer_center_-_al_twar", "dubai_festival_city", "al_twar_2"],
        "Entry Permits": ["amer_center_-_al_twar", "airport_t3"],
        "Fine Inquiries": ["amer_center_-_al_twar", "dubai_festival_city", "al_twar_2"],
        "Golden Visa Services": ["amer_center_-_al_twar", "airport_t3"],
        "Medical Fitness Applications": ["al_barsha", "amer_center_-_al_twar"],
        "Residency Permits": ["al_barsha", "amer_center_-_al_twar", "airport_t3", "al_twar_2"],
        "Visa Services": ["al_barsha", "amer_center_-_al_twar", "airport_t3", "dubai_festival_city", "al_twar_2"],
        "Visa Status Check": ["al_barsha", "amer_center_-_al_twar", "airport_t3", "dubai_festival_city", "al_twar_2"],
    }

    def _get_translatable_strings(self):
        """
        This is a dummy function that is never called.
        Its only purpose is to hold strings that need to be extracted for translation,
        but are generated dynamically elsewhere in the code.
        """
        # Center Names
        _("Al Barsha")
        _("Amer Center - Al Twar")
        _("Airport T3")
        _("Dubai Festival City")
        _("Al Twar 2")

        # Service Names (already handled in checkin.html, but good to have here too)
        for service in self.SERVICE_CENTERS:
            _(service)

        return False

    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_table()

    def get_all_services(self):
        """Returns a list of all available services."""
        return list(self.SERVICE_CENTERS.keys())

    def get_centers_for_service(self, service):
        """Returns a list of centers that offer a specific service."""
        return self.SERVICE_CENTERS.get(service, [])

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
        # Get last ticket number for this center for today, so it resets daily.
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute(
            "SELECT MAX(ticket_number) FROM queue WHERE center=? AND date(checkin_time) = ?",
            (center, today_str),
        )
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
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute("""
            SELECT ticket_number, name, age, service, health_issues, checkin_time
            FROM queue
            WHERE center=? AND status='waiting' AND date(checkin_time) = ?
            ORDER BY health_issues DESC, age DESC, checkin_time
        """, (center, today_str))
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
    
    def get_customer_position(self, center, ticket_number):
        """Returns the position of a customer in the waiting queue, or their status."""
        cur = self.conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")

        # Use a window function to find the position directly in the database.
        # This is more efficient and robust than fetching the entire queue.
        cur.execute("""
            WITH ranked_queue AS (
                SELECT
                    ticket_number,
                    ROW_NUMBER() OVER (ORDER BY health_issues DESC, age DESC, checkin_time ASC) as position
                FROM
                    queue
                WHERE
                    center = ? AND
                    status = 'waiting' AND
                    date(checkin_time) = ?
            )
            SELECT position FROM ranked_queue WHERE ticket_number = ?
        """, (center, today_str, ticket_number))
        
        result = cur.fetchone()
        if result:
            return result[0]

        # If not in waiting queue, check their current status
        cur.execute(
            "SELECT status FROM queue WHERE center=? AND ticket_number=? AND date(checkin_time) = ?",
            (center, ticket_number, today_str)
        )
        result = cur.fetchone()
        if result:
            status = result[0]
            if status.startswith('serving_at_'):
                return "serving"
            if status == 'served':
                return "served"

        return "not_found"

    def get_customer_details(self, center, ticket_number):
        """Returns details for a specific customer ticket for today."""

        cur = self.conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute(
            """
            SELECT name, service
            FROM queue
            WHERE center=? AND ticket_number=? AND date(checkin_time) = ?
            """,
            (center, ticket_number, today_str)
        )
        result = cur.fetchone()
        if result:
            return {"name": result[0], "service": result[1]}
        return None

    def get_now_serving(self, center):
        """
        Returns the ticket number of a customer currently being served.
        If multiple are serving, returns the one with the lowest ticket number for today.
        """
        cur = self.conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute("""
            SELECT MIN(ticket_number)
            FROM queue
            WHERE center=? AND status LIKE 'serving_at_%' AND date(checkin_time) = ?
        """, (center, today_str))
        result = cur.fetchone()
        return result[0] if result and result[0] is not None else None

    def is_valid_center(self, center):
        """Checks if the provided center is valid."""
        return center in self.VALID_CENTERS

    def mark_customer_as_served(self, ticket_number, center):
        """Marks a customer who is being served as 'served'."""
        cur = self.conn.cursor()
        cur.execute("""
            UPDATE queue
            SET status='served'
            WHERE center=? AND ticket_number=? AND status LIKE 'serving_at_%'
                """, (center, ticket_number))
        self.conn.commit()
        return cur.rowcount > 0

    def serve_from_queue(self, center, ticket_number):
        """Marks a customer from the waiting queue as 'served' without re-numbering."""
        cur = self.conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")

        try:
            # Mark the customer as served. This is for serving directly from the 'waiting' list.
            cur.execute("""
                UPDATE queue
                SET status='served'
                WHERE center=? AND ticket_number=? AND status='waiting' AND date(checkin_time) = ?
            """, (center, ticket_number, today_str))

            updated_rows = cur.rowcount
            self.conn.commit()
            return updated_rows > 0
        except sqlite3.Error as e:
            self.conn.rollback()
            print(f"Database error in serve_from_queue: {e}")
            return False

    def call_next_customer(self, counter_name, center):


        """
        Finds the next customer in the queue, marks them as 'serving',
        and returns their details.
        Priority is given to people with health issues, then by age.
        """
        cur = self.conn.cursor()
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        # Find the next waiting customer for today with priority
        cur.execute("""
            SELECT id, ticket_number, name, age, service, health_issues, checkin_time
            FROM queue
            WHERE center=? AND status='waiting' AND date(checkin_time) = ?
            ORDER BY health_issues DESC, age DESC, checkin_time
            LIMIT 1
        """, (center, today_str))
        customer_data = cur.fetchone()

        if not customer_data:
            return None

        customer_id = customer_data[0]
        # Mark them as being served by this counter
        serving_status = f'serving_at_{counter_name}'
        cur.execute("UPDATE queue SET status=? WHERE id=?", (serving_status, customer_id))
        self.conn.commit()

        return {
            "ticket_number": customer_data[1],
            "name": customer_data[2],
            "age": customer_data[3],
            "service": customer_data[4],
            "health_issues": bool(customer_data[5]),
            "checkin_time": customer_data[6]
        }

    def check_current_customer(self, counter_name, center):
        """Checks which customer is currently being served at a specific counter."""
        cur = self.conn.cursor()
        serving_status = f'serving_at_{counter_name}'
        today_str = datetime.now().strftime("%Y-%m-%d")

        cur.execute("""
            SELECT ticket_number, name, age, service, health_issues, checkin_time
            FROM queue
            WHERE center=? AND status=? AND date(checkin_time) = ?
        """, (center, serving_status, today_str))
        row = cur.fetchone()

        if not row:
            return None
        
        return {"ticket_number": row[0], "name": row[1], "age": row[2], "service": row[3], "health_issues": bool(row[4]), "checkin_time": row[5]}