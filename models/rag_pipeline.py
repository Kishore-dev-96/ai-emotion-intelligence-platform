import random
from models.ai_providers import GeminiClient, OllamaClient
from models.embeddings import EmbeddingIndex


class LocalRAGPipeline:
    def __init__(self, knowledge_dir, vector_dir=None):
        self.index = EmbeddingIndex(knowledge_dir, vector_dir or "vector_store")
        self.gemini = GeminiClient()
        self.ollama = OllamaClient()
        self.personality_mode = "friendly_ai"  # Default personality

    @property
    def backend(self):
        return {
            "retriever": self.index.backend,
            "embedding_model": "all-MiniLM-L6-v2" if self.index.backend == "faiss" else "local-tfidf-fallback",
            "llm": "gemini" if self.gemini.available else "ollama" if self.ollama.available else "local-rag",
        }

    def retrieve(self, query, limit=3):
        return self.index.search(query, limit=limit)

    def set_personality(self, mode):
        """Set AI personality mode for adaptive responses."""
        self.personality_mode = mode

    def generate_response(self, message, analysis=None, history=None, personality="friendly_ai"):
        """Generate contextual response with personality and variation."""
        self.personality_mode = personality
        retrieved = self.retrieve(message, limit=4)
        context = "\n\n".join(f"[{item['source']}] {item['content']}" for item in retrieved)
        
        # NEW: Dynamic temperature control
        temperature = self._get_temperature(analysis)
        
        prompt = self._dynamic_prompt(message, context, analysis, history, personality, temperature)

        gemini_text = self.gemini.generate(prompt, temperature=temperature)
        if gemini_text:
            response = gemini_text
            provider = "gemini"
        else:
            ollama_text = self.ollama.generate(prompt, temperature=temperature)
            if ollama_text:
                response = ollama_text
                provider = "ollama"
            else:
                response = self._local_response(message, analysis, retrieved, personality)
                provider = "local-rag"

        return {
            "response": response,
            "provider": provider,
            "retriever": self.index.backend,
            "retrieved_context": retrieved,
            "personality": personality,
            "temperature": temperature,
        }

    # NEW: Dynamic prompt generation with personality
    def _dynamic_prompt(self, message, context, analysis, history, personality, temperature):
        """Generate prompts with variation to prevent repetitive outputs."""
        history_text = "\n".join(history[-8:]) if history else "No prior conversation."
        
        # Get personality-specific tone
        personality_tones = {
            "supportive_coach": {
                "role": "an encouraging coach focused on growth and progress",
                "focus": "highlight potential, progress, and actionable growth steps",
                "style": "motivational but realistic",
            },
            "professional_analyst": {
                "role": "an objective analyst of communication and emotional patterns",
                "focus": "identify patterns, metrics, and structured insights",
                "style": "data-driven and insightful",
            },
            "wellness_guide": {
                "role": "a compassionate wellness guide prioritizing mental health",
                "focus": "recommend balance, recovery, and self-compassion practices",
                "style": "calm, mindful, and grounding",
            },
            "friendly_ai": {
                "role": "a warm, relatable emotional intelligence assistant",
                "focus": "understand context, validate feelings, and suggest practical steps",
                "style": "conversational and empathetic",
            },
            "motivational_mentor": {
                "role": "an inspiring mentor focused on momentum and achievement",
                "focus": "identify energy sources, celebrate wins, and push potential",
                "style": "energetic and ambitious",
            },
        }
        
        tone_config = personality_tones.get(personality, personality_tones["friendly_ai"])
        
        # Randomized prompt structures to prevent repetition
        prompt_templates = [
            f"""You are {tone_config['role']} for emotional intelligence and social communication.
Your approach: {tone_config['focus']} | Style: {tone_config['style']}

Context:
- Conversation history: {history_text}
- Emotional analysis: {analysis}
- Knowledge base: {context}
- User message: {message}

Provide: 1 genuine insight, 1 actionable reframe, and 2 specific next steps. Be natural and avoid generic advice.""",

            f"""As {tone_config['role']}, analyze this interaction:

User's message: {message}
Current emotion: {analysis}
Relevant knowledge: {context}
Prior context: {history_text}

{tone_config['style'].title()} response: Offer an {tone_config['focus'].lower()}, then suggest 2-3 concrete actions.""",

            f"""You're {tone_config['role']}.

Message received: {message}
Analysis: {analysis}
Knowledge: {context}

Respond in a {tone_config['style']} way. First, acknowledge the emotional reality. Then, draw from knowledge to suggest movement. 2-3 actions.""",
        ]
        
        return random.choice(prompt_templates)

    # NEW: Get dynamic temperature based on context
    def _get_temperature(self, analysis):
        """Calculate temperature for LLM creativity (higher = more variation, 0.7-1.0)."""
        analysis = analysis or {}
        temperature = 0.75  # Default
        
        # Increase temperature (more creativity) for positive/mixed emotions
        sentiment = analysis.get("sentiment", "Neutral")
        if sentiment == "Positive":
            temperature = 0.85
        elif sentiment == "Negative":
            temperature = 0.7  # More conservative for negative states
        
        # Adjust by intensity
        intensity = analysis.get("intensity", 0.5)
        if intensity > 0.8:
            temperature -= 0.1  # Less creative when intense
        
        # Wellness considerations
        wellness = analysis.get("wellness_flags", [])
        if wellness:
            temperature = 0.72  # Slightly more grounded for wellness concerns
        
        return round(max(0.7, min(1.0, temperature)), 2)

    # NEW: Randomized wellness alerts
    def _get_wellness_alert(self, analysis):
        """Generate contextual wellness alerts with variation."""
        flags = analysis.get("wellness_flags", [])
        if not flags:
            return None
        
        alert_pools = {
            "stress": [
                "🧠 Stress-related communication patterns detected. One small break might shift this.",
                "⚠️ Your message carries weight—try naming one pressure point you can control.",
                "😓 Emotional fatigue visible here. Consider one recovery action: water, breathing, or a pause.",
            ],
            "anxiety": [
                "⚡ Anxiety signals in your tone. Grounding into the present might help.",
                "😨 Worried energy here. What's one thing you can control right now?",
                "😟 Fear or worry visible. That's valid. What would steady feel like?",
            ],
            "burnout": [
                "🥱 Burnout patterns detected. Permission granted to slow down.",
                "💤 Exhaustion visible. Even rest is productivity.",
                "🧩 Overextension signals. One thing matters most. Which is it?",
            ],
            "loneliness": [
                "💔 Isolation signals here. Connection is not weakness.",
                "🌧️ Alone feeling detected. Reaching out counts as strength.",
                "😔 Disconnection visible. Even one conversation helps.",
            ],
            "low_mood": [
                "🌧️ Heaviness in this message. That's understandable.",
                "💔 Difficult feelings. They're temporary, even when they don't feel like it.",
                "😔 Low mood signals. One small thing can shift the direction.",
            ],
        }
        
        alerts = []
        for flag in flags:
            flag_lower = flag.lower().replace(" ", "_")
            if flag_lower in alert_pools:
                alerts.append(random.choice(alert_pools[flag_lower]))
        
        return alerts[0] if alerts else None

    def _prompt(self, message, context, analysis, history):
        """Legacy prompt method for backward compatibility."""
        history_text = "\n".join(history[-8:]) if history else "No prior conversation."
        return (
            "You are EmotionIQ, an empathetic AI emotion intelligence assistant for social media, "
            "mental wellness, and human communication analysis. Use retrieved RAG context and the "
            "emotion analysis. Be concise, emotionally aware, practical, and non-clinical. "
            "Do not diagnose. If immediate danger or self-harm is mentioned, recommend emergency "
            "or professional support.\n\n"
            f"Conversation memory:\n{history_text}\n\n"
            f"Emotion analysis:\n{analysis}\n\n"
            f"Retrieved knowledge context:\n{context}\n\n"
            f"User message:\n{message}\n\n"
            "Return: 1 emotional insight, 1 communication/wellness interpretation, and 3 actionable suggestions."
        )

    def _local_response(self, message, analysis, retrieved, personality="friendly_ai"):
        """Generate local response with personality variation."""
        analysis = analysis or {}
        sentiment = analysis.get("sentiment", "Neutral")
        emotion = analysis.get("dominant_emotion", {}).get("name", "Neutral")
        secondary = analysis.get("secondary_emotion", {}).get("name", None) if analysis.get("secondary_emotion") else None
        flags = analysis.get("wellness_flags", [])
        toxicity = analysis.get("toxicity", {}).get("label", "Low Risk")
        intensity = analysis.get("intensity", 0.5)
        
        # Personality-based variations
        personality_responses = {
            "supportive_coach": {
                "prefix": "🏆 I see potential here.",
                "tone": "encouraging",
            },
            "professional_analyst": {
                "prefix": "📊 The data shows:",
                "tone": "analytical",
            },
            "wellness_guide": {
                "prefix": "🧘 Let's ground this:",
                "tone": "calm",
            },
            "friendly_ai": {
                "prefix": "😊 Here's what I notice:",
                "tone": "warm",
            },
            "motivational_mentor": {
                "prefix": "🚀 You've got this:",
                "tone": "energetic",
            },
        }
        
        config = personality_responses.get(personality, personality_responses["friendly_ai"])
        
        # Dynamic opening with emotion blending
        if secondary:
            opening = f"{config['prefix']} Your message shows {emotion.lower()} blended with {secondary.lower()}."
        else:
            opening = f"{config['prefix']} Your message reads as {sentiment.lower()} with {emotion.lower()} signals."
        
        if flags:
            opening += f" I also see: {', '.join(flags).lower()}."
        
        if toxicity != "Low Risk":
            opening += f" Tone is marked as {toxicity.lower()}."
        
        # Context-specific suggestions
        if toxicity == "High Risk":
            next_steps = [
                "Replace labels with specific behavior observations.",
                "Reframe from 'you are' to 'I noticed that.'",
                "Pause if the goal is resolution over reaction.",
            ]
        elif flags and intensity > 0.6:
            next_steps = [
                "Name the pressure point—clarity reduces overwhelm.",
                "Choose one small recovery step (water, pause, reach out).",
                "It's okay to step back. Progress matters more than pace.",
            ]
        elif sentiment == "Positive":
            next_steps = [
                "Keep this energy specific with one concrete example.",
                "Invite connection with an open, low-pressure question.",
                "Pair your message with genuine emotion.",
            ]
        else:
            next_steps = [
                "Add one human detail—vulnerability connects.",
                "Make your request or main point crystal clear.",
                "Lead with what matters most.",
            ]
        
        wellness_alert = self._get_wellness_alert(analysis)
        alert_text = f"\n\n💡 Alert: {wellness_alert}" if wellness_alert else ""
        
        support = ""
        if retrieved:
            support = f"\n\n📚 Resource: {retrieved[0]['content'][:180].strip()}..."
        
        return f"{opening}\n\nNext steps:\n" + "\n".join(f"• {step}" for step in next_steps) + alert_text + support


