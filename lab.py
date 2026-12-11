import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"


def is_valid_youtube_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    pattern = r"^(https?://)?(www\.)?(youtube\.com/(watch\?v=|shorts/|embed/)|youtu\.be/)[\w-]{11}([&?].*)?$"
    return re.match(pattern, url.strip()) is not None


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        return None
    return genai.Client(api_key=api_key.strip())


def build_prompt(choice: str, youtube_url: str, quiz_count: int = 18) -> str:
    content_filter_rules = (
        "Strict Content Scope:\n"
        "- Focus ONLY on the core educational, academic, or technical subject matter taught in the video.\n"
        "- Completely ignore and exclude all non-lecture content, including sponsor segments, "
        "promotional announcements, discount or coupon codes, course/batch advertisements, "
        "channel intros/outros, and 'like, share, and subscribe' reminders.\n"
        "- Never create notes, flashcards, or quiz questions about ads, promos, offers, or channel housekeeping.\n\n"
    )

    base_check = (
        f"Check the YouTube video link: {youtube_url}\n"
        "If the link is invalid, inaccessible, or not a valid YouTube video, respond with JSON:\n"
        '{"valid": false, "error": "Valid link required"}\n\n'
        'If the link IS valid, set "valid": true and generate ONLY what is requested below based strictly on the core lecture content:\n\n'
        + content_filter_rules
    )

    if choice == "Notes":
        return (
            base_check
            + """Return JSON in this exact format:
{
  "valid": true,
  "short_notes": [
    "Concise core lecture point 1",
    "Concise core lecture point 2"
  ]
}
Rules: Write clear short study notes in point format covering ONLY the core educational, academic, or technical subject matter taught in the video."""
        )

    if choice == "Flashcards":
        return (
            base_check
            + """Return JSON in this exact format:
{
  "valid": true,
  "flashcards": [
    {
      "question": "Focused study question on core lecture material",
      "answer": "Clear 1-2 line answer based on core lecture material"
    }
  ]
}
Rules: Create 8 study flashcards based strictly on the core educational, academic, or technical subject matter taught in the video."""
        )

    safe_count = max(15, min(25, int(quiz_count)))
    return (
        base_check
        + f"""Return JSON in this exact format:
{{
  "valid": true,
  "quiz": [
    {{
      "question": "Accurate study MCQ question based strictly on core lecture subject matter",
      "options": [
        "A) First option",
        "B) Second option",
        "C) Third option",
        "D) Fourth option"
      ],
      "correct_index": 0,
      "explanation": "Clear explanation of the exact core concept or technical fact from the lecture and why the right answer is true."
    }}
  ]
}}
Rules:
- Generate exactly {safe_count} multiple-choice questions (strictly between 15 and 25) based ONLY on the core educational, academic, or technical subject matter taught in the video.
- Every question must have exactly 4 distinct options starting with "A) ", "B) ", "C) ", "D) ".
- Set "correct_index" as an integer from 0 to 3.
- Make "explanation" accurate, clear, and directly grounded in the core lecture content."""
    )


def generate_from_video(client, youtube_url: str, choice: str, quiz_count: int = 18, model: str = MODEL_NAME):
    prompt = build_prompt(choice, youtube_url.strip(), quiz_count=quiz_count)
    response = client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_uri(
                file_uri=youtube_url.strip(),
                mime_type="video/mp4",
            ),
            prompt,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    return json.loads((response.text or "{}").strip())


def inject_lecturelab_theme():
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif !important;
            }

            /* Midnight-indigo & cyan glassy background */
            .stApp {
                background:
                    radial-gradient(circle at 12% 15%, rgba(99, 102, 241, 0.22), transparent 36%),
                    radial-gradient(circle at 88% 18%, rgba(56, 189, 248, 0.18), transparent 40%),
                    radial-gradient(circle at 50% 90%, rgba(168, 85, 247, 0.14), transparent 45%),
                    linear-gradient(160deg, #070b14 0%, #0d1526 55%, #080d18 100%);
                background-size: 170% 170%;
                animation: studioShift 16s ease-in-out infinite alternate;
                color: #e2e8f0;
            }

            @keyframes studioShift {
                0% { background-position: 0% 0%; }
                50% { background-position: 60% 50%; }
                100% { background-position: 100% 100%; }
            }

            @keyframes panelEnter {
                from {
                    opacity: 0;
                    transform: translateY(12px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }

            @keyframes sheenSlide {
                0% { transform: translateX(-140%) skewX(-20deg); }
                100% { transform: translateX(260%) skewX(-20deg); }
            }

            /* Centered 850px container with generous vertical padding */
            .block-container,
            div[data-testid="stMainBlockContainer"] {
                max-width: 850px !important;
                margin-left: auto !important;
                margin-right: auto !important;
                padding-top: 3.5rem !important;
                padding-bottom: 4rem !important;
                padding-left: 1.5rem !important;
                padding-right: 1.5rem !important;
            }

            /* Bold prominent LectureLab title */
            h1, .stTitle {
                font-size: 2.9rem !important;
                font-weight: 800 !important;
                letter-spacing: -0.03em !important;
                line-height: 1.12 !important;
                margin-top: 0 !important;
                margin-bottom: 0.5rem !important;
                background: linear-gradient(90deg, #ffffff 0%, #c7d2fe 52%, #7dd3fc 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: panelEnter 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
            }

            /* Lighter gray 1.15rem subtitle */
            .lecturelab-subtitle {
                font-size: 1.15rem !important;
                font-weight: 400 !important;
                line-height: 1.6 !important;
                color: #cbd5e1 !important;
                margin-top: 0 !important;
                margin-bottom: 1.75rem !important;
                animation: panelEnter 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
            }

            h2, .stSubheader {
                font-size: 1.45rem !important;
                font-weight: 700 !important;
                color: #f1f5f9 !important;
                margin-top: 1.5rem !important;
                margin-bottom: 1rem !important;
                animation: panelEnter 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
            }

            /* Field labels */
            div[data-testid="stTextInput"] label,
            div[data-testid="stRadio"] > label,
            div[data-testid="stSlider"] label {
                font-size: 1.08rem !important;
                font-weight: 600 !important;
                color: #f1f5f9 !important;
                margin-bottom: 0.5rem !important;
            }

            /* Vertical spacing around form blocks */
            div[data-testid="stTextInput"],
            div[data-testid="stRadio"],
            div[data-testid="stSlider"] {
                margin-bottom: 1.75rem !important;
            }

            /* Taller, larger text input */
            div[data-testid="stTextInput"] input {
                font-size: 1.08rem !important;
                padding: 0.95rem 1.15rem !important;
                min-height: 3.35rem !important;
                border-radius: 14px !important;
                background: rgba(15, 23, 42, 0.68) !important;
                backdrop-filter: blur(16px) !important;
                -webkit-backdrop-filter: blur(16px) !important;
                border: 1px solid rgba(148, 163, 184, 0.28) !important;
                color: #f8fafc !important;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
                transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
            }

            div[data-testid="stTextInput"] input:focus {
                border-color: rgba(129, 140, 248, 0.9) !important;
                box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.26), 0 10px 24px rgba(0, 0, 0, 0.35) !important;
                transform: translateY(-1px);
            }

            /* Larger radio buttons */
            div[data-testid="stRadio"] > div {
                gap: 12px !important;
                flex-wrap: wrap !important;
            }

            div[data-testid="stRadio"] label {
                background: rgba(30, 41, 59, 0.58) !important;
                backdrop-filter: blur(14px) !important;
                -webkit-backdrop-filter: blur(14px) !important;
                border: 1px solid rgba(148, 163, 184, 0.25) !important;
                border-radius: 12px !important;
                padding: 0.7rem 1.15rem !important;
                margin-bottom: 0 !important;
                transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
            }

            div[data-testid="stRadio"] label p,
            div[data-testid="stRadio"] label span {
                font-size: 1.08rem !important;
                font-weight: 500 !important;
                color: #f1f5f9 !important;
            }

            div[data-testid="stRadio"] label:hover {
                background: rgba(99, 102, 241, 0.25) !important;
                border-color: rgba(165, 180, 252, 0.6) !important;
                transform: translateY(-2px);
            }

            /* Prominent full-width buttons */
            div[data-testid="stButton"] {
                margin-top: 0.5rem !important;
                margin-bottom: 1.75rem !important;
            }

            div[data-testid="stButton"] > button {
                position: relative;
                overflow: hidden;
                width: 100% !important;
                min-height: 3.4rem !important;
                font-size: 1.1rem !important;
                font-weight: 700 !important;
                padding: 0.9rem 1.5rem !important;
                border-radius: 14px !important;
                border: 1px solid rgba(165, 180, 252, 0.4) !important;
                background: linear-gradient(135deg, rgba(79, 70, 229, 0.92), rgba(37, 99, 235, 0.92)) !important;
                color: #ffffff !important;
                box-shadow: 0 10px 24px rgba(79, 70, 229, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
                transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
            }

            div[data-testid="stButton"] > button:hover {
                transform: translateY(-2px);
                box-shadow: 0 14px 28px rgba(99, 102, 241, 0.45) !important;
                filter: brightness(1.06);
            }

            div[data-testid="stButton"] > button:active {
                transform: translateY(0px) scale(0.99);
            }

            /* Glassy cards for notes & quiz */
            .lab-card {
                position: relative;
                overflow: hidden;
                background: rgba(15, 23, 42, 0.58);
                backdrop-filter: blur(18px) saturate(155%);
                -webkit-backdrop-filter: blur(18px) saturate(155%);
                border: 1px solid rgba(148, 163, 184, 0.24);
                border-left: 4px solid #818cf8;
                border-radius: 14px;
                padding: 1rem 1.25rem;
                margin-bottom: 0.85rem;
                font-size: 1.05rem;
                line-height: 1.65;
                color: #f1f5f9;
                box-shadow: 0 8px 24px rgba(2, 6, 23, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.08);
                animation: panelEnter 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
                transition: transform 0.22s ease, border-color 0.22s ease, background 0.22s ease;
            }

            .lab-card::after {
                content: "";
                position: absolute;
                top: 0;
                left: 0;
                width: 35%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.06), transparent);
                animation: sheenSlide 7s ease-in-out infinite;
                pointer-events: none;
            }

            .lab-card:hover {
                transform: translateX(4px);
                background: rgba(30, 41, 59, 0.7);
                border-left-color: #38bdf8;
            }

            div[data-testid="stExpander"] {
                background: rgba(15, 23, 42, 0.56) !important;
                backdrop-filter: blur(16px) !important;
                -webkit-backdrop-filter: blur(16px) !important;
                border: 1px solid rgba(148, 163, 184, 0.24) !important;
                border-radius: 14px !important;
                margin-bottom: 0.8rem !important;
                animation: panelEnter 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
            }

            div[data-testid="stExpander"] summary p {
                font-size: 1.05rem !important;
                font-weight: 600 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Custom cursor ring + droplet + click wave ripple
    components.html(
        """
        <script>
            const parentDoc = window.parent.document;
            if (!parentDoc.getElementById("lab-cursor-ring")) {
                const styleTag = parentDoc.createElement("style");
                styleTag.textContent = `
                    @keyframes labClickRipple {
                        0% {
                            width: 8px;
                            height: 8px;
                            opacity: 0.85;
                        }
                        100% {
                            width: 68px;
                            height: 68px;
                            opacity: 0;
                        }
                    }
                `;
                parentDoc.head.appendChild(styleTag);

                const ring = parentDoc.createElement("div");
                ring.id = "lab-cursor-ring";
                ring.style.cssText = `
                    position: fixed;
                    top: 0; left: 0;
                    width: 28px; height: 28px;
                    border: 1.5px solid rgba(129, 140, 248, 0.85);
                    background: rgba(99, 102, 241, 0.1);
                    border-radius: 999px;
                    pointer-events: none;
                    z-index: 999999;
                    transform: translate(-50%, -50%);
                    transition: width 0.18s ease, height 0.18s ease, border-color 0.18s ease, background 0.18s ease;
                    box-shadow: 0 0 14px rgba(129, 140, 248, 0.35);
                `;

                const dot = parentDoc.createElement("div");
                dot.id = "lab-cursor-dot";
                dot.style.cssText = `
                    position: fixed;
                    top: 0; left: 0;
                    width: 6px; height: 6px;
                    border-radius: 999px;
                    background: #e0e7ff;
                    pointer-events: none;
                    z-index: 1000000;
                    transform: translate(-50%, -50%);
                `;

                parentDoc.body.appendChild(ring);
                parentDoc.body.appendChild(dot);

                let mouseX = -100, mouseY = -100;
                let ringX = -100, ringY = -100;

                parentDoc.addEventListener("mousemove", (e) => {
                    mouseX = e.clientX;
                    mouseY = e.clientY;
                    dot.style.left = mouseX + "px";
                    dot.style.top = mouseY + "px";

                    const target = e.target.closest("button, a, input, label, summary");
                    if (target) {
                        ring.style.width = "44px";
                        ring.style.height = "44px";
                        ring.style.borderColor = "rgba(56, 189, 248, 0.95)";
                        ring.style.background = "rgba(56, 189, 248, 0.16)";
                    } else {
                        ring.style.width = "28px";
                        ring.style.height = "28px";
                        ring.style.borderColor = "rgba(129, 140, 248, 0.85)";
                        ring.style.background = "rgba(99, 102, 241, 0.1)";
                    }
                });

                parentDoc.addEventListener("click", (e) => {
                    const wave = parentDoc.createElement("div");
                    wave.style.cssText = `
                        position: fixed;
                        left: ${e.clientX}px;
                        top: ${e.clientY}px;
                        border: 1.5px solid rgba(129, 140, 248, 0.85);
                        background: rgba(99, 102, 241, 0.12);
                        border-radius: 999px;
                        pointer-events: none;
                        z-index: 999998;
                        transform: translate(-50%, -50%);
                        animation: labClickRipple 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards;
                    `;
                    parentDoc.body.appendChild(wave);
                    setTimeout(() => wave.remove(), 600);
                });

                function animateCursor() {
                    ringX += (mouseX - ringX) * 0.16;
                    ringY += (mouseY - ringY) * 0.16;
                    ring.style.left = ringX + "px";
                    ring.style.top = ringY + "px";
                    requestAnimationFrame(animateCursor);
                }
                animateCursor();
            }
        </script>
        """,
        height=0,
    )


def render_single_question_quiz(questions: list):
    st.subheader("Quiz")

    if not questions:
        st.info("No quiz questions were generated for this video.")
        return

    q_index = st.session_state.quiz_index
    total_q = len(questions)

    if q_index >= total_q:
        st.markdown(
            f'<div class="lab-card">'
            f'<div style="font-weight: 700; margin-bottom: 4px;">Quiz Completed</div>'
            f'<div>Score: {st.session_state.quiz_score} / {total_q}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
        if st.session_state.quiz_score == total_q:
            st.balloons()
        if st.button("Restart Quiz"):
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.session_state.quiz_answered = False
            st.session_state.quiz_selected = None
            st.rerun()
        return

    q = questions[q_index]
    options = q.get("options", [])
    if len(options) < 4:
        st.session_state.quiz_index += 1
        st.rerun()

    st.caption(f"Question {q_index + 1} of {total_q} · Score: {st.session_state.quiz_score}")

    st.markdown(
        f'<div class="lab-card">'
        f'<div style="font-weight: 600;">Q{q_index + 1}. {q.get("question", "")}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    chosen = st.radio(
        f"Select an option for Question {q_index + 1}",
        options=options,
        key=f"lecturelab_quiz_radio_{q_index}",
        index=None,
        disabled=st.session_state.quiz_answered,
        label_visibility="collapsed",
    )

    correct_idx = q.get("correct_index", 0)
    correct_ans = (
        options[correct_idx]
        if isinstance(correct_idx, int) and 0 <= correct_idx < len(options)
        else options[0]
    )
    explanation = q.get("explanation", "")

    if not st.session_state.quiz_answered:
        if st.button("Submit Answer", type="primary"):
            if chosen is None:
                st.warning("Please select an option first.")
            else:
                st.session_state.quiz_answered = True
                st.session_state.quiz_selected = chosen
                if chosen == correct_ans:
                    st.session_state.quiz_score += 1
                st.rerun()
    else:
        user_ans = st.session_state.quiz_selected
        if user_ans == correct_ans:
            st.success(f"Correct! Your answer {user_ans} is right.")
        else:
            st.error(f"Incorrect! You selected {user_ans}.")
            st.info(f"Correct Answer: {correct_ans}\n\nExplanation: {explanation}")

        next_label = "Next Question" if (q_index + 1) < total_q else "See Final Score"
        if st.button(next_label, type="primary"):
            st.session_state.quiz_index += 1
            st.session_state.quiz_answered = False
            st.session_state.quiz_selected = None
            st.rerun()


def main():
    st.set_page_config(page_title="LectureLab", page_icon="🎓", layout="centered")
    inject_lecturelab_theme()

    st.session_state.setdefault("generated_data", None)
    st.session_state.setdefault("generated_choice", None)
    st.session_state.setdefault("quiz_index", 0)
    st.session_state.setdefault("quiz_score", 0)
    st.session_state.setdefault("quiz_answered", False)
    st.session_state.setdefault("quiz_selected", None)

    st.title("LectureLab")
    st.markdown(
        '<p class="lecturelab-subtitle">Paste a YouTube lecture link and choose what you want to generate from the video.</p>',
        unsafe_allow_html=True,
    )

    youtube_url = st.text_input(
        "YouTube Video Link",
        placeholder="https://www.youtube.com/watch?v=...",
    )

    choice = st.radio(
        "Choose what to generate:",
        options=["Notes", "Flashcards", "Quiz"],
        horizontal=True,
    )

    quiz_count = 18
    if choice == "Quiz":
        quiz_count = st.slider(
            "Number of MCQs (15 to 25)",
            min_value=15,
            max_value=25,
            value=18,
        )

    if st.button("Generate", type="primary"):
        if not is_valid_youtube_url(youtube_url):
            st.error("Valid link required")
            st.stop()

        client = get_client()
        if client is None:
            st.error("GEMINI_API_KEY not found in .env file.")
            st.stop()

        try:
            with st.spinner("Generating This may take Time 👀\nDigesting...."):
                data = generate_from_video(
                    client,
                    youtube_url,
                    choice,
                    quiz_count=quiz_count,
                    model=MODEL_NAME,
                )

            if not data.get("valid", False):
                st.error("Valid link required")
                st.stop()

            st.session_state.generated_data = data
            st.session_state.generated_choice = choice
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.session_state.quiz_answered = False
            st.session_state.quiz_selected = None

        except Exception as e:
            st.error(f"Could not process video: {e}")

    data = st.session_state.generated_data
    active_choice = st.session_state.generated_choice

    if data and active_choice == "Notes":
        st.subheader("Short Notes")
        for idx, point in enumerate(data.get("short_notes", []), start=1):
            st.markdown(
                f'<div class="lab-card" style="animation-delay: {idx * 0.04}s;">• {point}</div>',
                unsafe_allow_html=True,
            )

    elif data and active_choice == "Flashcards":
        st.subheader("Flashcards")
        for i, card in enumerate(data.get("flashcards", []), start=1):
            with st.expander(f"Card {i}: {card.get('question', '')}"):
                st.write(card.get("answer", ""))

    elif data and active_choice == "Quiz":
        render_single_question_quiz(data.get("quiz", []))


if __name__ == "__main__":
    main()
