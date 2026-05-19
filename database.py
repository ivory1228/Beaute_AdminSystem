# database.py
import sqlite3
from datetime import datetime

DB_NAME = 'beaute_admin.db'

def init_db():
    """Initializes the database schema with columns optimized for premium payment metrics tracking."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        customer_name TEXT NOT NULL, 
        contact TEXT, 
        date TEXT NOT NULL, 
        time_range TEXT NOT NULL, 
        services TEXT NOT NULL, 
        price TEXT NOT NULL, 
        price_status TEXT NOT NULL, 
        dp_amount TEXT NOT NULL, 
        dp_status TEXT NOT NULL,
        remaining_balance TEXT DEFAULT '₱ 0.00',
        dp_forfeited TEXT DEFAULT 'No',
        appointment_status TEXT DEFAULT 'Scheduled',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Add migration for existing tables
    try:
        cursor.execute("ALTER TABLE appointments ADD COLUMN remaining_balance TEXT DEFAULT '₱ 0.00'")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute("ALTER TABLE appointments ADD COLUMN dp_forfeited TEXT DEFAULT 'No'")
    except sqlite3.OperationalError:
        pass  # Column already exists

    try:
        cursor.execute("ALTER TABLE appointments ADD COLUMN appointment_status TEXT DEFAULT 'Scheduled'")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()

def get_all_appointments():
    """Retrieve all appointments from database."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments ORDER BY date DESC, time_range ASC")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"Error fetching appointments: {e}")
        return []

def add_appointment(customer_name, contact, date, time_range, services, price, price_status, dp_amount, dp_status, remaining_balance, notes="", appointment_status="Scheduled"):
    """Add a new appointment to the database."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO appointments 
            (customer_name, contact, date, time_range, services, price, price_status, dp_amount, dp_status, remaining_balance, dp_forfeited, appointment_status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (customer_name, contact, date, time_range, services, price, price_status, dp_amount, dp_status, remaining_balance, "No", appointment_status, notes))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding appointment: {e}")
        return False

def update_appointment_status(appointment_id, price_status, dp_status, appointment_status=None):
    """Update appointment payment and optional archive status."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        if appointment_status:
            cursor.execute("""
                UPDATE appointments 
                SET price_status=?, dp_status=?, appointment_status=? 
                WHERE id=?
            """, (price_status, dp_status, appointment_status, appointment_id))
        else:
            cursor.execute("""
                UPDATE appointments 
                SET price_status=?, dp_status=? 
                WHERE id=?
            """, (price_status, dp_status, appointment_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error updating appointment: {e}")
        return False

def update_remaining_balance(appointment_id, remaining_balance, price_status):
    """Update remaining balance and payment status."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE appointments 
            SET remaining_balance=?, price_status=? 
            WHERE id=?
        """, (remaining_balance, price_status, appointment_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error updating remaining balance: {e}")
        return False

def mark_dp_forfeited(appointment_id):
    """Mark down payment as forfeited (for cancellations)."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE appointments 
            SET dp_forfeited='Yes'
            WHERE id=?
        """, (appointment_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error marking DP as forfeited: {e}")
        return False

def delete_appointment(appointment_id):
    """Archive an appointment as deleted so it appears in history."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE appointments 
            SET appointment_status='Deleted' 
            WHERE id=?
        """, (appointment_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting appointment: {e}")
        return False

def get_today_stats():
    """Get today's appointment statistics."""
    try:
        from datetime import date
        today = date.today().strftime("%B %d, %Y")
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Today's appointments count
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE date LIKE ?", (f"%{today}%",))
        today_count = cursor.fetchone()[0]
        
        # Pending payments
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE price_status='Unpaid' OR dp_status='Unpaid'")
        pending_count = cursor.fetchone()[0]
        
        # Today's revenue
        cursor.execute("""
            SELECT SUM(CAST(REPLACE(REPLACE(dp_amount, '₱', ''), ',', '') AS FLOAT))
            FROM appointments 
            WHERE date LIKE ? AND dp_status='Paid'
        """, (f"%{today}%",))
        revenue = cursor.fetchone()[0] or 0.0
        
        conn.close()
        return today_count, pending_count, revenue
    except Exception as e:
        print(f"Error fetching stats: {e}")
        return 0, 0, 0.0

if __name__ == "__main__":
    init_db()
    print("Database 'beaute_admin.db' initialized successfully.")