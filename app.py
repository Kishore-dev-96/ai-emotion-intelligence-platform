import os
from pathlib import Path

from flask import Flask, render_template

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

from api import api
from models.advanced_sentiment_model import AdvancedSentimentModel
from models.rag_pipeline_improved import ImprovedRAGPipeline
from models.pdf_analyzer import PDFEmotionAnalyzer
from models.ollama_engine import OllamaEngine
from utils.database import Database


BASE_DIR = Path(__file__).resolve().parent


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-for-production")
    app.config["REPORT_DIR"] = BASE_DIR / "reports"
    app.config["UPLOAD_DIR"] = BASE_DIR / "uploaded_pdfs"
    app.config["UPLOAD_DIR"].mkdir(exist_ok=True)
    
    # Initialize advanced models
    db = Database(BASE_DIR / "database.db")
    sentiment_analyzer = AdvancedSentimentModel()
    
    # Initialize Ollama engine
    ollama_engine = OllamaEngine()
    
    # Initialize improved RAG pipeline
    rag_pipeline = ImprovedRAGPipeline(
        knowledge_base_dir=BASE_DIR / "knowledge_base",
        vector_store_dir=BASE_DIR / "vector_store",
        ollama_engine=ollama_engine
    )
    
    # Initialize PDF analyzer
    pdf_analyzer = PDFEmotionAnalyzer(sentiment_analyzer)
    
    app.config["SERVICES"] = {
        "db": db,
        "analyzer": sentiment_analyzer,
        "rag": rag_pipeline,
        "ollama": ollama_engine,
        "pdf_analyzer": pdf_analyzer,
    }

    app.register_blueprint(api)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.route("/chatbot")
    def chatbot():
        return render_template("chatbot.html")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=True)
