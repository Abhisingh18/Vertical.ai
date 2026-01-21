import os
from groq import Groq
# Assuming we can grab DB content. For MVP, we will simulate retrieval from db.py
# In a real impl, we'd use LangChain or similar.

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

def generate_answer(query, context_chunks, citations=[]):
    """
    Generate an answer using Groq with provided context.
    """
    # Prepare context string
    context_str = "\n\n".join([f"doc_id: {c['doc_id']}\ntext: {c['text']}" for c in context_chunks])
    
    system_prompt = """
    You are a precise research assistant. Answer the user's question based ONLY on the provided context.
    If the answer is not in the context, say "I cannot find this information in the provided sources."
    Always cite your sources using [doc_id] notation.
    Format your answer in clean Markdown.
    """
    
    user_prompt = f"""
    Context:
    {context_str}
    
    Question: {query}
    
    Answer:
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=1000,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Groq generation error: {e}")
        return "I encountered an error generating the response."
