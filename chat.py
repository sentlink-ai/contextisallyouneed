"""
chat.py — Ollama API client for ContextIsAllYouNeed.
Inference profiles and web-augmented generation.
"""
import requests
import json
from web_search import search_internet, build_search_context


def chat_with_params(prompt, thinking_level="low", use_internet=False):
    url = "http://localhost:11434/api/chat"
    
    # 1. Inference profiles (hardware/math parameters, not text)
    profiles = {
        "low": {
            "temperature": 0.1,  # Nearly deterministic. Zero hallucinations.
            "top_k": 30,         # Only consider the top 30 options.
            "top_p": 0.9,        # Cut the probability tail quickly.
            "num_predict": 32768   # Max response length.
        },
        "medium": {
            "temperature": 0.5,
            "top_k": 40,
            "top_p": 0.9,
            "num_predict": 32768
        },
        "high": {
            "temperature": 0.9,  # High creativity.
            "top_k": 60,
            "top_p": 0.9,
            "num_predict": 32768
        },
    }

    # Select configuration (fallback to 'low' by default)
    chosen_options = profiles.get(thinking_level, profiles["low"])

    # Build system prompt: with or without internet data
    sources = []
    web_context = ""

    if use_internet:
        system_content, sources, web_context = build_search_context(prompt)
    else:
        system_content = "Answer the question."

    payload = {
        "model": "gemma3:1b-it-fp16",  # Or whichever model you use
        "messages": [
            {
                "role": "system",
                "content": system_content
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        
        # KEY: Inject the technical parameters
        "options": chosen_options
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        data = response.json()
        content = data.get('message', {}).get('content', '')
        # If the model didn't respond, show debug info
        if not content:
            print(f"⚠️ Empty response from model. Full API response:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        return content, response.elapsed.total_seconds(), sources, web_context
    except Exception as e:
        return f"Error: {str(e)}", 0, [], ""


# --- USAGE ---
test_prompt = """
cual es la hora actual en valencia españa?
"""

# Without internet search (original behavior)
# response, elapsed = chat_with_params(test_prompt, thinking_level="low")

# With internet search (new feature)
response, elapsed, sources, web_context = chat_with_params(test_prompt, thinking_level="low", use_internet=True)

print(f"⏱️ Time: {elapsed:.2f}s")
print(f"📝 Result: {response}")

if sources:
    print(f"\n🔗 Sources consulted:")
    for i, s in enumerate(sources, 1):
        print(f"   {i}. {s['title']}")
        print(f"      {s['link']}")

if web_context:
    print(f"\n📄 Retrieved web context:")
    print(web_context[:500])