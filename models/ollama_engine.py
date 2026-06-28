"""
Ollama Local LLM Integration
Lightweight local LLM inference for emotional guidance, wellness recommendations,
and contextual AI responses without cloud dependency.

Supports lightweight models:
- mistral (7B)
- phi3 (3.8B)
- llama3:8b
- gemma:2b
"""

import requests
import json
import re
from typing import Dict, List, Optional, Generator
from datetime import datetime
from pathlib import Path

try:
    import ollama
except ImportError:
    ollama = None


class OllamaEngine:
    """Local Ollama LLM integration"""
    
    def __init__(self, model_name: str = "mistral", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama engine
        
        Args:
            model_name: Model to use (mistral, phi3, llama3, gemma)
            base_url: Ollama server URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.api_endpoint = f"{base_url}/api"
        self.is_available = self._check_availability()
        self.conversation_history = []
    
    def _check_availability(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            response = requests.get(f"{self.api_endpoint}/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get("models", [])
                available_models = [m["name"] for m in models]
                
                # Check if our model is available
                for available in available_models:
                    if self.model_name in available:
                        return True
                
                print(f"⚠️  Model '{self.model_name}' not found. Available: {available_models}")
                return False
            return False
        except requests.exceptions.ConnectionError:
            print(f"⚠️  Ollama not running at {self.base_url}. Local LLM disabled.")
            return False
        except Exception as e:
            print(f"⚠️  Error checking Ollama: {e}")
            return False
    
    def generate_response(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False
    ) -> str:
        """
        Generate response using Ollama
        
        Args:
            prompt: Input prompt
            temperature: Creativity level (0-1)
            max_tokens: Maximum response length
            stream: Stream output or get full response
        
        Returns:
            Generated text
        """
        if not self.is_available:
            return self._fallback_response(prompt)
        
        try:
            data = {
                "model": self.model_name,
                "prompt": prompt,
                "temperature": temperature,
                "num_predict": max_tokens,
                "stream": False,  # Use non-streaming for simplicity
            }
            
            response = requests.post(
                f"{self.api_endpoint}/generate",
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                return self._fallback_response(prompt)
        
        except requests.exceptions.Timeout:
            return self._fallback_response(prompt)
        except Exception as e:
            print(f"Ollama generation error: {e}")
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt: str) -> str:
        """Fallback response when Ollama is unavailable"""
        return (
            "I understand. While I can't connect to the local AI engine right now, "
            "your emotional insights are being recorded and analyzed. "
            "Please check that Ollama is running on your system."
        )
    
    def generate_wellness_guidance(
        self,
        analysis: Dict,
        context: str = "",
        wellness_focus: str = "general"
    ) -> str:
        """
        Generate personalized wellness guidance based on emotion analysis
        
        Args:
            analysis: Emotion analysis result
            context: Additional context
            wellness_focus: Focus area (stress, anxiety, motivation, etc.)
        
        Returns:
            Wellness guidance
        """
        sentiment = analysis.get("sentiment", {})
        wellness_signals = analysis.get("wellness_signals", [])
        detected_emotions = analysis.get("detected_emotions", [])
        
        prompt = f"""You are an empathetic wellness coach with expertise in emotional intelligence.
        
Based on this emotional analysis, provide brief, actionable wellness guidance:

Sentiment: {sentiment.get('label', 'Unknown')}
Detected Emotions: {', '.join(detected_emotions) if detected_emotions else 'None'}
Wellness Signals: {', '.join(wellness_signals) if wellness_signals else 'None'}
Focus Area: {wellness_focus}
Additional Context: {context or 'None'}

Provide:
1. Acknowledgment of their emotional state
2. One specific, actionable suggestion
3. Brief encouragement

Keep response under 100 words. Be warm and genuine."""
        
        return self.generate_response(prompt, temperature=0.6, max_tokens=200)
    
    def generate_communication_suggestion(
        self,
        text: str,
        channel: str = "general",
        tone_improvement: str = "balanced"
    ) -> str:
        """
        Generate communication improvement suggestions
        
        Args:
            text: Original text
            channel: Social media channel (instagram, linkedin, twitter, etc.)
            tone_improvement: Desired tone (warm, professional, empathetic, etc.)
        
        Returns:
            Improvement suggestions
        """
        prompt = f"""You are a communication expert helping improve emotional intelligence in messaging.

Original Message:
"{text}"

Channel: {channel}
Desired Tone: {tone_improvement}

Suggest ONE specific way to reframe this message to be more emotionally intelligent while keeping the core meaning.
Make it concise and actionable. Consider: empathy, clarity, positivity, and authenticity.
Response should be under 80 words."""
        
        return self.generate_response(prompt, temperature=0.5, max_tokens=150)
    
    def generate_ai_coach_response(
        self,
        user_message: str,
        analysis: Dict,
        coach_personality: str = "supportive",
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate AI coach response in conversation
        
        Args:
            user_message: User's message
            analysis: Emotion analysis of message
            coach_personality: Personality (supportive, professional, mentor, etc.)
            conversation_history: Previous conversation messages
        
        Returns:
            AI coach response
        """
        # Build conversation context
        history_context = ""
        if conversation_history:
            # Handle both dict and string formats for history
            for msg in conversation_history[-3:] if isinstance(conversation_history, list) else []:
                if isinstance(msg, dict):
                    role = "Coach" if msg.get("role") == "assistant" else "You"
                    content = msg.get("content", "")
                    if isinstance(content, str) and len(content) > 100:
                        history_context += f"{role}: {content[:100]}...\n"
                    else:
                        history_context += f"{role}: {content}\n"
                elif isinstance(msg, str):
                    history_context += f"{msg}\n"
        
        sentiment = analysis.get("sentiment", {})
        wellness_signals = analysis.get("wellness_signals", [])
        
        personality_desc = {
            "supportive": "warm, encouraging, and validating",
            "professional": "professional, insightful, and analytical",
            "mentor": "experienced, motivational, and goal-oriented",
            "wellness": "compassionate, health-focused, and holistic",
        }
        
        personality_trait = personality_desc.get(coach_personality, "supportive")
        
        prompt = f"""You are an AI emotional intelligence coach. Be {personality_trait}.

Conversation History:
{history_context if history_context else "This is the start of conversation."}

User's Message: "{user_message}"
User's Emotional State: {sentiment.get('label', 'Unknown')}
Wellness Concerns: {', '.join(wellness_signals) if wellness_signals else 'None specific'}

Respond with:
1. Brief acknowledgment of their state
2. One insight or question that moves them forward
3. Gentle encouragement

Keep it under 100 words. Be genuine and avoid clichés."""
        
        return self.generate_response(prompt, temperature=0.7, max_tokens=200)
    
    def generate_pdf_summary(
        self,
        pdf_statistics: Dict,
        recommendations: List[str]
    ) -> str:
        """
        Generate summary insights from PDF analysis
        
        Args:
            pdf_statistics: PDF analysis statistics
            recommendations: Generated recommendations
        
        Returns:
            Summary insights
        """
        sentiment_dist = pdf_statistics.get("sentiment_distribution", {})
        avg_polarity = pdf_statistics.get("average_polarity", 0)
        wellness_signals = pdf_statistics.get("wellness_signals", {})
        
        prompt = f"""You are an expert in emotional intelligence analysis.

Based on PDF emotion analysis, provide insightful summary:

Sentiment Distribution: {sentiment_dist}
Average Emotional Polarity: {avg_polarity:.2f}
Wellness Signals Detected: {wellness_signals}
Generated Recommendations: {recommendations}

Provide:
1. Key insight about the emotional narrative
2. Pattern interpretation
3. Holistic perspective on emotional wellbeing shown

Keep it under 150 words. Be insightful and supportive."""
        
        return self.generate_response(prompt, temperature=0.6, max_tokens=250)
    
    def add_to_history(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.conversation_history
    
    def is_ollama_running(self) -> bool:
        """Check if Ollama service is currently running"""
        return self._check_availability()
    
    def pull_model(self, model_name: str) -> bool:
        """
        Pull a model from Ollama library
        
        Args:
            model_name: Model to pull (e.g., 'mistral', 'phi3')
        
        Returns:
            Success status
        """
        try:
            data = {"name": model_name}
            response = requests.post(
                f"{self.api_endpoint}/pull",
                json=data,
                timeout=300  # Long timeout for downloading
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error pulling model: {e}")
            return False
    
    @staticmethod
    def get_recommended_models() -> Dict[str, Dict]:
        """Get information about recommended lightweight models"""
        return {
            "mistral": {
                "size": "7.3B",
                "memory": "4GB",
                "speed": "Medium",
                "accuracy": "High",
                "description": "Good balance of speed and quality",
            },
            "phi3": {
                "size": "3.8B",
                "memory": "2GB",
                "speed": "Fast",
                "accuracy": "Good",
                "description": "Fastest, lowest memory",
            },
            "llama3": {
                "size": "8B",
                "memory": "4.5GB",
                "speed": "Medium",
                "accuracy": "Very High",
                "description": "Excellent quality, slightly slower",
            },
            "gemma": {
                "size": "2B",
                "memory": "1.5GB",
                "speed": "Very Fast",
                "accuracy": "Good",
                "description": "Ultra-lightweight, good for constrained devices",
            },
        }
