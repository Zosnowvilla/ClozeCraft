
import streamlit as st
import time
import json
from google import genai
from google.genai import types

st.set_page_config(
    page_title="ClozeCraft",
    page_icon="📚"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #F8F9FC;
    }

    h1 {
        color: #5B4BDB;
        font-weight: 800;
    }

    h2, h3 {
        color: #29264D;
        font-weight: 700;
    }

    .stButton > button {
        background-color: #5B4BDB;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 20px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #4435B5;
        color: white;
        border: none;
    }

    .stTextArea textarea {
        border-radius: 10px;
    }

    .stTextInput input {
        border-radius: 10px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
    }
</style>
""", unsafe_allow_html=True)



# App Header
st.markdown("""
<div style="
    background: linear-gradient(135deg, #5B4BDB, #8174F2);
    padding: 35px 30px;
    border-radius: 18px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
">
    <h1 style="
        color: white;
        font-size: 42px;
        margin-bottom: 8px;
    ">
        📚 ClozeCraft
    </h1>
    <p style="
        font-size: 20px;
        margin: 0;
        font-weight: 500;
    ">
        AI Cloze Test Generator
    </p>
    <p style="
        font-size: 13px;
        margin-top: 15px;
        opacity: 0.9;
    ">
        Developed by: ฉัตรพร ศรีปริยานนท์
    </p>
</div>
""", unsafe_allow_html=True)

# เก็บข้อมูลข้อสอบระหว่างการใช้งาน
if "quiz" not in st.session_state:
    st.session_state.quiz = None
if "quiz_difficulty" not in st.session_state:
    st.session_state.quiz_difficulty = None

if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}


st.write(
    "Create an English cloze test from any passage using Gemini AI."
)

# Input and Settings Section
with st.container(border=True):

    st.subheader("📝 Input Text")

    article = st.text_area(
        "Paste your English passage here:",
        height=250,
        placeholder="Enter or paste your English passage..."
    )

    st.divider()

    st.subheader("⚙️ Quiz Settings")

    col1, col2 = st.columns(2)

    with col1:
        difficulty = st.selectbox(
            "Difficulty Level:",
            ["Easy", "Medium", "Hard"]
        )

    with col2:
        num_blanks = st.number_input(
            "Number of Blanks:",
            min_value=1,
            max_value=5,
            value=5,
            step=1
        )

st.caption(
    "Choose your preferred difficulty and number of blanks "
    "before generating the test."
)

# Generate Cloze Test




if st.button("✨ Generate Cloze Test", type="primary"):

    if not article.strip():
        st.warning("Please enter an English passage first.")

    else:
        try:
            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"],
                http_options=types.HttpOptions(
                    timeout=30000,
                    retry_options=types.HttpRetryOptions(
                        attempts=1
                    )
                )
            )

            
            prompt = f"""
You are an expert English language teacher.

Create an English Cloze Test from the passage below.

Requirements:
1. Keep the original meaning of the passage.
2. Create exactly {num_blanks} blanks.
3. Match the difficulty level: {difficulty}.
4. Each blank must replace one important word.
5. Each question must contain a complete sentence with a numbered blank.
6. The sentence must replace the correct answer with "________".
7. The blank in each sentence must show its question number, for example "(1) ________".
8. The sentence must NOT reveal the correct answer.
9. Use the exact same blank number in both the passage and the question sentence.
Return ONLY valid JSON in this format:

{{
    "passage": "Complete passage with numbered blanks",
    "answers": [
        {{
            "number": 1,
            "sentence": "Without proper planning, it can be difficult to finish (1) ________ on time.",
            "answer": "everything",
            "explanation": "Everything refers to all the tasks that need to be completed."
        }}
    ]
}}

Passage:
{article}
"""



            with st.spinner("Gemini is creating your Cloze Test..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            if response.text:
                cleaned_response = response.text.strip()

                if cleaned_response.startswith("```"):
                    cleaned_response = cleaned_response.split("\n", 1)[1]
                    cleaned_response = cleaned_response.rsplit("```", 1)[0].strip()

                result = json.loads(cleaned_response)
                st.session_state.quiz = result
                st.session_state.quiz_difficulty = difficulty
                st.session_state.user_answers = {}

                

            else:
                st.warning("Gemini did not return any content.")

        except Exception as e:
            st.error("Unable to generate Cloze Test.")
            st.exception(e)

# Display Cloze Test and Answer Key
if st.session_state.quiz is not None:

    quiz = st.session_state.quiz

    st.success("Cloze Test generated successfully!")

    st.subheader("📖 Your Cloze Test")
    st.markdown(quiz["passage"])

    with st.expander("🔑 Show Answer Key"):
        for item in quiz["answers"]:
            st.write(
                f'{item["number"]}. {item["answer"]}'
            )
            st.caption(item["explanation"])            





# Answer Checker
if st.session_state.quiz is not None:

    st.divider()
    st.subheader("✍️ Answer Sheet")

    st.write("Read each sentence and fill in the missing word.")

    quiz = st.session_state.quiz

    for item in quiz["answers"]:
        number = item["number"]

        with st.container(border=True):

            st.markdown(f"### Question {number}")

            st.write(item["sentence"])

            st.text_input(
                f"Your answer for question {number}:",
                key=f"answer_{number}",
                placeholder="Type your answer here..."
            )

    if st.button("📝 Check Answers", type="primary", use_container_width=True):

        score = 0
        total = len(quiz["answers"])

        for item in quiz["answers"]:
            number = item["number"]
            correct_answer = item["answer"].strip().lower()

            user_answer = st.session_state.get(
                f"answer_{number}", ""
            ).strip().lower()

            if user_answer == correct_answer:
                score += 1

        

        st.subheader("📊 Your Result")

        percentage = (score / total) * 100 if total > 0 else 0

        with st.container(border=True):

            result_col1, result_col2 = st.columns(2)

            with result_col1:
                st.metric(
                    label="Your Score",
                    value=f"{score} / {total}"
                )

            with result_col2:
                st.metric(
                    label="Percentage",
                    value=f"{percentage:.0f}%"
                )

            st.progress(percentage / 100)

            if percentage == 100:
                st.success("🎉 Excellent! Perfect score! Keep up the great work!")
            elif percentage >= 80:
                st.success("👏 Great job! You did very well!")
            elif percentage >= 60:
                st.info("👍 Good effort! Keep practicing!")
            else:
                st.warning("💪 Don't give up! Keep learning and try again!")

        st.divider()
        st.subheader("📝 Detailed Feedback")

        for item in quiz["answers"]:
            number = item["number"]
            correct_answer = item["answer"].strip()
            user_answer = st.session_state.get(
                f"answer_{number}", ""
            ).strip()

            with st.container(border=True):

                st.markdown(f"### Question {number}")

                if user_answer.lower() == correct_answer.lower():
                    st.success("✅ Correct!")
                else:
                    st.error("❌ Incorrect!")

                st.write(
                    f"**Your answer:** {user_answer if user_answer else 'No answer'}"
                )

                st.write(f"**Correct answer:** {correct_answer}")

                st.info(f"💡 Explanation: {item['explanation']}")




# Download Cloze Test
if st.session_state.quiz is not None:

    st.divider()

    st.subheader("📥 Download Your Cloze Test")

    st.write(
        "Download your generated test and use it for practice or review."
    )

    quiz = st.session_state.quiz

    test_content = f"""
CLOZECRAFT - CLOZE TEST

Difficulty: {st.session_state.quiz_difficulty}
Number of Blanks: {len(quiz["answers"])}

{quiz["passage"]}
"""

    answer_content = test_content + "\n\nANSWER KEY\n\n"

    for item in quiz["answers"]:
        answer_content += (
            f'{item["number"]}. {item["answer"]}\n'
            f'{item["explanation"]}\n\n'
        )

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("### 📖 Test Only")
            st.caption("Download the Cloze Test without answers.")

            st.download_button(
                label="📥 Download Test",
                data=test_content,
                file_name="clozecraft_test.txt",
                mime="text/plain",
                use_container_width=True
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 🔑 Test with Answers")
            st.caption("Download the test together with the answer key.")

            st.download_button(
                label="📥 Download with Answers",
                data=answer_content,
                file_name="clozecraft_with_answers.txt",
                mime="text/plain",
                use_container_width=True
            )
