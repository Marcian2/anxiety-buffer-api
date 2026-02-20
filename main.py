import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

## Real Data with Pandas

# 1. Pandas loads the file from hard drive

df = pd.read_csv("emotions.csv")

# 2. group the 13 categories into 3 clean buffer categories

emotion_map = {
    "worry": "Heavy/Anxious", "sadness": "Heavy/Anxious", "hate": "Heavy/Anxious", "anger":"Heavy/Anxious", "empty": "Heavy/Anxious",
    "neutral": "Neutral", "surprise":"Neutral", "boredom": "neutral",
    "happiness": "Positive/Safe", "love": "Positive/Safe", "fun": "Positive/Safe", "relief": "Positive/Safe", "enthusiasm": "Positive/Safe"
}

#instantly replaces all 40000 labes 
df['sentiment'] = df['sentiment'].replace(emotion_map)

# 3. extract the columns into our X inputs and Y answers variables

X_texts = df['content'].values
Y_labes = df['sentiment'].values

# the blender 
vectorizer = CountVectorizer()
X_train_math = vectorizer.fit_transform(X_texts)

classifier = MultinomialNB()
classifier.fit(X_train_math,Y_labes)

#### THE API WAITER
app = FastAPI()

#define the shape of the data we expect to receive
class UserMessage(BaseModel):
    text: str

@app.get("/")
def read_root():
    return {"message": "Anxiety-Buffer API is online."}

#create the new door to receive a text
@app.post("/analyze")
def analyze_text(message: UserMessage):
    #put the new message
    user_math = vectorizer.transform([message.text])
    #predict based on what has learned
    ai_prediction = classifier.predict(user_math)
    
    
    return {
        "received_text": message.text,
        "detected_tone": ai_prediction[0],
        "status": "Analysis complete"
    }
