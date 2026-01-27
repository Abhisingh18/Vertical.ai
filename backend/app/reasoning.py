
from .config import config
from .master_prompts import GLOBAL_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT, QUIZ_SYSTEM_PROMPT, SLIDES_SYSTEM_PROMPT
from .normalizer import normalize_output
from typing import List, Optional
import json
import time

import requests

class ReasoningEngine:
    def __init__(self):
        self.api_key = config.OPENROUTER_API_KEY
        self.model_name = config.LLM_MODEL or "openai/gpt-oss-20b"
        
        if not self.api_key:
            print("Warning: OPENROUTER_API_KEY is missing. Inference will fail.")

    def _chat(self, messages: List[dict], temperature: float = 0.7, max_tokens: int = 1000, json_mode: bool = False) -> str:
        if not self.api_key:
            return "**Error**: OpenRouter Service Unavailable. Please check your `OPENROUTER_API_KEY` in `.env`."
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Vertical AI Research Assistant"
        }

        # If json_mode is requested, we should instruct the model or use response_format if supported by the provider.
        # OpenRouter/OpenAI supports response_format={"type": "json_object"} for compat models.
        # We will add it to the body if json_mode is True.
        
        data = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if json_mode:
            # Check if model supports it, but generally safe to prompt for JSON and strip markdown
            # Adding system instruction for JSON if not present is handled in higher level methods
            pass

        retries = 3
        for attempt in range(retries):
            try:
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=60
                )
                
                if response.status_code == 429:
                    print(f"Rate limited. Retrying {attempt+1}/{retries}...")
                    time.sleep(2 * (attempt + 1))
                    continue
                    
                response.raise_for_status()
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                
                # Cleanup if JSON mode was requested but markdown code blocks were returned
                if json_mode:
                    content = content.replace("```json", "").replace("```", "").strip()
                
                # Apply Global Normalization
                content = normalize_output(content)
                    
                return content
                
            except Exception as e:
                error_msg = str(e)
                print(f"OpenRouter Inference Attempt {attempt+1} Failed: {error_msg}")
                if attempt == retries - 1:
                    return f"**Generation Error**: {error_msg}"
        
        return "**Error**: Model unavailable after retries."

    def generate_answer(self, query: str, context_chunks: List[str], graph_context: List[str]):
        # Construct Prompt
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        # System prompt is now imported from master_prompts
        pass
        
        # Intent Classification (Simple Keyword Heuristic)
        intent = "explain" # Default
        q_lower = query.lower()
        if "find" in q_lower or "list" in q_lower:
            intent = "list_equations"
        elif "explain" in q_lower or "describe" in q_lower:
            intent = "explain_equation"
            
        # Context Assertion: Force the model to believe meaningful content exists if context is not empty.
        context_assertion = ""
        if len(context_chunks) > 0:
            context_assertion = (
                "\nIMPORTANT: The required mathematical equations and concepts ARE PRESENT in the provided sources. "
                "Your task is to EXPLAIN and STRUCTURE them. "
                "Do NOT say 'information not found' unless completely irrelevant."
            )

        user_prompt = f"""
        Question: {query}
        Detected Intent: {intent} (If 'list_equations', list AND EXPLAIN them from context. Do NOT just search.)

        Context from Papers:
        {context_text}

        Knowledge Graph Context:
        {graph_context}

        {context_assertion}

        Answer:
        """

        return self._chat([
            {"role": "system", "content": CHAT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ], temperature=0.5, max_tokens=1000)

    def generate_content(self, type: str, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompts = {
            "audio": """You are a calm, professional narrator.

Generate a spoken audio narration based ONLY on the given context.

Rules:
- Conversational tone
- Short sentences
- No bullet points
- No headings
- No citations
- 1–2 minutes length

Context:
{{RAG_CONTEXT}}

Return only the narration text.""",
            "video": "Create a video script with scene descriptions and narration to explain this paper visually. Format: [Scene]: ... [Narration]: ...",
            "reports": "Generate a formal academic report using these sections: Executive Summary, Methodology, Key Findings, Implications, Limitations. Use Markdown.",
            "flashcards": "Generate 10 Q&A flashcards. Format:\nQ: ...\nA: ...\n---",
            "quiz": "Generate 5 Multiple Choice Questions with valid options and the correct answer indicated.",
            "artifact": "Create a structured artifact (e.g., a code snippet, a table, or a formula list) representing the core contribution.",
            "infographic": "Describe a visual infographic layout. Use blocks like [Icon: ...] [Text: ...] to represent flow.",
            "slides": "Create a slide deck outline. For each slide provide: Title, Bullet Points, and Speaker Notes.",
            "data_table": "Extract all quantitative results and data into a Markdown table. If no data, summarize qualitative findings in a table."
        }

        prompt_template = prompts.get(type, "Summarize the research.")
        
        # Check for placeholder
        if "{{RAG_CONTEXT}}" in prompt_template:
            final_user_content = prompt_template.replace("{{RAG_CONTEXT}}", context_text)
        else:
            final_user_content = f"Task: {prompt_template}\n\nContext:\n{context_text}"

        return self._chat([
            {"role": "system", "content": GLOBAL_SYSTEM_PROMPT + " You are an expert AI Researcher. Generate the requested content based ONLY on the provided context."},
            {"role": "user", "content": final_user_content}
        ], temperature=0.7, max_tokens=2000) # Increased tokens for long scripts

    def generate_mind_map_root(self, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        prompt = (
            "Generate the ROOT node and its immediate high-level children (3-5 max) for a mind map of this research. "
            "Output valid JSON ONLY with this structure: "
            "{ 'id': 'root', 'label': 'Paper Title/Main Topic', 'type': 'root', 'children': [ "
            "{ 'id': 'unique_id', 'label': 'Concept Name', 'type': 'problem|method|component|result|future_work', 'has_children': true, 'expandable': true } ] }. "
            "Do not generate a full tree. Only the first level. Ensure JSON is valid."
        )

        return self._chat([
            {"role": "system", "content": "You are an AI system designer. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=1000, json_mode=True)

    def generate_mind_map_children(self, node_label: str, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        prompt = (
            f"Generate 3-5 sub-concepts (children) for the node: '{node_label}' based on the paper. "
            "Output valid JSON array ONLY. "
            "Each item: { 'id': 'unique_id', 'label': 'Sub-concept Name', 'type': 'component|method|result', 'has_children': boolean, 'expandable': boolean }. "
            "If the concept is specific enough (leaf), set has_children: false. "
            "Structure: { 'children': [ ... ] }."
        )

        return self._chat([
            {"role": "system", "content": "You are an AI system designer. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=1000, json_mode=True)

    def generate_slide_plan(self, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = (
            "You are a presentation planner. Based on the provided research context, "
            "create a professional slide outline suitable for a technical presentation. "
            "Return STRICT JSON only with this structure: "
            "{ 'slides': [ "
            "{ 'slide_id': 1, 'slide_title': 'Title', 'slide_type': 'Title|Problem|Method|Architecture|Results|Conclusion', "
            "'key_points': ['point 1', 'point 2'], 'speaker_notes': '...', "
            "'visual': { 'type': 'illustration|diagram|chart|icon|none', 'description': '...' } } "
            "] }. "
            "Rules: "
            "1. 8 to 12 slides. "
            "2. Architecture and Method slides MUST include diagrams (visual type 'diagram'). "
            "3. Intro/Background slides can include illustrations (visual type 'illustration'). "
            "4. Results slides can include charts (visual type 'chart')."
        )

        return self._chat([
            {"role": "system", "content": "You are an AI presentation designer. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=2000, json_mode=True)

    def generate_quiz(self, context_chunks: List[str], num_questions: int = 5, difficulty: str = "medium") -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = (
            f"You are an expert educator. Create a {num_questions}-question multiple-choice quiz "
            f"({difficulty} difficulty) based STRICTLY on the provided research context. "
            "Return STRICT JSON only with this structure: "
            "{ 'title': 'Quiz Title', 'questions': [ "
            "{ 'id': 1, 'question': '...', 'options': ['A', 'B', 'C', 'D'], 'correct_answer': 'A', 'explanation': '...' } "
            "] }. "
            "Rules: "
            "1. Questions must validatable from the context. "
            "2. Distractors should be plausible. "
            "3. Explanation should cite the source info implicitly."
        )

        return self._chat([
            {"role": "system", "content": "You are an AI quiz generator. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=2000, json_mode=True)

    def plan_flashcards(self, context_chunks: List[str], num_cards: int = 5, difficulty: str = "medium") -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = (
            f"You are an educational content designer. From the provided study material, "
            f"identify the {num_questions if 'num_questions' in locals() else num_cards} most important concepts "
            f"suitable for {difficulty}-level flashcards. "
            "Rules: "
            "1. Concepts must come only from the material. "
            "2. Prefer definitions, core ideas, and mechanisms. "
            "3. Avoid trivia. "
            "Output STRICT JSON: "
            "{ 'concepts': [ { 'concept': 'Backpropagation', 'type': 'definition' } ] }"
        )

        return self._chat([
            {"role": "system", "content": "You are an AI curriculum planner. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=1000, json_mode=True)

    def generate_flashcard_content(self, concept: str, context_chunks: List[str], difficulty: str) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = (
            f"Create a {difficulty} flashcard for the concept: '{concept}' based only on the given context. "
            "Rules: "
            "1. Front side: short question or term (max 10 words). "
            "2. Back side: clear, concise explanation. "
            "3. No extra information. "
            "4. No hallucination. "
            "Output STRICT JSON: { 'front': '...', 'back': '...' }"
        )
        
        return self._chat([
            {"role": "system", "content": "You are a flashcard generator. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=500, json_mode=True)

    def plan_infographic(self, context_chunks: List[str]) -> str:
        context_text = "\n\n".join([f"Source [{i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = (
            "You are a visual information designer. Analyze the provided text and plan a structural infographic "
            "that best summarizes the key information. \n"
            "1. Decide the Infographic Type: 'PROCESS' (steps), 'COMPARISON' (vs), 'TIMELINE' (chrono), 'HIERARCHY' (tree), or 'OVERVIEW' (cards).\n"
            "2. Extract 4-6 key sections/steps.\n"
            "3. For each section, provide a Title, an Icon Name (lucide compatible), and 2-3 short bullet points.\n"
            "Output STRICT JSON: \n"
            "{ \n"
            "  'title': 'Main Title', \n"
            "  'type': 'PROCESS', \n"
            "  'summary': 'Short 1-sentence intro.', \n"
            "  'sections': [ \n"
            "    { 'title': 'Step 1', 'icon': 'Target', 'points': ['Point A', 'Point B'] } \n"
            "  ] \n"
            "}"
        )

        return self._chat([
            {"role": "system", "content": "You are a visual designer. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=2000, json_mode=True)

    def plan_data_table(self, context_text: str, user_prompt: str = "") -> str:
        prompt = f"""
        You are an expert Data Analyst. Create a structured data table plan based on the user's request and context.
        User Instructions: "{user_prompt}"
        
        Output strictly valid JSON with this schema:
        {{
            "title": "Table Title",
            "columns": [
                {{ "key": "col_id_snake_case", "label": "Column Header", "type": "text|number|boolean|date" }}
            ],
            "row_entities": ["Row 1 Entity Name", "Row 2 Entity Name"]
        }}
        
        Guidelines:
        - Identify the most relevant comparative columns based on the user's prompt (or general context if vague).
        - Select 10-20 key entities (rows) that fit the table theme.
        - Ensure keys are proper snake_case identifiers.
        """
        return self._chat([
            {"role": "system", "content": GLOBAL_SYSTEM_PROMPT + " You are a Data Analyst. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=1000, json_mode=True)

    def extract_table_rows(self, row_entities: list, columns: list, context_text: str) -> str:
        columns_desc = json.dumps(columns)
        rows_desc = json.dumps(row_entities)
        
        prompt = f"""
        You are an expert Data Extractor. Fill in the data for the specified rows and columns based on the context.
        
        Columns: {columns_desc}
        Target Rows (Entities): {rows_desc}
        
        Output strictly valid JSON:
        {{
            "rows": [
                {{
                    "entity": "Row Entity Name",
                    "values": {{
                        "col_id_snake_case": "Extracted Value"
                    }}
                }}
            ]
        }}
        
        Rules:
        - "values" must have a key for every column defined in Columns.
        - If data is missing in context, use "N/A" or reasonable inferred "Unknown".
        - Keep answers concise (1-5 words usually, unless it's a 'Description' column).
        """
        
        return self._chat([
            {"role": "system", "content": "You are a Data Extractor. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=2500, json_mode=True)

    def plan_report(self, context_text: str, report_type: str, user_prompt: str = "") -> str:
        prompt = f"""
        You are an expert Content Strategist & Report Planner.
        Create a detailed content plan for a "{report_type}" based on the provided context.
        User Instructions: "{user_prompt}"
        
        REPORT TYPES & TONES:
        - Briefing Doc: concise, executive summary style, bullet points, key insights.
        - Study Guide: educational, clear definitions, quiz questions, glossary.
        - Blog Post: engaging, "hook" introduction, scannable headers, practical takeaways.
        - Research Proposal: formal, problem statement, methodology, expected outcomes.
        - Technical Whitepaper: academic/technical tone, abstract, methodology, results, conclusion.
        - Explanatory Article: clear, "layman" terms, analogies, step-by-step breakdown.
        
        Output strict JSON with this schema:
        {{
            "title": "Report Title",
            "sections": [
                {{
                    "heading": "Section Heading",
                    "description": "Detailed instruction for the writer on what to cover in this section. Be specific about covering key concepts from context."
                }}
            ]
        }}
        
        Rules:
        - Create 4-7 sections appropriate for the report type.
        - Ensure logical flow.
        - "description" serves as the prompt for the next step, so make it comprehensive.
        """
        return self._chat([
            {"role": "system", "content": "You are a Report Planner. Output strict JSON only."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=1500, json_mode=True)

    def generate_report_section(self, section_heading: str, section_description: str, report_type: str, context_text: str) -> str:
        prompt = f"""
        You are an expert Report Writer.
        Write the content for the section: "{section_heading}"
        Report Type: {report_type}
        
        Instructions:
        {section_description}
        
        Guidelines:
        - Write ONLY the content for this section. Do not repeat the heading.
        - Use Markdown formatting (bold, italics, lists).
        - Ground your writing STRICTLY in the provided Context.
        - If the context doesn't support the section, state what is known or infer strictly from context, avoiding hallucination.
        - Reference specific concepts or data points from the text.
        - Adapt tone to {report_type} (e.g., Blog = engaging, Whitepaper = formal).
        """
        
        return self._chat([
            {"role": "system", "content": f"You are a Report Writer for a {report_type}."},
            {"role": "user", "content": f"Task: {prompt}\n\nContext:\n{context_text}"}
        ], temperature=0.3, max_tokens=2000)

reasoning_engine = ReasoningEngine()
