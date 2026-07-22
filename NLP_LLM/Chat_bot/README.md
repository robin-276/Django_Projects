# NLP Engine: Django + Ollama

A full-stack, local NLP application that isolates the web server (Django) from the LLM inference server (Ollama). This architecture allows for heavy AI models to run on a dedicated GPU machine while serving lightweight web requests from a different machine or network.

## System Architecture

* **Frontend:** HTML/Tailwind CSS
* **Backend Framework:** Django (Python)
* **LLM Engine:** Ollama
* **Default Model:** Gemma2:2b
* **Communication:** RESTful HTTP POST requests

## Setup & Installation

### 1. The LLM Server (Machine A)

1. Install [Ollama](https://ollama.com/).
2. Pull the desired model:
   `ollama run gemma2:2b`
3. **Crucial:** You must expose Ollama to your local network.
   * **Windows:** Add an Environment Variable where `OLLAMA_HOST` is `0.0.0.0`. Restart the Ollama app.
   * **Linux/Mac:** Set `OLLAMA_HOST=0.0.0.0` before running `ollama serve`.
4. Find the IPv4 address of Machine A (e.g., `192.168.1.20`).

### 2. The Web Server (Machine B)

1. Clone this repository.
2. Create and activate a virtual environment:
   `python -m venv venv`
   `source venv/bin/activate` (Mac/Linux) OR `.\venv\Scripts\activate` (Windows)
3. Install dependencies:
   `pip install django requests`
4. Apply database migrations to enable Django Sessions (Chat History):
   `python manage.py migrate`

## How to Customize for Your Own LLM

If you want to use a different LLM (like Llama 3, Mistral, or a custom local model), follow these two steps:

**Step 1: Update the Target Server IP**
Open `Bot/settings.py` and scroll to the bottom. Change the IP address to point to the machine hosting your model:

```python
OLLAMA_SERVER_URL = "http://YOUR_MACHINE_IP:11434/api/chat"
```
