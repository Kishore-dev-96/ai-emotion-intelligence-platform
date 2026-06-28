import sqlite3
from pathlib import Path
from werkzeug.security import check_password_hash, generate_password_hash


class Database:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.init()

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def init(self):
        with self.connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    text TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    sentiment TEXT NOT NULL,
                    polarity REAL NOT NULL,
                    intensity REAL NOT NULL,
                    toxicity REAL NOT NULL,
                    dominant_emotion TEXT NOT NULL,
                    wellness_flags TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # PDF Analysis table
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS pdf_analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    pdf_name TEXT NOT NULL,
                    pdf_path TEXT NOT NULL,
                    total_sentences INTEGER,
                    average_polarity REAL,
                    average_toxicity REAL,
                    dominant_sentiment TEXT,
                    analyzed_data TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # PDF sentences table (for detailed analysis)
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS pdf_sentences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pdf_analysis_id INTEGER,
                    sentence_number INTEGER,
                    sentence_text TEXT,
                    sentiment_category TEXT,
                    polarity REAL,
                    confidence REAL,
                    toxicity REAL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(pdf_analysis_id) REFERENCES pdf_analyses(id)
                )
                """
            )

    def save_analysis(self, analysis, user_id=None):
        sentiment_value = analysis.get("sentiment", "Neutral")
        if isinstance(sentiment_value, dict):
            sentiment_label = sentiment_value.get("label", "Neutral")
            polarity = sentiment_value.get("polarity", 0)
        else:
            sentiment_label = sentiment_value
            polarity = analysis.get("polarity", 0)

        dominant = analysis.get("dominant_emotion", "neutral")
        if isinstance(dominant, dict):
            dominant = dominant.get("name", "neutral")

        toxicity_value = analysis.get("toxicity", {})
        if isinstance(toxicity_value, dict):
            toxicity_score = toxicity_value.get("score", toxicity_value.get("toxicity", 0))
        else:
            toxicity_score = toxicity_value or 0

        wellness = analysis.get("wellness_flags", analysis.get("wellness_signals", []))
        if not isinstance(wellness, list):
            wellness = [str(wellness)]

        with self.connect() as db:
            cursor = db.execute(
                """
                INSERT INTO analyses (
                    user_id, text, channel, sentiment, polarity, intensity, toxicity,
                    dominant_emotion, wellness_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    analysis.get("text", ""),
                    analysis.get("channel", "general"),
                    sentiment_label,
                    polarity,
                    analysis.get("intensity", 0.5),
                    toxicity_score,
                    dominant or "neutral",
                    ", ".join(wellness),
                ),
            )
            return cursor.lastrowid

    def history(self, user_id=None, limit=50):
        query = "SELECT * FROM analyses"
        params = []
        if user_id:
            query += " WHERE user_id = ?"
            params.append(user_id)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self.connect() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]

    def aggregate(self, user_id=None):
        rows = self.history(user_id=user_id, limit=500)
        sentiments = {"Positive": 0, "Neutral": 0, "Negative": 0}
        emotions = {}
        timeline = []
        toxicity_total = 0.0
        polarity_total = 0.0
        intensity_total = 0.0
        stress_count = 0
        for row in reversed(rows):
            sentiments[row["sentiment"]] = sentiments.get(row["sentiment"], 0) + 1
            emotions[row["dominant_emotion"]] = emotions.get(row["dominant_emotion"], 0) + 1
            toxicity_total += row["toxicity"]
            polarity_total += row["polarity"]
            intensity_total += row["intensity"]
            if "Stress" in row["wellness_flags"] or "Burnout" in row["wellness_flags"]:
                stress_count += 1
            timeline.append({
                "date": row["created_at"],
                "polarity": row["polarity"],
                "intensity": row["intensity"],
                "toxicity": row["toxicity"],
            })
        count = max(1, len(rows))
        emotion_percentages = {
            emotion: round((value / count) * 100, 1)
            for emotion, value in sorted(emotions.items(), key=lambda item: item[1], reverse=True)
        }
        return {
            "sentiments": sentiments,
            "emotions": emotions,
            "emotion_percentages": emotion_percentages,
            "timeline": timeline[-20:],
            "summary": {
                "total": len(rows),
                "avg_toxicity": round(toxicity_total / count, 3),
                "avg_polarity": round(polarity_total / count, 3),
                "avg_intensity": round(intensity_total / count, 3),
                "stress_events": stress_count,
                "stress_rate": round((stress_count / count) * 100, 1),
            },
        }

    def create_user(self, name, email, password):
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email.lower(), generate_password_hash(password)),
            )
            return cursor.lastrowid

    def verify_user(self, email, password):
        with self.connect() as db:
            row = db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            return dict(row)
        return None

    def save_chat(self, role, content, user_id=None):
        with self.connect() as db:
            db.execute(
                "INSERT INTO chat_messages (user_id, role, content) VALUES (?, ?, ?)",
                (user_id, role, content),
            )

    def chat_history(self, user_id=None, limit=12):
        query = "SELECT role, content FROM chat_messages"
        params = []
        if user_id:
            query += " WHERE user_id = ?"
            params.append(user_id)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self.connect() as db:
            rows = [dict(row) for row in db.execute(query, params).fetchall()]
        return [f"{row['role']}: {row['content']}" for row in reversed(rows)]

    # ============= PDF ANALYSIS METHODS =============

    def save_pdf_analysis(self, analysis, user_id=None):
        """Save PDF analysis to database"""
        import json
        
        with self.connect() as db:
            stats = analysis.get("statistics", {})
            
            cursor = db.execute(
                """
                INSERT INTO pdf_analyses (
                    user_id, pdf_name, pdf_path, total_sentences,
                    average_polarity, average_toxicity, dominant_sentiment, analyzed_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    analysis.get("pdf_name", ""),
                    analysis.get("pdf_path", ""),
                    analysis.get("total_sentences", 0),
                    stats.get("average_polarity", 0.0),
                    stats.get("average_toxicity", 0.0),
                    stats.get("dominant_sentiment", "neutral"),
                    json.dumps(analysis),
                ),
            )
            
            pdf_analysis_id = cursor.lastrowid
            
            # Save individual sentence analyses
            for sentence in analysis.get("analyzed_sentences", []):
                db.execute(
                    """
                    INSERT INTO pdf_sentences (
                        pdf_analysis_id, sentence_number, sentence_text,
                        sentiment_category, polarity, confidence, toxicity
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pdf_analysis_id,
                        sentence.get("sentence_number", 0),
                        sentence.get("text", ""),
                        sentence.get("sentiment_category", "neutral"),
                        sentence.get("polarity", 0.0),
                        sentence.get("confidence", 0.0),
                        sentence.get("toxicity", 0.0),
                    ),
                )
            
            return pdf_analysis_id

    def get_pdf_analysis(self, analysis_id, user_id=None):
        """Get PDF analysis details"""
        import json
        
        query = "SELECT * FROM pdf_analyses WHERE id = ?"
        params = [analysis_id]
        
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        
        with self.connect() as db:
            row = db.execute(query, params).fetchone()
        
        if not row:
            return None
        
        analysis = dict(row)
        analysis["analyzed_data"] = json.loads(row["analyzed_data"])
        
        # Get sentence analyses
        with self.connect() as db:
            sentences = [
                dict(row) for row in db.execute(
                    "SELECT * FROM pdf_sentences WHERE pdf_analysis_id = ? ORDER BY sentence_number",
                    [analysis_id]
                ).fetchall()
            ]
        
        analysis["sentences"] = sentences
        return analysis

    def get_pdf_history(self, user_id=None, limit=50):
        """Get PDF analysis history"""
        query = "SELECT id, pdf_name, total_sentences, average_polarity, dominant_sentiment, created_at FROM pdf_analyses"
        params = []
        
        if user_id:
            query += " WHERE user_id = ?"
            params.append(user_id)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        with self.connect() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]
