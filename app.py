from flask import Flask, request, render_template, session
import sqlite3

MODE = "insecure"

app = Flask(__name__)
app.secret_key = "secret123"

@app.route("/toggle_mode")
def toggle_mode():
    global MODE

    if MODE == "insecure":
        MODE = "secure"
    else:
        MODE = "insecure"

    return f"Mode changed to {MODE}"

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            balance INTEGER
        )
    ''')

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("home.html", mode=MODE)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute(f"INSERT INTO users (username, password, balance) VALUES ('{username}', '{password}', 1000)")

    conn.commit()
    conn.close()

    return "User registered!"

app.secret_key = "secret123"  # required for session

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # 🔴 Insecure Mode
    if MODE == "insecure":

        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        result = cursor.execute(query).fetchone()

    # 🟢 Secure Mode
    else:

        result = cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()

    conn.close()

    if result:
        session["user"] = username
        return "Login successful! <a href='/dashboard'>Go to Dashboard</a>"

    else:
        return "Login failed!"
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return "Please login first"

    username = session["user"]

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    user = cursor.execute(f"SELECT * FROM users WHERE username='{username}'").fetchone()

    conn.close()
    return render_template(
    "dashboard.html",
    username=username,
    balance=user[3],
    comment="",
    mode=MODE
)

@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if "user" not in session:
        return "Login required"

    if request.method == "GET":
        return render_template("transfer.html", mode=MODE)

    sender = session["user"]
    receiver = request.form["to"]
    amount = int(request.form["amount"])

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # deduct from sender
    cursor.execute(f"UPDATE users SET balance = balance - {amount} WHERE username='{sender}'")

    # add to receiver
    cursor.execute(f"UPDATE users SET balance = balance + {amount} WHERE username='{receiver}'")

    conn.commit()
    conn.close()

    return "Transfer successful!"

@app.route("/comment", methods=["POST"])
def comment():

    comment = request.form["comment"]

    return render_template(
        "dashboard.html",
        username=session["user"],
        balance=1000,
        comment=comment,
        mode=MODE
    )

# ✅ ALWAYS LAST
if __name__ == "__main__":
    app.run(debug=True)