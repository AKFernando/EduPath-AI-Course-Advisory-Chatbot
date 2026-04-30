from nlp.preprocessing import preprocess_text


INTENT_KEYWORDS = {
    "greeting": ["hi", "hii", "hello", "hey", "good morning", "good evening", "bye"],
    "course_info": ["course", "program", "offer", "available", "list", "it", "information", "technology"],
    "course_details": ["software engineering", "bsc it", "cybersecurity", "data science", "networking", "foundation computing"],
    "best_programming_course": ["best", "coding", "software", "programming", "developer", "apps", "development"],
    "networking_recommendation": ["networking", "network", "router", "server", "infrastructure", "best"],
    "fees": ["fee", "charge", "how", "much", "price", "cost"],
    "installment_plan": ["installment", "plan", "monthly", "parts", "pay", "payment"],
    "entry_requirements": ["entry", "requirements", "qualification", "eligible", "o/l", "a/l"],
    "branch_info": ["branch", "where", "location", "campus", "city", "kandy", "colombo", "galle", "kurunegala"],
    "online_learning": ["online", "virtual", "remote", "distance", "hybrid"],
    "registration": ["register", "join", "admission", "apply", "enrol", "enroll"],
    "timetable": ["timetable", "schedule", "weekday", "weekend", "evening", "class", "time"],
    "contact_details": ["contact", "phone", "email", "hotline", "call", "admissions"],
    "career_paths": ["job", "career", "pathway", "after", "role", "work"],
    "career_recommendation": ["recommend", "advice", "choose", "which", "best", "suitable"],
    "thanks": ["thanks", "thank", "appreciate", "grateful"],
}


def detect_intent_and_confidence(user_message, faqs=None, courses=None):
    """
    Detect intent and confidence using keyword overlap.
    Also includes FAQ keyword overlap to improve scoring.
    """
    lowered_message = (user_message or "").lower().strip()
    if lowered_message in {"hi", "hii", "hello", "hey", "good morning", "good evening"}:
        return "greeting", 0.99
    if "how are you" in lowered_message or "how are you doing" in lowered_message:
        return "greeting", 0.99

    tokens = preprocess_text(user_message)
    if not tokens:
        return "unknown", 0.0

    best_intent, best_confidence = "unknown", 0.0
    clear_match_detected = False

    for intent, keywords in INTENT_KEYWORDS.items():
        overlap = len(set(tokens) & set(keywords))
        base_score = overlap / max(1, min(6, len(set(keywords))))
        if overlap > 0:
            clear_match_detected = True

        faq_score = 0.0
        if faqs:
            intent_faqs = [f for f in faqs if f.get("intent") == intent]
            faq_keywords = []
            faq_question_tokens = []
            for faq in intent_faqs:
                faq_keywords.extend(faq.get("keywords", []))
                faq_question_tokens.extend(preprocess_text(faq.get("question", "")))
            if faq_keywords:
                faq_overlap = len(set(tokens) & set(faq_keywords))
                faq_score = max(faq_score, faq_overlap / max(1, min(8, len(set(faq_keywords)))))
            if faq_question_tokens:
                question_overlap = len(set(tokens) & set(faq_question_tokens))
                faq_score = max(faq_score, question_overlap / max(1, min(8, len(set(faq_question_tokens)))))
            if faq_score > 0:
                clear_match_detected = True

        course_score = 0.0
        if courses and intent in {"course_info", "course_details", "best_programming_course", "networking_recommendation", "career_paths", "career_recommendation", "fees"}:
            course_keywords = []
            for course in courses:
                course_keywords.extend(course.get("keywords", []))
                course_keywords.extend(preprocess_text(course.get("name", "")))
                course_keywords.extend(preprocess_text(" ".join(course.get("careers", []))))
            if course_keywords:
                course_overlap = len(set(tokens) & set(course_keywords))
                course_score = course_overlap / max(1, min(10, len(set(course_keywords))))
            if course_score > 0:
                clear_match_detected = True

        confidence = min(1.0, (0.5 * base_score) + (0.3 * faq_score) + (0.2 * course_score))
        if confidence > best_confidence:
            best_confidence = confidence
            best_intent = intent

    # Boost confidence slightly when there is a clear lexical match.
    if clear_match_detected and best_confidence > 0:
        best_confidence = min(1.0, best_confidence + 0.18)

    if best_confidence == 0.0:
        return "unknown", 0.0

    if clear_match_detected and best_confidence < 0.25:
        best_confidence = 0.25

    return best_intent, round(best_confidence, 2)
