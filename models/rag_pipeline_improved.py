"""
Lightweight RAG Pipeline with FAISS
Uses SentenceTransformers for embeddings and FAISS for efficient retrieval.
Integrates with local LLM and knowledge base.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re

try:
    import numpy as np
except Exception:
    np = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

try:
    import faiss
except ImportError:
    faiss = None


class ImprovedRAGPipeline:
    """
    Lightweight RAG using FAISS and SentenceTransformers
    Retrieves relevant knowledge and generates contextual responses
    """
    
    def __init__(
        self,
        knowledge_base_dir: str,
        vector_store_dir: str,
        embedding_model: str = "all-MiniLM-L6-v2",
        ollama_engine=None
    ):
        """
        Initialize RAG pipeline
        
        Args:
            knowledge_base_dir: Directory with knowledge base files
            vector_store_dir: Directory for FAISS indices
            embedding_model: SentenceTransformers model name
            ollama_engine: Optional OllamaEngine instance for response generation
        """
        self.knowledge_base_dir = Path(knowledge_base_dir)
        self.vector_store_dir = Path(vector_store_dir)
        self.ollama_engine = ollama_engine
        self.embedding_model = None
        self.faiss_index = None
        self.knowledge_chunks = []
        self.embedding_model_name = embedding_model
        
        self._initialize()
    
    def _initialize(self):
        """Initialize embeddings and FAISS index"""
        # Load embedding model
        if SentenceTransformer:
            try:
                self.embedding_model = SentenceTransformer(
                    self.embedding_model_name,
                    device="cpu"  # Force CPU
                )
            except Exception as e:
                print(f"Warning: Could not load embedding model: {e}")
        
        # Load knowledge base
        self._load_knowledge_base()
        
        # Build or load FAISS index
        self._initialize_faiss_index()
    
    def _load_knowledge_base(self):
        """Load all knowledge base documents"""
        self.knowledge_chunks = []
        
        if not self.knowledge_base_dir.exists():
            print(f"Knowledge base directory not found: {self.knowledge_base_dir}")
            return
        
        # Load all text files
        for file_path in self.knowledge_base_dir.glob("*.txt"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Split into chunks (roughly by paragraph)
                    chunks = self._chunk_text(content)
                    for chunk in chunks:
                        if chunk.strip():
                            self.knowledge_chunks.append({
                                "source": file_path.name,
                                "content": chunk,
                            })
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
    
    def _chunk_text(self, text: str, chunk_size: int = 300, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            chunk_size: Target chunk size in characters
            overlap: Overlap between chunks
        
        Returns:
            List of text chunks
        """
        chunks = []
        paragraphs = text.split("\n\n")
        
        current_chunk = ""
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _initialize_faiss_index(self):
        """Initialize FAISS index"""
        if not self.knowledge_chunks or not self.embedding_model or faiss is None or np is None:
            return
        
        try:
            # Generate embeddings for all chunks
            chunk_texts = [chunk["content"] for chunk in self.knowledge_chunks]
            embeddings = self.embedding_model.encode(chunk_texts, convert_to_numpy=True)
            
            # Create FAISS index
            dimension = embeddings.shape[1]
            self.faiss_index = faiss.IndexFlatL2(dimension)
            self.faiss_index.add(embeddings.astype(np.float32))
            
            print(f"✓ FAISS index created with {len(self.knowledge_chunks)} chunks")
        except Exception as e:
            print(f"Warning: Could not create FAISS index: {e}")
    
    def retrieve_relevant_knowledge(
        self,
        query: str,
        k: int = 5,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Retrieve relevant knowledge chunks using FAISS
        
        Args:
            query: Query text
            k: Number of results to retrieve
            threshold: Similarity threshold (0-1)
        
        Returns:
            List of relevant knowledge chunks
        """
        if not self.embedding_model or not self.faiss_index or not self.knowledge_chunks:
            return []
        
        try:
            # Encode query
            query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)
            
            # Search FAISS index
            distances, indices = self.faiss_index.search(query_embedding.astype(np.float32), k)
            
            # Convert distances to similarity scores
            retrieved = []
            for idx, distance in zip(indices[0], distances[0]):
                # L2 distance to similarity (lower distance = higher similarity)
                similarity = 1 / (1 + distance)
                
                if similarity >= threshold:
                    chunk = self.knowledge_chunks[int(idx)]
                    retrieved.append({
                        **chunk,
                        "similarity": float(similarity),
                        "distance": float(distance),
                    })
            
            return sorted(retrieved, key=lambda x: x["similarity"], reverse=True)
        
        except Exception as e:
            print(f"Error retrieving knowledge: {e}")
            return []
    
    def generate_response(
        self,
        user_message: str,
        analysis: Dict,
        history: Optional[List[Dict]] = None,
        personality: str = "friendly_ai",
        use_rag: bool = True,
        use_ollama: bool = True
    ) -> Dict:
        """
        Generate response combining RAG and LLM
        
        Args:
            user_message: User's message
            analysis: Emotion analysis results
            history: Conversation history
            personality: AI personality mode
            use_rag: Whether to use RAG
            use_ollama: Whether to use Ollama
        
        Returns:
            Response dictionary with guidance and retrieved knowledge
        """
        retrieved_knowledge = []
        response_text = ""
        
        # Retrieve relevant knowledge
        if use_rag:
            retrieved_knowledge = self.retrieve_relevant_knowledge(user_message, k=3)
        
        # Determine response based on sentiment and availability
        sentiment_category = analysis.get("sentiment", {}).get("category", "neutral")
        wellness_signals = analysis.get("wellness_signals", [])
        
        if use_ollama and self.ollama_engine:
            # Use Ollama for generation
            response_text = self._generate_ollama_response(
                user_message,
                analysis,
                retrieved_knowledge,
                personality,
                history
            )
        else:
            # Fallback rule-based response
            response_text = self._generate_rule_based_response(
                user_message,
                analysis,
                retrieved_knowledge,
                personality
            )
        
        return {
            "response": response_text,
            "retrieved_knowledge": retrieved_knowledge,
            "personality": personality,
            "uses_rag": len(retrieved_knowledge) > 0,
            "uses_ollama": use_ollama and self.ollama_engine,
        }
    
    def _generate_ollama_response(
        self,
        user_message: str,
        analysis: Dict,
        retrieved_knowledge: List[Dict],
        personality: str,
        history: Optional[List[Dict]] = None
    ) -> str:
        """Generate response using Ollama"""
        if not self.ollama_engine:
            return ""
        
        # Use Ollama's coach response generation
        return self.ollama_engine.generate_ai_coach_response(
            user_message,
            analysis,
            coach_personality=self._map_personality(personality),
            conversation_history=history
        )
    
    def _map_personality(self, personality: str) -> str:
        """Map personality modes to coach styles"""
        mapping = {
            "friendly_ai": "supportive",
            "supportive_coach": "mentor",
            "professional_analyst": "professional",
            "wellness_guide": "wellness",
            "motivational_mentor": "mentor",
        }
        return mapping.get(personality, "supportive")
    
    def _generate_rule_based_response(
        self,
        user_message: str,
        analysis: Dict,
        retrieved_knowledge: List[Dict],
        personality: str
    ) -> str:
        """Generate rule-based response when LLM not available"""
        sentiment = analysis.get("sentiment", {})
        category = sentiment.get("category", "neutral")
        wellness_signals = analysis.get("wellness_signals", [])
        
        # Base response by sentiment
        base_responses = {
            "highly_positive": "✨ Your positive energy is wonderful! {suggestion}",
            "slightly_positive": "🙂 I see your optimism. {suggestion}",
            "neutral": "📊 I understand. {suggestion}",
            "slightly_negative": "😔 That sounds challenging. {suggestion}",
            "highly_negative": "🚨 You're going through something difficult. {suggestion}",
            "mixed_emotion": "🧠 You're holding complexity with wisdom. {suggestion}",
        }
        
        template = base_responses.get(category, "I'm here to listen. {suggestion}")
        
        # Add suggestion from retrieved knowledge
        suggestion = ""
        if retrieved_knowledge:
            suggestion = f"Consider: {retrieved_knowledge[0]['content'][:100]}..."
        else:
            # Generic suggestion based on wellness signals
            if "stress" in wellness_signals:
                suggestion = "Consider taking a moment to breathe deeply and reset."
            elif "motivation" in wellness_signals:
                suggestion = "Channel this energy into something meaningful."
            else:
                suggestion = "Remember, your feelings are valid."
        
        return template.format(suggestion=suggestion)
    
    def add_knowledge_chunk(self, content: str, source: str = "custom"):
        """
        Add new knowledge chunk dynamically
        
        Args:
            content: Content to add
            source: Source name
        """
        self.knowledge_chunks.append({
            "source": source,
            "content": content,
        })
        
        # Rebuild FAISS index
        if self.embedding_model:
            self._initialize_faiss_index()
    
    def search_knowledge(self, query: str, k: int = 3) -> List[Dict]:
        """Search knowledge base"""
        return self.retrieve_relevant_knowledge(query, k)
    
    def get_stats(self) -> Dict:
        """Get RAG pipeline statistics"""
        return {
            "knowledge_chunks_loaded": len(self.knowledge_chunks),
            "embedding_model": self.embedding_model_name,
            "faiss_index_active": self.faiss_index is not None,
            "ollama_available": self.ollama_engine.is_available if self.ollama_engine else False,
        }
