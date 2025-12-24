import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.0-flash-exp') # Using a capable model

def analyze_email(subject, body, sender):
    """
    Analyze email content using Gemini to determine if action is required.
    
    Returns:
        dict: {"action_required": bool, "summary": str}
    """
    if not GEMINI_API_KEY:
        return {"action_required": False, "summary": "Error: No API Key"}

    prompt = f"""
    You are an intelligent email assistant. 
    Analyze the following email to see if it requires any specific action or response from the user (me).
    Ignore newsletters, promotional emails, automated notifications, or receipts unless they specifically ask for a reply or action.
    
    Email Details:
    Sender: {sender}
    Subject: {subject}
    Body:
    {body[:2000]}  # Truncate body to avoid hitting token limits if very large
    
    Return your response in PURE JSON format with no markdown formatting (no ```json blocks), with these keys:
    - "action_required": boolean (true/false)
    - "summary": string (A very concise summary of the action needed, e.g. "Reply with availability", "Review attached document". If no action, leave empty).
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        # Clean up potential markdown formatting if the model adds it despite instructions
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        
        result = json.loads(text)
        return result
    except Exception as e:
        print(f"AI Analysis failed: {e}")
        # Fallback
        return {"action_required": False, "summary": "Error during analysis"}
