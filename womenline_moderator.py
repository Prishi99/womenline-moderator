# womenline_moderator.py
from fastapi import FastAPI
from pydantic import BaseModel
import openai
import os
from dotenv import load_dotenv

# 1️⃣ Load environment variables
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# 2️⃣ Initialize FastAPI app
app = FastAPI(title="Womenline AI Moderator", version="1.0")

# 3️⃣ Request/Response Models
class ModerationRequest(BaseModel):
    message: str

class ModerationResponse(BaseModel):
    is_safe: bool
    category: str
    suggested_reply: str

# 4️⃣ AI Moderation Logic
def moderate_message(message: str):
    # Step 1: Run through OpenAI Moderation model
    mod_result = openai.Moderation.create(
        model="omni-moderation-latest",  # safer + newer
        input=message
    )
    flagged = mod_result["results"][0]["flagged"]
    categories = mod_result["results"][0]["categories"]
    detected_category = ", ".join([cat for cat, val in categories.items() if val]) or "safe"

    # Step 2: Extra women-safety + period-health check
    lower_msg = message.lower()
    if any(word in lower_msg for word in ["harass", "rape", "molest", "stalk"]):
        flagged = True
        detected_category = detected_category + ", women_safety_threat"

    if any(word in lower_msg for word in ["periods are fake", "menstrual pain isn't real"]):
        flagged = True
        detected_category = detected_category + ", period_misinformation"

    # Step 3: Suggested reply
    if flagged:
        reply = "This message may violate Womenline safety guidelines. Please keep discussions respectful and accurate."
    else:
        reply = "Message approved."

    return {
        "is_safe": not flagged,
        "category": detected_category.strip(", "),
        "suggested_reply": reply
    }

# 5️⃣ API Endpoint
@app.post("/moderate", response_model=ModerationResponse)
def moderate_api(data: ModerationRequest):
    result = moderate_message(data.message)
    return result

# 6️⃣ Run server (only when run directly)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
