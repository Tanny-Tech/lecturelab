# 🎓✨ LectureLab — AI-Powered YouTube Lecture Study Companion

**LectureLab** is a modern, interactive study workspace built with **Streamlit** 🎈 and **Google Gemini** 🤖 (`gemini-3.5-flash-lite`) that transforms any public YouTube lecture video 🎥 into structured, distraction-free study material. Instead of passively watching long lectures and taking scattered notes, learners can paste a lecture URL, choose how they want to study, and immediately review **Short Notes** 📝, practice with **Flashcards** 🃏, or test their understanding with a **Step-by-Step Interactive Quiz** 🧠.

---

## 🌟 Why LectureLab?

Long-form educational videos on YouTube are packed with valuable explanations, diagrams, code walkthroughs, and formulas—but they are also filled with sponsor reads, batch promotions, discount codes, and channel housekeeping. **LectureLab** solves this by:

1. **Focusing Strictly on Core Educational Content 🎯:** Every prompt sent to Gemini explicitly filters out sponsor segments, promotional announcements, discount/coupon codes, course advertisements, intros/outros, and "like & subscribe" reminders—keeping 100% of your study material focused on the actual lesson.
2. **Giving Learners Control Over Their Study Mode 🎛️:** Rather than overwhelming the screen with everything at once, learners choose whether they want **Notes**, **Flashcards**, or a **Quiz** for that session.
3. **Turning Passive Watching into Active Recall 🧠:** The quiz engine presents **15 to 25 MCQs one question at a time**, checks answers immediately, and explains *why* a wrong option is incorrect using the exact concepts taught in the video.

---

## 🚀 Key Features

### 🔗 1. Up-Front URL Validation & Friendly Error Handling
- Validates YouTube links (`youtube.com/watch?v=...`, `youtu.be/...`, `youtube.com/shorts/...`, `youtube.com/embed/...`) using `if / else` validation before making any API call.
- Immediately alerts the user with `"Valid link required"` ⚠️ if a link is empty, malformed, private, or inaccessible—saving API quota and avoiding confusing stack traces.

### 🎯 2. Strict Core-Lecture Prompt Filtering
- Uses structured JSON output schemas (`response_mime_type="application/json"`) so the UI reliably renders every note, flashcard, and quiz question without fragile text parsing.
- Explicitly instructs Gemini to extract only academic, technical, or conceptual subject matter taught in the video while ignoring non-lecture distractions.

### 📚 3. Three Interactive Study Modes
- **📝 Short Notes:** Generates concise, bulleted study takeaways capturing key ideas, definitions, steps, and formulas from the lecture.
- **🃏 Flashcards:** Creates 8 focused study flashcards rendered inside clean, expandable cards (`Question` → click to reveal `Answer`) for rapid self-testing.
- **🧠 Step-by-Step Quiz (15–25 MCQs):**
  - Lets the learner pick between **15 and 25 multiple-choice questions** via a slider.
  - Displays **one question at a time** with four distinct options (`A`, `B`, `C`, `D`) managed through `st.session_state`.
  - **Instant Feedback & Mistake Correction:** Selecting the right answer displays a **Correct** ✅ confirmation; selecting a wrong answer displays **Incorrect** ❌ along with the **right option** and a clear **explanation** 💡 grounded in the lecture before moving to the **Next Question** ➡️.
  - Tracks live score progress and displays a final score summary with a **Restart Quiz** 🔄 option at the end.

### 💎 4. Glassmorphic UI, Smooth Animations & Custom Cursor
- **Centered Layout (`850px`):** Balanced, spacious vertical rhythm with a bold gradient **LectureLab** title and clean, readable typography.
- **Frosted-Glass Cards & Subtle Sheen:** Translucent dark-indigo cards with backdrop blur, smooth slide-up entrance animations, and hover transitions.
- **Custom Interactive Cursor 🖱️:** Injects a trailing cursor ring and click-ripple wave effect for a polished web-app feel.

---

## 🏗️ How It Works (Architecture & Flow)

```text
User pastes YouTube URL & selects mode (Notes / Flashcards / Quiz)
                            │
                            ▼
         is_valid_youtube_url() [if / else check]
             ├── Invalid ──▶ Display "Valid link required" & stop
             └── Valid   ──▶ Load GEMINI_API_KEY from .env
                                  │
                                  ▼
             Gemini API (gemini-3.5-flash-lite)
             • Receives YouTube video URI + strict core-lecture prompt
             • Returns structured JSON for the chosen mode
                                  │
                                  ▼
             Streamlit Session State & UI Renderer
             • Notes      ──▶ Animated glass study cards
             • Flashcards ──▶ Expandable Q&A cards
             • Quiz       ──▶ Single-question MCQ flow + instant explanations
