
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


# Database Connection
def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn


# Display All Students
@app.route("/")
def home():

    conn = get_db()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("index.html", students=students)


# Student Registration Page
@app.route("/register")
def register():
    return render_template("add_student.html")


# Add New Student
@app.route("/add", methods=["POST"])
def add_student():

    name = request.form["name"]
    roll_no = request.form["roll_no"]
    email = request.form["email"]
    course = request.form["course"]

    conn = get_db()

    try:
        conn.execute("""
            INSERT INTO students (name, roll_no, email, course)
            VALUES (?, ?, ?, ?)
        """, (name, roll_no, email, course))

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()
        return "Roll Number Already Exists!"

    conn.close()

    return redirect("/")


# Edit Student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = get_db()

    if request.method == "POST":

        name = request.form["name"]
        roll_no = request.form["roll_no"]
        email = request.form["email"]
        course = request.form["course"]

        try:
            conn.execute("""
                UPDATE students
                SET name=?, roll_no=?, email=?, course=?
                WHERE id=?
            """, (name, roll_no, email, course, id))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Roll Number Already Exists!"

        conn.close()

        return redirect("/")

    student = conn.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()

    conn.close()

    if student is None:
        return "Student Not Found!"

    return render_template("edit_student.html", student=student)


# Delete Student
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id=?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# Search Student
@app.route("/search", methods=["GET"])
def search_student():

    keyword = request.args.get("keyword", "")

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students
        WHERE name LIKE ? OR roll_no LIKE ?
        ORDER BY id DESC
    """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    conn.close()

    return render_template("index.html", students=students)


# Run Flask Application
if __name__ == "__main__":
    app.run(debug=True)
