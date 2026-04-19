import os
import pandas as pd
from datetime import datetime, timezone
from typing import Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

# --- CONSTANTS ---
SENTIMENT_HEAVY = "Heavy/Anxious"
SENTIMENT_NEUTRAL = "Neutral"
SENTIMENT_SAFE = "Positive/Safe"

# --- ARCHITECTURAL LAYER: AI SERVICES ---
class SentimentAnalyzer:
    def __init__(self, data_path: str):
        self.vectorizer = CountVectorizer()
        self.classifier = MultinomialNB()
        self._train_model(data_path)

    def _train_model(self, data_path: str):
        df = pd.read_csv(data_path)
        emotion_map = {
            "worry": SENTIMENT_HEAVY, "sadness": SENTIMENT_HEAVY, 
            "hate": SENTIMENT_HEAVY, "anger": SENTIMENT_HEAVY, "empty": SENTIMENT_HEAVY,
            "neutral": SENTIMENT_NEUTRAL, "surprise": SENTIMENT_NEUTRAL, "boredom": SENTIMENT_NEUTRAL,
            "happiness": SENTIMENT_SAFE, "love": SENTIMENT_SAFE, 
            "fun": SENTIMENT_SAFE, "relief": SENTIMENT_SAFE, "enthusiasm": SENTIMENT_SAFE
        }
        df['sentiment'] = df['sentiment'].replace(emotion_map)
        
        X_train_math = self.vectorizer.fit_transform(df['content'].values)
        self.classifier.fit(X_train_math, df['sentiment'].values)

    def predict(self, text: str) -> str:
        math_vector = self.vectorizer.transform([text])
        return self.classifier.predict(math_vector)[0]

# --- ARCHITECTURAL LAYER: DATABASE ---
class DatabaseManager:
    def __init__(self, mongodb_url: str):
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client.anxiety_buffer
        self.logs = self.db.logs

    async def log_analysis(self, text: str, sentiment: str):
        log_entry = {
            "text": text,
            "sentiment": sentiment,
            "timestamp": datetime.now(timezone.utc) # Fix: Modern UTC approach
        }
        return await self.logs.insert_one(log_entry)

# --- INITIALIZATION ---
app = FastAPI()
analyzer = SentimentAnalyzer("emotions.csv")
db_manager = DatabaseManager(os.getenv("MONGODB_URL", "mongodb://localhost:27017"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserMessage(BaseModel):
    text: str

# --- ROUTES ---
@app.get("/")
def read_root():
    return {"message": "Anxiety-Buffer API is online."}

@app.post("/analyze")
async def analyze_text(message: UserMessage):
    # ML Prediction
    prediction = analyzer.predict(message.text)
    
    # DB Persistence
    await db_manager.log_analysis(message.text, prediction)
    
    return {
        "received_text": message.text,
        "buffer_category": prediction,
        "status": "Analysis complete & saved to DB",
        "saved_to_db": True
    }