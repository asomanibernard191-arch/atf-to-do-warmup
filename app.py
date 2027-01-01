import os
import sqlite3
from functools import wraps
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "todo.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-in-production")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


# ---------- Auth Routes ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "error")
            return render_template("register.html")

        with get_connection() as conn:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()
            if existing:
                flash("An account with that email already exists.", "error")
                return render_template("register.html")

            password_hash = generate_password_hash(password)
            cursor = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (email, password_hash),
            )
            user_id = cursor.lastrowid
            # Give every new user a starter list
            conn.execute(
                "INSERT INTO lists (user_id, title) VALUES (?, ?)",
                (user_id, "My First List"),
            )

        session.clear()
        session["user_id"] = user_id
        session["user_email"] = email
        flash("Account created! Welcome.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_connection() as conn:
            user = conn.execute(
                "SELECT id, email, password_hash FROM users WHERE email = ?",
                (email,),
            ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------- Dashboard, Lists & Todos Routes ----------

@app.route("/")
@login_required
def dashboard():
    user_id = session["user_id"]
    selected_list_id = request.args.get("list_id", type=int)

    with get_connection() as conn:
        lists = conn.execute(
                  """
                    SELECT lists.id, lists.title, COUNT(todos.id) AS open_count
                    FROM lists
                    LEFT JOIN todos ON todos.list_id = lists.id AND todos.is_done = 0
                    WHERE lists.user_id = ?
                    GROUP BY lists.id, lists.title
                    ORDER BY lists.id ASC
                 """,
                (user_id,),
            ).fetchall()

        active_list = None
        if lists:
            if selected_list_id:
                active_list = next(
                    (lst for lst in lists if lst["id"] == selected_list_id), None
                )
            if active_list is None:
                active_list = lists[0]

        todos = []
        open_count = 0
        if active_list:
            todos = conn.execute(
                """
                SELECT id, list_id, title, is_done
                FROM todos
                WHERE list_id = ? AND user_id = ?
                ORDER BY is_done ASC, id DESC
                """,
                (active_list["id"], user_id),
            ).fetchall()
            open_count = sum(1 for t in todos if t["is_done"] == 0)

    return render_template(
        "dashboard.html",
        lists=lists,
        active_list=active_list,
        todos=todos,
        open_count=open_count,
    )


@app.route("/lists", methods=["POST"])
@login_required
def create_list():
    title = request.form.get("title", "").strip()
    if not title:
        flash("List title cannot be empty.", "error")
        return redirect(url_for("dashboard"))

    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO lists (user_id, title) VALUES (?, ?)",
            (session["user_id"], title),
        )
        new_list_id = cursor.lastrowid

    return redirect(url_for("dashboard", list_id=new_list_id))


@app.route("/lists/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id: int):
    title = request.form.get("title", "").strip()
    user_id = session["user_id"]
    if not title:
        flash("List title cannot be empty.", "error")
        return redirect(url_for("dashboard", list_id=list_id))

    with get_connection() as conn:
        owned = conn.execute(
            "SELECT id FROM lists WHERE id = ? AND user_id = ?",
            (list_id, user_id),
        ).fetchone()
        if owned is None:
            flash("List not found.", "error")
            return redirect(url_for("dashboard"))

        conn.execute(
            "UPDATE lists SET title = ? WHERE id = ? AND user_id = ?",
            (title, list_id, user_id),
        )

    flash("List renamed.", "success")
    return redirect(url_for("dashboard", list_id=list_id))


@app.route("/lists/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id: int):
    user_id = session["user_id"]
    with get_connection() as conn:
        owned = conn.execute(
            "SELECT id FROM lists WHERE id = ? AND user_id = ?",
            (list_id, user_id),
        ).fetchone()
        if owned is None:
            flash("List not found.", "error")
            return redirect(url_for("dashboard"))

        # Delete child todos first in case foreign keys aren't ON DELETE CASCADE
        conn.execute(
            "DELETE FROM todos WHERE list_id = ? AND user_id = ?",
            (list_id, user_id),
        )
        conn.execute(
            "DELETE FROM lists WHERE id = ? AND user_id = ?",
            (list_id, user_id),
        )

    flash("List deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/todos/<int:todo_id>/edit", methods=["POST"])
@login_required
def edit_todo(todo_id: int):
    title = request.form.get("title", "").strip()
    user_id = session["user_id"]

    with get_connection() as conn:
        todo = conn.execute(
            "SELECT id, list_id FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id),
        ).fetchone()
        if todo is None:
            flash("Task not found.", "error")
            return redirect(url_for("dashboard"))

        if not title:
            flash("Task title cannot be empty.", "error")
            return redirect(url_for("dashboard", list_id=todo["list_id"]))

        conn.execute(
            "UPDATE todos SET title = ? WHERE id = ? AND user_id = ?",
            (title, todo_id, user_id),
        )

    flash("Task updated.", "success")
    return redirect(url_for("dashboard", list_id=todo["list_id"]))


@app.route("/todos", methods=["POST"])
@login_required
def create_todo():
    list_id = request.form.get("list_id", type=int)
    title = request.form.get("title", "").strip()
    user_id = session["user_id"]

    if not list_id or not title:
        flash("Please choose a list and enter a task.", "error")
        return redirect(url_for("dashboard", list_id=list_id))

    with get_connection() as conn:
        owned_list = conn.execute(
            "SELECT id FROM lists WHERE id = ? AND user_id = ?",
            (list_id, user_id),
        ).fetchone()
        if owned_list is None:
            flash("List not found.", "error")
            return redirect(url_for("dashboard"))

        conn.execute(
            "INSERT INTO todos (list_id, user_id, title, is_done) VALUES (?, ?, ?, 0)",
            (list_id, user_id, title),
        )

    return redirect(url_for("dashboard", list_id=list_id))


@app.route("/todos/<int:todo_id>/toggle", methods=["POST"])
@login_required
def toggle_todo(todo_id: int):
    user_id = session["user_id"]
    with get_connection() as conn:
        todo = conn.execute(
            "SELECT id, list_id, is_done FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id),
        ).fetchone()
        if todo is None:
            flash("Task not found.", "error")
            return redirect(url_for("dashboard"))

        new_state = 0 if todo["is_done"] == 1 else 1
        conn.execute(
            "UPDATE todos SET is_done = ? WHERE id = ? AND user_id = ?",
            (new_state, todo_id, user_id),
        )
        return redirect(url_for("dashboard", list_id=todo["list_id"]))


@app.route("/todos/<int:todo_id>/delete", methods=["POST"])
@login_required
def delete_todo(todo_id: int):
    user_id = session["user_id"]
    with get_connection() as conn:
        todo = conn.execute(
            "SELECT id, list_id FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id),
        ).fetchone()
        if todo is None:
            flash("Task not found.", "error")
            return redirect(url_for("dashboard"))

        conn.execute(
            "DELETE FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id),
        )
        return redirect(url_for("dashboard", list_id=todo["list_id"]))


if __name__ == "__main__":
    app.run(debug=True)
