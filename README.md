# 🚀 AI-Powered LinkedIn Post Generator

A premium Streamlit web application that leverages Google Gemini and Retrieval-Augmented Generation (RAG) to generate, analyze, and refine highly engaging, viral-ready LinkedIn posts in your personal writing voice.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

---

## 🌟 Key Features

*   **🧠 RAG Personal Voice Engine**: Teach the AI your unique writing style by uploading your past high-performing posts, newsletters, or PDFs.
*   **🎭 Dynamic Tone Selection**: Generate posts tailored to tones like *Thought Leader*, *Bold & Inspirational*, *Casual & Friendly*, *Humorous & Witty*, or *Professional*.
*   **📱 Real-time LinkedIn Feed Preview**: See exactly how your post will look on desktop and mobile feeds before posting (including the "see more" hook crop).
*   **📈 AI Performance Analytics**: Instantly evaluate your draft with visual scores for **Hook Strength**, **Readability**, and **Engagement Potential** with concrete feedback.
*   **⚡ One-Click Refinements**: Instantly optimize your copy using pre-tuned shortcuts:
    *   ✨ Add More Emojis
    *   🪝 Create a Punchier Hook
    *   ✂️ Shorten Sentences for mobile readability
*   **🎨 Premium Glassmorphic UI**: Experience a stunning custom-tailored dark mode interface.

---

## 🛠️ Setup & Installation

### Prerequisites

*   Python 3.9 or higher
*   A Google Gemini API Key (Get one from [Google AI Studio](https://aistudio.google.com/))

### Steps

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/Rakshi18290/Linkedin-Post-Generator.git
    cd Linkedin-Post-Generator
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Configuration**:
    Create a `.env` file in the root directory and add your Gemini API Key:
    ```env
    GEMINI_API_KEY=your_actual_gemini_api_key_here
    ```

4.  **Run the App**:
    ```bash
    streamlit run app.py
    ```

---

## 🚀 How to Use

1.  **Select Preferences**: Use the sidebar to set your target post length, language, tone, and preview profile details.
2.  **Add Style Reference (Optional)**: Switch the *RAG Learning Mode* to custom samples and upload text/PDF files of your writing.
3.  **Input Topic**: Briefly explain your post topic or raw idea in the main text area.
4.  **Generate**: Click **Generate Engaging Post**.
5.  **Refine**: Edit your post directly in the editor, or use one of the AI refinement quick buttons to polish the draft.
6.  **Preview & Copy**: Verify the formatting in the LinkedIn Feed Preview and click the copy icon on the raw Markdown code.

---

## 👤 Author

Developed with ❤️ by [Rakshi18290](https://github.com/Rakshi18290).
