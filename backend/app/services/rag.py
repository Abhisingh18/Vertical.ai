
from ..config import config
from ..config import config
import requests
import json
import time

def get_gemini_response(prompt, model_name=None):
    api_key = config.OPENROUTER_API_KEY
    if not api_key:
        return "Internal Error: OpenRouter API Key missing."
        
    # Use config model or safe default
    model_id = model_name or config.LLM_MODEL or "openai/gpt-oss-20b"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:3000",   # required
        "X-Title": "Vertical AI Research Assistant" # required
    }
    
    data = {
        "model": model_id,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"OpenRouter Generation Error: {e}")
        return f"I encountered an error generating the response: {str(e)}"

def generate_answer(query, context_chunks, citations=[]):
    """
    Generate an answer using OpenRouter with provided context.
    """
    # Prepare context string
    context_str = "\n\n".join([f"doc_id: {c.get('doc_id')}\ntext: {c.get('text')}" for c in context_chunks])
    
    system_instruction = """
    You are a precise research assistant. Answer the user's question based ONLY on the provided context.
    If the answer is not in the context, say "I cannot find this information in the provided sources."
    Always cite your sources using [doc_id] notation.
    Format your answer in clean Markdown.
    """
    
    user_prompt = f"""
    {system_instruction}
    
    Context:
    {context_str}
    
    Question: {query}
    
    Answer:
    """
    
    return get_gemini_response(user_prompt)
