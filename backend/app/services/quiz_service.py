import json
from ..reasoning import reasoning_engine
from ..vector import vector_store

class QuizService:
    def generate_quiz(self, notebook_id: str, num_questions: int = 5, difficulty: str = "medium"):
        # 1. Fetch Context
        # Search for broad concepts if query is not specific, or use "key concepts summary"
        context_chunks = vector_store.search("main concepts key facts summary", k=10, notebook_id=notebook_id)
        context_texts = [r[0] for r in context_chunks]
        
        if not context_texts:
            # Fallback
            context_texts = ["No specific documents found. Generate general knowledge questions about AI."]

        # 2. Generate Quiz
        quiz_json = reasoning_engine.generate_quiz(context_texts, num_questions, difficulty)
        
        # 3. Parse and Validate
        try:
            quiz_data = json.loads(quiz_json)
        except:
             # Try to strip code blocks
            start = quiz_json.find('{')
            end = quiz_json.rfind('}') + 1
            if start != -1:
                quiz_data = json.loads(quiz_json[start:end])
            else:
                raise Exception("Failed to parse quiz JSON")
                
        return quiz_data

quiz_service = QuizService()
