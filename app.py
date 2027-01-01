from flask import Flask, render_template, g, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask_mail import Mail, Message
from database.db import close_db, init_db, seed_db, get_db

def generate_reset_token(email, salt='password-reset-salt'):
    serializer = Serializer(app.secret_key, salt)
    return serializer.dumps(email, salt)

def verify_reset_token(token, salt='password-reset-salt', expiration=1800):
    serializer = Serializer(app.secret_key, salt)
    try:
        email = serializer.loads(
            token,
            salt=salt,
            max_age=expiration
        )
        return email
    except (BadSignature, ValueError):
        return None

app = Flask(__name__)
import os
import random
import string
from datetime import datetime, timedelta
from itsdangerous import URLSafeTimedSerializer as Serializer, BadSignature
import json

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# Configure Flask-Mail
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 465))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS') == 'True'
app.config['MAIL_USE_SSL'] = os.environ.get('MAIL_USE_SSL') == 'True'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')

mail = Mail(app)
app.teardown_appcontext(close_db)


# ------------------------------------------------------------------ #
# Auth helpers                                                       #
# ------------------------------------------------------------------ #

def login_required(view):
    """Decorator: redirect to login unless the user is logged in."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


def current_user():
    """Return the logged-in user's Row, or None."""
    user_id = session.get("user_id")
    if user_id is None:
        return None
    db = get_db()
    return db.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()


def get_db():
    """Lazily import to avoid a circular import with database.db."""
    from database.db import get_db as _get_db
    return _get_db()


# ------------------------------------------------------------------ #
# CLI commands                                                       #
# ------------------------------------------------------------------ #

@app.cli.command("init-db")
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    print("Initialized the database.")


@app.cli.command("seed-db")
def seed_db_command():
    """Seed the database with sample data."""
    seed_db()
    print("Seeded the database.")


# ------------------------------------------------------------------ #
# Routes                                                             #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return render_template("register.html", error="Please fill in all fields.", name=name, email=email)

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("An account with that email already exists.", "error")
            return render_template("register.html", error="An account with that email already exists.", name=name, email=email)

        password_hash = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        )
        db.commit()

        user = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = name

        flash("Account created — welcome to Fulora!", "success")
        return redirect(url_for("profile"))

    return render_template("register.html")



@app.route("/forgot-password", methods=["GET", "POST"])
@app.route("/reset-password/<token>", methods=["GET", "POST"])
@app.route("/reset-password", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return render_template("login.html", error="Please enter both email and password.", email=email)

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
            return render_template("login.html", error="Invalid email or password.", email=email)

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]

        flash(f"Welcome back, {user['name']}!", "success")
        return redirect(url_for("profile"))

    return render_template("login.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")
@app.route("/logout")
def logout():
    session.clear()
    flash("You've been signed out.", "info")
    return redirect(url_for("landing"))


@app.route("/profile")
@login_required
def profile():
    user = current_user()
    db = get_db()
    expenses = db.execute(
        "SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC",
        (user["id"],),
    ).fetchall()
    return render_template("profile.html", user=user, expenses=expenses)


# ------------------------------------------------------------------ #
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not email:
            flash("Please enter your email address.", "error")
            return render_template("forgot_password.html")

        user = get_db().execute(
            "SELECT id, email FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        # Always show the same message to avoid email enumeration
        flash("If this email is registered, a reset link has been sent.", "info")

        # Generate token and send email (only if user exists)
        if user:
            token = generate_reset_token(email)
            reset_url = url_for('reset_password', token=token, _external=True)
            msg = Message(
                subject="Fulora Password Reset Request",
                sender=os.environ.get('MAIL_USERNAME'),
                recipients=[email],
                body=f"""Click this link to reset your password:\n\n{reset_url}\n\nThis link expires in 30 minutes."""
            )
            try:
                mail.send(msg)
            except Exception as e:
                app.logger.error(f"Error sending password reset email: {str(e)}")
                flash("Error sending reset email. Please try again later.", "error")
                return render_template("forgot_password.html")

        return redirect(url_for('forgot_password'))

    return render_template("forgot_password.html")

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    email = verify_reset_token(token)
    if not email:
        flash("Invalid or expired reset link.", "error")
        return redirect(url_for('forgot_password'))

    if request.method == "POST":
        password1 = request.form.get("password1", "")
        password2 = request.form.get("password2", "")

        if not password1 or not password2:
            flash("Please fill in both password fields.", "error")
        elif password1 != password2:
            flash("Passwords do not match.", "error")
        elif len(password1) < 8:
            flash("Password must be at least 8 characters.", "error")
        else:
            # Update password
            db = get_db()
            db.execute(
                "UPDATE users SET password_hash = ? WHERE email = ?",
                (generate_password_hash(password1), email)
            )
            db.commit()
            flash("Password reset successfully!", "success")
            return redirect(url_for('login'))

    return render_template("reset_password.html", token=token)

# [Existing login/register routes remain unchanged]
# ------------------------------------------------------------------ #

@app.route("/expenses/add", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        amount = request.form.get("amount", 0, type=float)
        category = request.form.get("category", "")
        date = request.form.get("date", "")
        description = request.form.get("description", "").strip()

        if not amount or not category or not date:
            flash("Please fill in all required fields.", "error")
            return render_template("add_expense.html", amount=amount, category=category, date=date, description=description)

        db = get_db()
        user = current_user()
        db.execute(
            "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
            (user["id"], amount, category, description, date),
        )
        db.commit()

        flash(f"Expense of ₹{amount:.2f} added successfully!", "success")
        return redirect(url_for("profile"))

    return render_template("add_expense.html")


@app.route("/expenses/<int:id>/edit")
@login_required
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
@login_required
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    load_dotenv()
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=True, port=port, host='0.0.0.0')
