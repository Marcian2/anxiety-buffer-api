import pandas as pd
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

# ==========================================
# 1. THE AI CORE (Training on 40k messages)
# ==========================================
df = pd.read_csv("emotions.csv")

emotion_map = {
    "worry": "Heavy/Anxious", "sadness": "Heavy/Anxious", "hate": "Heavy/Anxious", "anger":"Heavy/Anxious", "empty": "Heavy/Anxious",
    "neutral": "Neutral", "surprise":"Neutral", "boredom": "Neutral",
    "happiness": "Positive/Safe", "love": "Positive/Safe", "fun": "Positive/Safe", "relief": "Positive/Safe", "enthusiasm": "Positive/Safe"
}

df['sentiment'] = df['sentiment'].replace(emotion_map)
X_texts = df['content'].values
Y_labels = df['sentiment'].values

vectorizer = CountVectorizer()
X_train_math = vectorizer.fit_transform(X_texts)

classifier = MultinomialNB()
classifier.fit(X_train_math, Y_labels)

# ==========================================
# 2. DATABASE SETUP (MongoDB)
# ==========================================
MONGODB_URL = os.getenv("MONGODB_URL")
client = AsyncIOMotorClient(MONGODB_URL)
db = client.anxiety_buffer
logs_collection = db.logs

# ==========================================
# 3. THE API WAITER
# ==========================================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows any website (like WhatsApp Web) to send requests
    allow_credentials=True,
    allow_methods=["*"],  # Allows POST, GET, etc.
    allow_headers=["*"],
)

class UserMessage(BaseModel):
    text: str

@app.get("/")
def read_root():
    return {"message": "Anxiety-Buffer API is online."}

@app.post("/analyze")
async def analyze_text(message: UserMessage):
    # AI Prediction Logic
    user_math = vectorizer.transform([message.text])
    ai_prediction = classifier.predict(user_math)[0]
    
    # Prepare the document for MongoDB
    log_entry = {
        "text": message.text,
        "sentiment": ai_prediction,
        "timestamp": datetime.utcnow()
    }
    
    # Save to Database asynchronously
    await logs_collection.insert_one(log_entry)
    
    return {
        "received_text": message.text,
        "buffer_category": ai_prediction,
        "status": "Analysis complete & saved to DB",
        "saved_to_db": True
    }