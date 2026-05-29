import sqlite3
import json
from werkzeug.security import generate_password_hash, check_password_hash

def init_db():
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        code TEXT,
        language TEXT,
        score INTEGER,
        data TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        email TEXT,
        contact_number TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Try adding user_id if it doesn't exist in older DB versions
    try:
        cur.execute("ALTER TABLE reviews ADD COLUMN user_id INTEGER")
    except sqlite3.OperationalError:
        pass
        
    # Try adding new columns to existing users table
    try:
        cur.execute("ALTER TABLE users ADD COLUMN email TEXT")
        cur.execute("ALTER TABLE users ADD COLUMN contact_number TEXT")
    except sqlite3.OperationalError:
        pass
        
    conn.commit()
    conn.close()

def create_user(username, password, email, contact_number):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username, password_hash, email, contact_number) VALUES (?, ?, ?, ?)",
                    (username, generate_password_hash(password), email, contact_number))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def authenticate_user(username, password):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    cur.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    if user and check_password_hash(user[1], password):
        return user[0] # Return user_id
    return None

def save_review(user_id, code, language, score, data_dict):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    data_json = json.dumps(data_dict)
    cur.execute("INSERT INTO reviews (user_id, code, language, score, data) VALUES (?, ?, ?, ?, ?)",
                (user_id, code, language, score, data_json))
    review_id = cur.lastrowid
    conn.commit()
    conn.close()
    return review_id

def get_review_by_id(review_id, user_id):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    cur.execute("SELECT code, language, data FROM reviews WHERE id = ? AND (user_id = ? OR user_id IS NULL)", (review_id, user_id))
    row = cur.fetchone()
    conn.close()
    if row:
        return {
            "code": row[0],
            "language": row[1],
            "data": json.loads(row[2])
        }
    return None

def get_reviews(user_id):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    cur.execute("SELECT id, language, score, created_at FROM reviews WHERE user_id = ? OR user_id IS NULL ORDER BY id DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def clear_user_history(user_id):
    conn = sqlite3.connect("ai_reviewer_pro_v3.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM reviews WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()