import json
from ..reasoning import reasoning_engine
from ..vector import vector_store

class InfographicService:
    def generate_infographic(self, notebook_id: str):
        # 1. Fetch Context
        context_chunks = vector_store.search("summary key concepts process workflow architecture", k=10, notebook_id=notebook_id)
        context_texts = [r[0] for r in context_chunks]
        
        if not context_texts:
            # Fallback
            return {
                "title": "No Content Found",
                "type": "OVERVIEW",
                "summary": "Please upload documents to generate an infographic.",
                "sections": []
            }

        # 2. Plan Infographic
        plan_json = reasoning_engine.plan_infographic(context_texts)
        
        try:
            data = json.loads(plan_json)
        except:
             # Try clean up
            start = plan_json.find('{')
            end = plan_json.rfind('}') + 1
            if start != -1:
                try:
                    data = json.loads(plan_json[start:end])
                except:
                     return {"title": "Error Parsing", "type": "OVERVIEW", "sections": []}
            else:
                return {"title": "Error Parsing", "type": "OVERVIEW", "sections": []}

        return data

infographic_service = InfographicService()
