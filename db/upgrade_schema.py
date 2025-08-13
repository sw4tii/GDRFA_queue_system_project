from database import get_db_connection

def upgrade_schema():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get existing columns
    cursor.execute("PRAGMA table_info(customers)")
    columns = [col[1] for col in cursor.fetchall()]
    print(f"Current columns: {columns}")

    # Add assigned_counter if it doesn't exist
    if 'assigned_counter' not in columns:
        cursor.execute("ALTER TABLE customers ADD COLUMN assigned_counter TEXT NULL")
        print("✅ Added 'assigned_counter' column")
    else:
        print("ℹ️ 'assigned_counter' column already exists")

    # Add status if it doesn't exist
    if 'status' not in columns:
        cursor.execute("ALTER TABLE customers ADD COLUMN status TEXT DEFAULT 'waiting'")
        print("✅ Added 'status' column")
    else:
        print("ℹ️ 'status' column already exists")

    conn.commit()
    conn.close()
    print("🎯 Database schema upgrade completed.")

if __name__ == "__main__":
    upgrade_schema()