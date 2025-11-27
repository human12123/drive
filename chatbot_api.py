from flask import Flask, request, jsonify, render_template
import requests
import os

# Set template folder
app = Flask(__name__, template_folder="ht")

# API Key - Replace with your actual key or use environment variable for safety
GEMINI_API_KEY = "AIzaSyCAYh7EwpSMNA5aSao6SUWA6_qPuQppIhY"  # or os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Gemini API key not found. Please set the GEMINI_API_KEY environment variable.")

# Corrected URL for Gemini 1.5 Pro
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1/models/gemini-1.5-pro:generateContent"

# Function to call Gemini API
def get_gemini_response(user_message):
    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "contents": [{
            "parts": [{
                "text": user_message
            }]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "topK": 40,
            "topP": 0.95,
            "maxOutputTokens": 1024
        }
    }

    try:
        response = requests.post(
            f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
            headers=headers,
            json=data
        )
        response.raise_for_status()  # Raise exception for HTTP errors

        result = response.json()
        if 'candidates' in result and result['candidates']:
            return result['candidates'][0]['content']['parts'][0]['text']
        else:
            return "Sorry, I couldn't generate a response."

    except requests.exceptions.RequestException as e:
        print(f"API Request Error: {e}")
        return "Sorry, there was an error processing your request."
    except Exception as e:
        print(f"Error: {e}")
        return "An unexpected error occurred."

# Frontend route
@app.route("/")
def home():
    return render_template("index.html")

# Chat route
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message", "")
        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        reply = get_gemini_response(user_message)
        return jsonify({"reply": reply})

    except Exception as e:
        print(f"Chat endpoint error: {e}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
