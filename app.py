import streamlit as st
import google.generativeai as genai
import json
import re

# ---------------- Gemini Configuration ----------------

GEMINI_API_KEY = "YOUR_API_KEY"
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="DataSakhi AI by Tanaya",
    page_icon="🎓",
    layout="wide"
)

# ---------------- Session State ----------------
defaults = {
    "topics_completed": 0,
    "quizzes_attempted": 0,
    "projects_completed": 0,
    "accuracy": 0,
    "total_score": 0,
    "total_questions": 0,
    "quiz": None,
    "coding": None,
    "current_page": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- Sidebar ----------------
st.sidebar.title("🎓 DataSakhi AI by Tanaya")
st.sidebar.caption("Your Personal Data Science Learning Companion")

name = st.sidebar.text_input("Your Name", "Student")

level = st.sidebar.selectbox(
    "Skill Level",
    ["Beginner", "Intermediate", "Advanced"]
)

goal = st.sidebar.selectbox(
    "Career Goal",
    [
        "Data Analyst",
        "Data Scientist",
        "Machine Learning Engineer",
        "Business Analyst",
        "AI Engineer"
    ]
)

page = st.sidebar.radio(
    "Menu",
    [
        "🏠 Home",
        "📚 Learn",
        "📝 Practice & Quiz",
        "💻 Coding Lab",
        "🗂 Projects",
        "🎯 Interview Prep",
        "📈 Progress",
        "🧭 Career Navigator"
    ]
)

# ---------------- Clear page-specific state when switching tabs ----------------
# This is what fixes the "quiz/coding still showing on other tabs" bug.
if st.session_state.current_page != page:
    if page != "📝 Practice & Quiz":
        st.session_state.quiz = None
    if page != "💻 Coding Lab":
        st.session_state.coding = None
    st.session_state.current_page = page

# ======================================================
# HOME
# ======================================================
if page == "🏠 Home":

    st.title("🎓 DataSakhi AI by Tanaya")
    st.subheader(f"Welcome, {name}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Topics Completed", st.session_state.topics_completed)
    c2.metric("Quizzes Attempted", st.session_state.quizzes_attempted)
    c3.metric("Projects Completed", st.session_state.projects_completed)
    c4.metric("Accuracy", f"{st.session_state.accuracy}%")

    st.markdown("---")
    st.markdown("## What would you like to do today?")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📚 Learn Concepts\n\nUnderstand any Data Science topic with simple explanations and real-world examples.")
        st.info("💻 Coding Lab\n\nPractice coding challenges with solutions and hints.")
        st.info("📈 Progress Tracker\n\nTrack your learning journey.")
        st.info("🧭 Career Navigator\n\nExplore personalized career roadmaps.")

    with col2:
        st.info("📝 Practice & Quiz\n\nTake quizzes and receive feedback.")
        st.info("🗂 Projects\n\nGenerate beginner-friendly projects.")
        st.info("🎯 Interview Prep\n\nPrepare with technical questions.")
        st.info("🧠 Knowledge Gap Detection\n\nIdentify weak areas and revise smarter.")

# ======================================================
# OTHER PAGES
# ======================================================
else:

    st.title(page)

    topic = st.text_input(
        "Enter Any Data Science Topic",
        placeholder="Examples: SQL Joins, Pandas, Regression, Statistics, Deep Learning"
    )

    # ==================================================
    # LEARN
    # ==================================================
    if page == "📚 Learn" and topic:

        if st.button("Start Learning"):

            prompt = f"""
You are DataSakhi AI by Tanaya.

Student:
Name: {name}
Level: {level}
Career Goal: {goal}

Teach:
{topic}

Include:
1. Simple explanation
2. Why it matters
3. Real-world applications
4. Key concepts
5. Examples
6. Common mistakes
7. Summary notes
8. What to learn next

Keep it beginner friendly.
"""
            with st.spinner("Generating lesson..."):
                response = model.generate_content(prompt)

            st.write(response.text)

            st.info(
                f"""
Today's Session Summary

Topic: {topic}

✓ Concept Learned
✓ Real-world applications explored
✓ Key ideas understood

Recommended Next Step:
Attempt a quiz on this topic.
"""
            )

            st.session_state.topics_completed += 1

    # ==================================================
    # QUIZ
    # ==================================================
    elif page == "📝 Practice & Quiz":

        if topic and st.button("Generate Quiz"):

            prompt = f"""
Create a quiz on {topic}.

Return ONLY valid JSON.

Format:
{{
"questions":[
{{
"question":"",
"options": {{
"A":"",
"B":"",
"C":"",
"D":""
}},
"answer":"",
"explanation":""
}}
]
}}

Generate exactly 10 questions.
Keep explanations short and accurate.
"""
            with st.spinner("Generating quiz..."):
                response = model.generate_content(prompt)

            text = response.text.strip()
            text = re.sub(r"```json|```", "", text).strip()

            try:
                quiz = json.loads(text)
                st.session_state.quiz = quiz
            except Exception:
                st.error("Quiz generation failed. Please try again.")
                st.session_state.quiz = None

        if st.session_state.quiz:

            st.subheader("Quiz")

            user_answers = []

            for i, q in enumerate(st.session_state.quiz["questions"]):

                st.write(f"### Question {i+1}")
                st.write(q["question"])

                option_map = q["options"]

                choice = st.radio(
                    "Choose your answer:",
                    [
                        f"A. {option_map['A']}",
                        f"B. {option_map['B']}",
                        f"C. {option_map['C']}",
                        f"D. {option_map['D']}"
                    ],
                    key=f"q{i}"
                )

                user_answers.append(choice)

            if st.button("Submit Quiz"):

                st.session_state.quizzes_attempted += 1

                st.write("---")
                st.subheader("Results")

                score = 0

                for i, q in enumerate(st.session_state.quiz["questions"]):

                    selected = user_answers[i][0]
                    correct = q["answer"]

                    st.write(f"Question {i+1}")

                    if selected == correct:
                        st.success("✅ Correct")
                        score += 1
                    else:
                        st.error(f"❌ Wrong\n\nCorrect Answer: {correct}")
                        st.info(f"Explanation: {q['explanation']}")

                st.success(f"Final Score: {score}/10")

                st.session_state.total_score += score
                st.session_state.total_questions += 10

                st.session_state.accuracy = int(
                    (st.session_state.total_score / st.session_state.total_questions) * 100
                )

                if score <= 4:
                    st.warning(
                        f"""
Knowledge Gap Detected in {topic}

Recommended:
• Revise fundamentals
• Learn through examples
• Attempt another quiz
"""
                    )

    # ==================================================
    # CODING LAB
    # ==================================================
    elif page == "💻 Coding Lab":

        if topic and st.button("Generate Coding Challenges"):

            prompt = f"""
Generate exactly 10 coding questions on {topic}.

Return ONLY valid JSON.

Format:
{{
"questions":[
{{
"question":"",
"solution":""
}}
]
}}

Keep questions beginner friendly and practical.
"""
            with st.spinner("Generating coding challenges..."):
                response = model.generate_content(prompt)

            text = response.text.strip()
            text = re.sub(r"```json|```", "", text).strip()

            try:
                coding = json.loads(text)
                st.session_state.coding = coding
            except Exception:
                st.error("Coding challenge generation failed. Please try again.")
                st.session_state.coding = None

        if st.session_state.coding:

            st.subheader("Coding Challenges")

            for i, q in enumerate(st.session_state.coding["questions"]):

                st.write(f"### Question {i+1}")
                st.write(q["question"])

                if st.button(f"Show Answer {i+1}", key=f"show{i}"):
                    st.success("Solution")
                    st.code(q["solution"], language="python")

    # ==================================================
    # PROJECTS
    # ==================================================
    elif page == "🗂 Projects" and topic:

        if st.button("Generate Project"):

            prompt = f"""
Generate one beginner friendly project on:
{topic}

Include:
Project Name
Why we build it
What problem it solves
Dataset needed
Step by step implementation
Expected Output
Skills learned
Difficulty Level

Explain everything like a mentor teaching a beginner.
"""
            with st.spinner("Generating project..."):
                response = model.generate_content(prompt)

            st.write(response.text)

            st.session_state.projects_completed += 1

    # ==================================================
    # INTERVIEW PREP
    # ==================================================
    elif page == "🎯 Interview Prep" and topic:

        if st.button("Generate Interview Questions"):

            prompt = f"""
Act as a Data Science interviewer.

Topic:
{topic}

Level:
{level}

Generate:
Technical Questions
Scenario Questions
Coding Questions
Model Answers
Interview Tips
"""
            with st.spinner("Generating interview questions..."):
                response = model.generate_content(prompt)

            st.write(response.text)

    # ==================================================
    # PROGRESS
    # ==================================================
    elif page == "📈 Progress":

        st.subheader("Learning Dashboard")

        st.write(f"Topics Completed: {st.session_state.topics_completed}")
        st.progress(min(st.session_state.topics_completed / 20, 1.0))

        st.write(f"Quizzes Attempted: {st.session_state.quizzes_attempted}")
        st.progress(min(st.session_state.quizzes_attempted / 20, 1.0))

        st.write(f"Projects Completed: {st.session_state.projects_completed}")
        st.progress(min(st.session_state.projects_completed / 10, 1.0))

        st.write(f"Accuracy: {st.session_state.accuracy}%")
        st.progress(st.session_state.accuracy / 100)

    # ==================================================
    # CAREER NAVIGATOR
    # ==================================================
    elif page == "🧭 Career Navigator":

        st.subheader(f"Roadmap to Become a {goal}")

        roadmap = {
            "Data Analyst": [
                "Learn Python Basics",
                "Learn SQL",
                "Master Statistics",
                "Learn Pandas & NumPy",
                "Learn Data Visualization",
                "Build Projects",
                "Prepare for Interviews"
            ],
            "Data Scientist": [
                "Learn Python",
                "Learn SQL",
                "Master Statistics",
                "Learn Machine Learning",
                "Build End-to-End Projects",
                "Learn Deployment",
                "Prepare for Interviews"
            ],
            "Machine Learning Engineer": [
                "Python Programming",
                "Statistics & Linear Algebra",
                "Machine Learning",
                "Deep Learning",
                "MLOps & Deployment",
                "Build Advanced Projects",
                "Interview Preparation"
            ],
            "Business Analyst": [
                "Excel",
                "SQL",
                "Statistics",
                "Power BI",
                "Business Case Studies",
                "Projects",
                "Interviews"
            ],
            "AI Engineer": [
                "Python",
                "Machine Learning",
                "Deep Learning",
                "Generative AI",
                "Deployment",
                "Projects",
                "Interviews"
            ]
        }

        steps = roadmap.get(goal, [])

        for i, step in enumerate(steps, start=1):
            st.success(f"{i}. {step}")
