from flask import Flask, render_template, request, redirect, url_for, make_response

app = Flask(__name__)

# Only valid credentials allowed
USERS = {
    "admin": "1234",
    "abdo": "1234",
}

# Intentional vulnerability: static/predictable session IDs kept active even after /logout
ACTIVE_SESSIONS = {
    "sess_1001": "admin",
    "sess_1002": "abdo",
}

SHIPMENTS = [
    {"id": "ATL-8041", "route": "Casablanca -> Tangier Med", "status": "In Transit", "eta": "18:30"},
    {"id": "ATL-8042", "route": "Rabat -> Marrakech", "status": "Customs Hold", "eta": "Tomorrow"},
    {"id": "ATL-8043", "route": "Berrechid Hub -> Fes", "status": "Delivered", "eta": "Completed"},
]


def get_current_user():
    session_id = request.cookies.get("session_id")
    return ACTIVE_SESSIONS.get(session_id)


@app.route("/")
def index():
    if get_current_user():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        if username in USERS and USERS[username] == password:
            session_id = "sess_1001" if username == "admin" else "sess_1002"
            resp = make_response(redirect(url_for("dashboard")))
            # Intentional vulnerability: httponly=False and secure=False
            resp.set_cookie("session_id", session_id, httponly=False, secure=False, samesite="Lax")
            return resp
        error = "Invalid credentials. Use admin or abdo with password 1234."

    return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))

    role = "Fleet Administrator" if user == "admin" else "Operations Dispatcher"
    return render_template(
        "dashboard.html",
        username=user,
        role=role,
        session_id=request.cookies.get("session_id"),
        shipments=SHIPMENTS,
    )


@app.route("/logout")
def logout():
    resp = make_response(redirect(url_for("login")))
    # Intentional vulnerability: clears browser cookie only, leaving ACTIVE_SESSIONS valid
    resp.delete_cookie("session_id")
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)