import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-later")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "drivenow.db")

#this is for the date and time
def format_us_date(value):
    if not value:
        return ""
    text = str(value).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            dt = datetime.strptime(text, fmt)
            return f"{dt.month}/{dt.day}/{dt.year} {dt.strftime('%I:%M %p').lstrip('0')}"
        except ValueError:
            continue
    try:
        dt = datetime.strptime(text[:10], "%Y-%m-%d")
        return f"{dt.month}/{dt.day}/{dt.year}"
    except ValueError:
        return text

app.jinja_env.filters["us_date"] = format_us_date

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/inventory")
def inventory():
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute(
                """
                SELECT
                    i.inventory_car_id,
                    i.inventory_car_vin,
                    i.inventory_car_make,
                    i.inventory_car_model,
                    i.inventory_car_color,
                    i.inventory_car_year,
                    i.inventory_car_mileage,
                    i.inventory_car_price,
                    i.inventory_car_status,
                    ct.car_type_body_style
                FROM Inventory i
                JOIN CarType ct
                    ON i.car_type_id = ct.car_type_id
                ORDER BY i.inventory_car_id;
                """
            )
            rows = cur.fetchall()
    except sqlite3.Error as err:
        return f"Database error: {err}", 500

    return render_template("inventory.html", rows=rows, role=session.get("user_role"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not (first_name and last_name and email and password):
            return render_template("signup.html", error="Please fill out all required fields.")

        password_hash = generate_password_hash(password)

        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA foreign_keys = ON;")
                cur = conn.cursor()

                cur.execute("SELECT 1 FROM User WHERE user_email = ?;", (email,))
                if cur.fetchone():
                    return render_template("signup.html", error="An account with that email already exists.")

                cur.execute(
                    """
                    INSERT INTO User (
                        user_first_name,
                        user_last_name,
                        user_email,
                        user_password_hash,
                        user_role
                    )
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    (first_name, last_name, email, password_hash, "Customer"),
                )
                conn.commit()
        except sqlite3.Error as err:
            return render_template("signup.html", error=f"Database error: {err}")

        return redirect(url_for("login"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()

            cur.execute("SELECT * FROM User WHERE user_email = ?;", (email,))
            user = cur.fetchone()

        if user is None or not check_password_hash(user["user_password_hash"], password):
            return render_template("login.html", error="Invalid email or password.")

        session["user_id"] = user["user_id"]
        session["user_first_name"] = user["user_first_name"]
        session["user_email"] = user["user_email"]
        session["user_role"] = user["user_role"]
        return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/account")
def account():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user_id = session["user_id"]
    test_drives_list = []
    purchases_list = []
    sales_list = []

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()

            cur.execute(
                """
                SELECT user_id, user_first_name, user_last_name, user_email, user_role
                FROM User
                WHERE user_id = ?;
                """,
                (user_id,),
            )
            user = cur.fetchone()

            if user is None:
                session.clear()
                return redirect(url_for("login"))

            role = user["user_role"]

            if role == "Customer":
                cur.execute(
                    """
                    SELECT
                        td.test_drive_id,
                        td.test_drive_scheduled_time,
                        td.test_drive_status,
                        i.inventory_car_year,
                        i.inventory_car_make,
                        i.inventory_car_model,
                        i.inventory_car_color,
                        s.user_first_name AS rep_first,
                        s.user_last_name AS rep_last
                    FROM TestDrive td
                    JOIN Inventory i ON td.inventory_car_id = i.inventory_car_id
                    LEFT JOIN User s ON td.sales_rep_id = s.user_id
                    WHERE td.customer_id = ?
                    ORDER BY td.test_drive_scheduled_time DESC;
                    """,
                    (user_id,),
                )
                test_drives_list = cur.fetchall()

                cur.execute(
                    """
                    SELECT
                        s.sale_id,
                        s.sale_date,
                        s.sale_price,
                        s.sale_payment_type,
                        s.sale_down_payment,
                        s.sale_monthly_payment,
                        s.sale_term_months,
                        i.inventory_car_year,
                        i.inventory_car_make,
                        i.inventory_car_model,
                        i.inventory_car_color,
                        i.inventory_car_mileage,
                        i.inventory_car_vin,
                        ct.car_type_body_style,
                        rep.user_first_name AS rep_first,
                        rep.user_last_name AS rep_last
                    FROM Sale s
                    JOIN Inventory i ON s.inventory_car_id = i.inventory_car_id
                    LEFT JOIN CarType ct ON i.car_type_id = ct.car_type_id
                    JOIN User rep ON s.sales_rep_id = rep.user_id
                    WHERE s.customer_id = ?
                    ORDER BY s.sale_date DESC, s.sale_id DESC;
                    """,
                    (user_id,),
                )
                purchases_list = cur.fetchall()

            elif role == "SalesRep":
                cur.execute(
                    """
                    SELECT
                        td.test_drive_id,
                        td.test_drive_scheduled_time,
                        td.test_drive_status,
                        i.inventory_car_year,
                        i.inventory_car_make,
                        i.inventory_car_model,
                        i.inventory_car_color,
                        i.inventory_car_vin,
                        c.user_first_name AS customer_first,
                        c.user_last_name AS customer_last,
                        c.user_email AS customer_email
                    FROM TestDrive td
                    JOIN Inventory i ON td.inventory_car_id = i.inventory_car_id
                    JOIN User c ON td.customer_id = c.user_id
                    WHERE td.sales_rep_id = ?
                    ORDER BY td.test_drive_scheduled_time DESC;
                    """,
                    (user_id,),
                )
                test_drives_list = cur.fetchall()

                cur.execute(
                    """
                    SELECT
                        s.sale_id,
                        s.sale_date,
                        s.sale_price,
                        s.sale_payment_type,
                        s.sale_down_payment,
                        s.sale_monthly_payment,
                        s.sale_term_months,
                        i.inventory_car_year,
                        i.inventory_car_make,
                        i.inventory_car_model,
                        i.inventory_car_color,
                        i.inventory_car_mileage,
                        i.inventory_car_vin,
                        ct.car_type_body_style,
                        c.user_first_name AS customer_first,
                        c.user_last_name AS customer_last,
                        c.user_email AS customer_email
                    FROM Sale s
                    JOIN Inventory i ON s.inventory_car_id = i.inventory_car_id
                    LEFT JOIN CarType ct ON i.car_type_id = ct.car_type_id
                    JOIN User c ON s.customer_id = c.user_id
                    WHERE s.sales_rep_id = ?
                    ORDER BY s.sale_date DESC, s.sale_id DESC;
                    """,
                    (user_id,),
                )
                sales_list = cur.fetchall()
    except sqlite3.Error as err:
        return f"Database error: {err}", 500

    return render_template(
        "account.html",
        user=user,
        role=user["user_role"],
        test_drives=test_drives_list,
        purchases=purchases_list,
        sales=sales_list,
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

ALLOWED_DRIVE_STATUSES = {"Confirmed", "Completed", "Cancelled"}

@app.route("/test-drives", methods=["GET", "POST"])
def test_drives():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user_id = session["user_id"]
    role = session.get("user_role")
    selected_car_id = request.args.get("car_id", type=int) or request.form.get("car_id", type=int)

    if request.method == "POST":
        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("PRAGMA foreign_keys = ON;")
                cur = conn.cursor()

                if role == "Customer":
                    action = request.form.get("action", "").strip()

                    if action == "cancel":
                        drive_id = request.form.get("test_drive_id", type=int)
                        if drive_id:
                            cur.execute(
                                """
                                UPDATE TestDrive
                                SET test_drive_status = 'Cancelled'
                                WHERE test_drive_id = ?
                                  AND customer_id = ?
                                  AND test_drive_status != 'Completed';
                                """,
                                (drive_id, user_id),
                            )
                    else:
                        car_id = request.form.get("inventory_car_id", type=int)
                        scheduled_time = request.form.get("test_drive_scheduled_time", "").strip()

                        if car_id and scheduled_time:
                            cur.execute(
                                """
                                SELECT 1
                                FROM Inventory
                                WHERE inventory_car_id = ?
                                  AND inventory_car_status = 'Available';
                                """,
                                (car_id,),
                            )
                            if cur.fetchone():
                                formatted_time = scheduled_time.replace("T", " ")
                                cur.execute(
                                    """
                                    INSERT INTO TestDrive (
                                        inventory_car_id,
                                        customer_id,
                                        sales_rep_id,
                                        test_drive_scheduled_time,
                                        test_drive_status
                                    )
                                    VALUES (?, ?, NULL, ?, 'Requested');
                                    """,
                                    (car_id, user_id, formatted_time),
                                )

                elif role == "SalesRep":
                    drive_id = request.form.get("test_drive_id")
                    new_status = request.form.get("test_drive_status")

                    if drive_id and new_status in ALLOWED_DRIVE_STATUSES:
                        cur.execute(
                            """
                            UPDATE TestDrive
                            SET test_drive_status = ?,
                                sales_rep_id = ?
                            WHERE test_drive_id = ?;
                            """,
                            (new_status, user_id, drive_id),
                        )

                conn.commit()
        except sqlite3.Error as err:
            return f"Database error: {err}", 500

        if role == "SalesRep" and selected_car_id:
            return redirect(url_for("test_drives", car_id=selected_car_id))
        return redirect(url_for("test_drives"))

    selected_car = None

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()

            if role == "SalesRep":
                if selected_car_id:
                    cur.execute(
                        """
                        SELECT
                            inventory_car_id,
                            inventory_car_year,
                            inventory_car_make,
                            inventory_car_model,
                            inventory_car_vin
                        FROM Inventory
                        WHERE inventory_car_id = ?;
                        """,
                        (selected_car_id,),
                    )
                    selected_car = cur.fetchone()

                    cur.execute(
                        """
                        SELECT
                            td.test_drive_id,
                            td.test_drive_scheduled_time,
                            td.test_drive_status,
                            i.inventory_car_year,
                            i.inventory_car_make,
                            i.inventory_car_model,
                            i.inventory_car_vin,
                            c.user_first_name AS customer_first,
                            c.user_last_name AS customer_last,
                            c.user_email AS customer_email,
                            s.user_first_name AS rep_first,
                            s.user_last_name AS rep_last
                        FROM TestDrive td
                        JOIN Inventory i ON td.inventory_car_id = i.inventory_car_id
                        JOIN User c ON td.customer_id = c.user_id
                        LEFT JOIN User s ON td.sales_rep_id = s.user_id
                        WHERE td.inventory_car_id = ?
                        ORDER BY td.test_drive_scheduled_time DESC;
                        """,
                        (selected_car_id,),
                    )
                else:
                    cur.execute(
                        """
                        SELECT
                            td.test_drive_id,
                            td.test_drive_scheduled_time,
                            td.test_drive_status,
                            i.inventory_car_year,
                            i.inventory_car_make,
                            i.inventory_car_model,
                            i.inventory_car_vin,
                            c.user_first_name AS customer_first,
                            c.user_last_name AS customer_last,
                            c.user_email AS customer_email,
                            s.user_first_name AS rep_first,
                            s.user_last_name AS rep_last
                        FROM TestDrive td
                        JOIN Inventory i ON td.inventory_car_id = i.inventory_car_id
                        JOIN User c ON td.customer_id = c.user_id
                        LEFT JOIN User s ON td.sales_rep_id = s.user_id
                        ORDER BY td.test_drive_scheduled_time DESC;
                        """
                    )
                drives = cur.fetchall()
                available_cars = []
            else:
                cur.execute(
                    """
                    SELECT
                        td.test_drive_id,
                        td.test_drive_scheduled_time,
                        td.test_drive_status,
                        i.inventory_car_year,
                        i.inventory_car_make,
                        i.inventory_car_model,
                        s.user_first_name AS rep_first,
                        s.user_last_name AS rep_last
                    FROM TestDrive td
                    JOIN Inventory i ON td.inventory_car_id = i.inventory_car_id
                    LEFT JOIN User s ON td.sales_rep_id = s.user_id
                    WHERE td.customer_id = ?
                    ORDER BY td.test_drive_scheduled_time DESC;
                    """,
                    (user_id,),
                )
                drives = cur.fetchall()

                cur.execute(
                    """
                    SELECT
                        inventory_car_id,
                        inventory_car_year,
                        inventory_car_make,
                        inventory_car_model,
                        inventory_car_price
                    FROM Inventory
                    WHERE inventory_car_status = 'Available'
                    ORDER BY inventory_car_year DESC;
                    """
                )
                available_cars = cur.fetchall()
    except sqlite3.Error as err:
        return f"Database error: {err}", 500

    return render_template(
        "test_drives.html",
        drives=drives,
        available_cars=available_cars,
        role=role,
        selected_car_id=selected_car_id,
        selected_car=selected_car,
    )

@app.route("/sales")
def sales():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if session.get("user_role") != "SalesRep":
        return redirect(url_for("home"))

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()
            cur.execute(
                """
                SELECT
                    s.sale_id,
                    s.sale_date,
                    s.sale_price,
                    s.sale_payment_type,
                    s.sale_down_payment,
                    s.sale_monthly_payment,
                    s.sale_term_months,
                    i.inventory_car_year,
                    i.inventory_car_make,
                    i.inventory_car_model,
                    i.inventory_car_color,
                    i.inventory_car_mileage,
                    i.inventory_car_price AS list_price,
                    i.inventory_car_vin,
                    ct.car_type_body_style,
                    c.user_first_name AS customer_first,
                    c.user_last_name AS customer_last,
                    c.user_email AS customer_email,
                    r.user_first_name AS rep_first,
                    r.user_last_name AS rep_last
                FROM Sale s
                JOIN Inventory i ON s.inventory_car_id = i.inventory_car_id
                LEFT JOIN CarType ct ON i.car_type_id = ct.car_type_id
                JOIN User c ON s.customer_id = c.user_id
                JOIN User r ON s.sales_rep_id = r.user_id
                ORDER BY s.sale_date DESC, s.sale_id DESC;
                """
            )
            sales_rows = cur.fetchall()
    except sqlite3.Error as err:
        return f"Database error: {err}", 500

    return render_template("sales.html", sales=sales_rows)

@app.route("/sales/new", methods=["GET", "POST"])
def log_sale():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if session.get("user_role") != "SalesRep":
        return redirect(url_for("home"))

    rep_id = session["user_id"]

    if request.method == "POST":
        car_id = request.form.get("inventory_car_id", type=int)
        customer_id = request.form.get("customer_id", type=int)
        sale_date = request.form.get("sale_date", "").strip()
        payment_type = request.form.get("sale_payment_type", "").strip()

        if payment_type == "Cash":
            sale_price = request.form.get("sale_price", type=float)
            down_payment = None
            monthly_payment = None
            term_months = None
        elif payment_type in ("Finance", "Lease"):
            down_payment = request.form.get("down_payment", type=float) or 0.0
            monthly_payment = request.form.get("monthly_payment", type=float) or 0.0
            term_months = request.form.get("term_months", type=int) or 0
            sale_price = round(down_payment + (monthly_payment * term_months), 2)
        else:
            return "Invalid payment type.", 400

        if not (car_id and customer_id and sale_date and payment_type and sale_price is not None):
            return "Please fill out all required sale fields.", 400

        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("PRAGMA foreign_keys = ON;")
                cur = conn.cursor()

                cur.execute(
                    """
                    SELECT 1
                    FROM Inventory
                    WHERE inventory_car_id = ?
                      AND inventory_car_status = 'Available';
                    """,
                    (car_id,),
                )
                if not cur.fetchone():
                    return "Selected vehicle is not available for sale.", 400

                cur.execute(
                    """
                    SELECT 1
                    FROM User
                    WHERE user_id = ?
                      AND user_role = 'Customer';
                    """,
                    (customer_id,),
                )
                if not cur.fetchone():
                    return "Selected customer not found.", 400

                cur.execute(
                    """
                    INSERT INTO Sale (
                        inventory_car_id,
                        customer_id,
                        sales_rep_id,
                        sale_price,
                        sale_payment_type,
                        sale_date,
                        sale_down_payment,
                        sale_monthly_payment,
                        sale_term_months
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        car_id,
                        customer_id,
                        rep_id,
                        sale_price,
                        payment_type,
                        sale_date,
                        down_payment,
                        monthly_payment,
                        term_months,
                    ),
                )

                cur.execute(
                    """
                    UPDATE Inventory
                    SET inventory_car_status = 'Sold'
                    WHERE inventory_car_id = ?;
                    """,
                    (car_id,),
                )

                conn.commit()
        except sqlite3.IntegrityError as err:
            return f"Could not record sale (vehicle may already be sold): {err}", 400
        except sqlite3.Error as err:
            return f"Database error: {err}", 500

        return redirect(url_for("sales"))

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            cur = conn.cursor()

            cur.execute(
                """
                SELECT
                    i.inventory_car_id,
                    i.inventory_car_year,
                    i.inventory_car_make,
                    i.inventory_car_model,
                    i.inventory_car_color,
                    ct.car_type_body_style,
                    i.inventory_car_mileage,
                    i.inventory_car_price,
                    i.inventory_car_vin,
                    i.inventory_car_status
                FROM Inventory i
                LEFT JOIN CarType ct ON i.car_type_id = ct.car_type_id
                ORDER BY i.inventory_car_id;
                """
            )
            all_cars = cur.fetchall()

            cur.execute(
                """
                SELECT
                    user_id,
                    user_first_name,
                    user_last_name,
                    user_email
                FROM User
                WHERE user_role = 'Customer'
                ORDER BY user_id;
                """
            )
            customers = cur.fetchall()
    except sqlite3.Error as err:
        return f"Database error: {err}", 500

    return render_template(
        "log_sale.html",
        all_cars=all_cars,
        customers=customers,
    )

if __name__ == "__main__":
    app.run(debug=True)
