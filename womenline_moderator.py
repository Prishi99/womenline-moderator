from fastapi import FastAPI
from pydantic import BaseModel
import openai
import os

# Load OpenAI key from environment
openai.api_key = os.getenv("OPENAI_API_KEY")

app = FastAPI()

# Define request body model
class MessageRequest(BaseModel):
    message: str

@app.post("/moderate")
async def moderate(request: MessageRequest):
    try:
        response = openai.Moderation.create(
            model="text-moderation-latest",
            input=request.message
        )
        return {"results": response["results"]}
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
def home():
    return {"message": "Womenline AI Moderator is running"}
