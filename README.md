# EduPath AI - Smart Course Advisor

EduPath AI is a Flask + NLTK + MongoDB chatbot project built for university coursework.  
It provides smart course guidance, intent detection, confidence scoring, career recommendations, and admin training.

## Features

- NLP preprocessing with NLTK (tokenization + lemmatization)
- Intent detection with confidence scoring
- Synonym mapping for student-friendly language
- MongoDB knowledge base (`courses`, `faqs`, `unknown_questions`, `chat_history`, `admin_users`, `recommendation_rules`)
- Unknown question learning workflow
- 3-step career recommendation conversation
- Admin panel for login, training, FAQ/course management, and dashboard stats
- Modern education-themed chatbot UI with typing indicator and emotion icons
- Chat history storage

## Tech Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- NLP: NLTK
- Database: MongoDB (PyMongo)

## Setup Instructions

### 1) Run MongoDB

Make sure MongoDB service is running locally at `mongodb://localhost:27017/`.

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Seed database

```bash
python seed_data.py
```

### 4) Start Flask app

```bash
python app.py
```

### 5) Open in browser

`http://127.0.0.1:5000`

## Admin Login

- URL: `http://127.0.0.1:5000/admin/login`
- Username: `admin`
- Password: `admin123`

## Demo Questions

- What courses do you offer?
- Which course is best for programming?
- What are the course fees?
- Can I join after O/L?
- Do you have installment plans?
- How can I register?
- Do you offer online learning?
- Do you have weekend classes?
- What jobs can I get after cybersecurity?

## Notes

- Unknown questions with low confidence (`< 0.30`) are saved into `unknown_questions` for admin training.
- Every chat message is stored in `chat_history` with intent, confidence, and emotion.
