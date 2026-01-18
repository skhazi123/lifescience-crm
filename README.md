# AI-First Life Science CRM – HCP Module

This is a full-stack AI-powered Life Science CRM for managing HCP interactions using FastAPI, LangGraph, Groq LLM, and React.

## Features
- Log HCP interactions
- Analyze sentiment
- Generate follow-up actions
- Fetch HCP interaction history

## Tech Stack
- Backend: Python, FastAPI, LangGraph, Groq
- Frontend: React

## Setup

### Backend
cd Backend  
python -m venv venv  
venv\Scripts\activate  
pip install -r requirements.txt  
set GROQ_API_KEY=your_groq_api_key  
uvicorn main:app --reload  

### Frontend
cd frontend  
npm install  
npm start  

## API Example
POST /chat  
{
  "message": "Met Dr. Rao to discuss insulin availability and pricing."
}

## Learning Outcome
Learned how to build an AI agent using LangGraph and integrate it with a full-stack application.
