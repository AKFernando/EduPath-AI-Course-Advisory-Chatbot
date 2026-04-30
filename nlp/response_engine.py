import random

from nlp.preprocessing import preprocess_text


EMOTION_BY_INTENT = {
    "greeting": "happy",
    "course_info": "helpful",
    "best_programming_course": "helpful",
    "fees": "helpful",
    "installment_plan": "helpful",
    "entry_requirements": "helpful",
    "branch_info": "helpful",
    "online_learning": "helpful",
    "registration": "helpful",
    "timetable": "helpful",
    "contact_details": "alert",
    "career_paths": "helpful",
    "career_recommendation": "happy",
    "thanks": "happy",
    "unknown": "apologetic",
}

DEFAULT_UNKNOWN = (
    "I am not fully sure about that yet. I have saved your question so an admin "
    "can train me with the correct answer."
)


def pick_response(intent, faqs, user_message=None):
    """Pick the best FAQ answer for the detected intent."""
    intent_faqs = [faq for faq in faqs if faq.get("intent") == intent]
    if not intent_faqs:
        return None

    if not user_message:
        return random.choice(intent_faqs).get("answer")

    user_tokens = set(preprocess_text(user_message))
    best_faq = None
    best_score = -1
    for faq in intent_faqs:
        faq_tokens = set(preprocess_text(faq.get("question", "")) + faq.get("keywords", []))
        score = len(user_tokens & faq_tokens)
        if score > best_score:
            best_score = score
            best_faq = faq

    return (best_faq or random.choice(intent_faqs)).get("answer")


def get_emotion(intent):
    return EMOTION_BY_INTENT.get(intent, "confused")
