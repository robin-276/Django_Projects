import os
from pathlib import Path
from dotenv import load_dotenv
import requests

# Load .env from project root
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

weather_key = os.getenv("OPENWEATHER_API_KEY")
router_key = os.getenv("OPENROUTER_API_KEY")
# 
#  -------------------------------------------------
# Test OpenWeather
# -------------------------------------------------
print("\n[2] OPENWEATHER TEST")
print("-" * 70)

city = "Kaloor, Kochi"

try:
    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={
            "q": city,
            "appid": weather_key,
            "units": "metric"
        },
        timeout=15
    )

    print("Question : What's today's weather in Kaloor, Kochi?")
    print("Status   :", response.status_code)

    if response.status_code == 200:
        data = response.json()

        print("\nWeather Answer")
        print("----------------------------")
        print(f"Location    : {data['name']}")
        print(f"Temperature : {data['main']['temp']}°C")
        print(f"Feels Like  : {data['main']['feels_like']}°C")
        print(f"Humidity    : {data['main']['humidity']}%")
        print(f"Condition   : {data['weather'][0]['description']}")
    else:
        print(response.json())

except Exception as e:
    print(e)

# -------------------------------------------------
# Test OpenRouter
# -------------------------------------------------
print("\n[3] OPENROUTER TEST")
print("-" * 70)

questions = [
    "Who are you?",
    "What is today's date?"
]

for question in questions:
    print(f"\nQuestion: {question}")

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {router_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": question
                    }
                ]
            },
            timeout=30
        )

        print("Status Code:", response.status_code)

        if response.status_code == 200:
            data = response.json()

            print("Answer:")
            print(data["choices"][0]["message"]["content"])

        else:
            print("Error:")
            print(response.json())

    except Exception as e:
        print("Exception:")
        print(e)