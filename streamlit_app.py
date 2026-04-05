import json
import re
from datetime import datetime
from pathlib import Path
import streamlit as st


QUESTIONS_FILE = "questions.json"

BACKUP_QUESTIONS = [
    "I actively contribute ideas during group study sessions.",
    "I complete my assigned tasks on time in group work.",
    "I participate equally compared to other group members.",
    "I stay focused during group study sessions.",
    "I take responsibility for helping my group succeed.",
    "I feel comfortable expressing my opinions in my study group.",
    "I listen carefully to other members' ideas.",
    "Group discussions help me understand difficult topics.",
    "My group communicates clearly when working together.",
    "I ask questions when I do not understand something.",
    "I learn new concepts from my peers.",
    "I explain topics to others when I understand them well.",
    "My group shares knowledge effectively among members.",
    "Group study helps reduce my misunderstandings.",
    "I benefit from different perspectives in my group.",
    "Group study motivates me to study more regularly.",
    "I feel more engaged when studying with others.",
    "Group work makes studying more interesting.",
    "I feel more confident when learning in a group.",
    "I am more willing to participate in learning activities when in a group.",
    "Some group members contribute less than others.",
    "Conflicts sometimes reduce the effectiveness of our group.",
    "Our group is well-organized during study sessions.",
    "My group works efficiently to achieve study goals.",
    "Overall, I am satisfied with my group learning experience."
]

REVERSE_SCORED = {21, 22}

OPTIONS = {
    "Never": 0,
    "Rarely": 1,
    "Sometimes": 2,
    "Often": 3,
    "Always": 4,
}

RESULT_CATEGORIES = [
    (0, 20, "Very Low Engagement & Weak Group Learning",
     "Minimal participation in group activities; student rarely contributes or benefits from peer interaction."),
    (21, 40, "Low Participation & Limited Learning Benefit",
     "Occasional involvement in group work; limited collaboration and inconsistent learning outcomes."),
    (41, 60, "Moderate Collaboration & Developing Skills",
     "Regular participation with some benefits; improving communication and understanding through group interaction."),
    (61, 80, "Strong Collaborative Learning Experience",
     "Active engagement in group work; effective communication, shared responsibility, and noticeable learning improvement."),
    (81, 100, "Excellent Peer Learning & High Engagement",
     "Highly active and motivated participant; strong collaboration, deep understanding, and high level of mutual learning."),
]


def load_questions(filename: str = QUESTIONS_FILE) -> list[str]:
    path = Path(filename)
    if not path.exists():
        return BACKUP_QUESTIONS.copy()

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list) and len(data) == 25 and all(isinstance(q, str) for q in data):
            return data
    except (OSError, json.JSONDecodeError):
        pass

    return BACKUP_QUESTIONS.copy()


def validate_name(name: str) -> bool:
    return bool(re.fullmatch(r"^[A-Za-z\s\-']+$", name.strip()))


def validate_student_id(student_id: str) -> bool:
    return student_id.isdigit()


def interpret_score(total_score: int) -> tuple[str, str]:
    for low, high, interpretation, description in RESULT_CATEGORIES:
        if low <= total_score <= high:
            return interpretation, description
    return "Unknown", "No interpretation available."


def reverse_score(score: int) -> int:
    return 4 - score


def build_result_data(name: str, dob: str, student_id: str, questions: list[str]) -> dict:
    responses = []
    total_score = 0

    for i, question in enumerate(questions, start=1):
        selected_label = st.session_state.get(f"q_{i}", "Never")
        original_score = OPTIONS[selected_label]
        final_score = reverse_score(original_score) if i in REVERSE_SCORED else original_score
        total_score += final_score

        responses.append({
            "question_number": i,
            "question": question,
            "selected_option": selected_label,
            "original_score": original_score,
            "reverse_scored": i in REVERSE_SCORED,
            "final_score": final_score
        })

    interpretation, description = interpret_score(total_score)

    return {
        "name": name,
        "date_of_birth": dob,
        "student_id": student_id,
        "total_score": total_score,
        "interpretation": interpretation,
        "description": description,
        "responses": responses
    }


st.set_page_config(page_title="Peer Study Group Survey", page_icon="🧠", layout="centered")

questions = load_questions()

st.title("Peer Study Group Dynamics and Mutual Learning Survey")
st.write("Please complete the form below.")
st.caption("Scale: Never (0), Rarely (1), Sometimes (2), Often (3), Always (4)")

with st.form("survey_form"):
    st.subheader("User Details")

    name = st.text_input("Surname and Given Name")
    dob = st.text_input("Date of Birth (YYYY-MM-DD)")
    student_id = st.text_input("Student ID")

    st.subheader("Questionnaire")

    for i, question in enumerate(questions, start=1):
        st.radio(
            f"{i}. {question}",
            options=list(OPTIONS.keys()),
            key=f"q_{i}",
            horizontal=True
        )

    submitted = st.form_submit_button("Calculate Result")

if submitted:
    errors = []

    if not name.strip():
        errors.append("Name cannot be empty.")
    elif not validate_name(name):
        errors.append("Name must contain only letters, spaces, hyphens, and apostrophes.")

    try:
        parsed_dob = datetime.strptime(dob.strip(), "%Y-%m-%d")
        if parsed_dob.date() >= datetime.today().date():
            errors.append("Date of birth must be in the past.")
    except ValueError:
        errors.append("Date of birth must be in YYYY-MM-DD format.")

    if not validate_student_id(student_id.strip()):
        errors.append("Student ID must contain digits only.")

    if errors:
        for error in errors:
            st.error(error)
    else:
        result_data = build_result_data(name.strip(), dob.strip(), student_id.strip(), questions)

        st.success("Survey completed successfully.")
        st.subheader("Result")
        st.write(f"**Name:** {result_data['name']}")
        st.write(f"**Date of Birth:** {result_data['date_of_birth']}")
        st.write(f"**Student ID:** {result_data['student_id']}")
        st.write(f"**Total Score:** {result_data['total_score']} / 100")
        st.write(f"**Interpretation:** {result_data['interpretation']}")
        st.write(f"**Description:** {result_data['description']}")

        json_string = json.dumps(result_data, indent=4, ensure_ascii=False)

        st.download_button(
            label="Download Results as JSON",
            data=json_string,
            file_name="survey_result.json",
            mime="application/json"
        )

        with st.expander("Show detailed responses"):
            st.json(result_data)