import json
import os
import re
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()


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


def build_prompt(choice: str, youtube_url: str) -> str:
    base_check = (
        f"Check the YouTube video link: {youtube_url}\n"
        "If the link is invalid, inaccessible, or not a valid YouTube video, respond with JSON:\n"
        '{"valid": false, "error": "Valid link required"}\n\n'
        'If the link IS valid, set "valid": true and generate ONLY what is requested below based strictly on the video:\n'
    )

    if choice == "Notes":
        return (
            base_check
            + """Return JSON in this exact format:
{
  "valid": true,
  "short_notes": [
    "Concise point 1 from the video",
    "Concise point 2 from the video"
  ]
}
Rules: Write clear short notes in point format covering only what is shown or said in the video."""
        )

    if choice == "Flashcards":
        return (
            base_check
            + """Return JSON in this exact format:
{
  "valid": true,
  "flashcards": [
    {
      "question": "Short question based on the video",
      "answer": "Short 1-2 line answer based on the video"
    }
  ]
}
Rules: Create 6 flashcards based strictly on the video."""
        )

    return (
        base_check
        + """Return JSON in this exact format:
{
  "valid": true,
  "quiz": [
    {
      "question": "Multiple-choice question based on the video",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_index": 0,
      "explanation": "Brief 1-2 line explanation"
    }
  ]
}
Rules: Create 5 multiple-choice questions with 4 options each and correct_index from 0 to 3, based strictly on the video."""
    )


def generate_from_video(client, youtube_url: str, choice: str, model: str = "gemini-3.5-flash-lite"):
    prompt = build_prompt(choice, youtube_url.strip())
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


def main():
    st.set_page_config(page_title="YouTube Study Kit", page_icon="🎓")
    st.title("YouTube Study Kit")
    st.write("Paste a YouTube video link and choose what you want to generate.")

    youtube_url = st.text_input("YouTube Video Link", placeholder="https://www.youtube.com/watch?v=...")

    choice = st.radio(
        "What do you want to generate?",
        options=["Notes", "Flashcards", "Quiz"],
        horizontal=True,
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
            with st.spinner(f"Generating {choice} from video..."):
                data = generate_from_video(client, youtube_url, choice)

            if not data.get("valid", False):
                st.error("Valid link required")
                st.stop()

            if choice == "Notes":
                st.subheader("Short Notes")
                for point in data.get("short_notes", []):
                    st.markdown(f"- {point}")

            elif choice == "Flashcards":
                st.subheader("Flashcards")
                for i, card in enumerate(data.get("flashcards", []), start=1):
                    with st.expander(f"Card {i}: {card.get('question', '')}"):
                        st.write(card.get("answer", ""))

            elif choice == "Quiz":
                st.subheader("Quiz")
                questions = data.get("quiz", [])
                for i, q in enumerate(questions, start=1):
                    st.markdown(f"**Q{i}. {q.get('question', '')}**")
                    options = q.get("options", [])
                    selected = st.radio(
                        f"Choose answer for Q{i}",
                        options=options,
                        key=f"quiz_q_{i}",
                        index=None,
                        label_visibility="collapsed",
                    )
                    correct_idx = q.get("correct_index", 0)
                    correct_ans = options[correct_idx] if 0 <= correct_idx < len(options) else ""
                    if selected is not None:
                        if selected == correct_ans:
                            st.success("Correct!")
                        else:
                            st.error(f"Incorrect. Correct answer: {correct_ans}")
                        st.caption(q.get("explanation", ""))

        except Exception as e:
            st.error(f"Could not process video: {e}")


if __name__ == "__main__":
    main()
