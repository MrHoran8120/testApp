from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

DATABASE = 'library.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # Create books table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE,
            available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create borrowers table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS borrowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create borrowing_records table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS borrowing_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            borrower_id INTEGER NOT NULL,
            borrowed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date DATE NOT NULL,
            returned_at TIMESTAMP NULL,
            FOREIGN KEY (book_id) REFERENCES books (id),
            FOREIGN KEY (borrower_id) REFERENCES borrowers (id)
        )
    ''')
    
    # Insert sample data if tables are empty
    if conn.execute('SELECT COUNT(*) FROM books').fetchone()[0] == 0:
        sample_books = [
            ('The Great Gatsby', 'F. Scott Fitzgerald', '9780743273565'),
            ('To Kill a Mockingbird', 'Harper Lee', '9780060935467'),
            ('1984', 'George Orwell', '9780451524935'),
            ('Pride and Prejudice', 'Jane Austen', '9780141439518'),
            ('The Catcher in the Rye', 'J.D. Salinger', '9780316769174')
        ]
        
        conn.executemany(
            'INSERT INTO books (title, author, isbn) VALUES (?, ?, ?)',
            sample_books
        )
    
    if conn.execute('SELECT COUNT(*) FROM borrowers').fetchone()[0] == 0:
        sample_borrowers = [
            ('John Doe', 'john.doe@email.com', '555-0101'),
            ('Jane Smith', 'jane.smith@email.com', '555-0102'),
            ('Mike Johnson', 'mike.johnson@email.com', '555-0103')
        ]
        
        conn.executemany(
            'INSERT INTO borrowers (name, email, phone) VALUES (?, ?, ?)',
            sample_borrowers
        )
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db_connection()
    
    # Get statistics
    total_books = conn.execute('SELECT COUNT(*) FROM books').fetchone()[0]
    available_books = conn.execute('SELECT COUNT(*) FROM books WHERE available = 1').fetchone()[0]
    borrowed_books = total_books - available_books
    total_borrowers = conn.execute('SELECT COUNT(*) FROM borrowers').fetchone()[0]
    
    # Get recent borrowing activity
    recent_activity = conn.execute('''
        SELECT br.id, b.title, bo.name, br.borrowed_at, br.due_date, br.returned_at
        FROM borrowing_records br
        JOIN books b ON br.book_id = b.id
        JOIN borrowers bo ON br.borrower_id = bo.id
        ORDER BY br.borrowed_at DESC
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                         total_books=total_books,
                         available_books=available_books,
                         borrowed_books=borrowed_books,
                         total_borrowers=total_borrowers,
                         recent_activity=recent_activity)

@app.route('/books')
def books():
    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books ORDER BY title').fetchall()
    conn.close()
    return render_template('books.html', books=books)

@app.route('/borrowers')
def borrowers():
    conn = get_db_connection()
    borrowers = conn.execute('SELECT * FROM borrowers ORDER BY name').fetchall()
    conn.close()
    return render_template('borrowers.html', borrowers=borrowers)

@app.route('/borrow')
def borrow():
    conn = get_db_connection()
    available_books = conn.execute('SELECT * FROM books WHERE available = 1 ORDER BY title').fetchall()
    borrowers = conn.execute('SELECT * FROM borrowers ORDER BY name').fetchall()
    conn.close()
    return render_template('borrow.html', books=available_books, borrowers=borrowers)

@app.route('/borrow', methods=['POST'])
def borrow_book():
    book_id = request.form['book_id']
    borrower_id = request.form['borrower_id']
    due_date = request.form['due_date']
    
    conn = get_db_connection()
    
    # Check if book is available
    book = conn.execute('SELECT * FROM books WHERE id = ? AND available = 1', (book_id,)).fetchone()
    if not book:
        flash('Book is not available for borrowing', 'error')
        return redirect(url_for('borrow'))
    
    # Create borrowing record
    conn.execute('''
        INSERT INTO borrowing_records (book_id, borrower_id, due_date)
        VALUES (?, ?, ?)
    ''', (book_id, borrower_id, due_date))
    
    # Mark book as unavailable
    conn.execute('UPDATE books SET available = 0 WHERE id = ?', (book_id,))
    
    conn.commit()
    conn.close()
    
    flash('Book borrowed successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/return')
def return_books():
    conn = get_db_connection()
    borrowed_books = conn.execute('''
        SELECT br.id, b.title, bo.name, br.borrowed_at, br.due_date
        FROM borrowing_records br
        JOIN books b ON br.book_id = b.id
        JOIN borrowers bo ON br.borrower_id = bo.id
        WHERE br.returned_at IS NULL
        ORDER BY br.due_date
    ''').fetchall()
    conn.close()
    return render_template('return.html', borrowed_books=borrowed_books)

@app.route('/return/<int:record_id>')
def return_book(record_id):
    conn = get_db_connection()
    
    # Get the borrowing record
    record = conn.execute('''
        SELECT book_id FROM borrowing_records WHERE id = ? AND returned_at IS NULL
    ''', (record_id,)).fetchone()
    
    if record:
        # Update borrowing record
        conn.execute('''
            UPDATE borrowing_records SET returned_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (record_id,))
        
        # Mark book as available
        conn.execute('UPDATE books SET available = 1 WHERE id = ?', (record['book_id'],))
        
        conn.commit()
        flash('Book returned successfully!', 'success')
    else:
        flash('Invalid return request', 'error')
    
    conn.close()
    return redirect(url_for('return_books'))

@app.route('/add_book', methods=['POST'])
def add_book():
    title = request.form['title']
    author = request.form['author']
    isbn = request.form['isbn']
    
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO books (title, author, isbn) VALUES (?, ?, ?)
        ''', (title, author, isbn))
        conn.commit()
        flash('Book added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Book with this ISBN already exists', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('books'))

@app.route('/add_borrower', methods=['POST'])
def add_borrower():
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO borrowers (name, email, phone) VALUES (?, ?, ?)
        ''', (name, email, phone))
        conn.commit()
        flash('Borrower added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Borrower with this email already exists', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('borrowers'))

@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": "Library Management System",
        "short_name": "LibraryMS",
        "description": "A simple library management system",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#007bff",
        "icons": [
            {
                "src": "/static/icon-192x192.svg",
                "sizes": "192x192",
                "type": "image/svg+xml"
            },
            {
                "src": "/static/icon-512x512.svg",
                "sizes": "512x512",
                "type": "image/svg+xml"
            }
        ]
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
