from flask import Blueprint, current_app, jsonify, request, send_file, session
from werkzeug.utils import secure_filename
from pathlib import Path
import os

from utils.reports import create_pdf_report


api = Blueprint("api", __name__, url_prefix="/api")

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def current_user_id():
    return session.get("user_id")


def services():
    return current_app.config["SERVICES"]


def normalize_analysis(analysis, text="", channel="general"):
    """Return the frontend-compatible shape while preserving advanced metadata."""
    if isinstance(analysis.get("sentiment"), str) and "dominant_emotion" in analysis:
        analysis.setdefault("text", text)
        analysis.setdefault("channel", channel)
        return analysis

    sentiment = analysis.get("sentiment", {}) if isinstance(analysis, dict) else {}
    polarity = float(sentiment.get("polarity", 0) or 0)
    label = sentiment.get("label", "Neutral")
    if "Positive" in label:
        simple_label = "Positive"
    elif "Negative" in label:
        simple_label = "Negative"
    elif "Mixed" in label:
        simple_label = "Mixed Emotion"
    else:
        simple_label = "Neutral"

    detected = analysis.get("detected_emotions", []) or []
    emotion_scores = analysis.get("emotion_scores", {}) or {}
    emotions = []
    for name, score in sorted(emotion_scores.items(), key=lambda item: item[1], reverse=True):
        emotions.append({"name": str(name).title(), "score": round(float(score), 3)})
    for name in detected:
        if not any(item["name"].lower() == str(name).lower() for item in emotions):
            emotions.append({"name": str(name).title(), "score": 0.72})
    if not emotions:
        emotions.append({"name": "Neutral", "score": 0.45})

    toxicity_raw = analysis.get("toxicity", {}) or {}
    toxicity_score = float(toxicity_raw.get("toxicity", 0) or toxicity_raw.get("score", 0) or 0)
    toxicity = {
        "score": round(toxicity_score, 3),
        "label": "High Risk" if toxicity_score >= 0.55 else "Watch" if toxicity_score >= 0.25 else "Low Risk",
        "matches": [key for key, value in toxicity_raw.items() if isinstance(value, (int, float)) and value >= 0.25],
        "breakdown": toxicity_raw,
        "cyberbullying_signal": toxicity_score >= 0.35,
    }

    intensity = min(1.0, max(0.08, abs(polarity) + toxicity_score * 0.4 + emotions[0].get("score", 0) * 0.35))
    tone_color = sentiment.get("color") or ("#37d99e" if polarity >= 0.18 else "#ff557a" if polarity <= -0.18 else "#6ab7ff")
    suggestions = [analysis.get("dynamic_suggestion", "")] if analysis.get("dynamic_suggestion") else []
    if not suggestions:
        suggestions = ["Emotion intelligence analysis complete. Review the guidance and dashboard trends."]

    return {
        "text": text,
        "channel": channel,
        "sentiment": simple_label,
        "sentiment_emoji": sentiment.get("emoji", "😐"),
        "polarity": round(polarity, 3),
        "subjectivity": min(1.0, max(0.0, intensity)),
        "intensity": round(intensity, 3),
        "dominant_emotion": emotions[0],
        "secondary_emotion": emotions[1] if len(emotions) > 1 else None,
        "emotion_emoji": sentiment.get("emoji", "😐"),
        "confidence": round(float(sentiment.get("confidence", 0.75) or 0.75) * 100) if float(sentiment.get("confidence", 0.75) or 0.75) <= 1 else round(float(sentiment.get("confidence", 75))),
        "emotions": emotions[:6],
        "toxicity": toxicity,
        "wellness_flags": [str(item).replace("_", " ").title() for item in analysis.get("wellness_signals", [])],
        "suggestions": suggestions,
        "reasoning": f"{label} | Polarity {polarity:.2f} | Top emotion {emotions[0]['name']} | Toxicity {toxicity['label']}",
        "ai_backends": {
            "sentiment": "Advanced hybrid VADER/TextBlob/Transformer fallback",
            "emotion": "HuggingFace emotion model when installed",
            "toxicity": "Detoxify when installed",
        },
        "tone_color": tone_color,
        "reading_signal": "Dense" if len(text.split()) > 28 else "Clear",
        "advanced": analysis,
    }


@api.get("/health")
def health():
    svc = services()
    ollama_status = svc["ollama"].is_ollama_running() if svc.get("ollama") else False
    rag_stats = svc["rag"].get_stats() if hasattr(svc["rag"], "get_stats") else {}
    
    return jsonify({
        "status": "ok",
        "ollama_available": ollama_status,
        "rag_pipeline": rag_stats,
    })


@api.post("/analyze")
def analyze():
    payload = request.get_json(force=True)
    text = payload.get("text", "")
    channel = payload.get("channel", "general")
    if not text.strip():
        return jsonify({"error": "Text is required"}), 400

    svc = services()
    raw_result = svc["analyzer"].analyze(text, channel=channel)
    result = normalize_analysis(raw_result, text=text, channel=channel)
    result["id"] = svc["db"].save_analysis(result, user_id=current_user_id())
    personality = payload.get("personality", "friendly_ai")
    guidance = svc["rag"].generate_response(
        text, 
        analysis=raw_result,
        history=svc["db"].chat_history(current_user_id()),
        personality=personality
    )
    result["ai_guidance"] = guidance
    
    # Clean result for JSON serialization - remove non-serializable objects
    clean_result = {}
    for key, val in result.items():
        try:
            # Test if value is JSON serializable
            import json
            json.dumps(val)
            clean_result[key] = val
        except (TypeError, ValueError):
            # Skip non-serializable values
            if isinstance(val, dict):
                clean_result[key] = {k: v for k, v in val.items() if not callable(v)}
            elif isinstance(val, list):
                clean_result[key] = [v for v in val if not callable(v)]
            else:
                clean_result[key] = str(val)
    
    return jsonify(clean_result)


@api.get("/history")
def history():
    db = services()["db"]
    return jsonify({
        "items": db.history(user_id=current_user_id()),
        "aggregate": db.aggregate(user_id=current_user_id()),
    })


@api.post("/chat")
def chat():
    payload = request.get_json(force=True)
    message = payload.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is required"}), 400

    svc = services()
    personality = payload.get("personality", "friendly_ai")
    raw_analysis = svc["analyzer"].analyze(message, channel="assistant")
    analysis = normalize_analysis(raw_analysis, text=message, channel="assistant")
    svc["db"].save_chat("user", message, user_id=current_user_id())
    response = svc["rag"].generate_response(
        message, 
        analysis=raw_analysis,
        history=svc["db"].chat_history(current_user_id()),
        personality=personality
    )
    svc["db"].save_chat("assistant", response["response"], user_id=current_user_id())
    return jsonify({"analysis": analysis, **response})


@api.post("/report")
def report():
    payload = request.get_json(force=True)
    text = payload.get("text", "")
    channel = payload.get("channel", "general")
    personality = payload.get("personality", "friendly_ai")
    if not text.strip():
        return jsonify({"error": "Text is required"}), 400

    svc = services()
    raw_analysis = svc["analyzer"].analyze(text, channel=channel)
    analysis = normalize_analysis(raw_analysis, text=text, channel=channel)
    analysis["id"] = svc["db"].save_analysis(analysis, user_id=current_user_id())
    guidance = svc["rag"].generate_response(
        text, 
        analysis=raw_analysis,
        history=svc["db"].chat_history(current_user_id()),
        personality=personality
    )
    path = create_pdf_report(current_app.config["REPORT_DIR"], analysis, guidance["response"])
    return send_file(path, as_attachment=True)


# ============= PDF ANALYSIS ROUTES =============

@api.post("/pdf/upload")
def pdf_upload():
    """Upload and analyze PDF file"""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files allowed"}), 400
    
    try:
        svc = services()
        upload_dir = current_app.config["UPLOAD_DIR"]
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = upload_dir / filename
        file.save(filepath)
        
        # Analyze PDF
        pdf_analyzer = svc["pdf_analyzer"]
        analysis = pdf_analyzer.analyze_pdf(str(filepath))
        
        # Save analysis to database
        analysis_id = svc["db"].save_pdf_analysis(
            analysis,
            user_id=current_user_id()
        )
        
        return jsonify({
            "success": True,
            "analysis_id": analysis_id,
            "filename": filename,
            "total_sentences": analysis["total_sentences"],
            "statistics": analysis["statistics"],
            "recommendations": analysis["recommendations"],
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.get("/pdf/analysis/<analysis_id>")
def pdf_analysis_detail(analysis_id):
    """Get detailed PDF analysis"""
    try:
        svc = services()
        analysis = svc["db"].get_pdf_analysis(analysis_id, user_id=current_user_id())
        
        if not analysis:
            return jsonify({"error": "Analysis not found"}), 404
        
        return jsonify(analysis)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.get("/pdf/history")
def pdf_history():
    """Get user's PDF analysis history"""
    try:
        svc = services()
        history = svc["db"].get_pdf_history(user_id=current_user_id())
        return jsonify({"items": history})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============= WELLNESS & RECOMMENDATIONS =============

@api.post("/wellness/guidance")
def wellness_guidance():
    """Generate personalized wellness guidance"""
    payload = request.get_json(force=True)
    analysis = payload.get("analysis", {})
    context = payload.get("context", "")
    
    if not analysis:
        return jsonify({"error": "Analysis data required"}), 400
    
    try:
        svc = services()
        guidance = svc["ollama"].generate_wellness_guidance(
            analysis,
            context=context,
            wellness_focus=payload.get("focus", "general")
        )
        
        return jsonify({
            "guidance": guidance,
            "ollama_available": svc["ollama"].is_available,
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.post("/communication/improve")
def improve_communication():
    """Get suggestions to improve communication tone"""
    payload = request.get_json(force=True)
    text = payload.get("text", "")
    
    if not text.strip():
        return jsonify({"error": "Text required"}), 400
    
    try:
        svc = services()
        suggestion = svc["ollama"].generate_communication_suggestion(
            text,
            channel=payload.get("channel", "general"),
            tone_improvement=payload.get("tone", "balanced")
        )
        
        return jsonify({
            "original": text,
            "suggestion": suggestion,
            "ollama_available": svc["ollama"].is_available,
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============= KNOWLEDGE BASE & RAG =============

@api.get("/knowledge/search")
def search_knowledge():
    """Search knowledge base"""
    query = request.args.get("q", "")
    
    if not query:
        return jsonify({"error": "Query required"}), 400
    
    try:
        svc = services()
        results = svc["rag"].search_knowledge(query, k=5)
        return jsonify({"results": results})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.get("/rag/stats")
def rag_stats():
    """Get RAG pipeline statistics"""
    try:
        svc = services()
        stats = svc["rag"].get_stats() if hasattr(svc["rag"], "get_stats") else {}
        return jsonify(stats)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============= OLLAMA & LLM =============

@api.get("/ollama/status")
def ollama_status():
    """Check Ollama availability and recommended models"""
    try:
        svc = services()
        ollama = svc["ollama"]
        
        return jsonify({
            "available": ollama.is_available,
            "is_running": ollama.is_ollama_running(),
            "current_model": ollama.model_name,
            "recommended_models": ollama.get_recommended_models(),
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============= AUTHENTICATION =============

@api.post("/signup")
def signup():
    payload = request.get_json(force=True)
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip()
    password = payload.get("password", "")
    if not name or not email or len(password) < 6:
        return jsonify({"error": "Name, email, and a 6+ character password are required"}), 400
    try:
        user_id = services()["db"].create_user(name, email, password)
    except Exception:
        return jsonify({"error": "That email is already registered"}), 409
    session["user_id"] = user_id
    session["user_name"] = name
    return jsonify({"ok": True, "name": name})


@api.post("/login")
def login():
    payload = request.get_json(force=True)
    user = services()["db"].verify_user(payload.get("email", ""), payload.get("password", ""))
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return jsonify({"ok": True, "name": user["name"]})


@api.post("/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})

