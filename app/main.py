import chromadb
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Optional
from openai import OpenAI

from app.config import Config
from app.db_connector import DBConnector
from app.file_listener import FileListener
from app.slide_embedding import SlideEmbedding

app = FastAPI()
open_api_client = OpenAI(api_key=Config.OPENAI_API_KEY)
chroma_client = chromadb.PersistentClient(path="C:/Shoubhik/Developer/ai-ml-ws/knowledge-search/chroma_store")
collection = chroma_client.get_or_create_collection(name="slide_vectors")


# file_listener = FileListener()
# file_listener.sync()
#SlideEmbedding.execute_embedding("d894b76d-cba8-45c0-96f4-9b75d0c94930")

class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = []


class SlideResponse(BaseModel):
    title: str
    ppt_name: str
    image_path: str
    slide_summary: str


class ChatResponse(BaseModel):
    matched_slides: List[SlideResponse]


def embed_query(text: str):
    response = open_api_client.embeddings.create(
        model="text-embedding-ada-002",
        input=text,
    )
    return response.data[0].embedding


def search_chroma(embedding, metadata_strings: List[str]):
    # Build a where clause to match any of the metadata strings in the document
    where_document = {"$or": [{"$contains": s} for s in metadata_strings]} if metadata_strings else {}
    return collection.query(
        query_embeddings=[embedding],
        n_results=5,
        where_document=where_document
    )


SYSTEM_PROMPT = """
                 You are a metadata extraction assistant. 
                 Your task is to extract metadata filters such as topic, technology, business domain, 
                 or product name from a user's natural language search query.   
                 Here are some examples of user inputs and their corresponding answers:
                 Question: Show me slides related to microservice architecture? 
                 Answer: architecture, microservice,cloud   
                 Question: SGive me presentations on In Scope? 
                 Answer: Project scope, In-scope, Out-of-scope                  
                 """


def extract_metadata_from_query(query: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query}
    ]

    response = open_api_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.2
    )
    try:
        #content = response.choices[0].message.content
        content = 'Answer: architecture, microservice,cloud'
        if content.lower().startswith("answer:"):
            content = content[len("answer:"):].strip()
        """lines = content.strip().split(',')
        metadata = {}
        for item in lines:
            if ':' in item:
                key, value = item.split(':', 1)
                metadata[key.strip()] = value.strip()"""
        return content
    except:
        return ""


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    metadata_string = extract_metadata_from_query(request.query)
    embedding = embed_query(request.query)
    chroma_results = search_chroma(embedding, metadata_string)

    slide_ids = chroma_results['ids'][0]
    slide_metadata = DBConnector().fetch_slide_metadata_from_db(slide_ids)
    return ChatResponse(matched_slides=slide_metadata)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
