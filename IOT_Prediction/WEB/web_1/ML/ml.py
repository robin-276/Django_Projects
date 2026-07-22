import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score  
from lightgbm import LGBMClassifier
import os

# This finds the exact folder where this ml.py script currently lives
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# This attaches the filename to that folder path
csv_path = os.path.join(CURRENT_DIR, "main_data_.csv")

# Now read the CSV using that dynamic path!
df = pd.read_csv(csv_path)

# Impute missing values
df["Air temperature [K]"] = df['Air temperature [K]'].fillna(df['Air temperature [K]'].mean())
df["Torque [Nm]"] = df['Torque [Nm]'].fillna(df['Torque [Nm]'].mean())
df["Tool wear [min]"] = df['Tool wear [min]'].fillna(df['Tool wear [min]'].mean())

y = df["Machine failure"]
x = df.drop(["Machine failure","Type"], axis=1)

# 2. FIXED SCALING (Removed redundant .fit() call)
scaler = MinMaxScaler()
x_scaled = scaler.fit_transform(x)

# Train/Test Split
x_train, x_test, y_train, y_test = train_test_split(x_scaled, y, test_size=0.3, random_state=True)

# Train LightGBM
model = LGBMClassifier(max_depth=7, learning_rate=0.05, n_estimators=200, random_state=42)
model.fit(x_train, y_train)

# Evaluate
y_pred = model.predict(x_test)
score = f1_score(y_test, y_pred) * 100 # Swapped args to correct standard order
print(f"Model F1 Score: {score:.2f}%")

# --- 3. FIXED PREDICTION LOGIC ---

values = [301.2, 311.1, 1627, 31.900000, 91.000000, 0, 0, 0, 0, 0, 9.9, 1744.9, 170.43, 34.4, 4.60]

# Convert the 1D list into a 2D array (1 row, many columns)
values_2d = np.array(values).reshape(1, -1)

# Scale the new data using the SAME scaler fitted earlier
values_scaled = scaler.transform(values_2d)

# Ask for the probability of class 1 (Failure) instead of a hard 0/1
probabilities = model.predict_proba(values_scaled)
failure_prob = probabilities[0][1] * 100  # Extract the percentage chance of failure

# 4. FIXED STATUS LOGIC (Mapping probability to your text)
if failure_prob < 10:
    status = "NO Chance"
elif failure_prob < 40:
    status = "Low chance"
elif failure_prob < 75:
    status = "Medium chance"
else:
    status = "High chance"

print(f"Predicted Failure Probability: {failure_prob:.2f}%")
print(f"System Status: {status}")