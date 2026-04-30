import re
import string

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize


def ensure_nltk_data():
    """Download needed NLTK resources if not available."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
        ("tokenizers/punkt_tab", "punkt_tab"),
    ]
    for resource_path, resource_name in resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(resource_name, quiet=True)


SYNONYM_MAP = {
    "programming": "coding",
    "developer": "software",
    "cost": "fee",
    "price": "fee",
    "prices": "fee",
    "payment": "fee",
    "apply": "register",
    "enrol": "register",
    "join": "register",
    "admission": "register",
    "job": "career",
    "future": "career",
    "pathway": "career",
    "campus": "branch",
    "location": "branch",
    "remote": "online",
    "virtual": "online",
    "monthly": "installment",
    "instalment": "installment",
    "schedule": "timetable",
    "time": "timetable",
    "classes": "timetable",
    "class": "timetable",
}

lemmatizer = WordNetLemmatizer()
ensure_nltk_data()
stop_words = set(stopwords.words("english"))


def preprocess_text(text):
    """Clean and normalize user input for intent matching."""
    if not text:
        return []

    clean = text.lower()
    clean = re.sub(f"[{re.escape(string.punctuation)}]", " ", clean)
    tokens = word_tokenize(clean)

    processed = []
    for token in tokens:
        lemma = lemmatizer.lemmatize(token)
        mapped = SYNONYM_MAP.get(lemma, lemma)
        if mapped not in stop_words and mapped.strip():
            processed.append(mapped)

    return processed
