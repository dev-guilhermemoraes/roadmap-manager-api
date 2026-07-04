import sqlite3

def get_db():
    conn = sqlite3.connect('roadmaps.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (date('now'))
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT DEFAULT 'to learn',
            progress INTEGER DEFAULT 0,
            comment TEXT DEFAULT '',
            created_at TEXT DEFAULT (date('now')),
            roadmap_id INTEGER NOT NULL,
            FOREIGN KEY (roadmap_id) REFERENCES roadmaps (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subtopics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            done INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (date('now')),
            topic_id INTEGER NOT NULL,
            FOREIGN KEY (topic_id) REFERENCES topics (id)
        )
    ''')

    conn.commit()
    conn.close()