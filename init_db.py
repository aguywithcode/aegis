import sqlite3

def init_db(db_path='aegis.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tickets table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caller_name TEXT,
        department TEXT,
        issue_type TEXT,
        location TEXT,
        priority TEXT,
        summary TEXT,
        status TEXT DEFAULT 'Open',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create on_call staff table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS on_call (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        department TEXT UNIQUE,
        staff_name TEXT,
        phone TEXT,
        status TEXT DEFAULT 'READY'
    )
    ''')

    # Insert default on-call staff
    cursor.executemany('''
    INSERT OR REPLACE INTO on_call (department, staff_name, phone, status)
    VALUES (?, ?, ?, ?)
    ''', [
        ('Facilities', 'Sarah Jenkins', '+1 (555) 019-2834', 'READY'),
        ('IT Helpdesk', 'Alex Rivera', '+1 (555) 014-9921', 'READY'),
        ('Security', 'Marcus Vance', '+1 (555) 017-4482', 'READY')
    ])

    conn.commit()
    conn.close()
    print("✅ aegis.db initialized successfully!")

if __name__ == "__main__":
    init_db()
