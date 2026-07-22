import os
import json
import requests
import re
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .nlp import process_text
from .rag import execute_tool

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "gemma2:2b"

# --- HELPER FUNCTIONS ---

def router_llm(history):
    router_prompt = {
        "role": "system",
        "content": (
            "You are ONLY a routing AI.\n\n"
            "If external information is required, output ONLY one of these:\n\n"
            "TOOL_CALL:get_weather|city\n"
            "TOOL_CALL:get_time|current\n"
            "TOOL_CALL:ask_cloud|original query\n\n"
            "Otherwise answer the user's question normally.\n"
            "Never explain your routing decision."
        )
    }

    messages = [router_prompt] + history

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": messages,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]["content"].strip()


def synthesizer_llm(history, tool_result, source):
    messages = history.copy()

    messages.append({
        "role": "system",
        "content": (
            f"Verified information from {source}.\n\n"
            f"{tool_result}\n\n"
            "Use this verified information to answer naturally.\n"
            "Do not mention tools.\n"
            "Do not mention APIs.\n"
            "Do not mention external sources unless the user asks."
        )
    })

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": messages,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]["content"].strip()


def parse_tool_call(text):
    cleaned = (
        text.replace("```", "")
            .replace("[", "")
            .replace("]", "")
            .replace("TRIGGER:", "")
            .strip()
    )

    if "tool_call:" not in cleaned.lower():
        return None

    # Split on tool_call: (case insensitive) and take maximum 1 split on the pipe
    parts = re.split(r"(?i)tool_call:", cleaned)[1].split("|", 1)

    if len(parts) != 2:
        return None

    return (
        parts[0].strip().lower(),
        parts[1].strip()
    )


# --- VIEWS ---

def landing_view(request):
    return render(request, 'landing.html')

def home_view(request):
    return render(request, 'home.html')

@csrf_exempt
def chat_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            full_history = data.get('history', [])
            if not full_history:
                return JsonResponse({'status': 'error', 'message': 'No history.'}, status=400)

            latest_message = full_history[-1]['content']

            # 1. NLP INTERCEPTION
            cleaned_text, intent, instant_reply = process_text(latest_message)
            if instant_reply:
                return JsonResponse({'status': 'success', 'reply': instant_reply})

            full_history[-1]['content'] = cleaned_text

            # 2. ROUTING (First Call to Local Ollama)
            ai_decision = router_llm(full_history)

            # 3. TOOL PARSING & EXECUTION
            tool = parse_tool_call(ai_decision)

            if tool:
                tool_name, tool_arg = tool
                
                print(f"DEBUG - Agent Routing Triggered: {tool_name} with arg '{tool_arg}'")

                # Run the tool to fetch data
                tool_result, source = execute_tool(
                    tool_name,
                    tool_arg
                )

                # 4. SYNTHESIS (Second Call to Local Ollama)
                final_answer = synthesizer_llm(
                    full_history,
                    tool_result,
                    source
                )

                return JsonResponse({
                    "status": "success",
                    "reply": final_answer
                })

            # 5. NO TOOL NEEDED (Direct Local Reply)
            print("DEBUG - Agent answered directly locally.")
            return JsonResponse({
                "status": "success",
                "reply": ai_decision
            })

        except Exception as e:
            print(f"CRITICAL BACKEND ERROR: {str(e)}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=400)