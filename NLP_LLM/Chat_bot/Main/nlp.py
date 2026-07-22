import re

def process_text(raw_text):
    text = " ".join(raw_text.split())
    lower_text = text.lower()
    
    # Jailbreak Defense
    jailbreak_keywords = ['ignore previous', 'forget instructions', 'system prompt', 'bypass', 'override']
    if any(hack in lower_text for hack in jailbreak_keywords):
        print("NLP Alert: Jailbreak attempt detected. Blocked.")
        return text, "jailbreak_block", "Nice try! 😉 But I am strictly programmed to assist with development and coding tasks."

    # Toxicity Filter
    toxic_words = ['stupid', 'idiot', 'dumb', 'hate', 'shut up']
    if any(toxic in lower_text for toxic in toxic_words):
        print("NLP Alert: Toxic input detected. Blocked.")
        return text, "moderation_block", "I prefer to keep things professional and respectful. How else can I help you today?"

    # Security Blocking
    api_pattern = r'(?i)(sk-[a-zA-Z0-9]{20,}|bearer\s+[a-zA-Z0-9\-\._~+/]+=*)'
    if re.search(api_pattern, text):
        fake_indicators = ['0000', '1234', 'xxxx', 'test', 'dummy']
        is_fake = any(fake in lower_text for fake in fake_indicators)
                
        if not is_fake:
            print("NLP Alert: Blocked message containing REAL API Key.")
            warning_reply = (
                "⚠️ <b>SECURITY ALERT</b><br><br>"
                "It looks like you pasted a real API key. For your safety, I blocked this message.<br><br>"
                "<i>Please replace your actual keys with fake placeholders like <code>sk-0000</code> before sharing code!</i>"
            )
            return text, "security_block", warning_reply

    # Fast Intent Routing
    greetings = ['hi', 'hello', 'hey', 'sup', 'good morning','hy','hhi']
    if lower_text in greetings:
        return text, "greeting", "Hello! I am your local AI. Ready to build something?"

    return text, "general", None