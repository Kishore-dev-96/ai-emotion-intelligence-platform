# 🚀 Quick Setup Guide

Get EmotionIQ running in 5 minutes!

---

## **Option 1: Windows (Fastest - 2 Clicks)**

### Step 1
Double-click **`run.ps1`** or **`run.bat`**

### Step 2
Open browser: **http://localhost:5000**

Done! ✅

---

## **Option 2: PowerShell (With Full AI)**

### Full Mode (All pretrained models + Gemini)
```powershell
$env:FULL_AI="1"
.\run.ps1
```

### Lite Mode (Fast, works offline)
```powershell
.\run.ps1
```

Then: **http://localhost:5000**

---

## **Option 3: macOS / Linux Terminal**

### Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-lite.txt
python app.py
```

### Full AI Mode
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then: **http://127.0.0.1:5000**

---

## **Option 4: Manual Setup (Advanced)**

### 1. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
# Option A: Lite (Minimal, works anywhere)
pip install -r requirements-lite.txt

# Option B: Full (All AI features)
pip install -r requirements.txt
```

### 3. Configure (Optional)
Create `.env` file:
```
GEMINI_API_KEY=your-api-key-here
SECRET_KEY=any-random-string
```

Get free Gemini key: https://ai.google.dev/

### 4. Run
```bash
python app.py
```

### 5. Open Browser
Visit: **http://localhost:5000**

---

## **What You Get**

### Lite Mode ✅ (Quick)
- ✅ Real sentiment analysis
- ✅ Demo emotion detection
- ✅ Basic toxicity check
- ✅ Dashboard & charts
- ✅ PDF reports
- ✅ AI chatbot (local fallback)

### Full Mode 🚀 (Powerful)
- ✅ Advanced sentiment + VADER
- ✅ Pretrained emotion model (HuggingFace)
- ✅ Deep toxicity detection
- ✅ Semantic search (FAISS)
- ✅ Gemini AI responses
- ✅ Everything from Lite

---

## **First Time?**

### First Run Takes Longer
- Lite mode: 5-10 seconds
- Full mode: 30-60 seconds (downloads models)

This is **normal**. Models cache after first run.

### Try This Text
Paste into the analyzer:
```
I feel stressed and exhausted, but I'm still grateful for my team's support.
```

Watch the AI analyze in real-time! ✨

---

## **Troubleshooting**

| Problem | Solution |
|---------|----------|
| "Python not found" | Install from https://www.python.org (check "Add to PATH") |
| "pip not found" | Use `python -m pip` instead of `pip` |
| "Port 5000 in use" | Change in `app.py`: `port=5001` |
| "Models downloading" | Normal on first run, let it complete |
| "Slow analysis" | Use lite mode or enable GPU support |

---

## **Next Steps**

### Try Different Channels
Select from dropdown:
- General message
- LinkedIn post
- Instagram caption
- Twitter/X post
- YouTube comment

### Use Dashboard
Click **Dashboard** tab to see:
- Analytics charts
- Emotion distribution
- Historical trends

### Chat with AI
Click **Assistant** tab to have conversations about emotions and wellness.

### Download Report
Click **PDF** button after analysis.

---

## **Advanced Features**

### Gemini API Key (Optional)
Get better AI responses with:
1. Visit https://ai.google.dev/
2. Click "Get API Key"
3. Copy key
4. Create `.env` file with:
   ```
   GEMINI_API_KEY=your-key-here
   ```
5. Restart app

### Ollama (Local LLM)
For offline LLM without API:
1. Install https://ollama.ai/
2. Run: `ollama pull llama2`
3. Set in `.env`: `LLM_PROVIDER=ollama`

---

## **System Requirements**

| Requirement | Lite | Full |
|-------------|------|------|
| Python | 3.8+ | 3.11+ |
| RAM | 512MB | 4GB |
| Disk | 200MB | 3GB |
| Internet | No | Optional* |

*Only for model download (first run)

---

## **File Structure**

```
emotion-intelligence-platform/
├── app.py                 ← Main application
├── run.ps1, run.bat       ← Windows launchers
├── requirements.txt       ← Full dependencies
├── requirements-lite.txt  ← Minimal dependencies
├── .env.example           ← Configuration template
├── README.md              ← Full documentation
│
├── templates/             ← HTML pages
├── static/               ← CSS, JavaScript, images
├── models/               ← AI models
├── utils/                ← Helper functions
├── api/                  ← API endpoints
└── knowledge_base/       ← AI guidance content
```

---

## **Common Tasks**

### Change Port
Edit `app.py`, line ~95:
```python
app.run(host="127.0.0.1", port=8080, debug=True)
```

### Use Different Model
Edit `.env`:
```
GEMINI_MODEL=gemini-1.5-pro
```

### Store More Data
Database auto-grows. Check `database.db` for history.

---

## **Performance Tips**

1. **First run:** Let models download completely
2. **For speed:** Use lite mode
3. **For accuracy:** Use full mode with GPU
4. **For API:** Get Gemini key for better responses

---

## **Getting Help**

1. **Check README.md** - Full documentation
2. **Check DEPLOYMENT.md** - Production setup
3. **Review code comments** - Inline explanations
4. **Check `.env.example`** - Configuration reference

---

## **Ready to Deploy?**

See **DEPLOYMENT.md** for:
- Render deployment (free tier)
- Docker setup
- Production configuration
- Scaling strategies

---

## **Want to Contribute?**

This is a complete, production-ready project. Feel free to:
- Customize UI colors
- Add new analysis features
- Integrate with APIs
- Deploy and share

---

**🎉 You're all set!**

**Open http://localhost:5000 and start analyzing emotions!**
