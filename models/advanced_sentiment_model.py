"""
Advanced Hybrid Sentiment Intelligence System
Combines VADER, TextBlob, HuggingFace Transformers, and Emotion Models
for truly dynamic, accurate emotional classification and contextual reasoning.

Uses dynamic weighted scoring to prevent repetitive predictions:
- Transformer (0.35 weight): Core polarity detection
- VADER (0.25 weight): Social media + punctuation sensitivity
- TextBlob (0.20 weight): Subjectivity + tone analysis
- Emotion Confidence (0.20 weight): Emotional intensity
"""

import random
import re
from typing import Dict, List, Tuple, Optional
from collections import Counter

try:
    import numpy as np
except Exception:
    class _RandomFallback:
        @staticmethod
        def choice(values):
            return random.choice(list(values)) if values else ""

    class _NumpyFallback:
        random = _RandomFallback()

    np = _NumpyFallback()

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except Exception:
    SentimentIntensityAnalyzer = None

try:
    from textblob import TextBlob
except Exception:
    TextBlob = None

try:
    from transformers import pipeline
except Exception:
    pipeline = None

try:
    from detoxify import Detoxify
except Exception:
    Detoxify = None


# ============= ADVANCED LEXICONS =============

POSITIVE_WORDS = {
    "happy", "joy", "great", "good", "amazing", "excellent", "love", "hope",
    "motivated", "confident", "calm", "proud", "grateful", "excited",
    "inspired", "positive", "kind", "supportive", "win", "growth", "strong",
    "wonderful", "fantastic", "awesome", "beautiful", "lovely", "thrilled",
    "blessed", "lucky", "fortunate", "accomplished", "successful",
}

NEGATIVE_WORDS = {
    "sad", "angry", "bad", "terrible", "awful", "hate", "stress", "stressed",
    "anxious", "alone", "lonely", "tired", "exhausted", "burnout", "burned",
    "depressed", "hopeless", "fear", "worried", "panic", "pressure", "toxic",
    "miserable", "disgusted", "devastated", "frustrated", "disappointed",
    "weak", "failure", "lost", "broken", "useless", "worthless",
}

TOXIC_WORDS = {
    "idiot", "stupid", "dumb", "trash", "worthless", "loser", "kill",
    "shut up", "hate you", "useless", "moron", "pathetic", "freak",
    "disgusting", "vile", "contempt", "despise", "jerk", "ass",
}

INTENSITY_MODIFIERS = {
    "extremely": 1.5, "very": 1.3, "so": 1.2, "really": 1.2, "absolutely": 1.4,
    "deeply": 1.4, "terribly": 1.3, "incredibly": 1.4, "massively": 1.3,
    "slightly": 0.6, "barely": 0.4, "almost": 0.5, "kind of": 0.7, "somewhat": 0.8,
    "quite": 1.1, "rather": 0.9, "fairly": 0.8, "pretty": 1.0,
}

NEGATION_WORDS = {"not", "no", "never", "neither", "nobody", "nothing", "nowhere", 
                   "don't", "doesn't", "didn't", "won't", "wouldn't", "can't", "couldn't"}

POSITIVE_EMOJIS = {"😊", "😄", "🌟", "✨", "💚", "💪", "🚀", "🎉", "❤️", "💯", "👍", "😍", "😸", "🙌"}
NEGATIVE_EMOJIS = {"😔", "😢", "😞", "😭", "💔", "😡", "😠", "🔥", "⚠️", "😰", "😨", "🚨", "😫", "😤"}

EMOTION_LEXICON = {
    "happy": {"happy", "joy", "glad", "smile", "grateful", "cheerful", "delighted", "blissful", "thrilled", "elated"},
    "sad": {"sad", "cry", "down", "hurt", "hopeless", "depressed", "grief", "melancholy", "blue", "down"},
    "angry": {"angry", "mad", "furious", "irritated", "annoyed", "rage", "indignant", "livid", "enraged"},
    "fear": {"fear", "scared", "afraid", "panic", "worried", "anxious", "terrified", "petrified", "dread"},
    "excited": {"excited", "thrilled", "hyped", "eager", "energized", "pumped", "ecstatic", "enthusiastic"},
    "motivated": {"motivated", "driven", "focused", "ambitious", "inspired", "determined", "committed"},
    "lonely": {"lonely", "alone", "isolated", "ignored", "abandoned", "disconnected", "forsaken"},
    "burnout": {"burnout", "burned", "exhausted", "drained", "overworked", "depleted", "spent"},
    "stressed": {"stress", "stressed", "pressure", "overwhelmed", "tense", "strained", "anxious", "frazzled"},
    "hopeful": {"hopeful", "optimistic", "encouraging", "promising", "uplifting", "bright", "positive"},
    "resilient": {"resilient", "bouncing", "recovering", "improving", "strengthening", "overcoming"},
}

WELLNESS_PATTERNS = {
    "stress": r"\b(stress|stressed|pressure|overwhelmed|tense|anxious|frazzled)\b",
    "anxiety": r"\b(anxious|anxiety|panic|worried|fear|scared|nervous)\b",
    "loneliness": r"\b(lonely|alone|isolated|ignored|abandoned)\b",
    "burnout": r"\b(burnout|burned out|exhausted|drained|overworked|depleted)\b",
    "low_mood": r"\b(depressed|hopeless|empty|worthless|sad|miserable)\b",
    "toxicity": r"\b(toxic|hate|despise|attack|abuse|insult)\b",
}

EMOTION_EMOJIS = {
    "happy": "😊", "joy": "😄", "excited": "🌟", "hopeful": "✨",
    "sad": "😔", "depressed": "😢", "empty": "💔", "grief": "🌧️",
    "angry": "😠", "furious": "🔥", "irritated": "😤", "frustrated": "😠",
    "fear": "😨", "anxious": "⚡", "worried": "😟", "panic": "😰",
    "stressed": "😓", "overwhelmed": "😓", "tense": "⚠️", "pressure": "🧠",
    "motivated": "🚀", "inspired": "💡", "driven": "✨", "ambitious": "🎯",
    "lonely": "💔", "isolated": "🌧️", "ignored": "😔", "abandoned": "💔",
    "burnout": "🥱", "exhausted": "💤", "drained": "🧩", "tired": "😴",
    "neutral": "😐", "calm": "😌", "peaceful": "🌙", "content": "😊",
    "gratitude": "💚", "confident": "💪", "proud": "🏆", "resilient": "🛡️",
}

SENTIMENT_RANGES = {
    "highly_positive": {
        "range": (0.75, 1.0),
        "label": "Highly Positive",
        "emoji": "😊✨",
        "color": "#37d99e",
        "description": "Strong positivity, motivation, excitement, encouragement",
    },
    "slightly_positive": {
        "range": (0.25, 0.75),
        "label": "Slightly Positive",
        "emoji": "🙂💚",
        "color": "#6ab7ff",
        "description": "Mild optimism, supportive communication, balanced positivity",
    },
    "neutral": {
        "range": (-0.25, 0.25),
        "label": "Neutral",
        "emoji": "😐📊",
        "color": "#b7bac6",
        "description": "Informational, emotionless, balanced communication",
    },
    "slightly_negative": {
        "range": (-0.75, -0.25),
        "label": "Slightly Negative",
        "emoji": "😔🌧️",
        "color": "#ffb454",
        "description": "Stress, mild sadness, frustration, emotional pressure",
    },
    "highly_negative": {
        "range": (-1.0, -0.75),
        "label": "Highly Negative",
        "emoji": "😠🚨",
        "color": "#ff557a",
        "description": "Toxic communication, hate, aggression, breakdown",
    },
    "mixed_emotion": {
        "range": None,
        "label": "Mixed Emotion",
        "emoji": "🧠⚡",
        "color": "#b98cff",
        "description": "Emotional contradictions, positivity within stress, nuance",
    },
}

DYNAMIC_SUGGESTIONS = {
    "highly_positive": [
        "✨ Your enthusiasm is genuinely infectious. Keep this energy authentic and grounded.",
        "🌟 Amazing positivity here. Channel this into concrete action for maximum impact.",
        "💚 This warmth and hope shine through. Your optimism creates ripple effects.",
        "🎉 Genuine excitement detected. Your energy could inspire others powerfully.",
        "🚀 This is the energy of growth and possibility. Keep building on it.",
    ],
    "slightly_positive": [
        "🙂 Your message carries quiet strength and hope despite challenges.",
        "💡 Subtle optimism visible. Even small positive reframes matter.",
        "💪 This shows resilience and measured confidence.",
        "🌈 There's hope beneath the surface here.",
        "✨ Building momentum. Keep nurturing this mindset.",
    ],
    "neutral": [
        "📊 This is balanced and informational.",
        "😐 Clear and measured communication.",
        "🎯 Objective perspective noted.",
        "💭 Room to add emotional authenticity here.",
        "📝 Straightforward observation.",
    ],
    "slightly_negative": [
        "😔 There's stress here, but it's manageable. What's one small relief?",
        "🌧️ The challenges are real. How can you lighten the load?",
        "😟 I notice frustration. Let's find what matters most here.",
        "⚠️ This is a signal worth listening to. What would help?",
        "💭 Beneath this is a need. What does it tell you?",
    ],
    "highly_negative": [
        "🚨 This urgency signals you need support. Reach out.",
        "😠 The intensity here matters. Consider professional guidance.",
        "💔 This pain is real. You deserve compassionate support.",
        "⛔ This boundary-crossing language needs healing.",
        "🆘 This is the moment to seek help and resources.",
    ],
    "mixed_emotion": [
        "🧠 You're holding multiple truths at once. Both are valid.",
        "⚡ Complexity is intelligent. Name both sides.",
        "🌓 Positivity AND challenges coexist. That's wisdom.",
        "🎭 You're navigating contradictions. That takes strength.",
        "💫 Nuance over simplicity. Hold both perspectives.",
    ],
}


class AdvancedSentimentModel:
    """Advanced hybrid sentiment analysis with dynamic weighted scoring"""
    
    def __init__(self):
        self.vader_analyzer = SentimentIntensityAnalyzer() if SentimentIntensityAnalyzer else None
        
        # Load transformer model for accurate sentiment
        self.transformer_model = None
        self.emotion_model = None
        try:
            self.transformer_model = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=-1  # CPU mode
            )
        except Exception as e:
            print(f"Warning: Could not load transformer model: {e}")
        
        try:
            self.emotion_model = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=-1  # CPU mode
            )
        except Exception as e:
            print(f"Warning: Could not load emotion model: {e}")
        
        self.detoxify_model = None
        try:
            self.detoxify_model = Detoxify("original", device="cpu")
        except Exception as e:
            print(f"Warning: Could not load toxicity model: {e}")

    def _extract_emojis(self, text: str) -> Tuple[float, float]:
        """Extract emoji sentiment contribution"""
        positive_count = sum(1 for emoji in POSITIVE_EMOJIS if emoji in text)
        negative_count = sum(1 for emoji in NEGATIVE_EMOJIS if emoji in text)
        
        emoji_contribution = 0.0
        if positive_count + negative_count > 0:
            emoji_contribution = (positive_count - negative_count) / (positive_count + negative_count)
        
        return emoji_contribution, max(positive_count, negative_count)

    def _apply_intensity_modifiers(self, text: str, base_score: float) -> float:
        """Apply contextual intensity modifiers to adjust score"""
        text_lower = text.lower()
        modifier = 1.0
        
        for word, multiplier in INTENSITY_MODIFIERS.items():
            if word in text_lower:
                modifier *= multiplier
                break  # Use first modifier found
        
        # Cap the score to [-1, 1]
        adjusted_score = base_score * modifier
        return max(-1.0, min(1.0, adjusted_score))

    def _detect_negation(self, text: str) -> bool:
        """Detect negation patterns that flip sentiment"""
        words = text.lower().split()
        for neg_word in NEGATION_WORDS:
            if neg_word in words:
                return True
        return False

    def _detect_mixed_emotions(self, text: str) -> bool:
        """Detect contradictory emotions (mixed sentiments)"""
        text_lower = text.lower()
        positive_count = sum(1 for word in POSITIVE_WORDS if word in text_lower)
        negative_count = sum(1 for word in NEGATIVE_WORDS if word in text_lower)
        
        return positive_count > 0 and negative_count > 0

    def _extract_detected_emotions(self, text: str) -> List[str]:
        """Extract specific emotions from lexicon"""
        text_lower = text.lower()
        detected = []
        
        for emotion, keywords in EMOTION_LEXICON.items():
            if any(keyword in text_lower for keyword in keywords):
                detected.append(emotion)
        
        return detected

    def _get_vader_score(self, text: str) -> float:
        """Get VADER sentiment score (social media optimized)"""
        if not self.vader_analyzer:
            return 0.0
        
        scores = self.vader_analyzer.polarity_scores(text)
        return scores["compound"]  # Returns [-1, 1]

    def _get_textblob_score(self, text: str) -> float:
        """Get TextBlob sentiment and subjectivity"""
        if not TextBlob:
            return 0.0
        
        try:
            blob = TextBlob(text)
            # Polarity: [-1, 1], Subjectivity: [0, 1]
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Combine: emotional text is more positive/negative
            if subjectivity > 0.7:  # Highly subjective
                return polarity * 1.1
            return polarity
        except Exception:
            return 0.0

    def _get_transformer_score(self, text: str) -> Tuple[float, float]:
        """Get transformer model sentiment (ROBERTA)"""
        if not self.transformer_model:
            return 0.0, 0.0
        
        try:
            result = self.transformer_model(text[:512])[0]  # Limit to 512 tokens
            
            label = result["label"].lower()
            score = result["score"]
            
            if label == "positive":
                return score, score
            elif label == "negative":
                return -score, score
            else:  # neutral
                return 0.0, score
        except Exception:
            return 0.0, 0.0

    def _get_emotion_scores(self, text: str) -> Dict[str, float]:
        """Get emotion distribution using emotion model"""
        if not self.emotion_model:
            return {}
        
        try:
            emotions = self.emotion_model(text[:512])
            emotion_dict = {}
            
            for emotion_result in emotions:
                label = emotion_result["label"].lower()
                score = emotion_result["score"]
                emotion_dict[label] = score
            
            return emotion_dict
        except Exception:
            return {}

    def _get_toxicity_score(self, text: str) -> Dict[str, float]:
        """Get toxicity scores"""
        if not self.detoxify_model:
            return {"toxicity": 0.0}
        
        try:
            scores = self.detoxify_model.predict(text[:512])
            return scores
        except Exception:
            return {"toxicity": 0.0}

    def _calculate_dynamic_weighted_score(self, text: str) -> Dict:
        """
        Calculate final sentiment using dynamic weighted scoring:
        - Transformer (0.35): Core polarity
        - VADER (0.25): Social media + punctuation
        - TextBlob (0.20): Tone and subjectivity
        - Emoji (0.10): Visual sentiment
        - Intensity (0.10): Contextual modifiers
        """
        # Get individual scores
        vader_score = self._get_vader_score(text)
        textblob_score = self._get_textblob_score(text)
        transformer_score, transformer_confidence = self._get_transformer_score(text)
        emoji_score, emoji_count = self._extract_emojis(text)
        
        # Check for intensity modifiers
        intensity_modifier = self._apply_intensity_modifiers(text, 1.0)
        
        # Calculate weighted score
        weights = {
            "transformer": 0.35,
            "vader": 0.25,
            "textblob": 0.20,
            "emoji": 0.10,
            "intensity": 0.10,
        }
        
        final_score = (
            transformer_score * weights["transformer"] +
            vader_score * weights["vader"] +
            textblob_score * weights["textblob"] +
            emoji_score * weights["emoji"] +
            (intensity_modifier - 1.0) * 0.5 * weights["intensity"]  # Normalize
        )
        
        # Cap to [-1, 1]
        final_score = max(-1.0, min(1.0, final_score))
        
        return {
            "final_score": final_score,
            "vader_score": vader_score,
            "textblob_score": textblob_score,
            "transformer_score": transformer_score,
            "transformer_confidence": transformer_confidence,
            "emoji_score": emoji_score,
            "emoji_count": emoji_count,
            "intensity_modifier": intensity_modifier,
            "scores_breakdown": {
                "transformer": (transformer_score, weights["transformer"]),
                "vader": (vader_score, weights["vader"]),
                "textblob": (textblob_score, weights["textblob"]),
                "emoji": (emoji_score, weights["emoji"]),
            }
        }

    def classify_sentiment(self, text: str) -> Dict:
        """Classify text into sentiment category"""
        scores = self._calculate_dynamic_weighted_score(text)
        final_score = scores["final_score"]
        
        # Detect mixed emotions
        is_mixed = self._detect_mixed_emotions(text)
        
        if is_mixed:
            category = "mixed_emotion"
        else:
            for category_name, config in SENTIMENT_RANGES.items():
                if category_name == "mixed_emotion":
                    continue
                if config["range"][0] <= final_score <= config["range"][1]:
                    category = category_name
                    break
            else:
                category = "neutral"
        
        config = SENTIMENT_RANGES[category]
        
        return {
            "category": category,
            "label": config["label"],
            "emoji": config["emoji"],
            "color": config["color"],
            "description": config["description"],
            "polarity": final_score,
            "confidence": scores["transformer_confidence"],
            "is_mixed": is_mixed,
            "scores_breakdown": scores["scores_breakdown"],
        }

    def analyze(self, text: str, channel: str = "general") -> Dict:
        """Full emotion analysis"""
        # Sentiment classification
        sentiment = self.classify_sentiment(text)
        
        # Get specific emotions detected
        detected_emotions = self._extract_detected_emotions(text)
        
        # Get emotion model scores
        emotion_scores = self._get_emotion_scores(text)
        
        # Get toxicity
        toxicity_scores = self._get_toxicity_score(text)
        
        # Wellness signals
        wellness_signals = []
        for wellness_type, pattern in WELLNESS_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                wellness_signals.append(wellness_type)
        
        # Get suggestion
        suggestion_pool = DYNAMIC_SUGGESTIONS.get(sentiment["category"], [])
        suggestion = np.random.choice(suggestion_pool) if suggestion_pool else ""
        
        return {
            "sentiment": sentiment,
            "detected_emotions": detected_emotions,
            "emotion_scores": emotion_scores,
            "toxicity": toxicity_scores,
            "wellness_signals": wellness_signals,
            "dynamic_suggestion": suggestion,
            "channel": channel,
            "text_length": len(text),
        }
