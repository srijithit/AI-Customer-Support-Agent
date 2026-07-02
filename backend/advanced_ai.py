import os
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "dummy") 

analyzer_llm = ChatOpenAI(
    model="gpt-3.5-turbo", 
    api_key=OPENAI_API_KEY,
    temperature=0
)

def classify_intent_and_sentiment(message: str) -> Dict[str, Any]:
    """
    Classifies the user intent (e.g. 'greeting', 'question', 'complaint', 'support_request')
    and extracts the sentiment (positive, neutral, negative).
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an AI assistant that analyzes user messages. Extract the intent and sentiment. "
                   "Format the output strictly as JSON with keys 'intent' and 'sentiment'.\n"
                   "Intent should be one of: [greeting, question, complaint, support_request, other].\n"
                   "Sentiment should be one of: [positive, neutral, negative]."),
        ("human", "{message}")
    ])
    
    chain = prompt | analyzer_llm | JsonOutputParser()
    try:
        result = chain.invoke({"message": message})
        return result
    except Exception as e:
        print(f"Classification error: {e}")
        return {"intent": "other", "sentiment": "neutral"}

def summarize_conversation(messages: list) -> str:
    """
    Generates a concise summary of the conversation history.
    """
    conversation_text = "\n".join([f"{m.role}: {m.content}" for m in messages])
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Summarize the following customer support conversation in 2-3 sentences."),
        ("human", "{conversation}")
    ])
    
    chain = prompt | analyzer_llm
    try:
        result = chain.invoke({"conversation": conversation_text})
        return result.content
    except Exception as e:
        print(f"Summarization error: {e}")
        return "Failed to summarize conversation."
