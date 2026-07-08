import os
import json
from fastapi import FastAPI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from database import init_db, load_history, save_results

load_dotenv()
init_db()

app = FastAPI()

class Review(BaseModel):
    text: str

class Analysis(BaseModel):
    label: str = Field(description="positive, negative, or neutral")
    score: int = Field(description="number from 1 to 5")
    theme: str = Field(description="ONE lowercase word for main topic")

llm = ChatMistralAI(model="mistral-small-latest", api_key=os.getenv("MISTRAL_API_KEY"))
structured_llm = llm.with_structured_output(Analysis)

@app.post("/analyze")
def analyze(review: Review):
    prompt = ChatPromptTemplate.from_template(
        "Analyze this customer review and return JSON: {text}"
    )
    chain = prompt | structured_llm
    result = chain.invoke({"text": review.text})
    
    return result.model_dump()

@app.post("/save-batch")
def save_batch(results: list[dict]):
    save_results(results)
    return {"status": "success"}

@app.get("/history")
def get_history():
    return load_history()