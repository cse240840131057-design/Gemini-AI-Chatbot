
import sqlite3

DATABASE_NAME = "chatbot.db"


# 1. Database connection
def get_connection():
    return sqlite3.connect(DATABASE_NAME)


# 2. Create database and table
def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    print("SQLite database and messages table ready!")


# 3. Save message
def save_message(session_id, role, message):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO messages (session_id, role, message)
        VALUES (?, ?, ?)
    """, (session_id, role, message))

    conn.commit()
    conn.close()


# 4. Get conversation history
def get_history(session_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, message
        FROM messages
        WHERE session_id = ?
        ORDER BY id ASC
    """, (session_id,))

    history = cursor.fetchall()

    conn.close()

    return history


# 5. Get all conversations
def get_all_sessions():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT session_id, MAX(created_at)
        FROM messages
        GROUP BY session_id
        ORDER BY MAX(created_at) DESC
    """)

    sessions = cursor.fetchall()

    conn.close()

    return sessions


# 6. Delete conversation
def delete_session(session_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM messages
        WHERE session_id = ?
    """, (session_id,))

    conn.commit()
    conn.close()

    print("Chat deleted successfully!")


# 7. Test database
if __name__ == "__main__":

    create_database()

    print("Database test completed successfully!")
