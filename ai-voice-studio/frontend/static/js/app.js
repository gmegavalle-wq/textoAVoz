const form = document.querySelector("#tts-form");
const button = document.querySelector("#generate-button");
const aiVoiceButton = document.querySelector("#ai-voice-button");
const generateScriptButton = document.querySelector("#generate-script-button");
const result = document.querySelector("#result");
const audio = document.querySelector("#audio");
const downloadLink = document.querySelector("#download-link");
const voiceSelect = document.querySelector("#voice");
const languageSelect = document.querySelector("#language");
const speedInput = document.querySelector("#speed");
const speedValue = document.querySelector("#speed-value");
const pitchInput = document.querySelector("#pitch");
const pitchValue = document.querySelector("#pitch-value");
const pauseStyleSelect = document.querySelector("#pause-style");
const textInput = document.querySelector("#text");
const aiPromptInput = document.querySelector("#ai-prompt");
const characterCounter = document.querySelector("#character-counter");
const voiceError = document.querySelector("#voice-error");
const generationStatus = document.querySelector("#generation-status");
const aiStatus = document.querySelector("#ai-status");
const historyList = document.querySelector("#history-list");
const clearHistoryBtn = document.querySelector("#clear-history");

const HISTORY_KEY = "creator_voice_history";
const templates = {
  hook: "No vas a creer lo que pasa cuando aplicas este truco en tus videos cortos. La mayoria lo ignora, pero puede cambiar por completo la forma en que tu audiencia se queda mirando.",
  intro: "Si estas creando contenido para TikTok, Reels o Shorts, esta idea te puede ahorrar horas de edicion y ayudarte a sonar mucho mas profesional.",
  misteriosa: "Todo parecia normal hasta que descubrieron un detalle que nadie habia notado. Lo que paso despues cambio por completo la historia.",
  historia: "Hace unos dias, una persona comun tomo una decision pequena. Nadie imaginaba que ese momento terminaria convirtiendose en una historia impactante.",
  dato: "Dato curioso: el cerebro decide en pocos segundos si quiere seguir viendo un video. Por eso una buena voz y un buen inicio pueden cambiarlo todo.",
  documental: "En el mundo digital actual, la atencion se ha convertido en el recurso mas valioso. Cada segundo cuenta, y cada palabra puede sostener o perder una audiencia.",
};

let voicesData = [];
let selectedAIStyle = "auto";

function updateCounter() {
  characterCounter.textContent = `${textInput.value.length} / ${textInput.maxLength}`;
}

function updateRangeLabels() {
  speedValue.textContent = `${Number(speedInput.value).toFixed(2)}x`;
  const pitch = Number(pitchInput.value);
  pitchValue.textContent = `${pitch >= 0 ? "+" : ""}${pitch}Hz`;
}

function setGenerationStatus(message, isError = false) {
  generationStatus.textContent = message;
  generationStatus.hidden = false;
  generationStatus.classList.toggle("error", isError);
  generationStatus.classList.add("status-text");
  if (!isError) {
    generationStatus.classList.remove("error");
  }
}

function setAIStatus(message, isError = false) {
  aiStatus.textContent = message;
  aiStatus.hidden = false;
  aiStatus.classList.toggle("error", isError);
  aiStatus.classList.add("status-text");
  if (!isError) {
    aiStatus.classList.remove("error");
  }
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function readErrorMessage(response, fallbackMessage) {
  try {
    const errorData = await response.json();
    return errorData.detail || fallbackMessage;
  } catch (error) {
    return fallbackMessage;
  }
}

function filteredVoices() {
  const language = languageSelect.value;
  return voicesData.filter((voice) => {
    const matchesLanguage = language === "all" || voice.locale === language;
    return matchesLanguage && voice.available;
  });
}

function renderVoices() {
  const voices = filteredVoices();
  voiceSelect.innerHTML = "";

  if (voices.length === 0) {
    voiceSelect.innerHTML = "<option disabled selected>No hay voces disponibles</option>";
    voiceError.textContent = "Instala edge-tts o revisa la configuracion de voces.";
    voiceError.hidden = false;
    return;
  }

  voiceError.hidden = true;
  voices.forEach((voice) => {
    const option = document.createElement("option");
    option.value = voice.id;
    option.textContent = `${voice.name} - ${voice.locale}`;
    voiceSelect.appendChild(option);
  });
}

async function loadVoices() {
  voiceSelect.disabled = true;
  voiceError.hidden = true;

  try {
    const response = await fetch("/api/v1/tts/voices");
    if (!response.ok) {
      throw new Error("No se pudo cargar la lista de voces.");
    }

    voicesData = await response.json();
    renderVoices();
  } catch (error) {
    voiceSelect.innerHTML = "<option disabled selected>Error cargando voces</option>";
    voiceError.textContent = error.message;
    voiceError.hidden = false;
  } finally {
    voiceSelect.disabled = false;
  }
}

async function validateBeforeGeneration() {
  try {
    const response = await fetch("/api/v1/tts/validate-before-generation", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ allow_external: false }),
    });

    if (response.ok) {
      return response.json();
    }
  } catch (error) {
    console.error("Error validando sistema:", error);
  }
  return null;
}

async function generateScriptFromAI() {
  const prompt = aiPromptInput.value.trim();
  if (!prompt) {
    setAIStatus("Escribe una orden para la IA.", true);
    aiPromptInput.focus();
    return null;
  }

  generateScriptButton.disabled = true;
  aiVoiceButton.disabled = true;
  setAIStatus("Generando guion IA...");

  try {
    const response = await fetch("/api/v1/content/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        prompt,
        style: selectedAIStyle,
        platform: "shorts",
        language: "es",
      }),
    });

    if (!response.ok) {
      throw new Error(await readErrorMessage(response, "No se pudo generar el guion IA."));
    }

    const data = await response.json();
    textInput.value = data.text;
    updateCounter();
    setAIStatus(data.provider === "gemini" ? "Guion generado con Gemini." : "Guion generado con plantillas locales.");
    return data.text;
  } catch (error) {
    setAIStatus(error.message, true);
    return null;
  } finally {
    generateScriptButton.disabled = false;
    aiVoiceButton.disabled = false;
  }
}

async function enqueueGeneration(payload) {
  const response = await fetch("/api/v1/tts/generate/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await readErrorMessage(response, "No se pudo iniciar la generacion."));
  }

  return response.json();
}

async function waitForGenerationJob(statusUrl) {
  const maxAttempts = 120;

  for (let attempt = 0; attempt < maxAttempts; attempt += 1) {
    const response = await fetch(statusUrl);
    if (!response.ok) {
      throw new Error(await readErrorMessage(response, "No se pudo consultar el trabajo de audio."));
    }

    const job = await response.json();
    if (job.status === "completed") return job.result;
    if (job.status === "failed") throw new Error(job.error || "La generacion de audio fallo.");

    setGenerationStatus(job.status === "queued" ? "Preparando voz IA..." : "Generando narracion...");
    await sleep(1000);
  }

  throw new Error("La generacion esta tardando mas de lo esperado.");
}

function getHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
  } catch (error) {
    return [];
  }
}

function saveHistory(items) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 10)));
}

function addToHistory(data, text) {
  const history = getHistory();
  history.unshift({
    id: data.id,
    voice: data.voice,
    url: data.audio_url,
    format: data.format,
    preview: text.slice(0, 80),
    createdAt: new Date().toLocaleString(),
  });
  saveHistory(history);
  renderHistory();
}

function renderHistory() {
  const history = getHistory();
  historyList.innerHTML = "";

  if (history.length === 0) {
    historyList.innerHTML = '<p class="empty-history">Aún no hay audios generados. ¡Crea uno para ver el historial!</p>';
    return;
  }

  history.forEach((item, index) => {
    const row = document.createElement("article");
    row.className = "history-item";
    row.style.animationDelay = `${index * 50}ms`;
    row.innerHTML = `
      <strong title="${item.preview || 'Audio generado'}">${item.preview || "Audio generado"}</strong>
      <span style="font-size: 0.85rem; color: var(--muted);">${item.createdAt}</span>
      <a href="${item.url}" download="${item.voice}-${item.id}.${item.format}">↓ Descargar</a>
    `;
    historyList.appendChild(row);
  });
}

document.querySelectorAll("[data-template]").forEach((templateButton) => {
  templateButton.addEventListener("click", () => {
    textInput.value = templates[templateButton.dataset.template] || textInput.value;
    updateCounter();
    textInput.focus();
  });
});

document.querySelectorAll("[data-ai-style]").forEach((styleButton) => {
  styleButton.addEventListener("click", () => {
    selectedAIStyle = styleButton.dataset.aiStyle;
    const label = styleButton.textContent.trim().toLowerCase();
    aiPromptInput.value = `Genera ${label} sobre `;
    aiPromptInput.focus();
    setAIStatus(`Modo IA: ${styleButton.textContent.trim()}`);
  });
});

generateScriptButton.addEventListener("click", generateScriptFromAI);

aiVoiceButton.addEventListener("click", async () => {
  const generatedText = await generateScriptFromAI();
  if (generatedText) {
    form.requestSubmit();
  }
});

languageSelect.addEventListener("change", renderVoices);
textInput.addEventListener("input", updateCounter);
speedInput.addEventListener("input", updateRangeLabels);
pitchInput.addEventListener("input", updateRangeLabels);
clearHistoryBtn.addEventListener("click", () => {
  saveHistory([]);
  renderHistory();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  button.disabled = true;
  button.innerHTML = "⏳ Generando...";
  result.hidden = true;
  setGenerationStatus("Validando motor de voz...");

  const validation = await validateBeforeGeneration();
  if (validation && !validation.can_proceed) {
    setGenerationStatus(validation.message, true);
    button.disabled = false;
    button.innerHTML = "🎙️ Generar Voz";
    return;
  }

  const formData = new FormData(form);
  const payload = {
    text: formData.get("text"),
    voice: formData.get("voice"),
    language: formData.get("language"),
    format: "mp3",
    speed: Number(formData.get("speed")),
    pitch: Number(formData.get("pitch")),
    pause_style: formData.get("pause_style"),
    emotion: "neutral",
    allow_external: false,
  };

  try {
    setGenerationStatus("Enviando guion al motor IA...");
    const job = await enqueueGeneration(payload);
    
    // Show waveform while processing
    const waveformContainer = document.getElementById("waveform-container");
    if (waveformContainer) {
      waveformContainer.style.display = "flex";
    }
    
    const data = await waitForGenerationJob(job.status_url);

    audio.src = data.audio_url;
    downloadLink.href = data.audio_url;
    downloadLink.download = `${data.voice}-${data.id}.${data.format}`;
    result.hidden = false;
    addToHistory(data, payload.text);
    setGenerationStatus("✓ Narración lista para publicar.");
    
    // Smooth scroll to result
    setTimeout(() => {
      result.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }, 300);
  } catch (error) {
    setGenerationStatus(error.message, true);
  } finally {
    button.disabled = false;
    button.innerHTML = "🎙️ Generar Voz";
  }
});

updateCounter();
updateRangeLabels();
renderHistory();
loadVoices();
