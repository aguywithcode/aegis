import sqlite3

def reset_db(db_path='aegis.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop existing tables
    cursor.execute('DROP TABLE IF EXISTS tickets')
    cursor.execute('DROP TABLE IF EXISTS on_call')

    # Recreate tickets table (empty)
    cursor.execute('''
    CREATE TABLE tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caller_name TEXT,
        department TEXT,
        issue_type TEXT,
        location TEXT,
        priority TEXT,
        summary TEXT,
        status TEXT DEFAULT 'Open',
        assigned_to TEXT DEFAULT 'Unassigned',
        resolution_notes TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Recreate on_call staff table with default READY roster
    cursor.execute('''
    CREATE TABLE on_call (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        department TEXT UNIQUE,
        staff_name TEXT,
        phone TEXT,
        status TEXT DEFAULT 'READY'
    )
    ''')

    cursor.executemany('''
    INSERT INTO on_call (department, staff_name, phone, status)
    VALUES (?, ?, ?, ?)
    ''', [
        ('Facilities', 'Sarah Jenkins', '+1 (555) 019-2834', 'READY'),
        ('IT Helpdesk', 'Alex Rivera', '+1 (555) 014-9921', 'READY'),
        ('Security', 'Marcus Vance', '+1 (555) 017-4482', 'READY')
    ])

    conn.commit()
    conn.close()
    print("✅ aegis.db reset to clean initial state!")

if __name__ == "__main__":
    reset_db()
