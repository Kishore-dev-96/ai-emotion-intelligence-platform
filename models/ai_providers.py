import json
import os
import urllib.request


class GeminiClient:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.model = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")

    @property
    def available(self):
        return bool(self.api_key)

    def generate(self, prompt, timeout=25, temperature=0.75):
        if not self.available:
            return None

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": min(2.0, max(0.0, temperature)),
                "topP": 0.9,
                "maxOutputTokens": 520,
            },
        }
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            return "\n".join(part.get("text", "") for part in parts).strip() or None
        except Exception:
            return None


class OllamaClient:
    def __init__(self):
        self.enabled = os.environ.get("LLM_PROVIDER", "").lower() == "ollama"
        self.url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/") + "/api/generate"
        self.model = os.environ.get("OLLAMA_MODEL", "llama3.1")

    @property
    def available(self):
        return self.enabled

    def generate(self, prompt, timeout=20, temperature=0.75):
        if not self.available:
            return None
        payload = json.dumps({
            "model": self.model, 
            "prompt": prompt,
            "temperature": min(2.0, max(0.0, temperature)),
            "stream": False
        }).encode("utf-8")
        request = urllib.request.Request(self.url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            return data.get("response", "").strip() or None
        except Exception:
            return None

