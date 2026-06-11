import os
import json
import numpy as np
import streamlit as st
from pypdf import PdfReader
from typing import List, Dict, Tuple, Optional
import llm_engine

class RAGEngine:
    def __init__(self, templates_path: str = "data/templates.json"):
        self.templates_path = templates_path
        self.default_templates = []
        self.load_default_templates()

    def load_default_templates(self):
        """
        Loads the pre-defined high-performing templates from data/templates.json.
        """
        if os.path.exists(self.templates_path):
            try:
                with open(self.templates_path, "r", encoding="utf-8") as f:
                    self.default_templates = json.load(f)
            except Exception as e:
                print(f"Error loading default templates: {e}")
                self.default_templates = []
        else:
            print(f"Templates file not found at {self.templates_path}")
            self.default_templates = []

    def extract_text_from_pdf(self, file_bytes) -> str:
        """
        Extracts raw text content from uploaded PDF bytes.
        """
        try:
            reader = PdfReader(file_bytes)
            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            return "\n".join(text_parts)
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""

    def chunk_text(self, text: str, source_name: str) -> List[Dict]:
        """
        Splits a text document into logical chunks representing separate post ideas.
        We attempt to split by common dividers (e.g. '---', '***') first,
        and fallback to splitting by paragraph if the text is long.
        """
        chunks = []
        # Attempt to split by custom separators first (e.g., if user pastes multiple posts separated by triple dashes)
        delimiters = ["\n---\n", "\n***\n", "\n===\n"]
        raw_chunks = [text]
        
        for delimiter in delimiters:
            temp_chunks = []
            for c in raw_chunks:
                if delimiter in c:
                    temp_chunks.extend(c.split(delimiter))
                else:
                    temp_chunks.append(c)
            raw_chunks = temp_chunks

        # Clean and filter chunks
        for i, chunk in enumerate(raw_chunks):
            cleaned = chunk.strip()
            if len(cleaned) > 50:  # Ignore tiny or empty chunks
                chunks.append({
                    "id": f"uploaded_{source_name}_{i}",
                    "name": f"Upload: {source_name} (Part {i+1})",
                    "description": f"Custom uploaded writing style from {source_name}",
                    "text": cleaned,
                    "prompt_guidelines": "Analyze the writing style of this custom reference. Mimic its hook, pacing, tone, and emoji frequency."
                })
        
        # If no chunks were created, but text exists, split by paragraphs
        if not chunks and text.strip():
            paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 50]
            for i, p in enumerate(paragraphs):
                chunks.append({
                    "id": f"uploaded_paragraph_{source_name}_{i}",
                    "name": f"Upload: {source_name} (Paragraph {i+1})",
                    "description": f"Custom uploaded paragraph from {source_name}",
                    "text": p,
                    "prompt_guidelines": "Mimic the specific sentence structure, formatting, and tone of this uploaded reference."
                })
                
        return chunks

    @staticmethod
    def cosine_similarity(v1: List[float], v2: List[float]) -> float:
        """
        Computes cosine similarity between two embedding vectors using NumPy.
        """
        arr1 = np.array(v1)
        arr2 = np.array(v2)
        dot_product = np.dot(arr1, arr2)
        norm_v1 = np.linalg.norm(arr1)
        norm_v2 = np.linalg.norm(arr2)
        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0
        return float(dot_product / (norm_v1 * norm_v2))

    def build_vector_store(self, api_key: str, uploaded_files_data: List[Tuple[str, bytes, str]] = None) -> List[Dict]:
        """
        Builds the complete knowledge base with embeddings.
        - Embeds default templates if not already done.
        - Processes, chunks, and embeds uploaded PDF or TXT files.
        Returns a list of dictionaries, each containing text, embedding, and metadata.
        """
        vector_store = []
        
        # 1. Process Default Templates
        for temp in self.default_templates:
            # Check if already embedded to save API calls
            embedding = llm_engine.get_embedding(temp["text"], api_key)
            if embedding:
                vector_store.append({
                    **temp,
                    "embedding": embedding
                })

        # 2. Process Uploaded Documents (if any)
        if uploaded_files_data:
            for filename, file_bytes, mime_type in uploaded_files_data:
                raw_text = ""
                if "pdf" in mime_type.lower():
                    raw_text = self.extract_text_from_pdf(file_bytes)
                else:
                    # Assume plain text/markdown
                    try:
                        raw_text = file_bytes.decode("utf-8")
                    except Exception:
                        try:
                            raw_text = file_bytes.decode("latin-1")
                        except Exception as e:
                            print(f"Error decoding text file {filename}: {e}")

                if raw_text.strip():
                    chunks = self.chunk_text(raw_text, filename)
                    for chunk in chunks:
                        embedding = llm_engine.get_embedding(chunk["text"], api_key)
                        if embedding:
                            vector_store.append({
                                **chunk,
                                "embedding": embedding
                            })
                            
        return vector_store

    def retrieve_references(self, query: str, vector_store: List[Dict], api_key: str, top_k: int = 2) -> List[Dict]:
        """
        Retrieves the top_k most similar writing styles from the vector store based on query topic.
        """
        if not vector_store:
            # Return subset of default templates as fallback if vector store is empty
            return self.default_templates[:top_k]

        query_embedding = llm_engine.get_embedding(query, api_key)
        if not query_embedding:
            return self.default_templates[:top_k]

        scored_items = []
        for item in vector_store:
            if "embedding" in item:
                sim = self.cosine_similarity(query_embedding, item["embedding"])
                scored_items.append((sim, item))

        # Sort by similarity descending
        scored_items.sort(key=lambda x: x[0], reverse=True)
        
        # Return the items of top_k results
        return [item for _, item in scored_items[:top_k]]
