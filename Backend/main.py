# main.py
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

# Local imports
from database import engine, Base
import models
from agent import agent  # Fixed agent.py

# 1. Load environment variables
load_dotenv()

# 2. Initialize database tables
Base.metadata.create_all(bind=engine)

# 3. Initialize FastAPI
app = FastAPI(
    title="AI-First Life Science CRM - HCP Module",
    description="Backend for logging HCP interactions using LangGraph and Groq",
)

# 4. Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 5. Request model
class ChatRequest(BaseModel):
    message: str

# 6. Health check endpoint
@app.get("/")
async def health_check():
    return {
        "status": "online",
        "model": "llama-3.3-70b-versatile",
        "module": "HCP Interaction Logging"
    }

# 7. Chat endpoint
@app.post("/chat")
async def chat_with_agent(req: ChatRequest):
    try:
        # Wrap user message in HumanMessage
        inputs = {"messages": [HumanMessage(content=req.message)]}
        # Call the agent asynchronously
        result = await agent.ainvoke(inputs)
        # Extract the final reply from the LLM
        final_reply = result["messages"][-1].content
        return {"reply": final_reply}
    except Exception as e:
        return {"error": str(e)}
