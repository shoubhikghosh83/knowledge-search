import chromadb
from chromadb.config import Settings
from typing import List, Dict
import uuid
import os
from app.db_connector import DBConnector

from openai import OpenAI

from app.config import Config
from app.llm_models import LLMModels


class SlideEmbedding:
    def __init__(self, openai_api_key: str):

        self.chroma_client = chromadb.PersistentClient(path="C:/Shoubhik/Developer/ai-ml-ws/knowledge-search/chroma_store")

        self.openai_client = OpenAI(api_key=openai_api_key)

        self.collection = self.chroma_client.get_or_create_collection(name="slide_vectors")

    def embed_summary(self, summary_text: str) -> List[float]:

        response = self.openai_client.embeddings.create(
            model="text-embedding-ada-002",
            input=summary_text,
        )
        return response.data[0].embedding

    def add_to_chroma(self, slide_id: str, summary: str, title: str, keywords: List[str]):
        embedding = self.embed_summary(summary)
        keywords_text = ", ".join(keywords)
        searchable_doc = f"{title}\n{summary}\nKeywords: {keywords_text}"
        metadata = {
            "title": title,
            "keywords": keywords_text
        }

        self.collection.add(
            ids=[slide_id],
            embeddings=[embedding],
            metadatas=[metadata],
            documents=[searchable_doc]
        )

    @staticmethod
    def execute_embedding(ppt_id: str):
        """
        For each slide in ppt_id, generate summary embeddings for the full summary text.
        """
        slides = DBConnector().get_slides_by_ppt_id(ppt_id)
        embedder = SlideEmbedding(openai_api_key=Config.OPENAI_API_KEY)
        for slide in slides:
            summary = slide.slide_summary or ""
            # embedding = embedder.embed_summary(summary)
            embedder.add_to_chroma(slide.slide_id, summary, slide.slide_title, slide.slide_metadata.split(",") if slide.slide_metadata else [])

        print(f"✅ Embedding complete for ppt_id={ppt_id}")



