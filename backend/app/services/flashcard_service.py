import json
import uuid
import asyncio
from ..reasoning import reasoning_engine
from ..vector import vector_store

class FlashcardService:
    def generate_flashcards(self, notebook_id: str, num_cards: int = 5, difficulty: str = "medium"):
        # 1. Fetch Context
        context_chunks = vector_store.search("key concepts definitions mechanisms", k=7, notebook_id=notebook_id)
        context_texts = [r[0] for r in context_chunks]
        
        if not context_texts:
            return {"flashcards": []}

        # 2. Plan Flashcards
        plan_json = reasoning_engine.plan_flashcards(context_texts, num_cards, difficulty)
        try:
            plan_data = json.loads(plan_json)
        except:
             # Try clean up
            start = plan_json.find('{')
            end = plan_json.rfind('}') + 1
            if start != -1:
                try:
                    plan_data = json.loads(plan_json[start:end])
                except:
                     return {"flashcards": []}
            else:
                return {"flashcards": []}

        concepts = plan_data.get('concepts', [])
        
        # 3. Generate Content (Loop)
        # In a real async app we would gather tasks here. 
        # Since reasoning_engine calls are synchronous (requests library), this will be slow.
        # But we'll do it for quality.
        
        flashcards = []
        for item in concepts:
            concept = item.get('concept')
            if not concept: continue
            
            content_json = reasoning_engine.generate_flashcard_content(concept, context_texts, difficulty)
            try:
                content = json.loads(content_json)
            except:
                start = content_json.find('{')
                end = content_json.rfind('}') + 1
                if start != -1:
                    try: 
                        content = json.loads(content_json[start:end])
                    except:
                        content = {"front": concept, "back": "Error generating content"}
                else:
                    content = {"front": concept, "back": "Error generating content"}
            
            flashcards.append({
                "flashcard_id": f"fc_{uuid.uuid4()}",
                "concept": concept,
                "front": content.get('front', concept),
                "back": content.get('back', ''),
                "difficulty": difficulty
            })
            
        return {"flashcards": flashcards}

flashcard_service = FlashcardService()
