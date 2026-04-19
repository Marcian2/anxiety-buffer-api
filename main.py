"""
Anxiety Buffer API - FastAPI Backend with ML-driven Sentiment Analysis
Provides sentiment classification for user messages and persists analysis results to MongoDB.
"""

import logging
import os
from datetime import datetime, timezone
from typing import Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

# --- LOGGING CONFIGURATION ---
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# --- CONSTANTS: SENTIMENT CATEGORIES ---
SENTIMENT_HEAVY = "Heavy/Anxious"
SENTIMENT_NEUTRAL = "Neutral"
SENTIMENT_POSITIVE_SAFE = "Positive/Safe"

# Emotion-to-sentiment mapping
EMOTION_MAP = {
    "worry": SENTIMENT_HEAVY,
    "sadness": SENTIMENT_HEAVY,
    "hate": SENTIMENT_HEAVY,
    "anger": SENTIMENT_HEAVY,
    "empty": SENTIMENT_HEAVY,
    "neutral": SENTIMENT_NEUTRAL,
    "surprise": SENTIMENT_NEUTRAL,
    "boredom": SENTIMENT_NEUTRAL,
    "happiness": SENTIMENT_POSITIVE_SAFE,
    "love": SENTIMENT_POSITIVE_SAFE,
    "fun": SENTIMENT_POSITIVE_SAFE,
    "relief": SENTIMENT_POSITIVE_SAFE,
    "enthusiasm": SENTIMENT_POSITIVE_SAFE,
}

# --- CONFIGURATION ---
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
EMOTIONS_DATA_PATH = "emotions.csv"


# --- ARCHITECTURAL LAYER: AI/ML SERVICES ---
class SentimentAnalyzer:
    """
    Responsible for training and predicting text sentiment using Naive Bayes classifier.
    Single Responsibility: ML prediction logic only.
    """

    def __init__(self, data_path: str) -> None:
        """
        Initialize the sentiment analyzer by training on provided dataset.

        Args:
            data_path: Path to CSV file containing training data
        """
        self.vectorizer = CountVectorizer()
        self.classifier = MultinomialNB()
        self._train_model(data_path)
        logger.info(f"SentimentAnalyzer initialized with data from {data_path}")

    def _train_model(self, data_path: str) -> None:
        """
        Train the ML model on emotion dataset.

        Args:
            data_path: Path to CSV file with 'content' and 'sentiment' columns
        """
        try:
            import pandas as pd

            df = pd.read_csv(data_path)
            df["sentiment"] = df["sentiment"].replace(EMOTION_MAP)

            X_train_vectors = self.vectorizer.fit_transform(df["content"].values)
            self.classifier.fit(X_train_vectors, df["sentiment"].values)
            logger.info("ML model training completed successfully")
        except Exception as e:
            logger.error(f"Failed to train model: {e}")
            raise

    def predict(self, text: str) -> str:
        """
        Predict sentiment category for given text.

        Args:
            text: User message to analyze

        Returns:
            Sentiment category (Heavy/Anxious, Neutral, or Positive/Safe)
        """
        if not text or not isinstance(text, str):
            return SENTIMENT_NEUTRAL
        text_vector = self.vectorizer.transform([text])
        return self.classifier.predict(text_vector)[0]


# --- ARCHITECTURAL LAYER: DATABASE ACCESS ---
class DatabaseManager:
    """
    Responsible for all database operations (MongoDB).
    Single Responsibility: Database persistence only.
    """

    def __init__(self, mongodb_url: str) -> None:
        """
        Initialize database connection.

        Args:
            mongodb_url: MongoDB connection string
        """
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client.anxiety_buffer
        self.logs = self.db.logs
        logger.info("DatabaseManager connected to MongoDB")

    async def log_analysis(self, text: str, sentiment: str) -> Dict[str, Any]:
        """
        Persist analysis result to database.

        Args:
            text: Original user message
            sentiment: Predicted sentiment category

        Returns:
            Result of MongoDB insert operation
        """
        log_entry = {
            "text": text,
            "sentiment": sentiment,
            "timestamp": datetime.now(timezone.utc),  # Modern UTC approach
        }
        try:
            result = await self.logs.insert_one(log_entry)
            logger.info(f"Analysis logged with ID: {result.inserted_id}")
            return {"success": True, "id": str(result.inserted_id)}
        except Exception as e:
            logger.error(f"Failed to log analysis: {e}")
            raise


# --- API DATA MODELS ---
class UserMessage(BaseModel):
    """Request schema for text analysis"""

    text: str


class AnalysisResponse(BaseModel):
    """Response schema for analysis result"""

    received_text: str
    buffer_category: str
    status: str
    saved_to_db: bool


# --- INITIALIZATION ---
app = FastAPI(
    title="Anxiety Buffer API",
    description="ML-powered sentiment analysis for anxiety buffering",
    version="1.0.0",
)

# Initialize services once (dependency injection pattern)
analyzer = SentimentAnalyzer(EMOTIONS_DATA_PATH)
db_manager = DatabaseManager(MONGODB_URL)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- API ROUTES ---
@app.get("/")
async def read_root() -> Dict[str, str]:
    """Health check endpoint"""
    return {"message": "Anxiety-Buffer API is online."}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_text(message: UserMessage) -> AnalysisResponse:
    """
    Analyze user message sentiment and persist result.

    Low Cognitive Complexity: Each service handles one responsibility.
    - SentimentAnalyzer: Prediction
    - DatabaseManager: Persistence
    - Route: Orchestration only

    Args:
        message: User message to analyze

    Returns:
        Analysis result including predicted sentiment category

    Raises:
        HTTPException: If analysis or persistence fails
    """
    try:
        # Step 1: ML Prediction (isolated responsibility)
        prediction = analyzer.predict(message.text)

        # Step 2: DB Persistence (isolated responsibility)
        await db_manager.log_analysis(message.text, prediction)

        # Step 3: Return result
        return AnalysisResponse(
            received_text=message.text,
            buffer_category=prediction,
            status="Analysis complete & saved to DB",
            saved_to_db=True,
        )
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Analysis failed")