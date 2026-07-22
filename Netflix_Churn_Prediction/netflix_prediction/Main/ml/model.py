import os
import pickle
import pandas as pd
from tensorflow.keras.models import load_model # Activated!

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ML_MODEL_PATH = os.path.join(BASE_DIR, 'netflix_ml_model.pkl') 
ANN_MODEL_PATH = os.path.join(BASE_DIR, 'netflix_ann_model.keras') # Activated!
SCALER_PATH = os.path.join(BASE_DIR, 'scaler.pkl')

# Load both models
with open(ML_MODEL_PATH, 'rb') as f:
    ml_model = pickle.load(f)

ann_model = load_model(ANN_MODEL_PATH)

with open(SCALER_PATH, 'rb') as f:
    scaler = pickle.load(f)

def predict_churn(form_data):
    df = pd.DataFrame([form_data])
    
    # 1. TRANSLATE TEXT TO NUMBERS
    df['favorite_genre'] = df['favorite_genre'].map({'Drama': 0, 'Comedy': 1, 'Documentary': 2, 'Thriller': 3, 'Action': 4})

    # 2. APPLY MIN-MAX SCALER
    scaled_data = scaler.transform(df)

    # 3. PREDICT (Machine Learning)
    ml_prediction = ml_model.predict(scaled_data)[0] 
    
    # 4. PREDICT (Deep Learning ANN)
    ann_probability = ann_model.predict(scaled_data)[0][0]
    ann_prediction = 1 if ann_probability >= 0.5 else 0
    
    return {
        'ml_result': ml_prediction,
        'ann_result': ann_prediction,
        'ann_probability': round(ann_probability * 100, 2) # Actual percentage!
    }