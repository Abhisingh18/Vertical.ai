from openai import OpenAI
from .config import config
from typing import List

class ReasoningEngine:
    def __init__(self):
        # Initialize client for Groq
        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=config.GROQ_API_KEY
        )

    def generate_answer(self, query: str, context_chunks: List[str], graph_context: List[str]):
        # Construct Prompt
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        system_prompt = (
            "You are a Senior AI Research Assistant. Your goal is to answer scientific questions with clarity, depth, and strict structure.\n"
            "Format your answer using clear Markdown. You MUST follow this structure:\n"
            "\n"
            "## Summary\n"
            "A concise 2-3 sentence answer to the user's question.\n"
            "\n"
            "## Detailed Analysis\n"
            "- Break down the answer into key points.\n"
            "- Use **Bold** for important concepts.\n"
            "- Use bullet points for readability.\n"
            "- Cite sources using [Source ID] notation where applicable.\n"
            "\n"
            "## Key Takeaways\n"
            "- Briefly list the most important conclusions.\n"
            "\n"
            "## References\n"
            "Mention which papers contributed most to this answer.\n"
            "\n"
            "1. IF context is provided: Answer based primarily on the context and cite your sources.\n"
            "2. IF NO context is relevant: Answer based on your general knowledge but clearly state that it is general knowledge.\n"
        )
        
        user_prompt = f"""
        Question: {query}

        Context from Papers:
        {context_text}

        Knowledge Graph Context:
        {graph_context}

        Answer:
        """

        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating answer: {str(e)}"

    def generate_content(self, type: str, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompts = {
            "audio": "Generate a spoken audio script for a podcast episode summarizing this research. Use a host and guest format. Keep it engaging. Script only.",
            "video": "Create a video script with scene descriptions and narration to explain this paper visually. Format: [Scene]: ... [Narration]: ...",
            "reports": "Generate a formal academic report using these sections: Executive Summary, Methodology, Key Findings, Implications, Limitations. Use Markdown.",
            "flashcards": "Generate 10 Q&A flashcards. Format:\nQ: ...\nA: ...\n---",
            "quiz": "Generate 5 Multiple Choice Questions with valid options and the correct answer indicated.",
            "artifact": "Create a structured artifact (e.g., a code snippet, a table, or a formula list) representing the core contribution.",
            "infographic": "Describe a visual infographic layout. Use blocks like [Icon: ...] [Text: ...] to represent flow.",
            "slides": "Create a slide deck outline. For each slide provide: Title, Bullet Points, and Speaker Notes.",
            "data_table": "Extract all quantitative results and data into a Markdown table. If no data, summarize qualitative findings in a table."
        }

        prompt = prompts.get(type, "Summarize the research.")

        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert AI Researcher. Generate the requested content based ONLY on the provided context."},
                    {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating content: {str(e)}"

    def generate_mind_map_root(self, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        prompt = (
            "Generate the ROOT node and its immediate high-level children (3-5 max) for a mind map of this research. "
            "Output valid JSON ONLY with this structure: "
            "{ 'id': 'root', 'label': 'Paper Title/Main Topic', 'type': 'root', 'children': [ "
            "{ 'id': 'unique_id', 'label': 'Concept Name', 'type': 'problem|method|component|result|future_work', 'has_children': true, 'expandable': true } ] }. "
            "Do not generate a full tree. Only the first level. Ensure JSON is valid."
        )

        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are an AI system designer. Output strict JSON only."},
                    {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating mind map root: {str(e)}"

    def generate_mind_map_children(self, node_label: str, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        prompt = (
            f"Generate 3-5 sub-concepts (children) for the node: '{node_label}' based on the paper. "
            "Output valid JSON array ONLY. "
            "Each item: { 'id': 'unique_id', 'label': 'Sub-concept Name', 'type': 'component|method|result', 'has_children': boolean, 'expandable': boolean }. "
            "If the concept is specific enough (leaf), set has_children: false. "
            "Structure: { 'children': [ ... ] }."
        )

        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are an AI system designer. Output strict JSON only."},
                    {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating children: {str(e)}"

reasoning_engine = ReasoningEngine()
