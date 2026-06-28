"""
PDF Emotion Analyzer
Analyzes PDFs sentence-by-sentence for emotional content,
generates reports with emotion distribution and recommendations.
"""

import re
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import json

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None


class PDFEmotionAnalyzer:
    """Analyzes PDFs for emotional content"""
    
    def __init__(self, sentiment_analyzer):
        """
        Args:
            sentiment_analyzer: Instance of AdvancedSentimentModel
        """
        self.sentiment_analyzer = sentiment_analyzer
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        
        # Try pdfplumber first (better for complex PDFs)
        if pdfplumber:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        text += page.extract_text() or ""
                        text += "\n"
                return text
            except Exception as e:
                print(f"pdfplumber extraction failed: {e}")
        
        # Fallback to PyPDF2
        if PdfReader:
            try:
                reader = PdfReader(pdf_path)
                for page in reader.pages:
                    text += page.extract_text() or ""
                    text += "\n"
                return text
            except Exception as e:
                print(f"PyPDF2 extraction failed: {e}")
        
        raise ValueError("Could not extract text from PDF. Ensure pdfplumber or PyPDF2 is installed.")
    
    def split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Handle abbreviations and common patterns
        text = re.sub(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', '\n', text)
        text = re.sub(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|!)\s+', '\n', text)
        
        sentences = text.split('\n')
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 3]
        
        return sentences
    
    def analyze_sentences(self, sentences: List[str]) -> List[Dict]:
        """Analyze each sentence for emotion"""
        analyzed_sentences = []
        
        for idx, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
            
            analysis = self.sentiment_analyzer.analyze(sentence, channel="pdf")
            
            analyzed_sentences.append({
                "sentence_number": idx + 1,
                "text": sentence,
                "sentiment_category": analysis["sentiment"]["category"],
                "sentiment_emoji": analysis["sentiment"]["emoji"],
                "polarity": analysis["sentiment"]["polarity"],
                "confidence": analysis["sentiment"]["confidence"],
                "detected_emotions": analysis["detected_emotions"],
                "toxicity": analysis["toxicity"].get("toxicity", 0.0),
                "wellness_signals": analysis["wellness_signals"],
            })
        
        return analyzed_sentences
    
    def calculate_statistics(self, analyzed_sentences: List[Dict]) -> Dict:
        """Calculate overall emotion statistics"""
        if not analyzed_sentences:
            return {}
        
        total = len(analyzed_sentences)
        
        # Category distribution
        categories = {}
        polarities = []
        toxicities = []
        
        for analysis in analyzed_sentences:
            category = analysis["sentiment_category"]
            categories[category] = categories.get(category, 0) + 1
            polarities.append(analysis["polarity"])
            toxicities.append(analysis["toxicity"])
        
        # Calculate percentages
        category_percentages = {cat: (count / total) * 100 for cat, count in categories.items()}
        
        # Wellness signals count
        wellness_count = {}
        for analysis in analyzed_sentences:
            for signal in analysis["wellness_signals"]:
                wellness_count[signal] = wellness_count.get(signal, 0) + 1
        
        # Emotion frequencies
        emotion_count = {}
        for analysis in analyzed_sentences:
            for emotion in analysis["detected_emotions"]:
                emotion_count[emotion] = emotion_count.get(emotion, 0) + 1
        
        return {
            "total_sentences": total,
            "sentiment_distribution": category_percentages,
            "average_polarity": float(np.mean(polarities)) if polarities else 0.0,
            "polarity_std": float(np.std(polarities)) if len(polarities) > 1 else 0.0,
            "average_toxicity": float(np.mean(toxicities)) if toxicities else 0.0,
            "max_polarity": float(max(polarities)) if polarities else 0.0,
            "min_polarity": float(min(polarities)) if polarities else 0.0,
            "wellness_signals": wellness_count,
            "detected_emotions_frequency": emotion_count,
            "most_common_emotion": max(emotion_count.items(), key=lambda x: x[1])[0] if emotion_count else None,
            "dominant_sentiment": max(categories.items(), key=lambda x: x[1])[0] if categories else None,
        }
    
    def generate_recommendations(self, statistics: Dict, text: str) -> List[str]:
        """Generate contextual recommendations based on PDF analysis"""
        recommendations = []
        
        avg_polarity = statistics.get("average_polarity", 0)
        avg_toxicity = statistics.get("average_toxicity", 0)
        wellness_signals = statistics.get("wellness_signals", {})
        dominant_sentiment = statistics.get("dominant_sentiment", "neutral")
        
        # Polarity-based recommendations
        if avg_polarity < -0.5:
            recommendations.append(
                "🌟 High stress/negativity detected. Consider: mental wellness check-in, "
                "breathing exercises, or speaking with a counselor."
            )
        elif avg_polarity < -0.2:
            recommendations.append(
                "💡 Some negativity detected. Try reframing challenges as growth opportunities "
                "and identifying support systems."
            )
        elif avg_polarity > 0.6:
            recommendations.append(
                "✨ Strong positivity! Channel this momentum into projects and help others "
                "with your optimism."
            )
        
        # Toxicity recommendations
        if avg_toxicity > 0.5:
            recommendations.append(
                "⚠️ Toxic language patterns detected. Practice compassionate communication "
                "and consider conflict resolution resources."
            )
        
        # Wellness signal recommendations
        if "stress" in wellness_signals or "anxiety" in wellness_signals:
            recommendations.append(
                "🧘 Stress/anxiety signals found. Recommended: meditation, exercise, "
                "or time management techniques."
            )
        
        if "burnout" in wellness_signals or "exhaustion" in wellness_signals:
            recommendations.append(
                "⚡ Burnout indicators present. Consider: taking breaks, delegating tasks, "
                "or boundary setting."
            )
        
        if "loneliness" in wellness_signals:
            recommendations.append(
                "💚 Loneliness detected. Action: reach out to friends, join communities, "
                "or seek social connection."
            )
        
        # Default recommendations
        if not recommendations:
            if dominant_sentiment in ["slightly_positive", "highly_positive"]:
                recommendations.append(
                    "🌈 Generally positive sentiment. Keep nurturing this mindset "
                    "through healthy habits and relationships."
                )
            else:
                recommendations.append(
                    "💭 Neutral overall. Opportunity to reflect on what brings you joy "
                    "and intentionally cultivate it."
                )
        
        return recommendations
    
    def analyze_pdf(self, pdf_path: str) -> Dict:
        """Full PDF emotion analysis"""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)
        
        # Split into sentences
        sentences = self.split_into_sentences(text)
        
        # Analyze each sentence
        analyzed_sentences = self.analyze_sentences(sentences)
        
        # Calculate statistics
        statistics = self.calculate_statistics(analyzed_sentences)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(statistics, text)
        
        return {
            "pdf_name": Path(pdf_path).name,
            "pdf_path": pdf_path,
            "analyzed_at": datetime.now().isoformat(),
            "total_text_length": len(text),
            "total_sentences": len(analyzed_sentences),
            "analyzed_sentences": analyzed_sentences,
            "statistics": statistics,
            "recommendations": recommendations,
        }
    
    def save_analysis_report(self, analysis: Dict, output_dir: str) -> str:
        """Save PDF analysis as JSON report"""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"pdf_analysis_{timestamp}.json"
        filepath = Path(output_dir) / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        return str(filepath)


# Import numpy for stats
try:
    import numpy as np
except ImportError:
    import math
    
    class np:
        @staticmethod
        def mean(values):
            return sum(values) / len(values) if values else 0
        
        @staticmethod
        def std(values):
            if len(values) < 2:
                return 0
            mean = np.mean(values)
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            return math.sqrt(variance)
