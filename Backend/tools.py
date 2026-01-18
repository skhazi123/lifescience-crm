# tools.py
from langchain_core.tools import tool
from sqlalchemy.orm import Session
from database import SessionLocal
import models

# Utility to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@tool
def log_interaction(hcp_name: str, topics: str, sentiment: str = "Neutral"):
    """
    Logs an HCP interaction. Creates the HCP if it doesn't exist.
    """
    db = next(get_db())
    
    # Check if HCP exists
    hcp = db.query(models.HCP).filter(models.HCP.name == hcp_name).first()
    if not hcp:
        hcp = models.HCP(name=hcp_name)
        db.add(hcp)
        db.commit()
        db.refresh(hcp)
    
    # Insert interaction
    interaction = models.Interaction(
        hcp_id=hcp.id,
        topics=topics,
        sentiment=sentiment
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    
    return f"Successfully logged interaction with {hcp_name}."

@tool
def edit_interaction(interaction_id: int, updated_topics: str = None, updated_sentiment: str = None):
    """
    Updates an existing interaction's content.
    """
    db = next(get_db())
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not interaction:
        return f"No interaction found with ID {interaction_id}."
    
    if updated_topics:
        interaction.topics = updated_topics
    if updated_sentiment:
        interaction.sentiment = updated_sentiment
    
    db.commit()
    db.refresh(interaction)
    
    return f"Updated interaction ID {interaction_id}."

@tool
def get_hcp_info(hcp_name: str):
    """
    Fetches HCP profile and their recent interactions.
    """
    db = next(get_db())
    hcp = db.query(models.HCP).filter(models.HCP.name == hcp_name).first()
    if not hcp:
        return f"No HCP found with name {hcp_name}."
    
    interactions = db.query(models.Interaction).filter(models.Interaction.hcp_id == hcp.id).all()
    interaction_summaries = [f"{i.topics} ({i.sentiment})" for i in interactions]
    
    return f"Profile for {hcp.name}: {len(interactions)} interactions.\nRecent: {interaction_summaries}"

@tool
def analyze_sentiment(text: str):
    """
    Mock sentiment analysis based on keywords.
    """
    text_lower = text.lower()
    if any(word in text_lower for word in ["good", "positive", "great", "effective"]):
        return "Positive"
    elif any(word in text_lower for word in ["bad", "negative", "poor"]):
        return "Negative"
    else:
        return "Neutral"

@tool
def suggest_follow_up(interaction_summary: str):
    """
    Suggests follow-up actions based on interaction summary.
    """
    if "trial" in interaction_summary.lower():
        return "Follow-up: Send clinical trial results PDF."
    if "interested" in interaction_summary.lower():
        return "Follow-up: Schedule a demo session."
    return "Follow-up: Send thank you email or additional materials."
