# 🚀 ADVANCED SETUP & QUICK START GUIDE

## Installation & Setup (5 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

**What's installed**:
- ✅ Flask (Web framework)
- ✅ VADER + TextBlob (Traditional NLP)
- ✅ Transformers (ROBERTA sentiment model)
- ✅ SentenceTransformers (Embeddings)
- ✅ FAISS (Vector search)
- ✅ Detoxify (Toxicity detection)
- ✅ pdfplumber (PDF extraction)

### Step 2 (Optional): Install Ollama for Local LLM
1. Download from https://ollama.ai
2. Install on Windows
3. Run: `ollama pull qwen2.5:7b` (or `mistral`, `phi3`, etc.)

**Current available models on your system**:
- ✅ qwen3.5:latest
- ✅ qwen2.5:7b

### Step 3: Start the Server
```bash
python app.py
# or
python -m flask run
```

Server runs on: **http://127.0.0.1:5000**

### Step 4: Test the System
Navigate to **http://127.0.0.1:5000** and try analyzing text!

---

## 🎯 CORE FEATURES & USAGE

### 1. REAL-TIME TEXT ANALYSIS ✨

**On First Run**: 
- Transformer models (~800MB) will auto-download
- This takes 1-2 minutes on first use
- Subsequent runs are instant

**Features**:
- Dynamic weighted sentiment scoring
- Emoji-based emotion detection
- Mixed emotion recognition
- Wellness signal detection
- Real-time AI suggestions

**Example**: 
```
Input: "I feel stressed but hopeful about the future"
Output:
  - Sentiment: Mixed Emotion 🧠⚡
  - Detected: [stressed, hopeful]
  - Wellness: [stress]
  - Suggestion: "You're holding multiple truths at once..."
```

---

### 2. PDF EMOTION ANALYSIS 📄

**How It Works**:
1. Upload a PDF file
2. System extracts all text
3. Analyzes each sentence individually
4. Generates comprehensive statistics
5. Provides wellness recommendations

**Example Output**:
```
PDF: "Meeting_Notes.pdf"
Total Sentences: 47

Sentence 1: "Great meeting today" → 😊 Highly Positive (0.92)
Sentence 2: "But stressed about deadlines" → 😔 Slightly Negative (-0.45)
Sentence 3: "Overall positive" → 🙂 Slightly Positive (0.38)

Statistics:
- Average Polarity: 0.28 (Slightly Positive)
- Sentiment Distribution: {Positive: 42%, Neutral: 38%, Negative: 20%}
- Wellness Signals: [stress, anxiety]
- Recommendations: [Consider stress management, breathing exercises]
```

**API Usage**:
```javascript
// Upload PDF
const formData = new FormData();
formData.append('file', pdfFile);

fetch('/api/pdf/upload', {
  method: 'POST',
  body: formData
})
.then(r => r.json())
.then(data => {
  console.log(data.recommendations);
});
```

---

### 3. WELLNESS GUIDANCE 💚

**AI-Generated Personalized Guidance** (requires Ollama):

```javascript
POST /api/wellness/guidance
{
  "analysis": {...},
  "context": "work pressure",
  "focus": "stress_management"
}

// Response from local LLM:
{
  "guidance": "Your stress is real. Here are three evidence-based approaches..."
}
```

---

### 4. COMMUNICATION IMPROVEMENT 🎯

**Get Suggestions to Improve Tone**:

```javascript
// Harsh version
Input: "This is stupid and useless"
Output Suggestion: "I have concerns about the effectiveness of this approach"

// Works for any channel (LinkedIn, Twitter, Instagram, etc.)
```

---

### 5. KNOWLEDGE BASE SEARCH 🔍

**Search 70+ Wellness Knowledge Chunks**:

```javascript
GET /api/knowledge/search?q=anxiety+management

// Returns relevant snippets from local knowledge base
// No internet required - all local!
```

---

## 🔧 SYSTEM ARCHITECTURE

### Sentiment Scoring Algorithm

```
Final Score = 
  (0.35 × Transformer) +
  (0.25 × VADER) +
  (0.20 × TextBlob) +
  (0.10 × Emoji Sentiment) +
  (0.10 × Intensity Modifiers)

Result: Score in range [-1.0, 1.0]
```

### Sentiment Categories
- **Highly Positive** (0.75 to 1.0): Strong enthusiasm, joy, motivation
- **Slightly Positive** (0.25 to 0.75): Mild optimism, contentment
- **Neutral** (-0.25 to 0.25): Informational, balanced
- **Slightly Negative** (-0.75 to -0.25): Mild stress, frustration
- **Highly Negative** (-1.0 to -0.75): Toxic, aggressive, breakdown
- **Mixed Emotion**: Contradictory emotions detected

---

## 📊 API REFERENCE

### Text Analysis
```
POST /api/analyze
Body: {
  "text": "Your text here",
  "channel": "general|Instagram|LinkedIn|Twitter|YouTube",
  "personality": "friendly_ai|supportive_coach|professional_analyst|wellness_guide|motivational_mentor"
}
```

### PDF Upload
```
POST /api/pdf/upload
Body: FormData with file field

Response: {
  "analysis_id": 1,
  "total_sentences": 47,
  "statistics": {...},
  "recommendations": [...]
}
```

### PDF History
```
GET /api/pdf/history
Response: List of previous PDF analyses
```

### Get PDF Details
```
GET /api/pdf/analysis/<analysis_id>
Response: Full analysis with sentence-level data
```

### Wellness Guidance
```
POST /api/wellness/guidance
Body: {
  "analysis": {...},
  "context": "optional context",
  "focus": "general"
}
Response: AI-generated wellness advice
```

### Communication Improvement
```
POST /api/communication/improve
Body: {
  "text": "Your message",
  "channel": "general",
  "tone": "professional|warm|empathetic"
}
Response: Improved version of your message
```

### Knowledge Search
```
GET /api/knowledge/search?q=<query>&k=<num_results>
Response: Relevant knowledge chunks
```

### System Health
```
GET /api/health
Response: {
  "status": "ok",
  "ollama_available": bool,
  "rag_pipeline": {...}
}
```

### Ollama Status
```
GET /api/ollama/status
Response: {
  "available": bool,
  "current_model": "qwen2.5:7b",
  "recommended_models": {...}
}
```

---

## ⚡ PERFORMANCE TIPS

### For Faster Analysis
1. **Warmup**: Run first analysis (models download ~1-2 min)
2. **Batch Processing**: Analyze multiple texts in sequence
3. **Use CPU Mode**: All models run on CPU (optimized)
4. **Monitor Memory**: Watch for memory spikes on long PDFs

### For Better Results
1. **Use Specific Channels**: Select correct social media context
2. **Choose Right Personality**: Match to your use case
3. **Provide Context**: RAG performs better with longer texts
4. **Upload Clean PDFs**: Better text extraction = better analysis

---

## 🐛 TROUBLESHOOTING

| Issue | Solution |
|-------|----------|
| "Could not load transformer model" | First run downloads ~800MB. Wait 1-2 minutes |
| Ollama connection refused | Install Ollama or disable for rule-based responses |
| High memory on PDF analysis | Process smaller PDFs or increase chunk size |
| Slow responses | First request is slower. Subsequent requests are fast |
| Port 5000 in use | Change port: `flask run --port 5001` |

---

## 📈 IMPROVEMENT TRACKING

**Track emotional patterns over time**:
- Analyze texts regularly
- View `/dashboard` for statistics
- Export reports in PDF format
- Monitor wellness signal trends

---

## 🔐 PRIVACY & SECURITY

✅ **All processing is local** - No data leaves your computer
✅ **No API keys required** (except optional Google Generative AI)
✅ **SQLite database** - All data stays on device
✅ **Open source** - Full transparency on what's running

---

## 🚀 ADVANCED CONFIGURATIONS

### Change Ollama Model
```python
# In app.py, modify:
ollama_engine = OllamaEngine(model_name="qwen2.5:7b")  # Change this
```

### Adjust Sentiment Weights
```python
# In models/advanced_sentiment_model.py
weights = {
    "transformer": 0.35,  # Increase for more accuracy
    "vader": 0.25,        # Increase for social media
    "textblob": 0.20,
    "emoji": 0.10,
    "intensity": 0.10,
}
```

### Custom Knowledge Base
1. Add `.txt` files to `/knowledge_base/`
2. Restart server
3. Knowledge automatically indexed via FAISS

---

## 📚 EXAMPLE USE CASES

### 1. Social Media Manager
Analyze Instagram captions for tone and engagement potential
```
Channel: "Instagram"
Personality: "friendly_ai"
```

### 2. HR Professional
Analyze employee feedback PDFs for wellness signals
```
Upload PDF → View wellness recommendations
```

### 3. Customer Support
Improve response tone to upset customers
```
Use: /api/communication/improve endpoint
```

### 4. Mental Health Researcher
Bulk analyze emotional patterns across documents
```
PDF Batch Analysis → Export statistics
```

---

## 🎓 LEARNING RESOURCES

- **VADER Sentiment**: Rule-based, great for social media
- **TextBlob**: Simple subjectivity analysis
- **Transformers**: SOTA sentiment via ROBERTA
- **FAISS**: Vector similarity search
- **Ollama**: Local LLM inference
- **Detoxify**: Toxicity classification

---

## 💡 NEXT LEVEL: CUSTOMIZATION

### Add Custom Emotions
Edit `EMOTION_LEXICON` in `models/advanced_sentiment_model.py`

### Add Custom Knowledge
Add `.txt` files to `/knowledge_base/` directory

### Fine-tune Models
Use `models/` structure to add custom adapters

### Deploy to Production
Use Gunicorn: `gunicorn app:app`

---

## ✨ FINAL NOTES

This system represents **state-of-the-art emotional intelligence** in a lightweight, local-first package. It:

- ✅ Understands context better than basic sentiment analysis
- ✅ Detects nuanced emotions like mixed feelings
- ✅ Provides wellness recommendations automatically
- ✅ Works entirely on your local machine
- ✅ Requires no internet connection after setup
- ✅ Processes sensitive data privately
- ✅ Runs efficiently on standard hardware

**You now have a professional-grade emotional intelligence platform!** 🌟

---

## 🤝 SUPPORT

For issues:
1. Check `/api/health` endpoint
2. Review terminal output for errors
3. Check model download status in logs
4. Verify system requirements (8GB RAM minimum recommended)

**Happy analyzing!** 💚
