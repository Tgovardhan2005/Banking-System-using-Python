from flask import Flask, render_template, request, redirect, url_for, flash, session, get_flashed_messages
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Database initialization
def init_db():
    print("Initializing database...")
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    
    # Create the users table if it doesn't exist
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password TEXT NOT NULL,
                 email TEXT UNIQUE NOT NULL,
                 full_name TEXT,
                 phone TEXT)''')
    
    # Check if the 'balance' column exists, and add it if missing
    c.execute("PRAGMA table_info(users);")
    columns = [column[1] for column in c.fetchall()]
    if 'balance' not in columns:
        print("Adding 'balance' column to 'users' table...")
        c.execute("ALTER TABLE users ADD COLUMN balance REAL DEFAULT 0.0;")
    
    # Create the transactions table if it doesn't exist
    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 user_id INTEGER,
                 type TEXT NOT NULL,
                 amount REAL NOT NULL,
                 date TEXT NOT NULL,
                 recipient_id INTEGER,
                 FOREIGN KEY (user_id) REFERENCES users(id),
                 FOREIGN KEY (recipient_id) REFERENCES users(id))''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")
# Home route
@app.route('/')
def index():
    return render_template('index.html')

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        full_name = request.form['full_name']
        phone = request.form['phone']
        try:
            conn = sqlite3.connect('bank.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, email, full_name, phone) VALUES (?, ?, ?, ?, ?)",
                     (username, password, email, full_name, phone))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists.', 'error')
        finally:
            conn.close()
    return render_template('register.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('bank.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?",
                 (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials.', 'error')
        messages = get_flashed_messages(with_categories=True)
        return render_template('login.html', messages=messages)
    messages = get_flashed_messages(with_categories=True)
    return render_template('login.html', messages=messages)

# Dashboard route
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first.', 'error')
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("SELECT balance, full_name, phone, email FROM users WHERE id = ?", (session['user_id'],))
    user_data = c.fetchone()
    c.execute("SELECT type, amount, date, recipient_id, (SELECT username FROM users WHERE id = recipient_id) as recipient_name FROM transactions WHERE user_id = ? OR recipient_id = ? ORDER BY date DESC",
             (session['user_id'], session['user_id']))
    transactions = c.fetchall()
    c.execute("SELECT id, username FROM users WHERE id != ?", (session['user_id'],))
    users = c.fetchall()
    conn.close()
    
    return render_template('dashboard.html', balance=user_data[0], transactions=transactions, 
                         full_name=user_data[1], phone=user_data[2], email=user_data[3], users=users)

# Deposit route
@app.route('/deposit', methods=['POST'])
def deposit():
    if 'user_id' not in session:
        flash('Please login first.', 'error')
        return redirect(url_for('login'))
    
    amount = float(request.form['amount'])
    if amount <= 0:
        flash('Amount must be positive.', 'error')
        return redirect(url_for('dashboard'))
    
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("UPDATE users SET balance = balance + ? WHERE id = ?",
             (amount, session['user_id']))
    c.execute("INSERT INTO transactions (user_id, type, amount, date) VALUES (?, ?, ?, ?)",
             (session['user_id'], 'Deposit', amount, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    conn.close()
    
    flash('Deposit successful!', 'success')
    return redirect(url_for('dashboard'))

# Withdraw route
@app.route('/withdraw', methods=['POST'])
def withdraw():
    if 'user_id' not in session:
        flash('Please login first.', 'error')
        return redirect(url_for('login'))
    
    amount = float(request.form['amount'])
    if amount <= 0:
        flash('Amount must be positive.', 'error')
        return redirect(url_for('dashboard'))
    
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = c.fetchone()[0]
    
    if amount > balance:
        flash('Insufficient balance.', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    c.execute("UPDATE users SET balance = balance - ? WHERE id = ?",
             (amount, session['user_id']))
    c.execute("INSERT INTO transactions (user_id, type, amount, date) VALUES (?, ?, ?, ?)",
             (session['user_id'], 'Withdrawal', amount, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    conn.close()
    
    flash('Withdrawal successful!', 'success')
    return redirect(url_for('dashboard'))

# Add new account route
@app.route('/add_account', methods=['POST'])
def add_account():
    if 'user_id' not in session:
        flash('Please login first.', 'error')   
        return redirect(url_for('login'))
    
    username = request.form['username']
    password = request.form['password']
    email = request.form['email']
    full_name = request.form['full_name']
    phone = request.form['phone']
    
    try:
        conn = sqlite3.connect('bank.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password, email, full_name, phone) VALUES (?, ?, ?, ?, ?)",
                 (username, password, email, full_name, phone))
        conn.commit()
        flash('New account added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Username or email already exists.', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('dashboard'))

# Edit account details route
@app.route('/edit_account', methods=['POST'])
def edit_account():
    if 'user_id' not in session:
        flash('Please login first.', 'error')
        return redirect(url_for('login'))
    
    full_name = request.form['full_name']
    phone = request.form['phone']
    email = request.form['email']
    
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET full_name = ?, phone = ?, email = ? WHERE id = ?",
                 (full_name, phone, email, session['user_id']))
        conn.commit()
        flash('Account details updated successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Email already in use.', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('dashboard'))

# Money transfer route
@app.route('/transfer', methods=['POST'])
def transfer():
    if 'user_id' not in session:
        flash('Please login first.', 'error')
        return redirect(url_for('login'))
    
    recipient_id = request.form['recipient_id']
    amount = float(request.form['amount'])
    
    if amount <= 0:
        flash('Amount must be positive.', 'error')
        return redirect(url_for('dashboard'))
    
    if recipient_id == str(session['user_id']):
        flash('Cannot transfer to yourself.', 'error')
        return redirect(url_for('dashboard'))
    
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = c.fetchone()[0]
    
    if amount > balance:
        flash('Insufficient balance.', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    c.execute("SELECT id FROM users WHERE id = ?", (recipient_id,))
    if not c.fetchone():
        flash('Recipient does not exist.', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    c.execute("UPDATE users SET balance = balance - ? WHERE id = ?",
             (amount, session['user_id']))
    c.execute("UPDATE users SET balance = balance + ? WHERE id = ?",
             (amount, recipient_id))
    c.execute("INSERT INTO transactions (user_id, type, amount, date, recipient_id) VALUES (?, ?, ?, ?, ?)",
             (session['user_id'], 'Transfer', amount, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), recipient_id))
    conn.commit()
    conn.close()
    
    flash('Transfer successful!', 'success')
    return redirect(url_for('dashboard'))

# Logout route
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/debug/schema')
def debug_schema():
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("PRAGMA table_info(users);")
    schema = c.fetchall()
    conn.close()
    return f"Schema of 'users' table: {schema}"

@app.route('/debug/tables')
def debug_tables():
    conn = sqlite3.connect('bank.db')
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = c.fetchall()
    conn.close()
    return f"Tables in database: {tables}"

if __name__ == '__main__':
    if not os.path.exists('bank.db'):
        init_db()
    else:
        try:
            # Test if the database is valid
            conn = sqlite3.connect('bank.db')
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = c.fetchall()
            conn.close()
            if not tables:
                print("Database is empty. Reinitializing...")
                init_db()
        except sqlite3.DatabaseError:
            print("Corrupted database detected. Reinitializing...")
            os.remove('bank.db')
            init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)