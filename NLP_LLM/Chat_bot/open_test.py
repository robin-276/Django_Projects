import os
import requests
from dotenv import load_dotenv

def test_openrouter_connection():
    print("=" * 60)
    print("STARTING OPENROUTER CONNECTION DIAGNOSTIC")
    print("=" * 60)

    # 1. Look for the .env file explicitly
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    print(f"[1/4] Checking for .env file at: {env_path}")
    if os.path.exists(env_path):
        print("  -> SUCCESS: .env file found.")
    else:
        print("  -> ERROR: .env file not found in this directory!")
        return

    # 2. Try to load the environment variables
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    print("[2/4] Verifying API Key status...")
    if not api_key:
        print("  -> ERROR: OPENROUTER_API_KEY is blank or missing inside the .env file!")
        return
    else:
        # Show only the first 6 and last 4 characters for security reasons
        masked_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else "Too Short"
        print(f"  -> SUCCESS: API Key loaded successfully. ({masked_key})")

    # 3. Attempt a direct API call to OpenRouter
    print("[3/4] Attempting secure handshake with OpenRouter endpoint...")
    payload = {
        "model": "openrouter/free", # <-- Swapped to a currently active free model
        "messages": [
            {"role": "user", "content": "Hello! If you can read this, reply with the words 'CONNECTION SECURED'."}
        ]
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://127.0.0.1:8000", 
        "X-Title": "Matrix Terminal Debug Node"
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=15
        )
        
        print(f"[4/4] Evaluating server response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            reply = result["choices"][0]["message"]["content"]
            print("\n" + "=" * 60)
            print("🎉 DIAGNOSTIC SUCCESSFUL!")
            print("=" * 60)
            print(f"Cloud Response:\n{reply}\n")
        else:
            print("\n" + "=" * 60)
            print("❌ SERVER ERROR DETECTED")
            print("=" * 60)
            print(f"Status Code: {response.status_code}")
            print(f"Raw Error Payload: {response.text}\n")
            
    except requests.exceptions.Timeout:
        print("\n  -> ERROR: Connection timed out! Check your internet connection or firewall.")
    except Exception as e:
        print(f"\n  -> CRITICAL EXCEPTION: {str(e)}")

if __name__ == "__main__":
    test_openrouter_connection()