# 🎯 QUICK COMMAND REFERENCE

## 🚀 GET STARTED IN 60 SECONDS

### 1. Start the Server (10 seconds)
```bash
cd emotion-intelligence-platform
python app.py
```
**Result:** http://127.0.0.1:5000 is live ✅

### 2. Check System Health (5 seconds)
```bash
curl http://127.0.0.1:5000/api/health
```
**Result:** All systems operational ✅

### 3. Run Tests (10 seconds)
```bash
python test_advanced_model.py
```
**Result:** All tests passing ✅

### 4. Open in Browser (5 seconds)
```
http://127.0.0.1:5000
```
**Result:** Homepage loading ✅

---

## 📊 API QUICK COMMANDS

### Analyze Text
```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I feel stressed but hopeful",
    "channel": "general",
    "personality": "supportive"
  }'
```

### Get Wellness Guidance
```bash
curl -X POST http://127.0.0.1:5000/api/wellness/guidance \
  -H "Content-Type: application/json" \
  -d '{"analysis": {}}'
```

### Search Knowledge Base
```bash
curl "http://127.0.0.1:5000/api/knowledge/search?q=stress&k=5"
```

### Check Ollama Status
```bash
curl http://127.0.0.1:5000/api/ollama/status
```

### Get RAG Statistics
```bash
curl http://127.0.0.1:5000/api/rag/stats
```

---

## 📁 DOCUMENTATION INDEX

```
📖 Start Here
  → QUICK_REFERENCE.md (overview + examples)
  → SETUP_GUIDE.md (installation)

🧠 Learn Features  
  → ADVANCED_UPGRADE_SUMMARY.md (what's new)
  → STATUS_REPORT.md (comprehensive)

🔧 Technical Details
  → IMPLEMENTATION_COMPLETE.md (deep dive)
  → PROJECT_INDEX.md (complete reference)

✅ Verify
  → COMPLETION_CHECKLIST.md (verification)
  → PROJECT_MANIFEST.md (deliverables)
```

---

## 🔧 COMMON CONFIGURATION COMMANDS

### Install Optional Dependencies
```bash
# Install all dependencies
pip install -r requirements.txt

# Or just lite version
pip install -r requirements-lite.txt
```

### Download LLM Models (Optional)
```bash
# Install Ollama first from https://ollama.ai
# Then pull models:
ollama pull qwen2.5:7b
ollama pull mistral
ollama pull phi3
```

### Run on Different Port
```bash
flask run --port 5001
```

### Run with Gunicorn (Production)
```bash
gunicorn app:app --workers 4 --bind 0.0.0.0:5000
```

### Enable Debug Logging
```bash
FLASK_ENV=development python app.py
```

---

## 🧪 TESTING COMMANDS

### Run All Tests
```bash
python test_advanced_model.py
```

### Test Specific Feature
```python
from test_advanced_model import *
# Then run individual tests
```

### Performance Benchmark
```bash
# Included in test_advanced_model.py
# Shows timing for each operation
```

---

## 🗄️ DATABASE COMMANDS

### Initialize Database
```bash
# Automatic on first run
# Or manually in Python:
from utils.database import Database
db = Database()
```

### Clear All Data
```python
import os
os.remove('database.db')  # Recreates on next run
```

### Export Analysis
```python
from utils.database import Database
db = Database()
analyses = db.get_all_analyses()
# Save to JSON/CSV as needed
```

---

## 📚 MODEL CUSTOMIZATION COMMANDS

### Change Sentiment Weights
```python
# Edit models/advanced_sentiment_model.py
# Line: _calculate_dynamic_weighted_score()
# Modify:
# transformer_weight = 0.35  # change this
# vader_weight = 0.25        # or this
# etc.
```

### Add Custom Emotions
```python
# Edit models/advanced_sentiment_model.py
# Add to EMOTION_LEXICON dict:
# "your_emotion": {"keywords": [...], "weight": 0.8}
```

### Extend Knowledge Base
```bash
# 1. Create file in knowledge_base/
echo "Your content here" > knowledge_base/custom_topic.txt

# 2. Restart server
# 3. System auto-indexes with FAISS
```

### Change LLM Model
```python
# Edit app.py
# Change:
# ollama_engine = OllamaEngine(model_name="qwen2.5:7b")
# To:
# ollama_engine = OllamaEngine(model_name="mistral")
```

---

## 🐛 TROUBLESHOOTING COMMANDS

### Check Python Version
```bash
python --version
# Should be 3.9 or higher
```

### Verify Dependencies
```bash
pip list | grep -E "flask|transformers|faiss|pdfplumber"
# Should show all packages
```

### Check Port Availability
```bash
# Windows
netstat -ano | findstr :5000

# Mac/Linux
lsof -i :5000
```

### Monitor Memory Usage
```bash
# While server is running
python -c "import psutil; print(psutil.virtual_memory())"
```

### Check Model Downloads
```bash
# VADER (small, auto-downloaded)
# ROBERTA (~800MB, downloads on first use)
# Emotion model (~300MB, downloads on first use)
# Check ~/.cache/huggingface/
```

---

## 📊 PERFORMANCE MONITORING

### Check Response Time
```bash
time curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "test"}'
```

### Monitor CPU Usage
```bash
# Windows PowerShell
Get-Process python | Select ProcessName, CPU, Memory

# Linux/Mac
top -p $(pgrep -f "python app.py")
```

### Monitor Memory
```bash
# While running, in separate terminal
watch 'curl http://127.0.0.1:5000/api/health | jq'
```

---

## 🔐 SECURITY COMMANDS

### Generate Secret Key
```python
import secrets
print(secrets.token_urlsafe(32))
```

### Set Environment Variables (Windows)
```powershell
$env:FLASK_ENV = "production"
$env:SECRET_KEY = "your-secret-key"
```

### Set Environment Variables (Mac/Linux)
```bash
export FLASK_ENV=production
export SECRET_KEY=your-secret-key
```

---

## 📦 DEPLOYMENT COMMANDS

### Package for Distribution
```bash
pip freeze > requirements.txt
tar -czf emotion-platform.tar.gz emotion-intelligence-platform/
```

### Docker Build (if needed)
```bash
docker build -t emotion-ai:latest .
docker run -p 5000:5000 emotion-ai:latest
```

### Backup Data
```bash
cp database.db database.db.backup
cp -r vector_store vector_store.backup
```

---

## 🎯 WORKFLOW COMMANDS

### Development Workflow
```bash
# 1. Start server
python app.py

# 2. In another terminal, run tests
python test_advanced_model.py

# 3. Test API
curl http://127.0.0.1:5000/api/health

# 4. Open browser
# http://127.0.0.1:5000
```

### Production Workflow
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Pull LLM models
ollama pull qwen2.5:7b

# 3. Start with Gunicorn
gunicorn app:app --workers 4

# 4. Configure reverse proxy (nginx)
# nginx.conf setup...

# 5. Enable SSL/HTTPS
# Let's Encrypt setup...
```

### Debugging Workflow
```bash
# 1. Enable debug logging
FLASK_ENV=development python app.py

# 2. Check logs
tail -f app.log

# 3. Test endpoints individually
curl http://127.0.0.1:5000/api/health
curl http://127.0.0.1:5000/api/ollama/status

# 4. Review database
sqlite3 database.db
```

---

## 📈 SCALING COMMANDS

### Monitor Concurrent Requests
```bash
# Use Apache Bench
ab -n 100 -c 10 http://127.0.0.1:5000/api/health
```

### Scale with Multiple Workers
```bash
# 4 workers (adjust based on CPU cores)
gunicorn app:app --workers 4 --worker-class sync

# 2 sync + 2 async workers
gunicorn app:app --workers 4 --worker-class gthread
```

### Load Balancing Setup
```bash
# nginx configuration for round-robin
upstream emotion_servers {
  server 127.0.0.1:5000;
  server 127.0.0.1:5001;
  server 127.0.0.1:5002;
}
```

---

## 🎓 QUICK FEATURE TESTS

### Test Mixed Emotion Detection
```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel stressed but hopeful about the future"}'
```

### Test PDF Analysis
```bash
# Requires frontend or direct API
# POST /api/pdf/upload with file
```

### Test Knowledge Search
```bash
curl "http://127.0.0.1:5000/api/knowledge/search?q=stress"
```

### Test Wellness Guidance
```bash
curl -X POST http://127.0.0.1:5000/api/wellness/guidance \
  -H "Content-Type: application/json" \
  -d '{"analysis": {"sentiment": {"polarity": -0.5}}}'
```

### Test Communication Improvement
```bash
curl -X POST http://127.0.0.1:5000/api/communication/improve \
  -H "Content-Type: application/json" \
  -d '{"text": "This is terrible", "channel": "linkedin"}'
```

---

## 📞 QUICK HELP

### View All Endpoints
```bash
curl http://127.0.0.1:5000/api/health | jq .
# Shows system status and available services
```

### View RAG Statistics
```bash
curl http://127.0.0.1:5000/api/rag/stats | jq .
# Shows knowledge chunks loaded
```

### Check Ollama Status
```bash
curl http://127.0.0.1:5000/api/ollama/status | jq .
# Shows LLM availability
```

---

## ⚡ PRO TIPS

1. **First Run is Slow**: Models download (~800MB). Subsequent runs are fast.

2. **Keep Server Running**: Easier than restarting for multiple tests.

3. **Test with curl First**: Before integrating with frontend.

4. **Monitor Resources**: High PDF processing? Check memory usage.

5. **Ollama Optional**: System works without it (rule-based fallback).

6. **Read Docs**: QUICK_REFERENCE.md has more examples.

7. **Customize Knowledge**: Add .txt files to knowledge_base/

8. **Adjust Weights**: Fine-tune sentiment weights for your domain.

---

## 🚀 YOU'RE READY TO GO!

```
Start Now: python app.py
Visit:     http://127.0.0.1:5000
Test:      python test_advanced_model.py
Deploy:    gunicorn app:app
Learn:     Read QUICK_REFERENCE.md
```

**Everything you need is working right now!** ✅

---

*Quick, efficient, and ready to use.* 🎯
