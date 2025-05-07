# filepath: c:\Users\Govardhan T\Documents\Subjects Mini Projects\Python Bank\init_db.py
import sqlite3

def init_db():
    # Connect to the SQLite database (creates the file if it doesn't exist)
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()

    # Read and execute the schema file
    with open('schema.sql', 'r') as f:
        cursor.executescript(f.read())

    # Commit changes and close the connection
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()