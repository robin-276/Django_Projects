import requests
import os
from datetime import datetime
from dotenv import load_dotenv

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

def execute_tool(tool_name, argument):
    if tool_name == "get_weather":
        return fetch_weather(argument), "OpenWeatherMap API"
    elif tool_name == "ask_cloud":
        return fetch_cloud_expert(argument), "OpenRouter Global Free Network"
    elif tool_name == "get_time":
        return fetch_current_time(), "System Clock API"
    else:
        return f"System Error: Tool '{tool_name}' does not exist.", "System Error"

def fetch_weather(city):
    key = os.getenv("OPENWEATHER_API_KEY")
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric"
    try:
        res = requests.get(url).json()
        temp = res['main']['temp']
        desc = res['weather'][0]['description']
        return f"The weather in {city} is {temp}°C and {desc}."
    except Exception:
        return f"Could not retrieve weather for {city}."

def fetch_current_time():
    now = datetime.now()
    return now.strftime("Today's Date is %B %d, %Y and the current local time is %I:%M %p.")

def fetch_cloud_expert(query):
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return "Cloud connection offline (Missing API Key)."
        
    payload = {
        "model": "openrouter/free", # <-- The magic auto-router
        "messages": [{"role": "user", "content": query}]
    }
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Cloud AI is currently unreachable. Error: {str(e)}"