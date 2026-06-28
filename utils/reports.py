from pathlib import Path


def create_pdf_report(report_dir, analysis, rag_response):
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    filename = f"emotion_report_{analysis.get('id', 'latest')}.pdf"
    path = report_dir / filename

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except Exception:
        fallback = path.with_suffix(".txt")
        fallback.write_text(_plain_report(analysis, rag_response), encoding="utf-8")
        return fallback

    doc = SimpleDocTemplate(str(path), pagesize=letter, title="AI Emotion Intelligence Report")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("AI Emotion Intelligence Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Sentiment: {analysis['sentiment']}", styles["Heading2"]),
        Paragraph(f"Dominant emotion: {analysis['dominant_emotion']['name']}", styles["Normal"]),
        Paragraph(f"Polarity: {analysis['polarity']} | Intensity: {analysis['intensity']}", styles["Normal"]),
        Paragraph(f"Toxicity: {analysis['toxicity']['label']} ({analysis['toxicity']['score']})", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("AI Guidance", styles["Heading2"]),
        Paragraph(_escape(rag_response), styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Original Text", styles["Heading2"]),
        Paragraph(_escape(analysis["text"]), styles["Normal"]),
    ]
    doc.build(story)
    return path


def _plain_report(analysis, rag_response):
    return (
        "AI Emotion Intelligence Report\n\n"
        f"Sentiment: {analysis['sentiment']}\n"
        f"Dominant emotion: {analysis['dominant_emotion']['name']}\n"
        f"Polarity: {analysis['polarity']}\n"
        f"Intensity: {analysis['intensity']}\n"
        f"Toxicity: {analysis['toxicity']['label']} ({analysis['toxicity']['score']})\n\n"
        f"AI Guidance:\n{rag_response}\n\n"
        f"Original Text:\n{analysis['text']}\n"
    )


def _escape(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
