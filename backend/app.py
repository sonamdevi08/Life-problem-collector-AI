"""
Life Problem Collector AI - Backend
=====================================
Full-stack Python backend: Flask REST API + SQLite (SQLAlchemy) +
bcrypt/JWT auth + scikit-learn category classifier + VADER sentiment
analysis + pandas/matplotlib analytics + photo upload.

Setup:
    pip install -r requirements.txt
    python train_model.py      # trains the category classifier (run once)
    python app.py              # starts the server on http://localhost:5000
"""

import os
from datetime import datetime

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from models import db, User, Problem, Category, seed_categories
from auth import hash_password, verify_password, generate_token, token_required
import ai_module
import analytics

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "problem_collector.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB max upload

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
db.init_app(app)

with app.app_context():
    db.create_all()
    seed_categories()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------
# MODULE 1 & 2 + Step 3: REGISTER / LOGIN (bcrypt + JWT)
# ---------------------------------------------------------------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(force=True)

    required = ["user_id", "name", "age", "gender", "mobile", "email", "password"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    if User.query.get(data["user_id"]):
        return jsonify({"error": "User ID already exists"}), 409
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(
        id=data["user_id"],
        name=data["name"],
        age=data["age"],
        gender=data["gender"],
        mobile=data["mobile"],
        email=data["email"],
        password_hash=hash_password(data["password"]),
        city=data.get("city", "NA"),
        occupation=data.get("occupation", "NA"),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registered successfully", "user_id": user.id}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    identifier = data.get("identifier", "")
    password = data.get("password", "")

    user = User.query.filter(
        (User.id == identifier) | (User.email == identifier)
    ).first()

    if not user or not verify_password(password, user.password_hash):
        return jsonify({"error": "Invalid credentials"}), 401

    token = generate_token(user.id)
    return jsonify({"message": "Login successful", "token": token, "user": user.to_dict()}), 200


# ---------------------------------------------------------------
# MODULE 3: SUBMIT PROBLEM (protected + real AI analysis + photo upload)
# ---------------------------------------------------------------
@app.route("/api/problems", methods=["POST"])
@token_required
def submit_problem():
    # multipart/form-data (photo ke sath) ya JSON dono support karta hai
    if request.content_type and "multipart/form-data" in request.content_type:
        form = request.form
        title = form.get("title")
        desc = form.get("desc")
        city = form.get("city", "NA")
        date = form.get("date")
        photo_file = request.files.get("photo")
    else:
        form = request.get_json(force=True) or {}
        title = form.get("title")
        desc = form.get("desc")
        city = form.get("city", "NA")
        date = form.get("date")
        photo_file = None

    if not title or not desc:
        return jsonify({"error": "title and desc are required"}), 400

    # Step 4: real AI/NLP analysis - category/frequency/severity/sentiment
    try:
        analysis = ai_module.full_analysis(desc)
    except ai_module.ModelNotTrainedError as e:
        return jsonify({"error": str(e)}), 500

    photo_path = None
    if photo_file and photo_file.filename and allowed_file(photo_file.filename):
        filename = secure_filename(f"{request.current_user_id}_{datetime.utcnow().timestamp()}_{photo_file.filename}")
        photo_file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        photo_path = filename

    problem = Problem(
        title=title,
        desc=desc,
        category=analysis["category"],
        frequency=analysis["frequency"],
        severity=analysis["severity"],
        sentiment=analysis["sentiment"],
        city=city or "NA",
        date=date or datetime.now().strftime("%Y-%m-%d"),
        photo_path=photo_path,
        fake=False,
        user_id=request.current_user_id,
    )
    db.session.add(problem)
    db.session.commit()

    return jsonify({"message": "Problem submitted", "problem": problem.to_dict()}), 201


@app.route("/api/problems", methods=["GET"])
def get_all_problems():
    return jsonify([p.to_dict() for p in Problem.query.all()]), 200


@app.route("/api/problems/<int:problem_id>", methods=["DELETE"])
@token_required
def delete_problem(problem_id):
    problem = Problem.query.get(problem_id)
    if not problem:
        return jsonify({"error": "Problem not found"}), 404
    db.session.delete(problem)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


@app.route("/uploads/<filename>")
def get_uploaded_photo(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# ---------------------------------------------------------------
# MODULE 5: SEARCH
# ---------------------------------------------------------------
@app.route("/api/problems/search", methods=["GET"])
def search_problems():
    keyword = request.args.get("keyword", "").lower()
    date = request.args.get("date", "")
    category = request.args.get("category", "")
    user = request.args.get("user", "").lower()
    city = request.args.get("city", "").lower()

    query = Problem.query
    if date:
        query = query.filter(Problem.date == date)
    if category:
        query = query.filter(Problem.category == category)
    if city:
        query = query.filter(Problem.city.ilike(f"%{city}%"))
    results = query.all()

    if keyword:
        results = [p for p in results if keyword in p.title.lower() or keyword in p.desc.lower()]
    if user:
        results = [p for p in results if p.author and user in p.author.name.lower()]

    return jsonify([p.to_dict() for p in results]), 200


# ---------------------------------------------------------------
# MODULE 4: CATEGORIES
# ---------------------------------------------------------------
@app.route("/api/categories", methods=["GET"])
def get_categories():
    return jsonify([c.to_dict() for c in Category.query.all()]), 200


@app.route("/api/categories", methods=["POST"])
@token_required
def add_category():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Category name required"}), 400
    if Category.query.filter(Category.name.ilike(name)).first():
        return jsonify({"error": "Category already exists"}), 409
    db.session.add(Category(name=name, icon="fa-tag"))
    db.session.commit()
    return jsonify({"message": "Category added"}), 201


@app.route("/api/categories/<name>", methods=["DELETE"])
@token_required
def delete_category(name):
    category = Category.query.filter_by(name=name).first()
    if not category:
        return jsonify({"error": "Category not found"}), 404
    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


# ---------------------------------------------------------------
# MODULE 6: DASHBOARD STATS
# ---------------------------------------------------------------
@app.route("/api/dashboard/stats", methods=["GET"])
def dashboard_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    real_problems = Problem.query.filter_by(fake=False).all()

    category_counts = {}
    for p in real_problems:
        category_counts[p.category] = category_counts.get(p.category, 0) + 1
    top_category = max(category_counts, key=category_counts.get) if category_counts else "-"

    stats = {
        "total_users": User.query.count(),
        "total_problems": len(real_problems),
        "today_problems": len([p for p in real_problems if p.date == today]),
        "top_category": top_category,
        "high_severity": len([p for p in real_problems if p.severity in ("High", "Critical")]),
        "active_users": User.query.filter_by(status="Active").count(),
    }
    return jsonify(stats), 200


# ---------------------------------------------------------------
# Step 4: AI ANALYSIS endpoint (real ML/NLP - not fake keyword matching)
# ---------------------------------------------------------------
@app.route("/api/ai/analyze", methods=["POST"])
def ai_analyze():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    try:
        result = ai_module.full_analysis(text)
    except ai_module.ModelNotTrainedError as e:
        return jsonify({"error": str(e)}), 500

    similar_count = Problem.query.filter_by(category=result["category"], fake=False).count()
    result["similar_problems"] = similar_count
    return jsonify(result), 200


# ---------------------------------------------------------------
# Step 5: ANALYTICS - pandas + matplotlib charts (base64 PNGs)
# ---------------------------------------------------------------
@app.route("/api/analytics/charts", methods=["GET"])
def analytics_charts():
    problems = [p.to_dict() for p in Problem.query.filter_by(fake=False).all()]
    charts = analytics.generate_all_charts(problems)
    return jsonify(charts), 200


# ---------------------------------------------------------------
# MODULE 9: ADMIN
# ---------------------------------------------------------------
@app.route("/api/admin/users", methods=["GET"])
@token_required
def admin_users():
    return jsonify([u.to_dict() for u in User.query.all()]), 200


@app.route("/api/admin/problems/fake", methods=["DELETE"])
@token_required
def delete_fake_problems():
    fake_problems = Problem.query.filter_by(fake=True).all()
    count = len(fake_problems)
    for p in fake_problems:
        db.session.delete(p)
    db.session.commit()
    return jsonify({"message": f"Deleted {count} fake problem(s)"}), 200


# ---------------------------------------------------------------
# MODULE 10: PROFILE
# ---------------------------------------------------------------
@app.route("/api/users/<user_id>", methods=["GET"])
@token_required
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200


@app.route("/api/users/<user_id>", methods=["PATCH"])
@token_required
def update_user(user_id):
    if request.current_user_id != user_id:
        return jsonify({"error": "You can only update your own profile"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(force=True)
    for field in ["name", "mobile", "email", "city", "occupation"]:
        if field in data and data[field]:
            setattr(user, field, data[field])

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()}), 200


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
