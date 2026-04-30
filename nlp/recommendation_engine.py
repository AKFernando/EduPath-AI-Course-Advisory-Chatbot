from nlp.preprocessing import preprocess_text


RECOMMENDATION_QUESTIONS = [
    "Which area interests you most: coding, cybersecurity, data, networking, or general IT?",
    "What type of work do you prefer: development, analysis, security, infrastructure, or general computing?",
    "What career goal do you prefer: software developer, cybersecurity analyst, data analyst, network engineer, or IT officer?",
]


def score_course(course, combined_answers):
    """Calculate a simple keyword score for each course."""
    keywords = course.get("keywords", [])
    careers = [c.lower() for c in course.get("careers", [])]
    haystack = set(keywords + careers)
    return len(set(combined_answers) & haystack)


def recommend_courses(courses, answers):
    """Return top 2 matching courses with short reasons."""
    combined = preprocess_text(" ".join(answers))
    if not combined:
        return []

    ranked = []
    for course in courses:
        score = score_course(course, combined)
        ranked.append((score, course))

    ranked.sort(key=lambda item: item[0], reverse=True)
    top_two = [item for item in ranked if item[0] > 0][:2]

    results = []
    for _, course in top_two:
        course_keywords = set(course.get("keywords", []))
        matched = list(course_keywords & set(combined))
        reason = (
            f"because your interests match areas like {', '.join(matched[:3])}."
            if matched
            else "because it aligns with your selected career goals."
        )
        results.append({"name": course.get("name"), "reason": reason})

    return results
