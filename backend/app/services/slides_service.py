import os
import json
import uuid
from pptx import Presentation
from pptx.util import Inches, Pt
from ..reasoning import reasoning_engine
from ..vector import vector_store

# Static directory for generated presentations
SLIDES_DIR = "static/slides"
IMAGES_DIR = "static/images"

os.makedirs(SLIDES_DIR, exist_ok=True)

class SlidesService:
    def generate_slide_deck(self, notebook_id: str):
        print(f"DEBUG: Generating slides for notebook {notebook_id}")
        # 1. Fetch Context
        # Search for a broad summary to plan the deck
        context_chunks = vector_store.search("summary main points architecture conclusion", k=15, notebook_id=notebook_id)
        context_texts = [r[0] for r in context_chunks]
        print(f"DEBUG: Found {len(context_texts)} context chunks")
        
        if not context_texts:
             print("DEBUG: No context found. Using generic fallback.")
             # Fallback context to avoid empty prompt failure if user has no docs
             context_texts = ["The user has not uploaded any documents yet. Create a generic template presentation about AI Research."]

        # 2. Plan Slides (LLM)
        try:
            plan_json = reasoning_engine.generate_slide_plan(context_texts)
            print(f"DEBUG: LLM Response (First 100 chars): {plan_json[:100]}...")
        except Exception as e:
            print(f"DEBUG: LLM planning failed: {e}")
            raise e
            
        if isinstance(plan_json, str):
            try:
                plan_data = json.loads(plan_json)
            except:
                # If LLM returns text with json block
                print("DEBUG: JSON parsing failed, trying to strip code blocks")
                start = plan_json.find('{')
                end = plan_json.rfind('}') + 1
                if start != -1 and end != 0:
                     try:
                        plan_data = json.loads(plan_json[start:end])
                     except Exception as parse_err:
                        print(f"DEBUG: Stripped JSON parse failed: {parse_err}")
                        print(f"DEBUG: Full content: {plan_json}")
                        raise parse_err
                else:
                     print(f"DEBUG: No JSON braces found. Content: {plan_json}")
                     raise Exception("Failed to parse slide plan JSON")
        else:
             plan_data = plan_json

        # 3. Build PPTX
        output_filename = f"presentation_{uuid.uuid4()}.pptx"
        output_path = os.path.join(SLIDES_DIR, output_filename)
        
        print(f"DEBUG: Building PPTX at {output_path}")
        try:
            self._build_pptx(plan_data, output_path)
        except Exception as e:
            print(f"DEBUG: Build PPTX failed: {e}")
            # print stack trace
            import traceback
            traceback.print_exc()
            raise e
        
        print("DEBUG: Slide deck generated successfully")
        return {
            "download_url": f"/{SLIDES_DIR}/{output_filename}",
            "outline": plan_data
        }

    def _build_pptx(self, plan_data, output_path):
        prs = Presentation()
        
        # Mapping visual types to static assets
        # We assume specific files exist in static/images
        visual_assets = {
            "illustration": os.path.join(IMAGES_DIR, "illustration.png"),
            "diagram": os.path.join(IMAGES_DIR, "diagram.png"),
            "chart": os.path.join(IMAGES_DIR, "chart.png"),
            "icon": os.path.join(IMAGES_DIR, "illustration.png") # Fallback
        }

        slides = plan_data.get('slides', [])
        
        for slide_info in slides:
            # Layout: 1 is Title and Content (usually)
            # Layout: 0 is Title Slide
            
            if slide_info.get('slide_type') == 'Title':
                slide_layout = prs.slide_layouts[0]
            else:
                slide_layout = prs.slide_layouts[1]
                
            slide = prs.slides.add_slide(slide_layout)
            
            # Set Title
            title = slide.shapes.title
            title.text = slide_info.get('slide_title', 'Untitled')
            
            # Set Content (Bullet points)
            # Check if content placeholder exists
            if len(slide.placeholders) > 1:
                body_shape = slide.placeholders[1]
                tf = body_shape.text_frame
                tf.clear() # Clear default prompt
                
                key_points = slide_info.get('key_points', [])
                for point in key_points:
                    p = tf.add_paragraph()
                    p.text = point
                    p.level = 0
            
            # Add Speaker Notes
            notes_slide = slide.notes_slide
            text_frame = notes_slide.notes_text_frame
            text_frame.text = slide_info.get('speaker_notes', '')
            
            # Add Visuals
            visual = slide_info.get('visual', {})
            visual_type = visual.get('type')
            
            if visual_type and visual_type != 'none':
                image_path = visual_assets.get(visual_type)
                if image_path:
                    # Resolve absolute path for backend
                    abs_image_path = os.path.abspath(image_path)
                    
                    if os.path.exists(abs_image_path):
                        # Position image: Right side or Bottom?
                        # Let's put it on the right half, resizing content
                        # Default slide width is 10 inches.
                        
                        try:
                            # Simply add picture at bottom right for now to avoid layout collision logic complexity
                            # Or overwrite content if it's meant to be visual only? No, hybrid.
                            
                            left = Inches(5.5)
                            top = Inches(2)
                            width = Inches(4)
                            
                            slide.shapes.add_picture(abs_image_path, left, top, width=width)
                            
                            # Add a caption/description if needed
                            # txBox = slide.shapes.add_textbox(left, top + width/aspect, width, Inches(1))
                            # txBox.text = visual.get('description', '')
                        except Exception as e:
                            print(f"Failed to add image {abs_image_path}: {e}")
                    else:
                        print(f"Visual asset missing: {abs_image_path}")

        prs.save(output_path)

slides_service = SlidesService()
