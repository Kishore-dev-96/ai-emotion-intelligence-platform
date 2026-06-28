# 🚀 Deployment Guide

Complete instructions for deploying EmotionIQ AI Emotion Intelligence Platform to production.

---

## Prerequisites

- Python 3.11+
- Git
- Deployment account (Render, Heroku, PythonAnywhere, etc.)
- Optional: Docker installed for containerized deployment

---

## Environment Variables

Create `.env` file with:

```bash
# === REQUIRED ===
SECRET_KEY=your-super-secret-key-generate-with-secrets.token_urlsafe(32)
GEMINI_API_KEY=your-google-ai-studio-api-key

# === SERVER ===
FLASK_ENV=production
DEBUG=False
PORT=5000

# === LLM (Optional) ===
GEMINI_MODEL=gemini-1.5-flash
LLM_PROVIDER=gemini              # or "ollama" for local
OLLAMA_URL=http://127.0.0.1:11434

# === FEATURES ===
USE_FAISS=true
USE_TRANSFORMERS=true
USE_DETOXIFY=true
```

### Generate Secure Secret Key

```python
import secrets
print(secrets.token_urlsafe(32))
```

---

## Deployment Platforms

### 1. Render (Recommended - Free Tier Available)

#### Setup

1. **Create Account:** https://render.com

2. **Connect Repository:**
   - Fork repository to GitHub
   - Connect in Render dashboard
   - Select repository

3. **Create New Web Service:**
   - Name: `emotioniq`
   - Environment: `Python 3.11`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app --workers 4 --timeout 120`

4. **Environment Variables:**
   - Add all variables from `.env`
   - Critical: `GEMINI_API_KEY`, `SECRET_KEY`

5. **Deploy:**
   - Click Deploy
   - Auto-deploys on git push

#### Scaling

- **Free tier:** Spins down after 15 min inactivity, cold starts possible
- **Paid:** Always-on, better performance, auto-scaling

#### Example Output
```
Render URL: https://emotioniq-<random>.onrender.com
```

---

### 2. Heroku (Free Tier Deprecated - Paid Only)

#### Setup

1. **Install CLI:**
   ```bash
   npm install -g heroku
   heroku login
   ```

2. **Create App:**
   ```bash
   heroku create emotioniq-app
   ```

3. **Set Variables:**
   ```bash
   heroku config:set GEMINI_API_KEY=your-key
   heroku config:set SECRET_KEY=your-secret
   ```

4. **Create Procfile:**
   ```
   web: gunicorn app:app --workers 4 --timeout 120
   ```

5. **Deploy:**
   ```bash
   git push heroku main
   ```

---

### 3. PythonAnywhere (Easy for Beginners)

1. **Create Account:** https://pythonanywhere.com
2. **Upload Files:** Via web interface or git
3. **Setup Virtual Environment**
4. **Configure Web App:** Point to `app.py`
5. **Set Environment Variables** in web app settings
6. **Deploy:** Enable web app

---

### 4. AWS (Elastic Beanstalk)

#### Setup

```bash
# Install CLI
pip install awsebcli-ce

# Create Elastic Beanstalk app
eb init -p python-3.11 emotioniq

# Create environment
eb create emotioniq-prod

# Set environment variables
eb setenv GEMINI_API_KEY=your-key SECRET_KEY=your-secret

# Deploy
eb deploy

# View logs
eb logs
```

---

### 5. Google Cloud Run (Container-Based)

#### Setup

```bash
# Authenticate
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Build and push image
gcloud run deploy emotioniq \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your-key,SECRET_KEY=your-secret
```

---

### 6. Docker (Any Platform)

#### Build Locally

```bash
# Build image
docker build -t emotioniq:latest .

# Run locally
docker run -p 5000:5000 \
  -e GEMINI_API_KEY=your-key \
  -e SECRET_KEY=your-secret \
  emotioniq:latest

# Visit http://localhost:5000
```

#### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p reports vector_store

# Expose port
EXPOSE 5000

# Run with Gunicorn
CMD ["gunicorn", "app:app", "--workers", "4", "--bind", "0.0.0.0:5000", "--timeout", "120"]
```

---

## Performance Optimization

### 1. Database

**SQLite (Current)** - Good for:
- Small to medium user bases (<100 concurrent)
- Development & testing
- Single-server deployments

**Upgrade to PostgreSQL** - For:
- Large scale deployments
- Multiple servers
- Better concurrency

Change in `utils/database.py`:
```python
# Instead of SQLite
from sqlalchemy import create_engine
engine = create_engine('postgresql://user:pass@localhost/emotioniq')
```

### 2. Caching

Add Redis caching:
```bash
pip install redis flask-caching
```

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/history')
@cache.cached(timeout=300)
def history():
    # Cached for 5 minutes
    ...
```

### 3. Model Optimization

**Quantization:**
```bash
pip install onnxruntime-web
```

Convert models to ONNX for faster inference.

**Model Serving:**
Consider separate inference server (TorchServe, TensorFlow Serving).

### 4. CDN for Static Assets

Use Cloudflare, AWS CloudFront, or similar:
```html
<link rel="stylesheet" href="https://cdn.example.com/css/styles.css">
```

### 5. Rate Limiting

```bash
pip install Flask-Limiter
```

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.remote_addr,
    default_limits=["200 per day", "50 per hour"]
)

@api.post("/analyze")
@limiter.limit("10 per minute")
def analyze():
    ...
```

---

## Monitoring & Logging

### Application Monitoring

**Sentry (Error Tracking)**
```bash
pip install sentry-sdk
```

```python
import sentry_sdk
sentry_sdk.init("https://YOUR_KEY@sentry.io/PROJECT_ID")
```

**New Relic**
```bash
pip install newrelic
NEW_RELIC_CONFIG_FILE=newrelic.ini newrelic-admin run-program gunicorn app:app
```

### Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Database Backups

**Automated Backups (SQLite):**
```bash
# Cron job (daily at 2 AM)
0 2 * * * cp /app/database.db /backups/database-$(date +\%Y\%m\%d).db
```

---

## SSL/HTTPS

### Let's Encrypt (Free)

Most platforms (Render, Heroku) auto-provision SSL.

For self-hosted:
```bash
# Using Certbot
certbot certonly --standalone -d yourdomain.com
```

Then configure nginx/Apache to use certificate.

---

## Security Checklist

- [ ] Set `SECRET_KEY` to strong random value
- [ ] Set `DEBUG=False` in production
- [ ] Use HTTPS only (redirect HTTP to HTTPS)
- [ ] Enable CORS restrictions
- [ ] Implement rate limiting
- [ ] Regular security audits
- [ ] Update dependencies monthly: `pip list --outdated`
- [ ] Monitor error logs for suspicious activity
- [ ] Use strong database password
- [ ] Enable API authentication if needed
- [ ] Add WAF (Web Application Firewall)

---

## Scaling Strategy

### Stage 1: Single Server (Current)
- Render free tier or similar
- SQLite database
- No caching
- Good for: MVP, demos, <100 users

### Stage 2: Optimized Single Server
- Paid tier with more resources
- Redis caching
- PostgreSQL database
- CDN for static assets
- Good for: 100-1000 users

### Stage 3: Multiple Servers
- Load balancer (nginx, HAProxy)
- PostgreSQL with replication
- Separate cache/session server
- Separate model serving
- Good for: 1000+ users

### Stage 4: Distributed Architecture
- Kubernetes orchestration
- Microservices (API, models, cache, DB)
- Message queue (Celery + RabbitMQ)
- Auto-scaling
- Good for: Enterprise scale

---

## Troubleshooting Deployments

### Issue: App crashes on startup

**Check logs:**
```bash
# Render
# View in dashboard or via CLI

# Heroku
heroku logs --tail

# Local Docker
docker logs <container_id>
```

**Common causes:**
- Missing environment variable
- Incompatible Python version
- Missing dependency
- Database connection error

### Issue: Models taking too long to load

**Solution:** Pre-warm models on startup
```python
# In app.py, after create_app()
if __name__ == '__main__':
    app = create_app()
    # Models load on startup
    print("Models warming up...")
    services()["analyzer"].analyze("test", channel="general")
    print("Ready!")
    app.run()
```

### Issue: Out of memory errors

**Solutions:**
- Use lite mode: `pip install -r requirements-lite.txt`
- Increase server RAM
- Implement model quantization
- Use model serving separate from API

### Issue: Slow API responses

**Solutions:**
- Enable Redis caching
- Optimize database queries
- Move heavy processing to background tasks
- Use GPU for inference
- Check third-party API latency

---

## Maintenance

### Weekly
- Monitor error logs
- Check resource usage
- Verify backups

### Monthly
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Security patches
- Performance review

### Quarterly
- Security audit
- Database optimization
- Architecture review
- Capacity planning

---

## Cost Estimation

| Platform | Free Tier | Hobby Tier | Production |
|----------|-----------|-----------|-----------|
| Render | $0 (limited) | $7/mo | $25+/mo |
| Heroku | None | $7-14/mo | $50+/mo |
| AWS | $0.05-0.12/req | $0.40/GB/mo | Varies |
| Google Cloud Run | $0.40M free calls | $0.40/M calls | Varies |
| PythonAnywhere | $5/mo | $5-50/mo | Custom |

**Typical monthly cost:** $10-30 for small-medium projects.

---

## Post-Deployment

### Monitor
- Check real-time logs daily
- Set up alerts for errors
- Monitor API response times

### Iterate
- Gather user feedback
- Analyze usage patterns
- Optimize based on data

### Scale
- When approaching limits, upgrade tier
- Add caching/CDN as needed
- Consider distributed architecture

---

## Support & Resources

- **Render Docs:** https://render.com/docs
- **Heroku Docs:** https://devcenter.heroku.com/
- **AWS Documentation:** https://docs.aws.amazon.com/
- **Docker Docs:** https://docs.docker.com/
- **Flask Deployment:** https://flask.palletsprojects.com/en/latest/deploying/

---

**Happy deploying! 🚀**

For questions or issues, refer to platform-specific documentation or contact support.
