from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)


# Database connection
def get_db_connection():
    conn = sqlite3.connect("jobs.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            job_role TEXT NOT NULL,
            location TEXT NOT NULL,
            job_type TEXT NOT NULL,
            salary TEXT,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/", methods=["GET", "POST"])
def home():

    # Add new application
    if request.method == "POST":

        company_name = request.form["company_name"]
        job_role = request.form["job_role"]
        location = request.form["location"]
        job_type = request.form["job_type"]
        salary = request.form["salary"]
        status = request.form["status"]

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO applications
            (company_name, job_role, location, job_type, salary, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            company_name,
            job_role,
            location,
            job_type,
            salary,
            status
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    # Search and filter
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "")

    conn = get_db_connection()

    query = "SELECT * FROM applications WHERE 1=1"
    params = []

    if search:
        query += """
            AND (company_name LIKE ? OR job_role LIKE ?)
        """
        params.extend([
            "%" + search + "%",
            "%" + search + "%"
        ])

    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id DESC"

    applications = conn.execute(
        query, params
    ).fetchall()

    # Dashboard statistics
    total = conn.execute(
        "SELECT COUNT(*) FROM applications"
    ).fetchone()[0]

    interviews = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE status = ?",
        ("Interview Scheduled",)
    ).fetchone()[0]

    selected = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE status = ?",
        ("Selected",)
    ).fetchone()[0]

    rejected = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE status = ?",
        ("Rejected",)
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        applications=applications,
        search=search,
        status=status,
        total=total,
        interviews=interviews,
        selected=selected,
        rejected=rejected
    )


# Delete application
@app.route("/delete/<int:id>", methods=["POST"])
def delete_application(id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM applications WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Edit application
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_application(id):

    conn = get_db_connection()

    if request.method == "POST":

        company_name = request.form["company_name"]
        job_role = request.form["job_role"]
        location = request.form["location"]
        job_type = request.form["job_type"]
        salary = request.form["salary"]
        status = request.form["status"]

        conn.execute("""
            UPDATE applications
            SET company_name = ?,
                job_role = ?,
                location = ?,
                job_type = ?,
                salary = ?,
                status = ?
            WHERE id = ?
        """, (
            company_name,
            job_role,
            location,
            job_type,
            salary,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    application = conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (id,)
    ).fetchone()

    conn.close()

    if application is None:
        return redirect(url_for("home"))

    return render_template(
        "edit.html",
        application=application
    )


init_db()

if __name__ == "__main__":
    app.run(debug=False)
