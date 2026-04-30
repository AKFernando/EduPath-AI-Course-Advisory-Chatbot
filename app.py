import uuid

from flask import Flask, jsonify, render_template, request, session
from pymongo.errors import PyMongoError

from admin.admin_routes import admin_bp
from config import Config
from database.course_repository import CourseRepository
from database.db import MongoConnection
from database.faq_repository import FAQRepository
from database.history_repository import HistoryRepository
from database.unknown_repository import UnknownRepository
from nlp.intent_engine import detect_intent_and_confidence
from nlp.recommendation_engine import RECOMMENDATION_QUESTIONS, recommend_courses
from nlp.response_engine import DEFAULT_UNKNOWN, get_emotion, pick_response

app = Flask(__name__)
app.config.from_object(Config)
app.register_blueprint(admin_bp)

recommendation_state = {}
conversation_context = {}


def normalize_text(value):
    return (value or "").strip().lower()


def get_course_name(course):
    return course.get("course_name") or course.get("name", "")


def get_session_id():
    if "chat_session_id" not in session:
        session["chat_session_id"] = str(uuid.uuid4())
    return session["chat_session_id"]


def get_context(session_id):
    if session_id not in conversation_context:
        conversation_context[session_id] = {
            "last_selected_course": None,
            "pending_action": "none",
            "last_bot_offer": None,
            "awaiting_installment_course": False,
            "awaiting_course_for_timetable": False,
        }
    return conversation_context[session_id]


@app.route("/")
def home():
    return render_template("index.html")


def is_how_are_you(message):
    lowered = normalize_text(message)
    return lowered in {"how are you", "how are you doing", "how are u"} or "how are you" in lowered


def is_affirmative(message):
    return normalize_text(message) in {"yes", "yess", "yeah", "yep", "sure", "ok", "okay", "tell me", "please", "go ahead"}


def is_installment_request(message):
    msg = normalize_text(message)
    return "installment" in msg or "monthly" in msg or "pay in parts" in msg


def is_timetable_query(message):
    msg = normalize_text(message)
    return any(term in msg for term in ["weekdays or weekend", "weekend classes", "class times", "timetable", "schedule", "weekend", "weekday"])


def is_branch_query(message):
    msg = normalize_text(message)
    return any(
        term in msg
        for term in [
            "which branch is near",
            "branch",
            "where can i register",
            "nearest branch",
            "contact branch",
            "register at",
            "negombo branch",
        ]
    )


def is_generic_installment_question(message):
    msg = normalize_text(message)
    return any(
        phrase in msg
        for phrase in [
            "do you have installment",
            "do you offer installment",
            "can i pay monthly",
            "can i pay in parts",
            "installment plans",
        ]
    ) and "for " not in msg


def is_networking_recommendation_query(message):
    msg = normalize_text(message)
    return ("network" in msg or "networking" in msg) and any(x in msg for x in ["best", "recommend", "which course", "i like"])


def is_programming_recommendation_query(message):
    msg = normalize_text(message)
    has_programming = any(x in msg for x in ["programming", "coding", "software development", "developer", "apps"])
    return has_programming and any(x in msg for x in ["best", "recommend", "which course", "i like"])


def find_course_by_message(message, courses):
    msg = normalize_text(message)
    aliases = {
        "software engineering": "HND in Software Engineering",
        "hnd software": "HND in Software Engineering",
        "bsc it": "BSc (Hons) Information Technology",
        "information technology": "BSc (Hons) Information Technology",
        "cybersecurity": "Diploma in Cybersecurity",
        "cyber security": "Diploma in Cybersecurity",
        "data science": "Diploma in Data Science and AI",
        "ai": "Diploma in Data Science and AI",
        "networking": "Diploma in Networking",
        "network": "Diploma in Networking",
        "foundation": "Foundation in Computing",
        "foundation computing": "Foundation in Computing",
        "basic computing": "Foundation in Computing",
    }
    for alias, canonical in aliases.items():
        if alias in msg:
            return next((c for c in courses if get_course_name(c) == canonical), None)
    for course in courses:
        if normalize_text(get_course_name(course)) in msg:
            return course
        for kw in course.get("keywords", []):
            if normalize_text(kw) in msg:
                return course
    return None


def get_branches_map():
    defaults = {
        "colombo": {
            "name": "Colombo",
            "phone": "011-0000000",
            "email": "colombo@edupathai.lk",
            "address": "No. 10, Main Road, Colombo",
            "registration_link": "https://example.com/register/colombo",
        },
        "kandy": {
            "name": "Kandy",
            "phone": "081-0000000",
            "email": "kandy@edupathai.lk",
            "address": "No. 20, City Centre Road, Kandy",
            "registration_link": "https://example.com/register/kandy",
        },
        "kurunegala": {
            "name": "Kurunegala",
            "phone": "037-0000000",
            "email": "kurunegala@edupathai.lk",
            "address": "No. 30, Lake Road, Kurunegala",
            "registration_link": "https://example.com/register/kurunegala",
        },
        "galle": {
            "name": "Galle",
            "phone": "091-0000000",
            "email": "galle@edupathai.lk",
            "address": "No. 40, Fort Road, Galle",
            "registration_link": "https://example.com/register/galle",
        },
        "negombo": {
            "name": "Negombo",
            "phone": "031-0000000",
            "email": "negombo@edupathai.lk",
            "address": "No. 50, Main Street, Negombo",
            "registration_link": "https://example.com/register/negombo",
        },
    }
    try:
        rows = list(MongoConnection.get_db()["branches"].find({}))
        if rows:
            mapped = {}
            for item in rows:
                mapped[normalize_text(item.get("name"))] = item
            return mapped
    except Exception:
        pass
    return defaults


def find_branch_by_message(message, branches_map):
    msg = normalize_text(message)
    for key, branch in branches_map.items():
        if key in msg:
            return branch
    return None


def branch_prompt():
    return (
        "Sure 😊 Which branch is nearest for you?\n\n"
        "1. Colombo\n"
        "2. Kandy\n"
        "3. Kurunegala\n"
        "4. Galle\n"
        "5. Negombo\n\n"
        "Please type the branch name."
    )


def format_branch_details(branch):
    return (
        f"Great! Here are the {branch.get('name')} branch details:\n\n"
        "📍 Branch:\n"
        f"{branch.get('name')}\n\n"
        "🏢 Address:\n"
        f"{branch.get('address')}\n\n"
        "📞 Phone:\n"
        f"{branch.get('phone')}\n\n"
        "📧 Email:\n"
        f"{branch.get('email')}\n\n"
        "📝 Registration Link:\n"
        f"{branch.get('registration_link')}\n\n"
        "⚠️ These are prototype/demo details.\n"
        "👉 You can contact this branch to confirm course availability, timetable, fees, and installment options."
    )


def format_course_list(courses):
    lines = ["Great question! Here are our available courses:\n"]
    hints = {
        "HND in Software Engineering": "Best for coding and software development",
        "BSc (Hons) Information Technology": "Broad IT knowledge and career flexibility",
        "Diploma in Cybersecurity": "Focus on security and ethical hacking",
        "Diploma in Data Science and AI": "Focus on data, AI, and analytics",
        "Diploma in Networking": "Focus on network infrastructure",
        "Foundation in Computing": "Beginner-friendly entry to IT",
    }
    for idx, course in enumerate(courses, start=1):
        cname = get_course_name(course)
        lines.append(f"{idx}. {cname}")
        lines.append(f"   -> {hints.get(cname, 'Career-focused IT pathway')}\n")
    lines.append("👉 Let me know your interest, and I can recommend the best course for you.")
    return "\n".join(lines)


def format_course_details(course):
    modules = course.get("course_outline", [])
    outline = "\n".join([f"{idx}. {module}" for idx, module in enumerate(modules, start=1)])
    study_types = sorted({slot.get("type", "") for slot in course.get("timetable_options", []) if slot.get("type")})
    study_modes = sorted({slot.get("mode", "") for slot in course.get("timetable_options", []) if slot.get("mode")})
    return (
        f"Great choice! 💻 Here are the details for {get_course_name(course)}:\n\n"
        "📘 Course Description:\n"
        f"{course.get('short_description', 'Course details are available.')}\n\n"
        "🧩 Course Outline:\n"
        f"{outline}\n\n"
        "⏱ Duration:\n"
        f"{course.get('duration', 'Please contact admissions')}\n\n"
        "🎓 Entry Requirements:\n"
        f"{course.get('entry_requirements', 'Please contact admissions')}\n\n"
        "💰 Course Fee:\n"
        f"{course.get('fee', 'Please contact admissions')}\n\n"
        "📌 Payment Breakdown:\n"
        f"• Registration / Initial Payment: {course.get('registration_fee', 'N/A')}\n"
        f"• Remaining Balance: {course.get('remaining_balance', 'N/A')}\n\n"
        "📅 Next Intake:\n"
        f"{course.get('next_intake', 'Please check with admissions')}\n\n"
        "🗓 Upcoming Intakes:\n"
        f"{', '.join(course.get('upcoming_intakes', []))}\n\n"
        "🏫 Delivery Mode:\n"
        f"{', '.join(course.get('delivery_mode', []))}\n\n"
        "📍 Available Branches:\n"
        f"{', '.join(course.get('branches', []))}\n\n"
        "💼 Career Paths:\n"
        f"{', '.join(course.get('career_paths', []))}\n\n"
        "⏰ Available Study Options:\n"
        f"• Batches: {', '.join(study_types) if study_types else 'Weekday / Weekend'}\n"
        f"• Modes: {', '.join(study_modes) if study_modes else 'Online / Hybrid / Physical'}\n\n"
        "👉 Would you like to see the full timetable or installment plan for this course?"
    )


def format_installment_response(course):
    return (
        f"Sure 😊 Here is the installment plan for {get_course_name(course)}:\n\n"
        "💰 Total Course Fee:\n"
        f"{course.get('fee', 'Please contact admissions')}\n\n"
        "📌 Payment Breakdown:\n"
        f"• Registration / Initial Payment: {course.get('registration_fee', 'N/A')}\n"
        f"• Remaining Balance: {course.get('remaining_balance', 'N/A')}\n\n"
        "📅 Suggested Installment Plan:\n"
        f"• Monthly installment: {course.get('installment_monthly_range', 'N/A')}\n"
        f"• Duration: {course.get('installment_duration', 'N/A')}\n\n"
        "⚠️ Important:\n"
        "This is an estimated academic project breakdown. Actual payment plans can change depending on branch, intake, promotions, and admissions approval.\n\n"
        "📞 For the most accurate installment plan, please contact:\n"
        f"{course.get('contact_number', '011-0000000')}\n\n"
        "👉 Would you like help with registration for this course?"
    )


def format_registration_steps(course=None):
    target = f" for {get_course_name(course)}" if course else ""
    return (
        f"Sure 👍 Here are the registration steps{target}:\n\n"
        "1. Choose your course and preferred intake\n"
        "2. Contact admissions or visit your nearest branch\n"
        "3. Submit basic documents (ID, academic records)\n"
        "4. Confirm eligibility and entry requirements\n"
        "5. Select payment plan (full payment or installment)\n"
        "6. Complete admission confirmation with the official team\n\n"
        "⚠️ Note: This chatbot gives guidance only. Final admission approval is handled by admissions.\n\n"
        "👉 I can also share intake dates or installment options for this course."
    )


def format_intake_response(course):
    if not course:
        return (
            "Great question 😊\n"
            "I can share next intake dates, but I need the course name first.\n"
            "👉 Which course are you interested in?"
        )
    return (
        f"Here are the intake details for {get_course_name(course)} 📅\n\n"
        f"• Next Intake: {course.get('next_intake', 'Please contact admissions')}\n"
        f"• Upcoming Intakes: {', '.join(course.get('upcoming_intakes', []))}\n\n"
        "👉 Would you like registration guidance for this intake?"
    )


def format_timetable_response(course):
    slots = course.get("timetable_options", [])
    lines = [
        f"Here are the timetable options for {get_course_name(course)}:",
        "",
        "📅 Next Intake:",
        f"{course.get('next_intake', 'Please contact admissions')}",
        "",
        "🗓 Upcoming Intakes:",
        f"{', '.join(course.get('upcoming_intakes', []))}",
        "",
        "⏰ Timetable Options:",
    ]
    for idx, slot in enumerate(slots, start=1):
        lines.extend(
            [
                f"{idx}. {slot.get('type', 'Batch')} Batch",
                f"   • Days: {slot.get('days', 'Please contact admissions')}",
                f"   • Time: {slot.get('time', 'Please contact admissions')}",
                f"   • Mode: {slot.get('mode', 'Please contact admissions')}",
                f"   • Branches: {slot.get('branch', 'Please contact admissions')}",
                "",
            ]
        )
    lines.extend(
        [
            "⚠️ Note:",
            "Timetable options may change depending on branch and intake.",
            "",
            "👉 Which branch is nearest for you? I can share contact details.",
        ]
    )
    return "\n".join(lines)


def polish_response(intent, response_text):
    if not response_text:
        return response_text
    if intent in {"greeting", "unknown", "installment_plan", "course_info", "course_details"}:
        return response_text
    cleaned = response_text.replace("  ", " ").strip()
    points = [p.strip() for p in cleaned.split(". ") if p.strip()]
    lines = ["Happy to help. 😊", ""]
    for item in points[:4]:
        if not item.endswith("."):
            item = f"{item}."
        lines.append(f"• {item}")
    lines.append("")
    lines.append("👉 Let me know if you want help choosing the best course.")
    return "\n".join(lines)


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    if not user_message:
        return jsonify({"response": "Please type your question so I can help you.", "intent": "unknown", "confidence": 0.0, "emotion": "confused"})

    faq_repo = FAQRepository()
    course_repo = CourseRepository()
    unknown_repo = UnknownRepository()
    history_repo = HistoryRepository()
    courses = course_repo.get_all()

    session_id = get_session_id()
    context = get_context(session_id)
    state = recommendation_state.get(session_id)

    if state and state.get("active"):
        state["answers"].append(user_message)
        next_index = len(state["answers"])
        if next_index < 3:
            bot_response = RECOMMENDATION_QUESTIONS[next_index]
            intent, confidence, emotion = "career_recommendation", 0.95, "helpful"
        else:
            picks = recommend_courses(courses, state["answers"])
            if not picks:
                bot_response = "I need a little more detail to recommend accurately. Could you tell me your preferred IT area again?"
            else:
                lines = ["Based on your answers, I recommend:"]
                for idx, item in enumerate(picks, start=1):
                    lines.append(f"{idx}. {item['name']} - {item['reason']}")
                bot_response = "\n".join(lines)
            recommendation_state[session_id] = {"active": False, "answers": []}
            intent, confidence, emotion = "career_recommendation", 0.97, "happy"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    branches_map = get_branches_map()

    # Active pending branch selection.
    if context.get("pending_action") == "show_branch_options":
        if "next intake" in normalize_text(user_message) or "next intakes" in normalize_text(user_message) or "upcoming intakes" in normalize_text(user_message):
            context["pending_action"] = "none"
        elif is_timetable_query(user_message):
            context["pending_action"] = "none"
        elif find_course_by_message(user_message, courses):
            context["pending_action"] = "none"
        else:
            selected_branch = find_branch_by_message(user_message, branches_map)
            if selected_branch:
                bot_response = format_branch_details(selected_branch)
                context["pending_action"] = "none"
                context["last_bot_offer"] = "shown_branch_details"
                intent, confidence, emotion = "branch_info", 0.97, "helpful"
            else:
                bot_response = branch_prompt()
                intent, confidence, emotion = "branch_info", 0.7, "helpful"
            history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
            return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Active pending timetable course selection.
    if context.get("pending_action") == "show_timetable" and context.get("awaiting_course_for_timetable"):
        selected = find_course_by_message(user_message, courses)
        if selected:
            context["last_selected_course"] = selected
            context["awaiting_course_for_timetable"] = False
            context["pending_action"] = "show_branch_options"
            bot_response = format_timetable_response(selected)
            intent, confidence, emotion = "timetable", 0.97, "helpful"
        else:
            bot_response = (
                "Sure 😊 Which course timetable do you want to check?\n\n"
                "1. HND in Software Engineering\n"
                "2. BSc (Hons) Information Technology\n"
                "3. Diploma in Cybersecurity\n"
                "4. Diploma in Data Science and AI\n"
                "5. Diploma in Networking\n"
                "6. Foundation in Computing"
            )
            intent, confidence, emotion = "timetable", 0.72, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Priority 1: active context flow
    if context.get("awaiting_installment_course"):
        selected = find_course_by_message(user_message, courses)
        if selected:
            context["last_selected_course"] = selected
            context["awaiting_installment_course"] = False
            context["pending_action"] = "show_registration"
            context["last_bot_offer"] = "ask_registration"
            bot_response, confidence = format_installment_response(selected), 0.97
        else:
            bot_response, confidence = "Installment plans are available 😊\n👉 Please tell me which course you are interested in so I can share the exact breakdown.", 0.7
        intent, emotion = "installment_plan", "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    if is_affirmative(user_message):
        selected = context.get("last_selected_course")
        if context.get("pending_action") == "show_course_details" and selected:
            bot_response = format_course_details(selected)
            context["pending_action"] = "none"
            context["last_bot_offer"] = "ask_timetable_or_installment"
            intent, confidence, emotion = "course_details", 0.97, "helpful"
            history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
            return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})
        if context.get("pending_action") == "show_installment" and selected:
            bot_response = format_installment_response(selected)
            context["pending_action"] = "show_registration"
            context["last_bot_offer"] = "ask_registration"
            intent, confidence, emotion = "installment_plan", 0.95, "helpful"
            history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
            return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})
        if context.get("pending_action") == "show_registration" and selected:
            bot_response = format_registration_steps(selected)
            context["pending_action"] = "none"
            context["last_bot_offer"] = "shown_registration"
            intent, confidence, emotion = "registration", 0.95, "helpful"
            history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
            return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})
        if context.get("last_bot_offer") == "ask_timetable_or_installment":
            bot_response = "Sure 😊 Which one would you like for this course: timetable or installment plan?"
            context["pending_action"] = "none"
            intent, confidence, emotion = "course_details", 0.82, "helpful"
            history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
            return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Priority 2: direct course details (unless explicit recommendation query)
    direct_course = find_course_by_message(user_message, courses)
    if direct_course and not is_networking_recommendation_query(user_message) and not is_programming_recommendation_query(user_message):
        context["last_selected_course"] = direct_course
        if "register" in normalize_text(user_message) or "apply" in normalize_text(user_message) or "admission" in normalize_text(user_message):
            bot_response, intent = format_registration_steps(direct_course), "registration"
            context["pending_action"] = "none"
            context["last_bot_offer"] = "shown_registration"
        elif is_timetable_query(user_message):
            bot_response, intent = format_timetable_response(direct_course), "timetable"
            context["pending_action"] = "show_branch_options"
            context["last_bot_offer"] = "ask_branch_for_timetable"
        elif is_installment_request(user_message):
            bot_response, intent = format_installment_response(direct_course), "installment_plan"
            context["pending_action"] = "show_registration"
            context["last_bot_offer"] = "ask_registration"
        else:
            bot_response, intent = format_course_details(direct_course), "course_details"
            context["pending_action"] = "none"
            context["last_bot_offer"] = "ask_timetable_or_installment"
        confidence, emotion = 0.98, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Priority 3: installment request
    if is_installment_request(user_message):
        if is_generic_installment_question(user_message):
            bot_response = "Yes, installment plans are available for most courses 😊\n👉 Which course are you interested in?"
            context["awaiting_installment_course"] = True
            context["pending_action"] = "show_installment"
            context["last_bot_offer"] = "ask_course_for_installment"
        elif context.get("last_selected_course"):
            bot_response = format_installment_response(context["last_selected_course"])
            context["pending_action"] = "show_registration"
            context["last_bot_offer"] = "ask_registration"
        else:
            bot_response = "Yes, installment plans are available for most courses 😊\n👉 Which course are you interested in?"
            context["awaiting_installment_course"] = True
            context["pending_action"] = "show_installment"
            context["last_bot_offer"] = "ask_course_for_installment"
        intent, confidence, emotion = "installment_plan", 0.9, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Intake context
    message_lower = normalize_text(user_message)
    if "next intake" in message_lower or "next intakes" in message_lower or "upcoming intakes" in message_lower:
        bot_response = format_intake_response(context.get("last_selected_course"))
        intent, confidence, emotion = "course_details", (0.94 if context.get("last_selected_course") else 0.78), "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Timetable contextual flow.
    if is_timetable_query(user_message):
        if context.get("last_selected_course"):
            bot_response = format_timetable_response(context["last_selected_course"])
            context["pending_action"] = "show_branch_options"
            context["last_bot_offer"] = "ask_branch_for_timetable"
            intent, confidence, emotion = "timetable", 0.96, "helpful"
        else:
            bot_response = (
                "Sure 😊 Which course timetable do you want to check?\n\n"
                "1. HND in Software Engineering\n"
                "2. BSc (Hons) Information Technology\n"
                "3. Diploma in Cybersecurity\n"
                "4. Diploma in Data Science and AI\n"
                "5. Diploma in Networking\n"
                "6. Foundation in Computing"
            )
            context["pending_action"] = "show_timetable"
            context["awaiting_course_for_timetable"] = True
            context["last_bot_offer"] = "ask_course_for_timetable"
            intent, confidence, emotion = "timetable", 0.82, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Branch counselling flow.
    if is_branch_query(user_message):
        branch = find_branch_by_message(user_message, branches_map)
        if branch:
            bot_response = format_branch_details(branch)
            context["pending_action"] = "none"
            context["last_bot_offer"] = "shown_branch_details"
        else:
            bot_response = branch_prompt()
            context["pending_action"] = "show_branch_options"
            context["last_bot_offer"] = "ask_branch_selection"
        intent, confidence, emotion = "branch_info", 0.9, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Priority 4: targeted recommendations
    if is_networking_recommendation_query(user_message):
        bot_response = (
            "For networking, the best first choice is Diploma in Networking because it focuses on network infrastructure, servers, routers, and IT support skills.\n"
            "A second option is BSc (Hons) IT if you want a broader academic pathway.\n\n"
            "👉 If you want, I can share full details for Diploma in Networking."
        )
        networking_course = next((c for c in courses if get_course_name(c) == "Diploma in Networking"), None)
        context["last_selected_course"] = networking_course
        context["pending_action"] = "show_course_details"
        context["last_bot_offer"] = "offer_networking_course_details"
        intent, confidence, emotion = "networking_recommendation", 0.98, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    if is_programming_recommendation_query(user_message):
        bot_response = (
            "For programming, the best first choice is HND in Software Engineering because it gives strong practical coding and development training.\n"
            "A second option is BSc (Hons) Information Technology for broader IT depth with software career flexibility.\n\n"
            "👉 Let me know if you want full course details."
        )
        intent, confidence, emotion = "best_programming_course", 0.98, "helpful"
        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})

    # Priority 5: normal intent matching
    try:
        faqs = faq_repo.get_all()
        intent, confidence = detect_intent_and_confidence(user_message, faqs, courses)
        emotion = get_emotion(intent)
        bot_response = None

        if is_how_are_you(user_message):
            intent, confidence, emotion = "greeting", 0.99, "happy"
            bot_response = "I am doing great, thank you! 😊\nI am here to help you choose the best course and answer any questions you have.\n👉 Tell me your goal, and I will guide you step by step."
        elif intent == "greeting":
            confidence = max(confidence, 0.95)
            bot_response = "Hello! 😊 I am EduPath AI.\nI can help you with courses, fees, registration, and career guidance.\n👉 What would you like to know today?"

        if intent == "career_recommendation":
            recommendation_state[session_id] = {"active": True, "answers": []}
            bot_response, confidence, emotion = RECOMMENDATION_QUESTIONS[0], max(confidence, 0.9), "happy"
        else:
            bot_response = bot_response or pick_response(intent, faqs, user_message)

        bot_response = format_course_list(courses) if intent == "course_info" else polish_response(intent, bot_response)

        if intent != "greeting" and (confidence < 0.25 or not bot_response):
            unknown_repo.save_question(user_message, confidence)
            intent, bot_response, emotion = "unknown", DEFAULT_UNKNOWN, "apologetic"

        history_repo.save_chat(user_message, bot_response, intent, confidence, emotion)
        return jsonify({"response": bot_response, "intent": intent, "confidence": confidence, "emotion": emotion})
    except PyMongoError:
        return jsonify({"response": "I am facing a temporary database issue. Please try again in a moment.", "intent": "unknown", "confidence": 0.0, "emotion": "alert"}), 500
    except Exception:
        return jsonify({"response": "Something unexpected happened. Please try your question again.", "intent": "unknown", "confidence": 0.0, "emotion": "alert"}), 500


if __name__ == "__main__":
    app.run(debug=True)
