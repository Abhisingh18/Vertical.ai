import json
from ..reasoning import reasoning_engine
from ..vector import vector_store

class TableService:
    async def generate_table(self, notebook_id: str, prompt: str):
        print(f"DEBUG: Generating table for notebook {notebook_id} with prompt: {prompt}")
        
        # 1. Fetch Context
        context_chunks = vector_store.search("comparison data statistics vs difference", k=20, notebook_id=notebook_id)
        context_texts = [r[0] for r in context_chunks]

        if not context_texts:
             context_texts = ["The user has not uploaded any documents yet. Cannot generate table."]

        full_context = "\n\n".join(context_texts)

        # 2. Plan Table (Columns & Rows)
        try:
            plan_json_str = reasoning_engine.plan_data_table(full_context, prompt)
            plan_data = json.loads(plan_json_str)
        except Exception as e:
            print(f"DEBUG: Table planning failed: {e}")
            raise Exception("Failed to plan data table.")

        title = plan_data.get("title", "Data Table")
        columns = plan_data.get("columns", [])
        row_entities = plan_data.get("row_entities", [])

        if not columns or not row_entities:
            return {
                "title": title,
                "columns": [],
                "rows": []
            }

        # 3. Extract Rows (Bulk or Batched)
        # For simplicity and speed in this v1, we try to extract all at once. 
        # If row_entities is huge (>20), we might need to paginate, but we limited it in prompt.
        
        try:
            extraction_json_str = reasoning_engine.extract_table_rows(row_entities, columns, full_context)
            extraction_data = json.loads(extraction_json_str)
            rows = extraction_data.get("rows", [])
        except Exception as e:
            print(f"DEBUG: Table extraction failed: {e}")
            rows = []

        return {
            "title": title,
            "columns": columns,
            "rows": rows
        }

table_service = TableService()
