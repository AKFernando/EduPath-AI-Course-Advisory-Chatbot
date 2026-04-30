import json

from bson import ObjectId
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from admin.auth import login_required
from database.course_repository import CourseRepository
from database.db import MongoConnection
from database.faq_repository import FAQRepository
from database.history_repository import HistoryRepository
from database.unknown_repository import UnknownRepository

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        users_col = MongoConnection.get_db()["admin_users"]
        admin_user = users_col.find_one({"username": username})

        if admin_user and check_password_hash(admin_user.get("password_hash", ""), password):
            session["admin_logged_in"] = True
            flash("Login successful. Welcome to the dashboard!")
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.")

    return render_template("admin_login.html")


@admin_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin.login"))


@admin_bp.route("/dashboard")
@login_required
def dashboard():
    course_repo = CourseRepository()
    faq_repo = FAQRepository()
    unknown_repo = UnknownRepository()
    history_repo = HistoryRepository()

    stats = {
        "total_courses": len(course_repo.get_all()),
        "total_faqs": len(faq_repo.get_all()),
        "pending_unknown": len([q for q in unknown_repo.get_all() if q.get("status") == "pending"]),
        "total_messages": history_repo.total_messages(),
    }
    return render_template("admin_dashboard.html", stats=stats)


@admin_bp.route("/unknown-questions", methods=["GET", "POST"])
@login_required
def unknown_questions():
    unknown_repo = UnknownRepository()
    faq_repo = FAQRepository()

    if request.method == "POST":
        question_id = request.form.get("question_id")
        intent = request.form.get("intent", "unknown").strip()
        original_question = request.form.get("original_question", "").strip()
        answer = request.form.get("answer", "").strip()
        keywords = [k.strip().lower() for k in request.form.get("keywords", "").split(",") if k.strip()]

        if answer and intent:
            faq_repo.create(
                {
                    "intent": intent,
                    "question": original_question or "Trained from unknown",
                    "answer": answer,
                    "keywords": keywords,
                }
            )
            unknown_repo.mark_trained(ObjectId(question_id))
            flash("Unknown question trained successfully.")
        else:
            flash("Intent and answer are required to train.")

    questions = unknown_repo.get_all()
    return render_template("unknown_questions.html", questions=questions)


@admin_bp.route("/faqs", methods=["GET", "POST"])
@login_required
def faqs():
    faq_repo = FAQRepository()
    if request.method == "POST":
        faq_id = request.form.get("faq_id")
        data = {
            "intent": request.form.get("intent", "").strip(),
            "question": request.form.get("question", "").strip(),
            "answer": request.form.get("answer", "").strip(),
            "keywords": [k.strip().lower() for k in request.form.get("keywords", "").split(",") if k.strip()],
        }

        action = request.form.get("action")
        if action == "delete" and faq_id:
            faq_repo.delete(ObjectId(faq_id))
            flash("FAQ deleted.")
        elif faq_id:
            faq_repo.update(ObjectId(faq_id), data)
            flash("FAQ updated.")
        else:
            faq_repo.create(data)
            flash("FAQ created.")

    return render_template("manage_faqs.html", faqs=faq_repo.get_all())


@admin_bp.route("/courses", methods=["GET", "POST"])
@login_required
def courses():
    course_repo = CourseRepository()
    if request.method == "POST":
        course_id = request.form.get("course_id")
        timetable_raw = request.form.get("timetable_options", "[]").strip()
        try:
            timetable_options = json.loads(timetable_raw) if timetable_raw else []
            if not isinstance(timetable_options, list):
                timetable_options = []
        except json.JSONDecodeError:
            timetable_options = []
        data = {
            "name": request.form.get("name", "").strip(),
            "course_name": request.form.get("name", "").strip(),
            "short_description": request.form.get("short_description", "").strip(),
            "course_outline": [m.strip() for m in request.form.get("course_outline", "").split("\n") if m.strip()],
            "duration": request.form.get("duration", "").strip(),
            "entry_requirements": request.form.get("entry_requirements", "").strip(),
            "fee": request.form.get("fee", "").strip(),
            "registration_fee": request.form.get("registration_fee", "").strip(),
            "remaining_balance": request.form.get("remaining_balance", "").strip(),
            "installment_monthly_range": request.form.get("installment_monthly_range", "").strip(),
            "installment_duration": request.form.get("installment_duration", "").strip(),
            "next_intake": request.form.get("next_intake", "").strip(),
            "upcoming_intakes": [i.strip() for i in request.form.get("upcoming_intakes", "").split(",") if i.strip()],
            "delivery_mode": [d.strip() for d in request.form.get("delivery_mode", "").split(",") if d.strip()],
            "delivery": [d.strip() for d in request.form.get("delivery", "").split(",") if d.strip()],
            "branches": [b.strip() for b in request.form.get("branches", "").split(",") if b.strip()],
            "career_paths": [c.strip() for c in request.form.get("career_paths", "").split(",") if c.strip()],
            "careers": [c.strip() for c in request.form.get("careers", "").split(",") if c.strip()],
            "contact_number": request.form.get("contact_number", "").strip(),
            "timetable_options": timetable_options,
            "keywords": [k.strip().lower() for k in request.form.get("keywords", "").split(",") if k.strip()],
        }

        action = request.form.get("action")
        if action == "delete" and course_id:
            course_repo.delete(ObjectId(course_id))
            flash("Course deleted.")
        elif course_id:
            course_repo.update(ObjectId(course_id), data)
            flash("Course updated.")
        else:
            course_repo.create(data)
            flash("Course created.")

    return render_template("manage_courses.html", courses=course_repo.get_all())


@admin_bp.route("/branches", methods=["GET", "POST"])
@login_required
def branches():
    branches_col = MongoConnection.get_db()["branches"]
    if request.method == "POST":
        branch_id = request.form.get("branch_id")
        data = {
            "name": request.form.get("name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "email": request.form.get("email", "").strip(),
            "address": request.form.get("address", "").strip(),
            "registration_link": request.form.get("registration_link", "").strip(),
        }
        action = request.form.get("action")
        if action == "delete" and branch_id:
            branches_col.delete_one({"_id": ObjectId(branch_id)})
            flash("Branch deleted.")
        elif branch_id:
            branches_col.update_one({"_id": ObjectId(branch_id)}, {"$set": data})
            flash("Branch updated.")
        else:
            branches_col.insert_one(data)
            flash("Branch created.")
    all_branches = list(branches_col.find().sort("name", 1))
    return render_template("manage_branches.html", branches=all_branches)
