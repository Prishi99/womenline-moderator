from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
import os

# Initialize OpenAI client with API key from environment variable
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()

# Request body model
class MessageRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"message": "Womenline AI Moderator is running"}

@app.post("/moderate")
async def moderate(request: MessageRequest):
    try:
        response = client.moderations.create(
            model="omni-moderation-latest",  # You can switch to "text-moderation-latest" if needed
            input=request.message
        )
        # Convert response to plain dict for JSON output
        return {"results": [r.dict() for r in response.results]}
    except Exception as e:
        return {"error": str(e)}
