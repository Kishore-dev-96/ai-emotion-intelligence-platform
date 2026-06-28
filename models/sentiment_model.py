"""
Advanced Hybrid Sentiment Intelligence System
Combines VADER, TextBlob, Transformers, and contextual analysis
for truly dynamic emotional classification and reasoning.
"""
import math
import re
import random
from collections import Counter

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except Exception:
    SentimentIntensityAnalyzer = None

try:
    from textblob import TextBlob
except Exception:
    TextBlob = None


# ============= ADVANCED LEXICONS =============

POSITIVE_WORDS = {
    "happy", "joy", "great", "good", "amazing", "excellent", "love", "hope",
    "motivated", "confident", "calm", "proud", "grateful", "excited",
    "inspired", "positive", "kind", "supportive", "win", "growth", "strong",
    "wonderful", "fantastic", "awesome", "beautiful", "lovely", "thrilled",
}

NEGATIVE_WORDS = {
    "sad", "angry", "bad", "terrible", "awful", "hate", "stress", "stressed",
    "anxious", "alone", "lonely", "tired", "exhausted", "burnout", "burned",
    "depressed", "hopeless", "fear", "worried", "panic", "pressure", "toxic",
    "miserable", "disgusted", "devastated", "frustrated", "disappointed",
}

TOXIC_WORDS = {
    "idiot", "stupid", "dumb", "trash", "worthless", "loser", "kill",
    "shut up", "hate you", "useless", "moron", "pathetic", "freak",
    "disgusting", "vile", "contempt", "despise",
}

# Contextual modifiers that boost/dampen sentiment
INTENSITY_MODIFIERS = {
    "extremely": 1.5, "very": 1.3, "so": 1.2, "really": 1.2, "absolutely": 1.4,
    "deeply": 1.4, "terribly": 1.3, "incredibly": 1.4, "massively": 1.3,
    "slightly": 0.6, "barely": 0.4, "almost": 0.5, "kind of": 0.7, "somewhat": 0.8,
}

# Negation patterns
NEGATION_WORDS = {"not", "no", "never", "neither", "nobody", "nothing", "nowhere", "don't", "doesn't", "didn't"}

# Emoji sentiment contribution
POSITIVE_EMOJIS = {"😊", "😄", "🌟", "✨", "💚", "💪", "🚀", "🎉", "❤️", "💯", "👍", "😍"}
NEGATIVE_EMOJIS = {"😔", "😢", "😞", "😭", "💔", "😡", "😠", "🔥", "⚠️", "😰", "😨", "🚨"}

EMOTION_LEXICON = {
    "happy": {"happy", "joy", "glad", "smile", "grateful", "cheerful", "delighted", "blissful"},
    "sad": {"sad", "cry", "down", "hurt", "hopeless", "depressed", "grief", "melancholy"},
    "angry": {"angry", "mad", "furious", "irritated", "annoyed", "rage", "indignant"},
    "fear": {"fear", "scared", "afraid", "panic", "worried", "anxious", "terrified"},
    "excited": {"excited", "thrilled", "hyped", "eager", "energized", "pumped"},
    "motivated": {"motivated", "driven", "focused", "ambitious", "inspired", "determined"},
    "lonely": {"lonely", "alone", "isolated", "ignored", "abandoned", "disconnected"},
    "burnout": {"burnout", "burned", "exhausted", "drained", "overworked", "depleted"},
    "stressed": {"stress", "stressed", "pressure", "overwhelmed", "tense", "strained"},
    "hopeful": {"hopeful", "optimistic", "encouraging", "promising", "uplifting"},
    "resilient": {"resilient", "bouncing", "recovering", "improving", "strengthening"},
}

WELLNESS_PATTERNS = {
    "stress": r"\b(stress|stressed|pressure|overwhelmed|tense)\b",
    "anxiety": r"\b(anxious|anxiety|panic|worried|fear|scared)\b",
    "loneliness": r"\b(lonely|alone|isolated|ignored)\b",
    "burnout": r"\b(burnout|burned out|exhausted|drained|overworked)\b",
    "low_mood": r"\b(depressed|hopeless|empty|worthless|sad)\b",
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
    "hopeful": "🌟", "optimistic": "☀️",
}

# Advanced sentiment ranges with reasoning
SENTIMENT_RANGES = {
    "highly_positive": {
        "range": (0.75, 1.0),
        "label": "Highly Positive ✨",
        "emoji": "😊✨",
        "color": "#37d99e",
        "description": "Strong positivity, motivation, excitement, encouragement",
    },
    "slightly_positive": {
        "range": (0.25, 0.75),
        "label": "Slightly Positive 🙂",
        "emoji": "🙂💚",
        "color": "#6ab7ff",
        "description": "Mild optimism, supportive communication, balanced positivity",
    },
    "neutral": {
        "range": (-0.25, 0.25),
        "label": "Neutral 😐",
        "emoji": "😐📊",
        "color": "#b7bac6",
        "description": "Informational, emotionless, balanced communication",
    },
    "slightly_negative": {
        "range": (-0.75, -0.25),
        "label": "Slightly Negative 😔",
        "emoji": "😔🌧️",
        "color": "#ffb454",
        "description": "Stress, mild sadness, frustration, emotional pressure",
    },
    "highly_negative": {
        "range": (-1.0, -0.75),
        "label": "Highly Negative 😠",
        "emoji": "😠🚨",
        "color": "#ff557a",
        "description": "Toxic communication, hate, aggression, breakdown",
    },
    "mixed_emotion": {
        "range": None,  # Special case
        "label": "Mixed Emotion 🧠",
        "emoji": "🧠⚡",
        "color": "#b98cff",
        "description": "Emotional contradictions, positivity within stress, nuance",
    },
}

# Dynamic suggestion pools
DYNAMIC_SUGGESTIONS = {
    "highly_positive": [
        "✨ Your enthusiasm is genuinely infectious. Keep this energy authentic and grounded.",
        "🌟 Amazing positivity here. Channel this into concrete action for maximum impact.",
        "💚 This warmth and hope shine through. Your optimism creates ripple effects.",
        "🎉 Genuine excitement detected. Your energy could inspire others powerfully.",
    ],
    "slightly_positive": [
        "🙂 Your message carries quiet strength and hope despite challenges.",
        "💡 Subtle optimism visible. Even small positive reframes matter.",
        "✨ Balanced perspective here. You're holding complexity well.",
        "🌟 Gentle encouragement detected. Your tone remains supportive.",
    ],
    "neutral": [
        "📊 Clear communication. Add emotional specificity if you want stronger connection.",
        "😐 Balanced tone here. Consider what feeling you want to convey.",
        "🧠 Informational and steady. Emotional authenticity could strengthen it.",
        "💭 Neutral stance. Warmth or clarity about your actual feeling would help.",
    ],
    "slightly_negative": [
        "😔 You're expressing real difficulty, but with grace and thoughtfulness.",
        "🌧️ Emotional weight here, yet you're communicating it clearly.",
        "⚠️ Mild stress visible. One small recovery step might help.",
        "😓 Pressure detected, but your communication remains structured.",
    ],
    "highly_negative": [
        "😠 Strong emotions here. Direct this intensity toward specific solutions.",
        "🚨 Intense feeling detected. Consider if this is the message you want to send.",
        "🔥 Powerful reaction here. Pause and reframe if resolution matters.",
        "💔 Deep pain in this message. Reach out for support if needed.",
    ],
    "mixed_emotion": [
        "🧩 Complex feelings here—that's realistic and emotionally intelligent.",
        "💫 You're holding contradictions well. Nuance is strength.",
        "⚖️ Stress + hope detected. That's resilience in action.",
        "🔄 Mixed signals here show emotional depth and maturity.",
    ],
}


class AdvancedEmotionAnalyzer:
    """Hybrid sentiment intelligence combining VADER, TextBlob, Transformers, and contextual analysis."""
    
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer() if SentimentIntensityAnalyzer else None
        self.transformer_emotion = self._load_transformer_emotion()
        self.detoxify = self._load_detoxify()

    def analyze(self, text, channel="general"):
        """Comprehensive emotional analysis with dynamic classification."""
        cleaned = (text or "").strip()
        if not cleaned:
            return self._empty_analysis()
        
        tokens = self._tokens(cleaned)
        
        # Multi-model analysis
        vader_scores = self._get_vader_scores(cleaned) if self.vader else None
        textblob_scores = self._get_textblob_scores(cleaned)
        transformer_scores = self._get_transformer_scores(cleaned)
        emoji_boost = self._analyze_emojis(cleaned)
        
        # Hybrid weighted scoring
        polarity, subjectivity, intensity = self._hybrid_sentiment_scoring(
            vader_scores, textblob_scores, transformer_scores, tokens, cleaned, emoji_boost
        )
        
        # Dynamic sentiment classification
        sentiment_category = self._classify_sentiment(polarity, tokens, cleaned)
        
        # Emotion analysis
        emotions = self._analyze_emotions(tokens, cleaned, transformer_scores)
        dominant_emotion, secondary_emotion = self._blend_emotions(emotions)
        emotion_emoji = self._get_emotion_emoji(dominant_emotion, secondary_emotion)
        
        # Toxicity detection
        toxicity = self._analyze_toxicity(cleaned, tokens)
        
        # Wellness flags
        wellness = self._detect_wellness_signals(cleaned)
        
        # Advanced reasoning
        reasoning = self._generate_reasoning(sentiment_category, emotions, toxicity, wellness, cleaned)
        
        # Confidence scoring
        confidence = self._calculate_confidence(polarity, subjectivity, emotions, toxicity)
        
        # Dynamic suggestions
        suggestions = self._generate_suggestions(sentiment_category, intensity, toxicity, wellness, emotions, cleaned)
        
        # Tone color based on sentiment
        tone_color = self._get_tone_color(sentiment_category, toxicity)

        return {
            "text": cleaned,
            "channel": channel,
            "sentiment": sentiment_category["label"],
            "sentiment_emoji": sentiment_category["emoji"],
            "polarity": round(polarity, 3),
            "subjectivity": round(subjectivity, 3),
            "intensity": round(intensity, 3),
            "dominant_emotion": dominant_emotion,
            "secondary_emotion": secondary_emotion,
            "emotion_emoji": emotion_emoji,
            "emotions": emotions,
            "toxicity": toxicity,
            "wellness_flags": wellness,
            "suggestions": suggestions,
            "reasoning": reasoning,
            "tone_color": tone_color,
            "word_count": len(tokens),
            "reading_signal": self._get_reading_signal(cleaned),
            "confidence": confidence,
            "ai_backends": {
                "sentiment": "hybrid-vader-textblob-transformer",
                "emotion": "j-hartmann/emotion-english-distilroberta-base" if self.transformer_emotion else "lexicon",
                "toxicity": "detoxify" if self.detoxify else "lexicon",
            },
        }

    def _empty_analysis(self):
        """Return empty state analysis."""
        return {
            "text": "",
            "sentiment": "Neutral 😐",
            "polarity": 0.0,
            "subjectivity": 0.5,
            "intensity": 0.0,
            "dominant_emotion": {"name": "Neutral", "score": 0.0},
            "secondary_emotion": None,
            "emotion_emoji": "😐",
            "emotions": [],
            "toxicity": {"score": 0.0, "label": "Low Risk"},
            "wellness_flags": [],
            "suggestions": ["Start typing to analyze emotion."],
            "reasoning": "Waiting for input.",
            "tone_color": "#b7bac6",
            "word_count": 0,
            "reading_signal": "Clear",
            "confidence": 0,
        }

    def _load_transformer_emotion(self):
        """Load HuggingFace emotion transformer."""
        try:
            from transformers import pipeline
            return pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                return_all_scores=True,
            )
        except Exception:
            return None

    def _load_detoxify(self):
        """Load toxicity detector."""
        try:
            from detoxify import Detoxify
            return Detoxify("original")
        except Exception:
            return None

    def _tokens(self, text):
        """Tokenize text."""
        return re.findall(r"[a-zA-Z']+", text.lower())

    def _get_vader_scores(self, text):
        """Get VADER sentiment scores."""
        if not self.vader:
            return None
        scores = self.vader.polarity_scores(text)
        return {
            "positive": scores.get("pos", 0),
            "negative": scores.get("neg", 0),
            "neutral": scores.get("neu", 0),
            "compound": scores.get("compound", 0),
        }

    def _get_textblob_scores(self, text):
        """Get TextBlob sentiment scores."""
        if not TextBlob:
            return None
        try:
            sentiment = TextBlob(text).sentiment
            return {
                "polarity": float(sentiment.polarity),
                "subjectivity": float(sentiment.subjectivity),
            }
        except Exception:
            return None

    def _get_transformer_scores(self, text):
        """Get transformer emotion scores."""
        if not self.transformer_emotion or not text.strip():
            return None
        try:
            scores = self.transformer_emotion(text[:512])[0]
            return {item["label"].lower(): round(float(item["score"]), 3) for item in scores}
        except Exception:
            return None

    def _analyze_emojis(self, text):
        """Analyze emoji sentiment contribution."""
        emoji_boost = 0
        for char in text:
            if char in POSITIVE_EMOJIS:
                emoji_boost += 0.15
            elif char in NEGATIVE_EMOJIS:
                emoji_boost -= 0.15
        return max(-0.5, min(0.5, emoji_boost))

    def _hybrid_sentiment_scoring(self, vader_scores, textblob_scores, transformer_scores, tokens, text, emoji_boost):
        """Combine multiple models into hybrid score with advanced logic."""
        scores = []
        weights = []
        
        # VADER contribution (40%)
        if vader_scores:
            scores.append(vader_scores["compound"])
            weights.append(0.40)
        
        # TextBlob contribution (30%)
        if textblob_scores:
            scores.append(textblob_scores["polarity"])
            weights.append(0.30)
        
        # Transformer contribution (30%)
        if transformer_scores:
            joy_score = transformer_scores.get("joy", 0)
            sadness_score = transformer_scores.get("sadness", 0)
            anger_score = transformer_scores.get("anger", 0)
            transformer_polarity = joy_score - (sadness_score * 0.6 + anger_score * 0.7)
            scores.append(transformer_polarity)
            weights.append(0.30)
        
        # Calculate weighted polarity
        if scores:
            total_weight = sum(weights)
            polarity = sum(s * w for s, w in zip(scores, weights)) / total_weight if total_weight > 0 else 0
        else:
            # Lexicon fallback
            pos_hits = sum(1 for t in tokens if t in POSITIVE_WORDS)
            neg_hits = sum(1 for t in tokens if t in NEGATIVE_WORDS)
            polarity = (pos_hits - neg_hits) / max(3, len(tokens)) if tokens else 0
        
        # Apply contextual modifiers
        polarity = self._apply_modifiers(polarity, text, tokens)
        
        # Handle negations
        polarity = self._handle_negations(polarity, text, tokens)
        
        # Add emoji boost
        polarity = max(-1.0, min(1.0, polarity + emoji_boost))
        
        # Get subjectivity
        subjectivity = textblob_scores["subjectivity"] if textblob_scores else 0.5 + (len(tokens) * 0.02)
        subjectivity = max(0, min(1, subjectivity))
        
        # Calculate intensity
        intensity = self._calculate_intensity(polarity, text, tokens)
        
        return polarity, subjectivity, intensity

    def _apply_modifiers(self, polarity, text, tokens):
        """Apply intensity modifiers (very, extremely, slightly, etc.)."""
        modified = polarity
        
        for modifier, factor in INTENSITY_MODIFIERS.items():
            if modifier in text.lower():
                # Find words after modifier
                pattern = rf"{modifier}\s+(\w+)"
                matches = re.findall(pattern, text.lower())
                for word in matches:
                    if word in POSITIVE_WORDS:
                        modified += (1.0 - abs(modified)) * (factor - 1) * 0.3
                    elif word in NEGATIVE_WORDS:
                        modified -= (1.0 + abs(modified)) * (factor - 1) * 0.3
        
        return max(-1.0, min(1.0, modified))

    def _handle_negations(self, polarity, text, tokens):
        """Handle negations properly (not happy → less positive)."""
        lower_text = text.lower()
        
        # Check for negation patterns
        negation_patterns = [
            (r"not\s+\w+\s+(happy|good|great|amazing|excellent|love|hope)", -0.4),
            (r"not\s+\w+\s+(sad|bad|terrible|awful|hate|angry)", 0.4),
            (r"don't|doesn't|didn't\s+\w+\s+(like|love|care|want)", -0.3),
        ]
        
        adjusted = polarity
        for pattern, adjustment in negation_patterns:
            if re.search(pattern, lower_text):
                adjusted += adjustment
        
        return max(-1.0, min(1.0, adjusted))

    def _calculate_intensity(self, polarity, text, tokens):
        """Calculate emotional intensity based on multiple signals."""
        exclamations = min(text.count("!"), 5) * 0.08
        caps_words = len(re.findall(r"\b[A-Z]{3,}\b", text)) * 0.06
        emotional_hits = sum(1 for t in tokens if t in POSITIVE_WORDS or t in NEGATIVE_WORDS) / max(1, len(tokens))
        questions = text.count("?") * 0.04
        
        intensity = min(1.0, max(0.05, abs(polarity) * 0.6 + emotional_hits * 1.0 + exclamations + caps_words + questions))
        return round(intensity, 3)

    def _classify_sentiment(self, polarity, tokens, text):
        """Classify sentiment into advanced categories."""
        # Check for mixed emotions
        pos_count = sum(1 for t in tokens if t in POSITIVE_WORDS)
        neg_count = sum(1 for t in tokens if t in NEGATIVE_WORDS)
        
        if pos_count > 0 and neg_count > 0 and abs(polarity) < 0.5:
            return SENTIMENT_RANGES["mixed_emotion"]
        
        # Classify by polarity range
        for category, config in SENTIMENT_RANGES.items():
            if category == "mixed_emotion":
                continue
            if config["range"] and config["range"][0] <= polarity <= config["range"][1]:
                return config
        
        # Default
        return SENTIMENT_RANGES["neutral"]

    def _analyze_emotions(self, tokens, text, transformer_scores):
        """Analyze emotions with multiple sources."""
        emotions = []
        
        # Transformer emotions (priority)
        if transformer_scores:
            sorted_emotions = sorted(transformer_scores.items(), key=lambda x: x[1], reverse=True)
            for emotion, score in sorted_emotions[:6]:
                if score > 0.15:
                    emotion_name = emotion.title()
                    if emotion_name.lower() == "joy":
                        emotion_name = "Happy"
                    emotions.append({"name": emotion_name, "score": score})
        
        # Lexicon-based fallback
        if not emotions or len(emotions) < 3:
            counts = Counter(tokens)
            for emotion_type, lexicon in EMOTION_LEXICON.items():
                hits = sum(counts[word] for word in lexicon)
                phrase_bonus = 1 if emotion_type in text.lower() else 0
                score = min(1.0, (hits + phrase_bonus) / max(2, len(tokens)))
                if score > 0.1:
                    emotions.append({"name": emotion_type.title(), "score": round(score, 3)})
        
        return sorted(emotions, key=lambda x: x["score"], reverse=True)[:6] or [{"name": "Neutral", "score": 0.3}]

    def _blend_emotions(self, emotions):
        """Extract dominant and secondary emotions."""
        if not emotions:
            return {"name": "Neutral", "score": 0.0}, None
        
        dominant = emotions[0]
        secondary = emotions[1] if len(emotions) > 1 and emotions[1]["score"] > 0.2 else None
        
        return dominant, secondary

    def _get_emotion_emoji(self, dominant_emotion, secondary_emotion):
        """Get emoji based on emotion blend."""
        dominant_name = dominant_emotion.get("name", "Neutral").lower() if dominant_emotion else "neutral"
        
        emoji = EMOTION_EMOJIS.get(dominant_name, "😐")
        
        if secondary_emotion:
            secondary_name = secondary_emotion.get("name", "").lower()
            if secondary_name in EMOTION_EMOJIS:
                emoji += EMOTION_EMOJIS[secondary_name]
        
        return emoji

    def _analyze_toxicity(self, text, tokens):
        """Analyze toxicity using Detoxify or lexicon."""
        if self.detoxify:
            try:
                raw = self.detoxify.predict(text[:1000])
                breakdown = {key: round(float(value), 3) for key, value in raw.items()}
                score = max(breakdown.get("toxicity", 0), breakdown.get("insult", 0), breakdown.get("threat", 0))
                return {
                    "score": round(score, 3),
                    "label": "High Risk" if score >= 0.55 else "Watch" if score >= 0.25 else "Low Risk",
                    "breakdown": breakdown,
                }
            except Exception:
                pass
        
        # Lexicon fallback
        toxic_hits = sum(1 for word in TOXIC_WORDS if word in text.lower())
        score = min(1.0, toxic_hits * 0.35)
        
        return {
            "score": round(score, 3),
            "label": "High Risk" if score >= 0.55 else "Watch" if score >= 0.25 else "Low Risk",
            "breakdown": {"toxicity": round(score, 3), "insult": round(score, 3) if toxic_hits else 0.0},
        }

    def _detect_wellness_signals(self, text):
        """Detect wellness-related patterns."""
        flags = []
        for name, pattern in WELLNESS_PATTERNS.items():
            if re.search(pattern, text.lower()):
                flags.append(name.replace("_", " ").title())
        return flags

    def _generate_reasoning(self, sentiment_category, emotions, toxicity, wellness, text):
        """Generate intelligent emotional reasoning."""
        reasoning = []
        
        # Sentiment reasoning
        reasoning.append(f"Sentiment: {sentiment_category['description']}")
        
        # Emotion reasoning
        if emotions:
            emotion_names = ", ".join([e["name"] for e in emotions[:2]])
            reasoning.append(f"Detected emotions: {emotion_names}")
        
        # Toxicity reasoning
        if toxicity["score"] > 0.25:
            reasoning.append(f"Toxicity level: {toxicity['label']} ({toxicity['score']})")
        
        # Wellness reasoning
        if wellness:
            reasoning.append(f"Wellness signals: {', '.join(wellness)}")
        
        # Contextual reasoning
        if any(word in text.lower() for word in ["but", "however", "though", "although"]):
            reasoning.append("Contextual complexity: Mixed emotional signals detected")
        
        return " | ".join(reasoning)

    def _calculate_confidence(self, polarity, subjectivity, emotions, toxicity):
        """Calculate AI confidence (45-99%)."""
        confidence = 0.55
        
        if abs(polarity) > 0.6:
            confidence += 0.15
        elif abs(polarity) < 0.2:
            confidence += 0.05
        
        if emotions and emotions[0]["score"] > 0.7:
            confidence += 0.15
        
        if toxicity["score"] > 0.5 or toxicity["score"] < 0.1:
            confidence += 0.1
        
        if subjectivity > 0.7:
            confidence += 0.05
        
        return round(min(0.99, max(0.45, confidence)) * 100)

    def _generate_suggestions(self, sentiment_category, intensity, toxicity, wellness, emotions, text):
        """Generate contextual suggestions with variation."""
        suggestions = []
        
        # Get category key
        category_key = None
        for key, config in SENTIMENT_RANGES.items():
            if config["label"] == sentiment_category["label"]:
                category_key = key
                break
        
        if category_key and category_key in DYNAMIC_SUGGESTIONS:
            suggestions.append(random.choice(DYNAMIC_SUGGESTIONS[category_key]))
        
        # Toxicity suggestion
        if toxicity["score"] > 0.25:
            suggestions.append("🔴 Consider softening harsh language for better reception.")
        
        # Wellness suggestion
        if wellness:
            suggestions.append(f"💚 Wellness signal detected ({wellness[0]}): Small recovery steps help.")
        
        # Intensity suggestion
        if intensity > 0.8:
            suggestions.append("⚡ High emotional energy here. Channel it into specific action.")
        
        # Channel-specific
        if not suggestions:
            suggestions.append("✨ Your message is clear. Add specific next steps for impact.")
        
        return suggestions[:4]

    def _get_tone_color(self, sentiment_category, toxicity):
        """Get color based on sentiment and toxicity."""
        if toxicity["score"] >= 0.35:
            return "#ff557a"  # Red
        
        return sentiment_category.get("color", "#6ab7ff")

    def _get_reading_signal(self, text):
        """Analyze reading difficulty."""
        words = max(1, len(self._tokens(text)))
        sentences = max(1, len(re.findall(r"[.!?]+", text)) or 1)
        avg_sentence = words / sentences
        
        if avg_sentence > 24:
            return "Dense"
        elif avg_sentence < 7:
            return "Punchy"
        return "Clear"


# Backward compatibility
EmotionAnalyzer = AdvancedEmotionAnalyzer
