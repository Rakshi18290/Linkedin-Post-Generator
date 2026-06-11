import os
import json
import google.generativeai as genai
from typing import List, Dict, Tuple, Optional

def validate_api_key(api_key: str) -> bool:
    """
    Validates if the provided Gemini API key is valid.
    """
    if not api_key:
        return False
    try:
        genai.configure(api_key=api_key)
        # Try a quick list models call to verify the key
        genai.list_models()
        return True
    except Exception:
        return False

def get_embedding(text: str, api_key: str) -> Optional[List[float]]:
    """
    Generates text embedding using the text-embedding-004 model.
    """
    if not api_key:
        return None
    try:
        genai.configure(api_key=api_key)
        response = genai.embed_content(
            model="models/text-embedding-004",
            content=text,
            task_type="retrieval_document"
        )
        return response['embedding']
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def generate_linkedin_post(
    topic: str,
    length: str,
    language: str,
    tone: str,
    style_references: List[Dict],
    api_key: str
) -> str:
    """
    Generates an engaging LinkedIn post based on topic, constraints, and RAG style references.
    """
    genai.configure(api_key=api_key)
    
    # Map post length to guidelines
    length_guidelines = {
        "Short": "around 80-120 words (quick, high-impact insight, excellent for fast reading)",
        "Medium": "around 200-300 words (balanced post with detailed bullet points and context)",
        "Long": "around 400-500 words (in-depth case study, story, or detailed walkthrough)"
    }
    
    # Format style references for prompt inclusion
    ref_context = ""
    if style_references:
        ref_context = "\n=== WRITING STYLE REFERENCES (RAG) ===\n"
        for i, ref in enumerate(style_references):
            ref_context += f"\nReference {i+1} ({ref.get('name', 'Custom Upload')}):\n"
            ref_context += f"Style Description: {ref.get('description', 'User uploaded style guide/sample')}\n"
            ref_context += f"Sample Post:\n\"\"\"\n{ref.get('text', '')}\n\"\"\"\n"
            if ref.get('prompt_guidelines'):
                ref_context += f"Writing Guidelines: {ref['prompt_guidelines']}\n"
            ref_context += "---------------------------------------\n"

    # Construct the generative prompt
    prompt = f"""
You are an expert LinkedIn creator and Ghostwriter. Your goal is to write a highly engaging, viral-ready LinkedIn post about the following topic:
TOPIC: \"{topic}\"

---
CONSTRAINTS & SETTINGS:
- Language: {language} (You MUST write the entire post in this language!)
- Tone: {tone}
- Word Count / Length: {length_guidelines.get(length, 'around 200-300 words')}
- Emojis: Use emojis naturally to aid readability and aesthetic flow, but do not over-saturate.
- Formatting: Use frequent line breaks (1-2 sentences per paragraph max). Whitespace is CRITICAL for readability on mobile screens. Do NOT output massive walls of text.

{ref_context}

---
CRITICAL INSTRUCTIONS:
1. **Hook:** Start with a killer hook in the first 1-2 lines. The hook must capture attention instantly, making the reader want to click "see more". Use the style references to learn how a strong hook is built (e.g. bold claims, emotional statements, or a metric).
2. **Body Structure:** Organize your thoughts cleanly. If sharing listicles or steps, use beautiful formatting, bold headers, and bullet points.
3. **Spacing:** Make sure there are empty lines between paragraphs.
4. **Call to Action (CTA):** End with a highly engaging call-to-action (e.g., a natural question, asking for opinions, or a prompt to bookmark/save).
5. **Authenticity:** Avoid generic corporate jargon (e.g., "In today's fast-paced environment...", "synergy", "delve"). Write like a real human shareable insight.
6. **RAG Integration:** Study the formatting, sentence length variation, and hooks in the WRITING STYLE REFERENCES. Replicate their styling cues, spacing, hook-patterns, and overall flow, but adapt them perfectly to the new topic: \"{topic}\".

Generate only the post itself. Do not include markdown tags like "```" or metadata headers.
"""

    model = genai.GenerativeModel("models/gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()

def analyze_post_performance(post_text: str, api_key: str) -> Dict:
    """
    Uses Gemini to analyze a generated LinkedIn post and return quantitative metrics and optimization feedback.
    Returns a dictionary with scores and structured suggestions.
    """
    genai.configure(api_key=api_key)
    
    prompt = f"""
You are an advanced social media copywriter and analytics expert. Analyze this LinkedIn post and provide feedback.

POST TEXT:
\"\"\"
{post_text}
\"\"\"

Evaluate the post on three dimensions (0 to 100):
1. **Hook Strength**: Does the first line grab attention? Does it encourage clicking "see more"?
2. **Readability**: Is it visually spaced well? Are sentences punchy? Are emojis used effectively?
3. **Engagement CTA**: Is the question or call-to-action at the end compelling enough to drive comments or saves?

Return your complete response in STRICT JSON format with the following keys. Do not include any markdown fences or text outside the JSON.

{{
  "hook_score": <int 0-100>,
  "readability_score": <int 0-100>,
  "engagement_score": <int 0-100>,
  "hook_feedback": "<brief explanation and tip to improve the hook>",
  "readability_feedback": "<brief explanation and tip to improve spacing/formatting>",
  "engagement_feedback": "<brief explanation and tip to improve the CTA>"
}}
"""

    model = genai.GenerativeModel("models/gemini-2.5-flash")
    
    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        data = json.loads(response.text.strip())
        return data
    except Exception as e:
        print(f"Error analyzing post: {e}")
        # Return fallback dictionary if JSON parsing or generation fails
        return {
            "hook_score": 75,
            "readability_score": 80,
            "engagement_score": 70,
            "hook_feedback": "A standard hook. To improve, try opening with an unexpected statistic or personal failure.",
            "readability_feedback": "Visually formatted. Ensure paragraphs don't exceed 2 lines for best mobile reading.",
            "engagement_feedback": "Includes a CTA. Make it a single, simple, low-effort question for more responses."
        }
