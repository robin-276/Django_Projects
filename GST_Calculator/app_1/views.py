# app_1/views.py
from django.shortcuts import render
from app_1.service.logic import get_item_details, calculate_missing_price

def gst_calculator(request):
    context = {}
    if request.method == "POST":
        item = request.POST.get('item_name')
        rate = request.POST.get('rate')
        net = request.POST.get('net_price')
        gross = request.POST.get('gross_price')

        # If user is doing the first search
        if item and not rate:
            details = get_item_details(item)
            if details:
                context = {'item': item, 'category': details['category'], 'rate': details['rate']}
            else:
                context['message'] = "Item not found."
        
        # If user is pressing the 2nd calculate button
        elif rate:
            results = calculate_missing_price(net, gross, rate)
            context = {
                'item': item, 'category': request.POST.get('category'), 'rate': rate,
                'net': results['net'], 'gross': results['gross']
            }
            
    return render(request, 'home.html', context)