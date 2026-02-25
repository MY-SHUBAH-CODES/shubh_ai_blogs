from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from .services import ask_groq
from .models import User, Blog
from . import db, bcrypt

main = Blueprint("main", __name__)

# ==========================
# API ROUTE (Postman Use)
# ==========================
@main.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()

        if not data or "prompt" not in data:
            return jsonify({"error": "Prompt is required"}), 400

        prompt = data.get("prompt")

        response = ask_groq(prompt)

        return jsonify({"response": response})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==========================
# HOME - All Blogs (Public)
# ==========================
@main.route("/")
def home():
    blogs = Blog.query.order_by(Blog.created_at.desc()).all()
    return render_template("home.html", blogs=blogs)


# ==========================
# REGISTER
# ==========================
@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            return "User already exists"

        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("main.login"))

    return render_template("register.html")


# ==========================
# LOGIN
# ==========================
@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("main.dashboard"))

        return "Invalid credentials"

    return render_template("login.html")


# ==========================
# LOGOUT
# ==========================
@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.home"))


# ==========================
# DASHBOARD (Generate Page)
# ==========================
@main.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


# ==========================
# GENERATE BLOG
# ==========================
@main.route("/generate", methods=["POST"])
@login_required
def generate():
    prompt = request.form.get("prompt")

    if not prompt:
        return redirect(url_for("main.dashboard"))

    full_prompt = f"""
    Write a professional SEO-optimized blog article about: {prompt}.
    Make it well structured, readable and engaging.
    """

    content = ask_groq(full_prompt)

    return render_template(
        "dashboard.html",
        blog={"title": prompt, "content": content}
    )


# ==========================
# SAVE BLOG
# ==========================
@main.route("/save", methods=["POST"])
@login_required
def save():
    title = request.form.get("title")
    content = request.form.get("content")

    new_blog = Blog(
        title=title,
        content=content,
        user_id=current_user.id
    )

    db.session.add(new_blog)
    db.session.commit()

    return redirect(url_for("main.home"))


# ==========================
# MY BLOGS
# ==========================
@main.route("/my-blogs")
@login_required
def my_blogs():
    blogs = Blog.query.filter_by(user_id=current_user.id) \
                      .order_by(Blog.created_at.desc()) \
                      .all()

    return render_template("my_blogs.html", blogs=blogs)