from flask import Flask, render_template, request, redirect, url_for, session
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecret"  # session uchun

DATA_FILE = "data.json"

ADMIN_USERNAME = "GULAMJON"
ADMIN_PASSWORD = "12345678"  # demo uchun

# Home page - foydalanuvchi formasi
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name")
        item = request.form.get("item")
        quantity = int(request.form.get("quantity"))
        price = float(request.form.get("price"))
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
        except FileNotFoundError:
            data = []

        entry = {
            "id": len(data) + 1,
            "name": name,
            "item": item,
            "quantity": quantity,
            "price": price,
            "date": date
        }
        data.append(entry)

        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

        return redirect(url_for("success"))

    return render_template("index.html")

# Success page
@app.route("/success")
def success():
    return render_template("success.html")

# Admin panel + login
@app.route("/admin", methods=["GET", "POST"])
def admin():
    # Agar admin login qilmagan bo‘lsa login form
    if not session.get("admin_logged_in"):
        error = ""
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                session["admin_logged_in"] = True
                return redirect(url_for("admin"))
            else:
                error = "Username yoki password xato"
        return render_template("admin_login_filter.html", error=error)

    # Agar login qilgan bo‘lsa, ma’lumotlarni ko‘rsatish va filtr
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []

    filtered_data = data
    if request.method == "POST" and session.get("admin_logged_in"):
        filter_name = request.form.get("filter_name")
        if filter_name:
            filtered_data = [d for d in data if filter_name.lower() in d["name"].lower()]

    return render_template("admin_login_filter.html", entries=filtered_data, logged_in=True)

# Logout
@app.route("/admin_logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(debug=True)