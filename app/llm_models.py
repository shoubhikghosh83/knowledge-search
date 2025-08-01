import os
from app.config import Config
import google.generativeai as genai


class LLMModels:
    @staticmethod
    def get_vision_model():
        """
        Returns an instance of the Gemini 2.5 Flash vision model using genai.generativemodel and API key from config.
        """
        api_key = Config.GEMINI_API_KEY
        model_id = "gemini-2.5-flash"
        genai.configure(api_key=api_key)
        vision_model = genai.GenerativeModel(model_id)
        return vision_model

    @staticmethod
    def get_embedded_model():

        api_key = Config.GEMINI_API_KEY
        model_id = "gemini-embedding-001"
        genai.configure(api_key=api_key)
        embedded_model = genai.GenerativeModel(model_id)
        return embedded_model

