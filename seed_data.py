from werkzeug.security import generate_password_hash

from database.db import MongoConnection
from nlp.preprocessing import ensure_nltk_data


def seed_courses(db):
    courses = [
        {
            "course_name": "HND in Software Engineering",
            "name": "HND in Software Engineering",
            "short_description": "This course is suitable for students who want to become software developers, web developers, app developers, or QA engineers. It focuses on programming, database systems, web development, software engineering principles, and project work.",
            "course_outline": [
                "Programming Fundamentals",
                "Web Development",
                "Database Design",
                "Software Engineering Principles",
                "Object-Oriented Programming",
                "System Analysis and Design",
                "Software Testing",
                "Final Project",
            ],
            "duration": "18 months",
            "entry_requirements": "O/L or A/L qualification with basic English and ICT knowledge",
            "fee": "LKR 250,000 approximately",
            "registration_fee": "LKR 50,000",
            "remaining_balance": "LKR 200,000",
            "installment_monthly_range": "LKR 16,000 - 18,000",
            "installment_duration": "12-15 months",
            "next_intake": "July 2026",
            "upcoming_intakes": ["July 2026", "September 2026", "January 2027"],
            "delivery_mode": ["Physical", "Online", "Hybrid"],
            "delivery": ["Physical", "Online", "Hybrid"],
            "branches": ["Colombo", "Kandy", "Kurunegala", "Galle", "Negombo"],
            "career_paths": ["Software Developer", "Web Developer", "Mobile App Developer", "QA Engineer"],
            "careers": ["Software Developer", "Web Developer", "Mobile App Developer", "QA Engineer"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Monday and Wednesday", "time": "6.00 PM - 8.00 PM", "mode": "Online / Hybrid", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Saturday", "time": "9.00 AM - 1.00 PM", "mode": "Physical / Hybrid", "branch": "Colombo, Negombo, Kandy"},
            ],
            "keywords": ["software", "coding", "programming", "apps", "developer"],
        },
        {
            "course_name": "BSc (Hons) Information Technology",
            "name": "BSc (Hons) Information Technology",
            "short_description": "This degree is ideal for students who want broad IT expertise and long-term career flexibility. It covers software, systems, data, networking, and business technology applications.",
            "course_outline": [
                "Computing Fundamentals",
                "Programming Concepts",
                "Database Management Systems",
                "Network and System Administration",
                "Information Systems Analysis",
                "Cloud and Enterprise Technologies",
                "Research and Professional Practice",
                "Final Year Project",
            ],
            "duration": "3 years",
            "entry_requirements": "A/L or equivalent qualification",
            "fee": "LKR 650,000 approximately",
            "registration_fee": "LKR 120,000",
            "remaining_balance": "LKR 530,000",
            "installment_monthly_range": "LKR 28,000 - 35,000",
            "installment_duration": "18-24 months",
            "next_intake": "August 2026",
            "upcoming_intakes": ["August 2026", "November 2026", "February 2027"],
            "delivery_mode": ["Physical", "Hybrid"],
            "delivery": ["Physical", "Hybrid"],
            "branches": ["Colombo", "Kandy", "Negombo"],
            "career_paths": ["IT Officer", "Systems Analyst", "IT Consultant", "Business Analyst"],
            "careers": ["IT Officer", "Systems Analyst", "IT Consultant", "Business Analyst"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Tuesday and Thursday", "time": "6.00 PM - 8.30 PM", "mode": "Online / Hybrid", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Sunday", "time": "9.00 AM - 1.00 PM", "mode": "Physical", "branch": "Colombo, Kandy, Negombo"},
            ],
            "keywords": ["it", "information", "technology", "systems", "computing"],
        },
        {
            "course_name": "Diploma in Cybersecurity",
            "name": "Diploma in Cybersecurity",
            "short_description": "This diploma is designed for students interested in protecting systems, networks, and digital assets. It introduces practical cybersecurity operations, threat analysis, and secure system practices.",
            "course_outline": [
                "Cybersecurity Fundamentals",
                "Network Security Basics",
                "Ethical Hacking Concepts",
                "Security Monitoring and Incident Response",
                "Risk Assessment and Governance",
                "Secure Infrastructure Practices",
                "Digital Forensics Basics",
                "Capstone Practical Project",
            ],
            "duration": "12 months",
            "entry_requirements": "O/L or A/L with basic ICT knowledge",
            "fee": "LKR 180,000 approximately",
            "registration_fee": "LKR 35,000",
            "remaining_balance": "LKR 145,000",
            "installment_monthly_range": "LKR 12,000 - 14,000",
            "installment_duration": "10-12 months",
            "next_intake": "June 2026",
            "upcoming_intakes": ["June 2026", "October 2026", "January 2027"],
            "delivery_mode": ["Physical", "Online"],
            "delivery": ["Physical", "Online"],
            "branches": ["Colombo", "Kandy", "Galle", "Negombo"],
            "career_paths": ["Cybersecurity Analyst", "Security Officer", "Ethical Hacking Assistant"],
            "careers": ["Cybersecurity Analyst", "Security Officer", "Ethical Hacking Assistant"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Monday and Thursday", "time": "6.30 PM - 8.30 PM", "mode": "Online / Hybrid", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Saturday", "time": "2.00 PM - 6.00 PM", "mode": "Physical", "branch": "Colombo, Kandy, Galle"},
            ],
            "keywords": ["cyber", "cybersecurity", "security", "hacking", "network"],
        },
        {
            "course_name": "Diploma in Data Science and AI",
            "name": "Diploma in Data Science and AI",
            "short_description": "This diploma is suitable for students who want careers in data analysis and AI-assisted solutions. It focuses on statistics, data tools, machine learning concepts, and business analytics.",
            "course_outline": [
                "Data Fundamentals and Statistics",
                "Python for Data Analysis",
                "Database and Data Warehousing Basics",
                "Machine Learning Foundations",
                "Data Visualization",
                "Business Intelligence Concepts",
                "AI Applications in Industry",
                "Final Data Project",
            ],
            "duration": "12 months",
            "entry_requirements": "A/L or equivalent with basic mathematics knowledge",
            "fee": "LKR 220,000 approximately",
            "registration_fee": "LKR 40,000",
            "remaining_balance": "LKR 180,000",
            "installment_monthly_range": "LKR 14,000 - 16,000",
            "installment_duration": "11-13 months",
            "next_intake": "July 2026",
            "upcoming_intakes": ["July 2026", "November 2026", "February 2027"],
            "delivery_mode": ["Online", "Hybrid"],
            "delivery": ["Online", "Hybrid"],
            "branches": ["Colombo", "Kandy", "Negombo"],
            "career_paths": ["Data Analyst", "AI Assistant Developer", "Business Intelligence Analyst"],
            "careers": ["Data Analyst", "AI Assistant Developer", "Business Intelligence Analyst"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Wednesday and Friday", "time": "6.00 PM - 8.00 PM", "mode": "Online / Hybrid", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Sunday", "time": "9.00 AM - 12.30 PM", "mode": "Physical / Hybrid", "branch": "Colombo, Kandy, Negombo"},
            ],
            "keywords": ["data", "ai", "artificial", "intelligence", "machine", "learning", "analytics"],
        },
        {
            "course_name": "Diploma in Networking",
            "name": "Diploma in Networking",
            "short_description": "This course is ideal for students who want hands-on skills in network infrastructure, servers, routing, and IT support operations. It emphasizes practical networking and troubleshooting.",
            "course_outline": [
                "Networking Fundamentals",
                "Router and Switch Configuration",
                "Windows and Linux Server Basics",
                "Network Security Essentials",
                "Infrastructure Troubleshooting",
                "Cloud Networking Basics",
                "IT Support and Service Operations",
                "Practical Lab Project",
            ],
            "duration": "12 months",
            "entry_requirements": "O/L or A/L with basic ICT knowledge",
            "fee": "LKR 160,000 approximately",
            "registration_fee": "LKR 30,000",
            "remaining_balance": "LKR 130,000",
            "installment_monthly_range": "LKR 11,000 - 13,000",
            "installment_duration": "10-12 months",
            "next_intake": "August 2026",
            "upcoming_intakes": ["August 2026", "October 2026", "February 2027"],
            "delivery_mode": ["Physical", "Hybrid"],
            "delivery": ["Physical", "Hybrid"],
            "branches": ["Colombo", "Kurunegala", "Galle", "Negombo"],
            "career_paths": ["Network Technician", "Network Administrator", "IT Support Officer"],
            "careers": ["Network Technician", "Network Administrator", "IT Support Officer"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Tuesday and Thursday", "time": "6.00 PM - 8.00 PM", "mode": "Online / Hybrid", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Sunday", "time": "9.00 AM - 12.30 PM", "mode": "Physical", "branch": "Colombo, Negombo, Galle"},
            ],
            "keywords": ["network", "networking", "infrastructure", "router", "server"],
        },
        {
            "course_name": "Foundation in Computing",
            "name": "Foundation in Computing",
            "short_description": "This beginner-friendly program is suitable for school leavers and students new to IT. It builds essential computing, digital literacy, and introductory programming knowledge.",
            "course_outline": [
                "Introduction to Computing",
                "Digital Literacy and Productivity Tools",
                "Basic Programming Concepts",
                "Fundamentals of Web Technologies",
                "Computer Hardware and Operating Systems",
                "Mathematics for Computing",
                "Communication Skills for IT",
                "Mini Practical Project",
            ],
            "duration": "6 months",
            "entry_requirements": "School leavers with interest in IT",
            "fee": "LKR 95,000 approximately",
            "registration_fee": "LKR 20,000",
            "remaining_balance": "LKR 75,000",
            "installment_monthly_range": "LKR 8,000 - 9,500",
            "installment_duration": "6-9 months",
            "next_intake": "May 2026",
            "upcoming_intakes": ["May 2026", "September 2026", "January 2027"],
            "delivery_mode": ["Physical", "Online"],
            "delivery": ["Physical", "Online"],
            "branches": ["Colombo", "Kandy", "Kurunegala", "Galle", "Negombo"],
            "career_paths": ["Pathway to IT Diploma", "Junior IT Assistant"],
            "careers": ["Pathway to IT Diploma", "Junior IT Assistant"],
            "contact_number": "011-0000000",
            "timetable_options": [
                {"type": "Weekday", "days": "Monday and Thursday", "time": "5.30 PM - 7.30 PM", "mode": "Online / Physical", "branch": "Colombo, Negombo"},
                {"type": "Weekend", "days": "Saturday", "time": "9.00 AM - 12.00 PM", "mode": "Physical", "branch": "Colombo, Kandy, Negombo"},
            ],
            "keywords": ["foundation", "beginner", "basic", "computing", "computer"],
        },
    ]
    db["courses"].delete_many({})
    db["courses"].insert_many(courses)
    print("[OK] Seeded courses collection with 6 courses.")


def seed_faqs(db):
    faqs = [
        {
            "intent": "course_info",
            "question": "What courses do you offer?",
            "answer": (
                "Great question. We currently offer 6 IT-focused programs: "
                "1) HND in Software Engineering (strong software development pathway), "
                "2) BSc (Hons) Information Technology (broad academic IT degree), "
                "3) Diploma in Cybersecurity (security operations and cyber defense basics), "
                "4) Diploma in Data Science and AI (data analysis, AI, and analytics skills), "
                "5) Diploma in Networking (infrastructure, servers, and networking practice), and "
                "6) Foundation in Computing (beginner-friendly path into IT). "
                "If you want, I can suggest which one matches your goals."
            ),
            "keywords": ["course", "courses", "program", "available", "it", "offer", "list"],
        },
        {
            "intent": "course_info",
            "question": "Tell me about your courses",
            "answer": (
                "Happy to help. EduPath AI includes 6 main programs: HND Software Engineering, BSc (Hons) IT, "
                "Diploma in Cybersecurity, Diploma in Data Science and AI, Diploma in Networking, and Foundation in Computing. "
                "Each course targets different career goals, from coding and cybersecurity to data and networking. "
                "Tell me your interest area and I will recommend the best fit."
            ),
            "keywords": ["tell", "about", "courses", "it", "programs", "available"],
        },
        {
            "intent": "course_info",
            "question": "What IT courses are available?",
            "answer": (
                "We provide six IT programs with different difficulty levels and career outcomes: "
                "Foundation in Computing, HND Software Engineering, BSc (Hons) IT, Diploma in Cybersecurity, "
                "Diploma in Data Science and AI, and Diploma in Networking. "
                "A counsellor can help finalize the right intake and mode."
            ),
            "keywords": ["it", "courses", "available", "technology", "computing"],
        },
        {
            "intent": "course_info",
            "question": "Do you have software engineering courses?",
            "answer": (
                "Yes, we do. Our HND in Software Engineering is designed for students who enjoy coding, app development, and software projects. "
                "As a broader option, BSc (Hons) IT also supports software and systems pathways. "
                "I can compare both for you if needed."
            ),
            "keywords": ["software", "engineering", "coding", "developer"],
        },
        {
            "intent": "best_programming_course",
            "question": "Which course is best for programming?",
            "answer": (
                "If your main goal is programming, the first recommendation is HND in Software Engineering because it focuses directly on coding, "
                "application development, and practical software skills. A strong second option is BSc (Hons) Information Technology, which gives a "
                "broader IT foundation while still supporting software development pathways. "
                "For final course selection, please confirm curriculum and intake details with admissions."
            ),
            "keywords": ["best", "programming", "coding", "software", "development", "developer", "apps"],
        },
        {
            "intent": "best_programming_course",
            "question": "I like coding, what course should I choose?",
            "answer": (
                "Great choice area. For coding-focused students, HND in Software Engineering is usually the best first option due to its practical software emphasis. "
                "BSc (Hons) IT is a strong second option if you also want broader IT knowledge with software opportunities. "
                "Next step: share your current qualification so I can suggest the best entry route."
            ),
            "keywords": ["coding", "choose", "course", "software", "developer"],
        },
        {
            "intent": "best_programming_course",
            "question": "Best course for software development?",
            "answer": (
                "For software development, I recommend HND in Software Engineering first because it is highly aligned with programming and app-building outcomes. "
                "BSc (Hons) IT is the second recommendation for students wanting a wider IT degree pathway with software career flexibility. "
                "Please check current module outlines with admissions before final enrollment."
            ),
            "keywords": ["best", "software", "development", "programming", "engineering"],
        },
        {
            "intent": "registration",
            "question": "How can I register?",
            "answer": (
                "You can follow this process: 1) Choose your preferred course, 2) Contact admissions or visit your nearest branch, "
                "3) Submit basic documents, 4) Confirm entry requirements, 5) Select your payment/installment plan, "
                "6) Complete final registration with the admissions team. "
                "This chatbot provides guidance, but it is not an official admission confirmation."
            ),
            "keywords": ["register", "registration", "apply", "admission", "enrol", "join", "process"],
        },
        {
            "intent": "registration",
            "question": "How can I apply?",
            "answer": (
                "To apply: select a course, contact admissions, submit your documents, verify eligibility, choose payment plan, and complete registration. "
                "If you tell me your target course, I can guide you step-by-step. "
                "Please treat chatbot guidance as informational and confirm final admission details with the official team."
            ),
            "keywords": ["apply", "admission", "register", "enrol", "join"],
        },
        {
            "intent": "registration",
            "question": "What is the admission process?",
            "answer": (
                "Admission is usually completed in six steps: course selection, admissions contact/branch visit, document submission, entry check, payment plan selection, and final registration confirmation. "
                "For exact intake deadlines and document checklist, please contact admissions directly."
            ),
            "keywords": ["admission", "process", "steps", "register"],
        },
        {
            "intent": "installment_plan",
            "question": "Do you have installment plans?",
            "answer": (
                "Yes, installment plans are available for most courses. Usually, students can pay an initial registration/down payment and then continue with monthly installments. "
                "The exact installment amount may depend on the course, branch, intake, and current offers. "
                "For final confirmation, please contact the admissions team."
            ),
            "keywords": ["installment", "monthly", "payment", "plan", "pay", "parts"],
        },
        {
            "intent": "installment_plan",
            "question": "Can I pay monthly?",
            "answer": (
                "In most cases, yes. A monthly installment setup is commonly available after the initial registration payment. "
                "Final installment structures vary by program and branch, so admissions will confirm the official schedule."
            ),
            "keywords": ["monthly", "installment", "pay", "fee"],
        },
        {
            "intent": "installment_plan",
            "question": "Can I pay the course fee in parts?",
            "answer": (
                "Yes, many students pay in parts through installment plans. You typically complete a first payment and continue through scheduled installments. "
                "Please verify the latest payment breakdown with admissions because offers can change by intake."
            ),
            "keywords": ["pay", "parts", "installment", "payment", "plan"],
        },
        {
            "intent": "online_learning",
            "question": "Do you offer online learning?",
            "answer": (
                "Yes, online and hybrid learning options are available for several programs. For example, Software Engineering, Cybersecurity, Data Science and AI, and Foundation in Computing include online or hybrid delivery options in many intakes. "
                "Availability can vary by branch and intake, so please confirm the final mode with admissions."
            ),
            "keywords": ["online", "virtual", "remote", "hybrid", "study"],
        },
        {
            "intent": "online_learning",
            "question": "Can I study online?",
            "answer": (
                "Yes, many students can study through online or hybrid pathways depending on course structure and intake plans. "
                "Share your preferred course and I can suggest likely learning modes before you contact admissions for official confirmation."
            ),
            "keywords": ["study", "online", "hybrid", "remote"],
        },
        {
            "intent": "online_learning",
            "question": "Are online classes available?",
            "answer": (
                "Yes, online classes are available for selected programs and hybrid delivery is also common. "
                "Because mode availability can differ by location and schedule, please verify your specific intake with admissions."
            ),
            "keywords": ["online", "classes", "available", "hybrid"],
        },
        {
            "intent": "fees",
            "question": "What are the course fees?",
            "answer": (
                "Here are approximate course fees: HND in Software Engineering - LKR 250,000, BSc (Hons) IT - LKR 650,000, Diploma in Cybersecurity - LKR 180,000, "
                "Diploma in Data Science and AI - LKR 220,000, Diploma in Networking - LKR 160,000, Foundation in Computing - LKR 95,000. "
                "Fees are approximate and subject to final confirmation by admissions."
            ),
            "keywords": ["fees", "fee", "price", "cost", "how much", "course"],
        },
        {
            "intent": "fees",
            "question": "How much is software engineering?",
            "answer": (
                "The HND in Software Engineering fee is approximately LKR 250,000. "
                "Please note that this is a guide value and final fees, offers, and installment options should be confirmed with admissions."
            ),
            "keywords": ["how much", "software", "engineering", "fee", "price"],
        },
        {
            "intent": "fees",
            "question": "What is the price of cybersecurity course?",
            "answer": (
                "The Diploma in Cybersecurity is approximately LKR 180,000. "
                "This is a prototype estimate, so please confirm the latest official fee and payment options with admissions."
            ),
            "keywords": ["price", "cybersecurity", "fee", "cost"],
        },
        {
            "intent": "entry_requirements",
            "question": "What are the entry requirements?",
            "answer": (
                "Entry requirements vary by level. Foundation programs are suitable for school leavers interested in IT. "
                "Many diploma and HND pathways generally accept O/L or A/L with basic ICT knowledge, while degree pathways like BSc (Hons) IT usually require A/L or equivalent. "
                "For final eligibility, admissions will verify your exact qualifications."
            ),
            "keywords": ["entry", "requirements", "qualification", "o/l", "a/l", "eligible"],
        },
        {
            "intent": "entry_requirements",
            "question": "Can I join after O/L?",
            "answer": (
                "Yes, in many cases students after O/L can join selected pathways such as Foundation in Computing and some diploma-level options with basic ICT knowledge. "
                "A quick admissions check is recommended to confirm the exact route for your profile."
            ),
            "keywords": ["join", "o/l", "after", "entry"],
        },
        {
            "intent": "entry_requirements",
            "question": "Can I join after A/L?",
            "answer": (
                "Yes, A/L students can usually apply for diploma, HND, and degree pathways depending on the course and qualification details. "
                "The admissions team can confirm direct entry options and any exemptions."
            ),
            "keywords": ["join", "a/l", "apply", "entry"],
        },
        {
            "intent": "branch_info",
            "question": "Where are the branches?",
            "answer": (
                "Our common branch locations include Colombo, Kandy, Kurunegala, and Galle (course availability may differ by branch). "
                "Next step: tell me your preferred city and I can suggest likely course options there."
            ),
            "keywords": ["branch", "branches", "where", "location", "campus", "colombo", "kandy", "galle", "kurunegala"],
        },
        {
            "intent": "branch_info",
            "question": "Which branches are available?",
            "answer": (
                "Sample branch network includes Colombo, Kandy, Kurunegala, and Galle. "
                "Some programs run only in selected branches, so confirm final availability with admissions."
            ),
            "keywords": ["which", "branches", "available", "location"],
        },
        {
            "intent": "branch_info",
            "question": "Do you have Kandy branch?",
            "answer": (
                "Yes, Kandy is one of the main sample branches. "
                "Please check admissions for intake-wise course availability in Kandy."
            ),
            "keywords": ["kandy", "branch", "campus"],
        },
        {
            "intent": "timetable",
            "question": "Do you have weekend classes?",
            "answer": (
                "Weekend classes may be available for selected courses and branches. "
                "In many cases, weekday and evening schedules are also offered depending on the intake. "
                "Please contact admissions for your exact timetable options."
            ),
            "keywords": ["weekend", "classes", "timetable", "schedule"],
        },
        {
            "intent": "timetable",
            "question": "What are the class times?",
            "answer": (
                "Class times vary by branch and intake. Typically, institutions may provide weekday, weekend, and evening slots for different programs. "
                "For the latest official timetable, please speak with admissions."
            ),
            "keywords": ["class", "times", "schedule", "weekday", "evening"],
        },
        {
            "intent": "timetable",
            "question": "Are weekday classes available?",
            "answer": (
                "Yes, weekday classes are commonly available for many courses, while weekend/evening options may also exist. "
                "Your exact schedule should be confirmed with admissions."
            ),
            "keywords": ["weekday", "classes", "available", "time"],
        },
        {
            "intent": "contact_details",
            "question": "How can I contact you?",
            "answer": (
                "You can contact admissions using these prototype details: Admissions Hotline: 011-0000000, Email: admissions@edupathai.lk. "
                "These are sample prototype contacts for this coursework demo."
            ),
            "keywords": ["contact", "phone", "email", "hotline", "admissions"],
        },
        {
            "intent": "contact_details",
            "question": "What is the contact number?",
            "answer": (
                "Prototype admissions hotline: 011-0000000. You can also use admissions@edupathai.lk for email support. "
                "These are demonstration details in this prototype."
            ),
            "keywords": ["contact", "number", "phone", "call", "hotline"],
        },
        {
            "intent": "contact_details",
            "question": "How do I speak to admissions?",
            "answer": (
                "You can speak to admissions via hotline 011-0000000 or email admissions@edupathai.lk. "
                "Please note these are prototype contact details for this demo chatbot."
            ),
            "keywords": ["speak", "admissions", "contact", "call", "email"],
        },
        {
            "intent": "career_paths",
            "question": "What jobs can I get after software engineering?",
            "answer": (
                "After software-focused studies, common roles include Software Developer, Web Developer, Mobile App Developer, and QA Engineer. "
                "Your final role depends on projects, internship exposure, and technical portfolio. "
                "If you want, I can suggest a course pathway for this career target."
            ),
            "keywords": ["jobs", "software", "engineering", "career", "developer", "qa"],
        },
        {
            "intent": "career_paths",
            "question": "What career can I do after cybersecurity?",
            "answer": (
                "Cybersecurity pathways can lead to roles such as Cybersecurity Analyst, Security Officer, and Ethical Hacking Assistant. "
                "To improve employability, combine your coursework with practical labs and certifications."
            ),
            "keywords": ["career", "cybersecurity", "job", "security", "analyst"],
        },
        {
            "intent": "career_paths",
            "question": "What jobs are available after data science?",
            "answer": (
                "Data pathway careers include Data Analyst, AI Assistant Developer, Business Intelligence Analyst, and analytics-focused IT roles. "
                "Career outcomes improve when you build practical portfolios and real data projects."
            ),
            "keywords": ["jobs", "data", "science", "ai", "analyst", "career"],
        },
        {
            "intent": "career_paths",
            "question": "What jobs can I get after networking?",
            "answer": (
                "Networking programs can lead to roles such as Network Technician, Network Administrator, Infrastructure Support, and IT Support Officer. "
                "Hands-on lab experience is very useful for these roles."
            ),
            "keywords": ["jobs", "networking", "network", "administrator", "infrastructure"],
        },
        {
            "intent": "career_paths",
            "question": "What jobs can I get after IT?",
            "answer": (
                "General IT pathways may lead to roles like IT Officer, Systems Analyst, IT Consultant, and Business Analyst. "
                "The best role depends on your specialization and practical experience."
            ),
            "keywords": ["jobs", "it", "career", "systems", "analyst", "consultant"],
        },
        {
            "intent": "greeting",
            "question": "hi",
            "answer": "Hi there. Welcome to EduPath AI. I am here to guide you with courses, fees, admissions, and career advice.",
            "keywords": ["hi", "hello", "hey", "greetings"],
        },
        {
            "intent": "greeting",
            "question": "hello",
            "answer": "Hello and welcome. Tell me what you want to explore first: courses, fees, registration, or career direction.",
            "keywords": ["hello", "hi", "good"],
        },
        {
            "intent": "greeting",
            "question": "good morning",
            "answer": "Good morning. I am happy to support your course planning today. What would you like to know first?",
            "keywords": ["good", "morning"],
        },
        {
            "intent": "thanks",
            "question": "thank you",
            "answer": "You are very welcome. If you want, I can also recommend the best course based on your goals.",
            "keywords": ["thanks", "thank", "appreciate"],
        },
        {
            "intent": "thanks",
            "question": "thanks",
            "answer": "Happy to help. Feel free to ask about fees, entry requirements, or career paths anytime.",
            "keywords": ["thanks", "thank"],
        },
        {
            "intent": "thanks",
            "question": "bye",
            "answer": "Goodbye and all the best with your studies. Come back anytime if you need more guidance.",
            "keywords": ["bye", "goodbye", "see you"],
        },
    ]
    db["faqs"].delete_many({})
    db["faqs"].insert_many(faqs)
    print(f"[OK] Seeded FAQs collection with {len(faqs)} records.")


def seed_branches(db):
    branches = [
        {"name": "Colombo", "phone": "011-0000000", "email": "colombo@edupathai.lk", "address": "No. 10, Main Road, Colombo", "registration_link": "https://example.com/register/colombo"},
        {"name": "Kandy", "phone": "081-0000000", "email": "kandy@edupathai.lk", "address": "No. 20, City Centre Road, Kandy", "registration_link": "https://example.com/register/kandy"},
        {"name": "Kurunegala", "phone": "037-0000000", "email": "kurunegala@edupathai.lk", "address": "No. 30, Lake Road, Kurunegala", "registration_link": "https://example.com/register/kurunegala"},
        {"name": "Galle", "phone": "091-0000000", "email": "galle@edupathai.lk", "address": "No. 40, Fort Road, Galle", "registration_link": "https://example.com/register/galle"},
        {"name": "Negombo", "phone": "031-0000000", "email": "negombo@edupathai.lk", "address": "No. 50, Main Street, Negombo", "registration_link": "https://example.com/register/negombo"},
    ]
    db["branches"].delete_many({})
    db["branches"].insert_many(branches)
    print("[OK] Seeded branches collection with demo details.")


def seed_admin_user(db):
    db["admin_users"].delete_many({})
    db["admin_users"].insert_one(
        {
            "username": "admin",
            "password_hash": generate_password_hash("admin123"),
        }
    )
    print("[OK] Seeded admin user (username: admin, password: admin123).")


def seed_collections(db):
    # Clear runtime sample collections so repeated seeding starts clean.
    db["unknown_questions"].delete_many({})
    db["chat_history"].delete_many({})
    db["recommendation_rules"].delete_many({})
    print("[OK] Cleared unknown_questions, chat_history, and recommendation_rules.")


if __name__ == "__main__":
    ensure_nltk_data()
    database = MongoConnection.get_db()
    print("Starting EduPath AI seed process...")
    seed_courses(database)
    seed_faqs(database)
    seed_branches(database)
    seed_admin_user(database)
    seed_collections(database)
    print("EduPath AI seed data reset and insertion completed successfully.")
