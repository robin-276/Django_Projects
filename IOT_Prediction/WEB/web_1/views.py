from django.shortcuts import render
import pandas as pd
import os
import joblib

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

from sklearn.preprocessing import MinMaxScaler
from lightgbm import LGBMClassifier

def home(request):
    return render(request, 'home.html')

# ==========================================
# TRAINING PHASE
# ==========================================
def train_and_dashboard(request):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, "ML", "main_data_.csv")
    
    df = pd.read_csv(csv_path)
    df["Air temperature [K]"] = df['Air temperature [K]'].fillna(df['Air temperature [K]'].mean())
    df["Torque [Nm]"] = df['Torque [Nm]'].fillna(df['Torque [Nm]'].mean())
    df["Tool wear [min]"] = df['Tool wear [min]'].fillna(df['Tool wear [min]'].mean())

    y = df["Machine failure"]
    x = df.drop(["Machine failure", "Type"], axis=1)

    scaler = MinMaxScaler()
    x_scaled = scaler.fit_transform(x)

    model = LGBMClassifier(max_depth=7, learning_rate=0.05, n_estimators=200, random_state=42, class_weight='balanced')
    model.fit(x_scaled, y)

    joblib.dump(model, os.path.join(current_dir, "ML", "lgb_model.pkl"))
    joblib.dump(scaler, os.path.join(current_dir, "ML", "scaler.pkl"))

    # PRE-RENDER CHARTS
    sns.set_theme(style="darkgrid", rc={"axes.facecolor": "#0f0f1a", "figure.facecolor": "#16213e", "text.color": "white", "axes.labelcolor": "white", "xtick.color": "white", "ytick.color": "white"})

    plt.figure(figsize=(14, 8))
    top_cols = ['Air temperature [K]', 'Process temperature [K]', 'Rotational speed [rpm]', 'Torque [Nm]', 'Tool wear [min]', 'Machine failure']
    sns.heatmap(df[top_cols].corr(), annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5, cbar_kws={'label': 'Correlation'})
    plt.title('Primary Sensor Correlation Heatmap', fontsize=18, color='white', pad=20)
    plt.savefig(os.path.join(current_dir, "ML", "static_heatmap.png"), facecolor='#16213e', bbox_inches='tight')
    plt.close()

    plt.figure(figsize=(14, 7))
    imp_df = pd.DataFrame({'Feature': x.columns, 'Importance': model.feature_importances_}).sort_values(by='Importance', ascending=False).head(8)
    sns.barplot(data=imp_df, x='Importance', y='Feature', palette='viridis', hue='Feature', legend=False)
    plt.title('LightGBM Feature Importance (Top 8)', fontsize=18, color='white', pad=20)
    plt.savefig(os.path.join(current_dir, "ML", "static_importance.png"), facecolor='#16213e', bbox_inches='tight')
    plt.close()

    return render(request, 'predict.html')


# ==========================================
# PREDICTION PHASE
# ==========================================
def run_ml(request):
    if request.method == 'POST':
        values = [
            float(request.POST.get('air_temp')), float(request.POST.get('process_temp')),
            float(request.POST.get('rot_speed')), float(request.POST.get('torque')),
            float(request.POST.get('tool_wear')), float(request.POST.get('twf')),
            float(request.POST.get('hdf')), float(request.POST.get('pwf')),
            float(request.POST.get('osf')), float(request.POST.get('rnf')),
            float(request.POST.get('temp_diff')), float(request.POST.get('speed_3hr_mean')),
            float(request.POST.get('torque_3hr_variance')), float(request.POST.get('humidity')),
            float(request.POST.get('vibration'))
        ]

        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(current_dir, "ML", "lgb_model.pkl")
        scaler_path = os.path.join(current_dir, "ML", "scaler.pkl")
        
        # Load the models
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)

        columns = ['Air temperature [K]', 'Process temperature [K]', 'Rotational speed [rpm]', 
                   'Torque [Nm]', 'Tool wear [min]', 'TWF', 'HDF', 'PWF', 'OSF', 'RNF', 
                   'temp_difference_c', 'speed_3hr_mean', 'torque_3hr_variance', 
                   'humidity_percent', 'vibration_mm_s']
        
        values_df = pd.DataFrame([values], columns=columns)
        values_scaled = scaler.transform(values_df)

        probabilities = model.predict_proba(values_scaled)
        failure_prob = probabilities[0][1] * 100

        if failure_prob < 10: status = "NO Chance"
        elif failure_prob < 40: status = "Low chance"
        elif failure_prob < 75: status = "Medium chance"
        else: status = "High chance"

        # --- AUTO-HEAL: Create charts if they went missing ---
        heatmap_path = os.path.join(current_dir, "ML", "static_heatmap.png")
        imp_path = os.path.join(current_dir, "ML", "static_importance.png")
        df_full = pd.read_csv(os.path.join(current_dir, "ML", "main_data_.csv"))

        sns.set_theme(style="darkgrid", rc={"axes.facecolor": "#0f0f1a", "figure.facecolor": "#16213e", "text.color": "white", "axes.labelcolor": "white", "xtick.color": "white", "ytick.color": "white"})

        if not os.path.exists(heatmap_path):
            plt.figure(figsize=(14, 8))
            top_cols = ['Air temperature [K]', 'Process temperature [K]', 'Rotational speed [rpm]', 'Torque [Nm]', 'Tool wear [min]', 'Machine failure']
            sns.heatmap(df_full[top_cols].corr(), annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5, cbar_kws={'label': 'Correlation'})
            plt.savefig(heatmap_path, facecolor='#16213e', bbox_inches='tight')
            plt.close()

        if not os.path.exists(imp_path):
            plt.figure(figsize=(14, 7))
            imp_df = pd.DataFrame({'Feature': columns, 'Importance': model.feature_importances_}).sort_values(by='Importance', ascending=False).head(8)
            sns.barplot(data=imp_df, x='Importance', y='Feature', palette='viridis', hue='Feature', legend=False)
            plt.savefig(imp_path, facecolor='#16213e', bbox_inches='tight')
            plt.close()

        # Load the Pre-Rendered Charts
        def encode_image(filepath):
            with open(filepath, "rb") as f:
                return base64.b64encode(f.read()).decode('utf-8')

        chart2 = encode_image(heatmap_path)
        chart3 = encode_image(imp_path)

        # Dynamically Draw Chart 1 (Fast 1000-row sample)
        df_sample = df_full.sample(n=1000, random_state=42)
        
        fig, axes = plt.subplots(1, 2, figsize=(18, 7))
        sns.kdeplot(data=df_sample, x='Torque [Nm]', hue='Machine failure', fill=True, ax=axes[0], palette=['#00ff88', '#ff2a4b'], common_norm=False)
        axes[0].axvline(values[3], color='white', linestyle='--', linewidth=3, label='Your Input')
        axes[0].set_title('Torque Danger Zone Analysis', fontsize=16, color='white')
        
        sns.kdeplot(data=df_sample, x='Rotational speed [rpm]', hue='Machine failure', fill=True, ax=axes[1], palette=['#00ff88', '#ff2a4b'], common_norm=False)
        axes[1].axvline(values[2], color='white', linestyle='--', linewidth=3, label='Your Input')
        axes[1].set_title('Rotational Speed Danger Zone Analysis', fontsize=16, color='white')
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', facecolor='#16213e')
        buffer.seek(0)
        chart1 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        plt.close()

        context = {
            'prediction_result': status,
            'failure_prob': round(failure_prob, 2),
            'chart1': chart1,
            'chart2': chart2,
            'chart3': chart3,
        }
        return render(request, 'predict.html', context)

    return render(request, 'predict.html')