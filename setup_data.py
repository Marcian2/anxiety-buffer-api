import pandas as pd

print("Downloading 40,000 real text messages from the internet...")
url = "https://raw.githubusercontent.com/campusx-official/jupyter-masterclass/main/tweet_emotions.csv"

# 1. Pandas reads the raw CSV directly from the GitHub URL
df = pd.read_csv(url)

# 2. We save a permanent local copy to your hard drive 
# so your API doesn't have to download it every time it boots up.
df.to_csv("emotions.csv", index=False)

print("\n✅ Download complete! Saved as 'emotions.csv'")
print("\n--- Here is a sneak peek at the DataStructure ---")
print(df.head())

print("\n--- Here is the exact count of every emotion we can teach the AI ---")
print(df['sentiment'].value_counts())