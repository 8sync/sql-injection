from flask import Flask, render_template, request, redirect, session, g
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"
DATABASE = 'users.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL)''')
        db.commit()

@app.route('/')
def index():
    if 'user' in session:
        return redirect('/home')
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    results = []
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        db = get_db()
        
        query = f"SELECT id, username, password FROM users WHERE username='{user}' AND password='{pwd}'"
        try:
            cur = db.execute(query)
            all_results = cur.fetchall()  # Get all results, not just one
            
            if all_results:
                results = all_results
                error = f"✅ Query executed successfully. Found {len(all_results)} record(s)."
                
                extracted_data = []
                for row in all_results:
                    extracted_data.append(f"ID: {row[0]}, Username: {row[1]}, Password: {row[2]}")
                
                if len(extracted_data) > 0:
                    error += f" Data: {' | '.join(extracted_data)}"
                    
                # Uncomment for actual login (but keep commented for injection testing):
                session['user'] = user
                return redirect('/home')
            else:
                error = f"❌ No results found. Query executed: {query}"
        except Exception as e:
            error = f"🔍 SQL Error: {str(e)} | Query: {query}"
            
    return render_template('login.html', error=error, results=results if 'results' in locals() else [])

# @app.route('/signup', methods=['GET', 'POST'])
# def signup():
#     error = None
#     if request.method == 'POST':
#         user = request.form['username']
#         pwd = request.form['password']
#         try:
#             db = get_db()
#             db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user, pwd))
#             db.commit()
#             return redirect('/login')
#         except sqlite3.IntegrityError:
#             error = "⚠️ Username already exists. Try another one."
#     return render_template('signup.html', error=error)


@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/login')
    return render_template('home.html', username=session['user'])

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
