from django.contrib import admin
from django.urls import path
from web_1 import views  

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'), 
    
    # The new route that trains the model and then opens the dashboard
    path('train-model/', views.train_and_dashboard, name='train_and_dashboard'),
    
    # The route for instant predictions on the dashboard
    path('run-ml/', views.run_ml, name='run_ml'),
]