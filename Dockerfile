# 1. Use a lightweight Python environment as our base
FROM python:3.11-slim

# 2. Set the "home" folder inside the container
WORKDIR /app

# 3. Copy your requirements list first (for faster building)
COPY requirements.txt .

# 4. Install all the libraries (FastAPI, scikit-learn, pandas, etc.)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy your AI code and your 40,000-row dataset into the container
COPY main.py .
COPY emotions.csv .

# 6. Tell Docker how to start your API when the container turns on
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]