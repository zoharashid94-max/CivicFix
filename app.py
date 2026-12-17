
import os
import sqlite3
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("CIVICFIX_SECRET_KEY")

DATABASE = "civicfix.db"

ADMIN_USERNAME = os.environ.get("CIVICFIX_ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.environ.get("CIVICFIX_ADMIN_PASSWORD", "")

# Password hash is generated for verification.
ADMIN_PASSWORD_HASH = (
    generate_password_hash(ADMIN_PASSWORD)
    if ADMIN_PASSWORD
    else None
)


def init_db():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                priority TEXT NOT NULL,
                reporter_name TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def admin_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))

        return view_function(*args, **kwargs)

    return wrapped_view


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/report", methods=["GET", "POST"])
def report_issue():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        priority = request.form.get("priority", "").strip()
        reporter_name = request.form.get("reporter_name", "").strip()
        description = request.form.get("description", "").strip()

        valid_categories = {
            "Roads", "Waste", "Streetlights",
            "Water", "Drainage", "Other"
        }
        valid_priorities = {"Low", "Medium", "High"}

        if not all([
            title, category, location,
            priority, reporter_name, description
        ]):
            return "Please complete all required fields.", 400

        if (
            category not in valid_categories
            or priority not in valid_priorities
        ):
            return "Invalid category or priority.", 400

        with sqlite3.connect(DATABASE) as conn:
            conn.execute("""
                INSERT INTO issues (
                    title, category, location, priority,
                    reporter_name, description
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                title, category, location, priority,
                reporter_name, description
            ))
            conn.commit()

        return redirect(url_for("report_issue", success=1))

    return render_template(
        "report.html",
        success=request.args.get("success") == "1"
    )


@app.route("/issues")
def all_issues():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    priority = request.args.get("priority", "").strip()

    valid_categories = {
        "Roads", "Waste", "Streetlights",
        "Water", "Drainage", "Other"
    }
    valid_priorities = {"Low", "Medium", "High"}

    if category not in valid_categories:
        category = ""

    if priority not in valid_priorities:
        priority = ""

    query = """
        SELECT *
        FROM issues
        WHERE 1=1
    """
    params = []

    if search:
        query += """
            AND (
                title LIKE ?
                OR description LIKE ?
                OR location LIKE ?
                OR reporter_name LIKE ?
            )
        """
        term = f"%{search}%"
        params.extend([term, term, term, term])

    if category:
        query += " AND category = ?"
        params.append(category)

    if priority:
        query += " AND priority = ?"
        params.append(priority)

    query += """
        ORDER BY
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
                ELSE 4
            END,
            created_at DESC
    """

    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        issues = conn.execute(query, params).fetchall()

    return render_template(
        "issues.html",
        issues=issues,
        search=search,
        selected_category=category,
        selected_priority=priority
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("is_admin"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not app.config["SECRET_KEY"]:
            flash("Server security configuration is missing.", "error")
        elif not ADMIN_PASSWORD_HASH or not ADMIN_USERNAME:
            flash("Admin credentials are not configured.", "error")
        elif (
            username == ADMIN_USERNAME
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):
            session.clear()
            session["is_admin"] = True
            session["admin_username"] = ADMIN_USERNAME

            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")

    return render_template("admin_login.html")


@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
@admin_required
def dashboard():
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row

        stats = conn.execute("""
            SELECT
                COUNT(*) AS total_reports,
                SUM(
                    CASE
                        WHEN LOWER(status) = 'pending'
                        THEN 1 ELSE 0
                    END
                ) AS pending_issues,
                SUM(
                    CASE
                        WHEN LOWER(priority) = 'high'
                        THEN 1 ELSE 0
                    END
                ) AS high_priority,
                SUM(
                    CASE
                        WHEN LOWER(status) = 'resolved'
                        THEN 1 ELSE 0
                    END
                ) AS resolved_issues
            FROM issues
        """).fetchone()

        recent_issues = conn.execute("""
            SELECT id, title, category, location,
                   priority, status, created_at
            FROM issues
            ORDER BY created_at DESC
            LIMIT 5
        """).fetchall()

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_issues=recent_issues
    )


@app.route("/admin/issues/<int:issue_id>/status", methods=["POST"])
@admin_required
def update_issue_status(issue_id):
    new_status = request.form.get("status", "").strip()

    if new_status not in {"Pending", "Resolved"}:
        flash("Invalid issue status.", "error")
        return redirect(url_for("dashboard"))

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.execute(
            "UPDATE issues SET status = ? WHERE id = ?",
            (new_status, issue_id)
        )
        conn.commit()

    if cursor.rowcount == 0:
        flash("Issue not found.", "error")
    else:
        flash("Issue status updated successfully.", "success")

    return redirect(url_for("dashboard"))


init_db()

if __name__ == "__main__":
    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "Set CIVICFIX_SECRET_KEY before starting CivicFix."
        )

    app.run(debug=True)
