import os
import uuid
from functools import wraps

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from config import Config


app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def get_db_connection():
    return mysql.connector.connect(
        host=app.config["MYSQL_HOST"],
        user=app.config["MYSQL_USER"],
        password=app.config["MYSQL_PASSWORD"],
        database=app.config["MYSQL_DATABASE"],
    )


def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)

    return wrapper


@app.context_processor
def add_user_to_templates():
    return {"current_user": session.get("user_name")}


def allowed_file(filename):
    allowed_extensions = {"png", "jpg", "jpeg", "webp"}
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "warning")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "warning")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            connection.close()
            flash("This email is already registered.", "warning")
            return redirect(url_for("register"))

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password),
        )
        connection.commit()
        user_id = cursor.lastrowid
        cursor.close()
        connection.close()

        session["user_id"] = user_id
        session["user_name"] = name
        flash("Account created successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT COUNT(*) AS total FROM items WHERE user_id = %s AND status = 'active'",
        (session["user_id"],),
    )
    active_reports = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM items WHERE user_id = %s AND status = 'resolved'",
        (session["user_id"],),
    )
    resolved_reports = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT * FROM items WHERE user_id = %s ORDER BY created_at DESC LIMIT 5",
        (session["user_id"],),
    )
    recent_items = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "dashboard.html",
        active_reports=active_reports,
        resolved_reports=resolved_reports,
        recent_items=recent_items,
    )


@app.route("/report", methods=["GET", "POST"])
@login_required
def report_item():
    if request.method == "POST":
        item_type = request.form.get("type")
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        color = request.form.get("color", "").strip()
        brand = request.form.get("brand", "").strip()
        location = request.form.get("location", "").strip()
        item_date = request.form.get("item_date")
        description = request.form.get("description", "").strip()
        image = request.files.get("image")
        image_name = None

        if item_type not in ["lost", "found"] or not item_name or not category or not location or not item_date:
            flash("Please fill all required fields.", "warning")
            return redirect(url_for("report_item"))

        if image and image.filename:
            if not allowed_file(image.filename):
                flash("Only PNG, JPG, JPEG and WEBP images are allowed.", "warning")
                return redirect(url_for("report_item"))

            clean_name = secure_filename(image.filename)
            image_name = f"{uuid.uuid4().hex}_{clean_name}"
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], image_name))

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO items
            (user_id, type, item_name, description, category, color, brand, location, item_date, image)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                session["user_id"],
                item_type,
                item_name,
                description,
                category,
                color,
                brand,
                location,
                item_date,
                image_name,
            ),
        )
        connection.commit()
        cursor.close()
        connection.close()

        flash("Item report added successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("report.html")


@app.route("/explore")
def explore():
    search = request.args.get("search", "").strip()
    item_type = request.args.get("type", "").strip()
    category = request.args.get("category", "").strip()

    query = "SELECT * FROM items WHERE status = 'active'"
    values = []

    if search:
        query += " AND (item_name LIKE %s OR description LIKE %s OR location LIKE %s)"
        search_value = f"%{search}%"
        values.extend([search_value, search_value, search_value])

    if item_type in ["lost", "found"]:
        query += " AND type = %s"
        values.append(item_type)

    if category:
        query += " AND category LIKE %s"
        values.append(f"%{category}%")

    query += " ORDER BY created_at DESC"

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query, values)
    items = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template("explore.html", items=items, search=search, item_type=item_type, category=category)


@app.route("/item/<int:item_id>")
def item_details(item_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT items.*, users.name AS reporter_name
        FROM items
        JOIN users ON items.user_id = users.id
        WHERE items.id = %s
        """,
        (item_id,),
    )
    item = cursor.fetchone()
    cursor.close()
    connection.close()

    if not item:
        flash("Item not found.", "warning")
        return redirect(url_for("explore"))

    return render_template("item_details.html", item=item)


if __name__ == "__main__":
    app.run(debug=True)
