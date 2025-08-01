import json
from typing import Dict
import re
from PIL import Image

from app import llm_models
from app.llm_models import LLMModels


class SlideSummarization:
    def __init__(self):
        self.model = LLMModels.get_vision_model()

    def summarize_slide_image(self, image_path: str) -> Dict:
        try:
            image = Image.open(image_path)
        except Exception as e:
            print(f"[Image Error] Could not load image: {e}")
            return {
                    "title": "N/A",
                    "summary": "Could not load slide image.",
                    "keywords": []
                }

        prompt = """
    You are an AI assistant helping to analyze presentation slides.
    Given this slide image, return a JSON object with:
    - "title": Extract the title of the slide from the image.
    - "summary": A 2–4 sentence summary of the slide content. Understand the context of the slide and generate a concise summary. Please 
    understand the context of the slide and generate a realistic summary
    - "keywords": 3–6 relevant keywords or phrases that best describe this slide. 
    These keywords will be helpful to search the particular slide via a search engine.

    Respond ONLY in the following format:
    {
      "title": "...",
      "summary": "...",
      "keywords": ["...", "..."]
    }
    """

        try:
            response = self.model.generate_content(
                [prompt, image],
                generation_config={"temperature": 0.4}
                )
            return self._parse_response_to_json(response.text)
        except Exception as e:
            print(f"[Gemini Error] {e}")
            return {
                    "title": "N/A",
                    "summary": "Could not summarize this slide image.",
                    "keywords": []
            }

    def _parse_response_to_json(self, response_text: str) -> Dict:
        try:
            return json.loads(response_text.strip())
        except json.JSONDecodeError:
            match = re.search(r'{.*}', response_text, re.DOTALL)
            if match:
                return json.loads(match.group())
            else:
                return {
                    "title": "Parsing Error",
                    "summary": "Invalid or unstructured JSON returned.",
                    "keywords": []
                }
