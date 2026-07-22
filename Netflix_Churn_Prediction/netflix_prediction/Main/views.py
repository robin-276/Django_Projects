from django.shortcuts import render
from Main.ml.model import predict_churn
import traceback

def home(request):
    return render(request, 'home.html')

def model_page(request):
    results = None
    error_message = None # Variable to hold our errors
    
    if request.method == 'POST':
        try:
            # Grab the 9 inputs
            customer_data = {
                'favorite_genre': request.POST.get('favorite_genre', 'Drama'),
                'avg_watch_time_minutes': int(request.POST.get('avg_watch_time_minutes', 0)),
                'watch_sessions_per_week': int(request.POST.get('watch_sessions_per_week', 0)),
                'binge_watch_sessions': int(request.POST.get('binge_watch_sessions', 0)),
                'completion_rate': float(request.POST.get('completion_rate', 0.0)),
                'rating_given': float(request.POST.get('rating_given', 0.0)),
                'content_interactions': int(request.POST.get('content_interactions', 0)),
                'recommendation_click_rate': float(request.POST.get('recommendation_click_rate', 0.0)),
                'days_since_last_login': int(request.POST.get('days_since_last_login', 0))
            }
            
            # Run the prediction
            predictions = predict_churn(customer_data)
            
            # Format text
            # Format text
            ml_text = "High Risk: Likely to CHURN" if predictions['ml_result'] in [1, 'Yes'] else "Low Risk: Likely to STAY"
            # This forces exactly 1 decimal place using :.1f
            ann_text = f"High Risk: Likely to CHURN ({float(predictions['ann_probability']):.1f}% chance)" if predictions['ann_result'] == 1 else f"Low Risk: Likely to STAY ({float(predictions['ann_probability']):.1f}% chance)"
    
            results = {
                'ml_text': ml_text,
                'ann_text': ann_text,
                'ml_churned': predictions['ml_result'] in [1, 'Yes'],
                'ann_churned': predictions['ann_result'] == 1
            }
            
        except Exception as e:
            # If ANY math or model error happens, print it to the terminal...
            print("=== PYTHON ERROR ===")
            traceback.print_exc()
            
            # ...and send the exact error message to the HTML page!
            error_message = f"Prediction System Error: {str(e)}"

    return render(request, 'model.html', {'results': results, 'error_message': error_message})