const state = {
  lastText: "",
  lastChannel: "general",
  personality: "friendly_ai",
  charts: {},
};

const $ = (selector) => document.querySelector(selector);

document.addEventListener("DOMContentLoaded", () => {
  initBackground();
  initAnimations();
  initAuth();
  initAnalyzer();
  initChat();
  loadDashboard();
});

function initAnalyzer() {
  const input = $("#analysis-input");
  const analyzeBtn = $("#analyze-btn");
  const sampleBtn = $("#sample-btn");
  const reportBtn = $("#report-btn");
  const channel = $("#channel-select");
  const personality = $("#personality-select");
  if (!input || !analyzeBtn) return;

  const samples = [
    "I feel mentally exhausted and stressed, but I still want to communicate kindly with my team.",
    "Huge milestone today. I am grateful for the people who helped me learn, fail, improve, and keep going.",
    "This comment is useless and stupid. I hate how people keep ignoring basic facts.",
  ];

  sampleBtn?.addEventListener("click", () => {
    input.value = samples[Math.floor(Math.random() * samples.length)];
    runAnalysis();
  });

  analyzeBtn.addEventListener("click", runAnalysis);
  channel.addEventListener("change", runAnalysis);
  personality.addEventListener("change", runAnalysis);
  reportBtn?.addEventListener("click", downloadReport);

  input.addEventListener("input", debounce(() => {
    if (input.value.trim().length > 8) runAnalysis(true);
  }, 650));
}

async function runAnalysis(isLive = false) {
  const input = $("#analysis-input");
  const channel = $("#channel-select");
  const status = $("#live-status");
  if (!input?.value.trim()) return;
  state.lastText = input.value;
  state.lastChannel = channel?.value || "general";
  state.personality = $("#personality-select")?.value || "friendly_ai";
  if (status) status.textContent = isLive ? "Live analysis running..." : "Analyzing...";

  try {
    const data = await postJSON("/api/analyze", { 
      text: state.lastText, 
      channel: state.lastChannel,
      personality: state.personality 
    });
    renderAnalysis(data);
    await loadDashboard();
    if (status) status.textContent = "Analysis complete";
  } catch (error) {
    // Fallback to local preview analysis when backend is unavailable
    if (status) status.textContent = "Backend unreachable — using preview analyzer";
    try {
      const data = localMockAnalyze(state.lastText, state.lastChannel);
      renderAnalysis(data);
    } catch (err) {
      if (status) status.textContent = err.message || "Analysis failed";
    }
  }
}

function localMockAnalyze(text, channel) {
  const tokens = (text || "").toLowerCase().match(/[a-zA-Z']+/g) || [];
  const positive = ["happy","joy","good","great","excited","grateful","confident"];
  const negative = ["sad","stress","stressed","tired","lonely","burnout","angry","anxious","exhausted"];
  const toxic = ["stupid","hate","idiot","dumb","trash","kill"];
  const posHits = tokens.filter((t) => positive.includes(t)).length;
  const negHits = tokens.filter((t) => negative.includes(t)).length;
  const toxHits = tokens.filter((t) => toxic.includes(t)).length;
  const polarity = Math.max(-1, Math.min(1, (posHits - negHits) / Math.max(3, tokens.length)));
  const subjectivity = Math.min(1, Math.max(0, (posHits + negHits) / Math.max(1, tokens.length)));
  const intensity = Math.min(1, Math.abs(polarity) * 0.8 + (posHits + negHits) / Math.max(1, tokens.length));
  const emotions = [];
  if (negHits > posHits) emotions.push({ name: "Stressed", score: Math.min(1, negHits / 3) });
  if (posHits > negHits) emotions.push({ name: "Happy", score: Math.min(1, posHits / 3) });
  if (!emotions.length) emotions.push({ name: "Neutral", score: 0.45 });
  const toxicity = { score: Math.min(1, toxHits * 0.4), label: toxHits ? "Watch" : "Low Risk", matches: toxHits ? toxic.slice(0, toxHits) : [] };
  const dominant_emotion = emotions[0];
  const secondary_emotion = emotions.length > 1 ? emotions[1] : null;
  const confidence = Math.round(65 + Math.random() * 25);
  const emotion_emojis = { "Stressed": "😓", "Happy": "😊", "Neutral": "😐", "Angry": "😠", "Sad": "😔" };
  const emotion_emoji = emotion_emojis[dominant_emotion.name] || "😐";
  
  // Generate reasoning
  const sentimentLevel = polarity >= 0.18 ? "Positive" : polarity <= -0.18 ? "Negative" : "Neutral";
  const reasoning = `Sentiment: ${sentimentLevel} tone detected | Emotions: ${dominant_emotion.name}${secondary_emotion ? `, ${secondary_emotion.name}` : ""} | Toxicity: ${toxicity.label} | Word count: ${tokens.length}`;
  
  return {
    text,
    channel,
    sentiment: sentimentLevel,
    sentiment_emoji: "😐",
    polarity: Number(polarity.toFixed(3)),
    subjectivity: Number(subjectivity.toFixed(3)),
    intensity: Number(intensity.toFixed(3)),
    dominant_emotion,
    secondary_emotion,
    emotion_emoji,
    confidence,
    emotions,
    toxicity,
    wellness_flags: negative.some((w) => text.toLowerCase().includes(w)) ? ["Stress"] : [],
    suggestions: ["Preview suggestion: treat as demo output."],
    reasoning,
    ai_backends: { sentiment: "preview-lexicon", emotion: "preview-lexicon", toxicity: "preview-lexicon" },
    ai_guidance: { response: "This is a preview suggestion. Start the live app for full AI guidance.", retrieved_context: [] },
    tone_color: polarity >= 0.18 ? "#37d99e" : polarity <= -0.18 ? "#ff6b6b" : "#6ab7ff",
    reading_signal: text.length > 120 ? "Dense" : "Clear",
  };
}

function renderAnalysis(data) {
  setText("#sentiment-label", data.sentiment);
  
  // NEW: Add emoji and confidence
  const secondaryNote = data.secondary_emotion ? ` + ${data.secondary_emotion.name}` : "";
  setText("#tone-summary", `${data.emotion_emoji} ${data.dominant_emotion.name}${secondaryNote} | Confidence: ${data.confidence || 75}%`);
  
  // Display reasoning for transparency
  const reasoningBox = $("#sentiment-reasoning");
  if (reasoningBox && data.reasoning) {
    reasoningBox.innerHTML = `<em>${escapeHTML(data.reasoning)}</em>`;
  }
  
  setText("#polarity-value", Number(data.polarity).toFixed(2));
  setText("#subjectivity-value", Number(data.subjectivity).toFixed(2));
  setText("#intensity-value", Number(data.intensity).toFixed(2));
  setText("#meter-value", `${Math.round(data.intensity * 100)}%`);
  setText("#hero-emotion", `${data.emotion_emoji} ${data.dominant_emotion.name}`);
  setText("#hero-signal", data.suggestions?.[0] || "Analysis complete.");

  const toneCard = $(".tone-card");
  if (toneCard) {
    toneCard.style.borderColor = data.tone_color;
    // Animated color transition
    toneCard.style.transition = "all 0.5s ease";
    toneCard.style.boxShadow = `0 0 20px ${data.tone_color}33`;
  }
  
  const ring = $("#intensity-ring");
  if (ring) {
    ring.style.background = `conic-gradient(${data.tone_color} ${data.intensity * 360}deg, rgba(255,255,255,.14) 0deg)`;
    ring.style.transition = "all 0.6s ease";
  }

  const heroOrb = $("#hero-orb");
  if (heroOrb) {
    heroOrb.style.filter = `drop-shadow(0 0 34px ${data.tone_color}77)`;
    heroOrb.style.transition = "filter 0.6s ease";
    heroOrb.animate([{ transform: "scale(1)" }, { transform: "scale(1.08)" }, { transform: "scale(1)" }], { duration: 620, easing: "ease-out" });
  }

  // Emoji in mood meter
  const meterEmoji = $("#meter-emoji");
  if (meterEmoji) {
    meterEmoji.textContent = data.emotion_emoji;
    meterEmoji.style.animation = "pulse 2s infinite";
  }

  const emotionList = $("#emotion-list");
  if (emotionList) {
    emotionList.innerHTML = data.emotions.map((emotion) => `
      <div class="emotion-pill">
        <span>${emotion.name}</span>
        <strong>${Math.round(emotion.score * 100)}%</strong>
      </div>
    `).join("");
  }

  const suggestions = $("#suggestions-list");
  if (suggestions) {
    const guidance = data.ai_guidance?.response || "";
    suggestions.innerHTML = [
      ...(data.suggestions || []).map((item) => `<div class="suggestion">${escapeHTML(item)}</div>`),
      guidance ? `<div class="suggestion">${escapeHTML(guidance).replaceAll("\n", "<br>")}</div>` : "",
    ].join("");
  }

  const ragBox = $("#rag-box");
  const retrieved = data.ai_guidance?.retrieved_context || [];
  if (ragBox && retrieved.length) {
    ragBox.innerHTML = `
      <span class="card-kicker">Retrieved knowledge</span>
      ${retrieved.map((item) => `<p><strong>${item.source}</strong>: ${escapeHTML(item.content.slice(0, 190))}</p>`).join("")}
    `;
  }

  const backendBox = $("#backend-box");
  if (backendBox) {
    backendBox.innerHTML = `
      <span class="card-kicker">AI stack</span>
      <p>Sentiment: ${escapeHTML(data.ai_backends.sentiment)}</p>
      <p>Emotion: ${escapeHTML(data.ai_backends.emotion)}</p>
      <p>Toxicity: ${escapeHTML(data.ai_backends.toxicity)}</p>
      <p>RAG: ${escapeHTML(data.ai_guidance?.retriever || "local")}, LLM: ${escapeHTML(data.ai_guidance?.provider || "local-rag")}</p>
      <p>🎯 Confidence: ${data.confidence || 75}%</p>
    `;
  }
}

async function downloadReport() {
  if (!state.lastText) await runAnalysis();
  if (!state.lastText) return;
  const response = await fetch("/api/report", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: state.lastText, channel: state.lastChannel }),
  });
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "emotion-intelligence-report.pdf";
  link.click();
  URL.revokeObjectURL(url);
}

async function loadDashboard() {
  if (!$("#sentimentChart") && !$("#history-list")) return;
  try {
    const data = await fetch("/api/history").then((res) => res.json());
    renderCharts(data.aggregate);
    renderHistory(data.items);
    setText("#total-analyses", data.aggregate.summary.total);
    setText("#stress-events", data.aggregate.summary.stress_events);
    setText("#avg-toxicity", Number(data.aggregate.summary.avg_toxicity).toFixed(2));
    setText("#avg-polarity", Number(data.aggregate.summary.avg_polarity).toFixed(2));
    setText("#avg-intensity", Number(data.aggregate.summary.avg_intensity).toFixed(2));
    setText("#stress-rate", `${Number(data.aggregate.summary.stress_rate).toFixed(1)}%`);
  } catch (error) {
    console.warn(error);
  }
}

function renderCharts(aggregate) {
  if (!window.Chart) return;
  const sentimentCanvas = $("#sentimentChart");
  const timelineCanvas = $("#timelineChart");
  if (sentimentCanvas) {
    state.charts.sentiment?.destroy();
    state.charts.sentiment = new Chart(sentimentCanvas, {
      type: "doughnut",
      data: {
        labels: Object.keys(aggregate.sentiments),
        datasets: [{
          data: Object.values(aggregate.sentiments),
          backgroundColor: ["#37d99e", "#6ab7ff", "#ff557a"],
          borderWidth: 0,
        }],
      },
      options: chartOptions(),
    });
  }
  if (timelineCanvas) {
    state.charts.timeline?.destroy();
    state.charts.timeline = new Chart(timelineCanvas, {
      type: "line",
      data: {
        labels: aggregate.timeline.map((_, index) => index + 1),
        datasets: [
          {
            label: "Polarity",
            data: aggregate.timeline.map((item) => item.polarity),
            borderColor: "#37d99e",
            backgroundColor: "rgba(55,217,158,.16)",
            tension: 0.35,
            fill: true,
          },
          {
            label: "Intensity",
            data: aggregate.timeline.map((item) => item.intensity),
            borderColor: "#ffb454",
            tension: 0.35,
          },
        ],
      },
      options: chartOptions(true, "bipolar"),
    });
  }
  const emotionCanvas = $("#emotionChart");
  if (emotionCanvas) {
    state.charts.emotion?.destroy();
    state.charts.emotion = new Chart(emotionCanvas, {
      type: "bar",
      data: {
        labels: Object.keys(aggregate.emotion_percentages || {}),
        datasets: [{
          label: "Emotion %",
          data: Object.values(aggregate.emotion_percentages || {}),
          backgroundColor: "rgba(106, 183, 255, .72)",
          borderColor: "#6ab7ff",
          borderWidth: 1,
        }],
      },
      options: chartOptions(true),
    });
  }
  const toxicityCanvas = $("#toxicityChart");
  if (toxicityCanvas) {
    state.charts.toxicity?.destroy();
    state.charts.toxicity = new Chart(toxicityCanvas, {
      type: "line",
      data: {
        labels: aggregate.timeline.map((_, index) => index + 1),
        datasets: [{
          label: "Toxicity",
          data: aggregate.timeline.map((item) => item.toxicity),
          borderColor: "#ff557a",
          backgroundColor: "rgba(255,85,122,.14)",
          tension: 0.35,
          fill: true,
        }],
      },
      options: chartOptions(true, "unit"),
    });
  }
}

function chartOptions(showScales = false, range = "auto") {
  return {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      legend: { labels: { color: "#f7f7fb" } },
    },
    scales: showScales ? {
      x: { ticks: { color: "#b7bac6" }, grid: { color: "rgba(255,255,255,.08)" } },
      y: {
        ticks: { color: "#b7bac6" },
        grid: { color: "rgba(255,255,255,.08)" },
        ...(range === "bipolar" ? { min: -1, max: 1 } : {}),
        ...(range === "unit" ? { min: 0, max: 1 } : {}),
      },
    } : {},
  };
}

function renderHistory(items) {
  const list = $("#history-list");
  if (!list) return;
  if (!items.length) {
    list.innerHTML = `<p class="empty-state">No analyses yet. Run the analyzer to build an emotion timeline.</p>`;
    return;
  }
  list.innerHTML = items.slice(0, 18).map((item) => `
    <div class="history-item">
      <strong>${item.sentiment}</strong>
      <span>${escapeHTML(item.text.slice(0, 130))}${item.text.length > 130 ? "..." : ""}</span>
      <span>${item.dominant_emotion}</span>
    </div>
  `).join("");
}

function initChat() {
  const form = $("#chat-form");
  const input = $("#chat-input");
  const windowEl = $("#chat-window");
  if (!form || !input || !windowEl) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return;
    appendMessage("user", message);
    input.value = "";
    appendMessage("assistant", "Thinking with retrieved context...");
    try {
      const personality = state.personality || "friendly_ai";
      const data = await postJSON("/api/chat", { message, personality });
      const pending = windowEl.querySelector(".message.assistant:last-child p");
      if (pending) pending.innerHTML = escapeHTML(data.response).replaceAll("\n", "<br>");
      setText("#assistant-meta", `Provider: ${data.provider} | Personality: ${data.personality} | Signal: ${data.analysis.dominant_emotion.name}`);
    } catch (error) {
      const pending = windowEl.querySelector(".message.assistant:last-child p");
      if (pending) pending.textContent = error.message;
    }
  });

  function appendMessage(role, content) {
    const div = document.createElement("div");
    div.className = `message ${role}`;
    div.innerHTML = `<strong>${role === "user" ? "You" : "EmotionIQ"}</strong><p>${escapeHTML(content)}</p>`;
    windowEl.appendChild(div);
    windowEl.scrollTop = windowEl.scrollHeight;
  }
}

function initAuth() {
  const modal = $("#auth-modal");
  const open = $("#auth-open");
  const close = $("#auth-close");
  const form = $("#auth-form");
  const nameInput = $("#auth-name");
  const message = $("#auth-message");
  let mode = "login";

  open?.addEventListener("click", () => modal.hidden = false);
  close?.addEventListener("click", () => modal.hidden = true);
  document.querySelectorAll("[data-auth-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      mode = button.dataset.authTab;
      document.querySelectorAll("[data-auth-tab]").forEach((item) => item.classList.toggle("active", item === button));
      nameInput.hidden = mode !== "signup";
      message.textContent = "";
    });
  });

  form?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const payload = {
      name: nameInput.value,
      email: $("#auth-email").value,
      password: $("#auth-password").value,
    };
    try {
      const data = await postJSON(`/api/${mode}`, payload);
      message.textContent = `Welcome, ${data.name}.`;
      setTimeout(() => modal.hidden = true, 650);
      await loadDashboard();
    } catch (error) {
      message.textContent = error.message;
    }
  });
}

function initAnimations() {
  if (!window.gsap) return;
  gsap.from(".hero-copy > *", { y: 22, opacity: 0, duration: 0.8, stagger: 0.08, ease: "power3.out" });
  gsap.from(".signal-panel, .analysis-console, .results-panel, .wide-panel, .feature-card", {
    y: 20,
    opacity: 0,
    duration: 0.7,
    stagger: 0.04,
    ease: "power3.out",
    delay: 0.15,
  });
}

function initBackground() {
  const canvas = $("#neural-bg");
  if (!canvas || !window.THREE) return;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
  camera.position.z = 58;

  const geometry = new THREE.BufferGeometry();
  const count = 260;
  const positions = [];
  for (let i = 0; i < count; i += 1) {
    positions.push((Math.random() - 0.5) * 120, (Math.random() - 0.5) * 80, (Math.random() - 0.5) * 80);
  }
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  const material = new THREE.PointsMaterial({ color: 0x37d99e, size: 0.42, transparent: true, opacity: 0.72 });
  const particles = new THREE.Points(geometry, material);
  scene.add(particles);

  function resize() {
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", resize);
  resize();

  function animate() {
    particles.rotation.y += 0.0009;
    particles.rotation.x += 0.00035;
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  animate();
}

async function postJSON(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

function debounce(callback, delay) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => callback(...args), delay);
  };
}

function setText(selector, value) {
  const element = $(selector);
  if (element) element.textContent = value;
}

function escapeHTML(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
