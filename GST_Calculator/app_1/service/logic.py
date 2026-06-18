# app_1/services/logic.py
from app_1.models import GSTItem

def get_item_details(item_name):
    try:
        # This replaces the dictionary loop. 
        # .get(name__iexact=...) means it looks for the name 
        # regardless of capital or small letters (e.g., "Milk" vs "milk").
        item = GSTItem.objects.get(name__iexact=item_name)
        
        return {
            "category": item.category,
            "rate": float(item.gst_rate)
        }
    except GSTItem.DoesNotExist:
        # If the item isn't in your database table, this returns None
        return None

def calculate_missing_price(net, gross, rate):
    # This logic remains the same because it uses the variables passed from your view
    rate = float(rate)
    net = float(net) if net else 0
    gross = float(gross) if gross else 0

    if net > 0 and gross == 0:
        gross = net + (net * rate / 100)
    elif gross > 0 and net == 0:
        net = gross / (1 + (rate / 100))
    
    return {"net": round(net, 2), "gross": round(gross, 2)}