import google.generativeai as genai

# Apni API key yahan daalo
GEMINI_API_KEY = "AQ.Ab8RN6JIsA4_6bktB1HA7fG3U2tpMJcFSIIuO8jQ-h6FJmuGzw"

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-3.5-flash")

prompt = """
Extract information from this citizen complaint into clean JSON format with keys: Location, Issue, Urgency (High/Medium/Low).
Complaint: "Bhaiya Vijay Nagar me pipeline phut gayi hai aur pura paani sadak par beh raha hai, jaldi theek karwao."
"""

print("Gemini API call ho rahi hai...")
response = model.generate_content(prompt)
print("\n--- Output ---")
print(response.text)