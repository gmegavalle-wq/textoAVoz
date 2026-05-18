import json
import urllib.error
import urllib.request

from app.core.config import Settings
from app.schemas.content import ContentGenerateRequest, ContentGenerateResponse


class ContentGenerationService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(self, payload: ContentGenerateRequest) -> ContentGenerateResponse:
        if self.settings.gemini_api_key:
            try:
                text = self._generate_with_gemini(payload)
                return ContentGenerateResponse(
                    text=text,
                    provider="gemini",
                    style=payload.style,
                    platform=payload.platform,
                )
            except RuntimeError:
                pass

        return ContentGenerateResponse(
            text=self._generate_local(payload),
            provider="local-template",
            style=payload.style,
            platform=payload.platform,
        )

    def _generate_with_gemini(self, payload: ContentGenerateRequest) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
            f"?key={self.settings.gemini_api_key}"
        )
        prompt = self._build_prompt(payload)
        body = json.dumps(
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 1.1,
                    "maxOutputTokens": 2500,
                    "topP": 0.95,
                },
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))
        except (urllib.error.HTTPError, urllib.error.URLError) as error:
            raise RuntimeError("No se pudo generar contenido con Gemini.") from error

        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError) as error:
            raise RuntimeError("Respuesta inesperada de Gemini.") from error

        return self._clean_output(text)

    def _build_prompt(self, payload: ContentGenerateRequest) -> str:
        return (
            "ROLE: Eres un guionista experto en contenido viral para TikTok, Reels y YouTube Shorts. "
            "Tu especialidad es crear narrativas profundas, emocionales y cautivadoras.\n\n"
            "INSTRUCCIONES ESTRICTAS:\n"
            "- NUNCA repitas la instrucción del usuario.\n"
            "- NUNCA expliques lo que vas a hacer.\n"
            "- NUNCA hables como un chatbot.\n"
            "- Entrega SOLO el contenido final, listo para voz IA.\n\n"
            "ESTRUCTURA OBLIGATORIA:\n"
            "1. HOOK INICIAL (2-3 líneas) - Captura atención inmediata, genera curiosidad/impacto\n"
            "2. DESARROLLO (6-10 líneas) - Narrativa completa, storytelling natural, suspense\n"
            "3. TENSIÓN/GIRO (2-3 líneas) - Punto de inflexión emocional, revelación\n"
            "4. CIERRE IMPACTANTE (2-3 líneas) - Conclusión memorable, call-to-action implícito\n\n"
            "REQUISITOS DE FORMATO:\n"
            "- Español neutro, frases cortas y con ritmo narrativo\n"
            "- Sin markdown, títulos, hashtags ni emojis\n"
            "- Mínimo 400 palabras, máximo 1500 palabras\n"
            "- Cada párrafo corto para legibilidad en video\n"
            "- Pausas naturales entre secciones (línea en blanco)\n\n"
            "PARÁMETROS DE CONTENIDO:\n"
            f"- Plataforma: {payload.platform}\n"
            f"- Estilo narrativo: {payload.style}\n"
            f"- Tema/Concepto del usuario: {payload.prompt}\n\n"
            "TONO Y EMOCIÓN:\n"
            "- Auténtico, directo, sin condescendencia\n"
            "- Mantén tensión y curiosidad constantemente\n"
            "- Crea conexión emocional profunda\n"
            "- Storytelling cinematográfico\n\n"
            "COMIENZA AHORA - Genera el guion completo:"
        )

    def _generate_local(self, payload: ContentGenerateRequest) -> str:
        prompt = payload.prompt.strip().rstrip(".")
        style = payload.style if payload.style != "auto" else self._infer_style(prompt)
        templates = {
            "hook": (
                "No vas a creer esto, pero lo que te voy a contar en los próximos segundos puede cambiar completamente la forma en que entiendes esto.\n\n"
                "La mayoría de la gente lo pasa por alto. Avanzan sin pensar, sin cuestionarse, sin darse cuenta de que hay algo mucho más profundo sucediendo detrás de escenas.\n\n"
                "{prompt}\n\n"
                "Y aquí es donde todo cobra sentido. Cuando conectas los puntos, cuando ves la imagen completa, te das cuenta de que esto no es solo un detalle menor. Es fundamental.\n\n"
                "Cada día, miles de personas toman decisiones basadas en información incompleta, porque nunca se detienen a pensar en lo que realmente importa.\n\n"
                "Pero tú, tú estás aquí, escuchando esto. Eso significa que ya estás un paso adelante. Porque el último detalle, el que la mayoría nunca descubre, es el que cambia todo. Y es exactamente lo que estás a punto de aprender."
            ),
            "terror": (
                "Todo empezó con algo pequeño. Una sensación, un murmullo, algo que la mayoría hubiera ignorado.\n\n"
                "Al principio nadie le dio importancia. Era solo un detalle, una anécdota. Pero esa noche, todo cambió.\n\n"
                "{prompt}\n\n"
                "El silencio se volvió pesado, casi sofocante. Las luces fallaron. Una por una. Y en esa oscuridad, cuando la verdad salió a la luz, fue demasiado tarde para atrás.\n\n"
                "Porque lo que descubrieron nadie estaba preparado para verlo. Era real. Demasiado real. Y desde ese momento, nada volvió a ser igual.\n\n"
                "Algunos dicen que todavía sigue sucediendo. Otros prefieren no hablar de ello. Pero la verdad está ahí, esperando a quien se atreva a verla."
            ),
            "intro": (
                "Si estás creando contenido, si quieres que tu mensaje llegue a la gente de verdad, escucha esto con toda tu atención.\n\n"
                "{prompt}\n\n"
                "En los próximos segundos vas a descubrir una idea simple, pero poderosa. Una que la mayoría nunca piensa en aplicar. Y eso es exactamente lo que la hace diferente.\n\n"
                "Porque mientras otros están complicando todo, tú ya habrás entendido que la verdadera magia está en la simplicidad.\n\n"
                "Esto no es complicado. No necesitas herramientas caras ni años de experiencia. Solo necesitas entender un principio fundamental, y desde ahí, todo se vuelve posible."
            ),
            "curioso": (
                "Dato curioso que probablemente no sabías: {prompt}\n\n"
                "Lo interesante, lo que la mayoría no ve, es que este detalle afecta más cosas de las que imaginas.\n\n"
                "Piénsalo. Todo está conectado. Una pequeña verdad que nadie menciona puede ser la llave que abre cien puertas diferentes.\n\n"
                "Y por eso tanta gente está usando esto para crear contenido. Porque cuando descubren cómo funcionan realmente las cosas, todo cambia.\n\n"
                "Lo que era invisible se vuelve obvio. Lo que parecía complicado se simplifica. Y lo que otros tardaron años en descubrir, ahora tú lo sabes.\n\n"
                "Esa es la verdadera diferencia. No entre los que saben y los que no saben. Es entre los que empiezan a aplicarlo, y los que siguen esperando."
            ),
            "motivacional": (
                "A veces no necesitas cambiar toda tu vida. A veces no necesitas un plan perfecto o esperar a que todo esté listo.\n\n"
                "Solo necesitas empezar con una decisión. Una sola. {prompt}\n\n"
                "Porque la verdad que la mayoría no entiende es que el cambio no viene de la perfección. Viene de la acción.\n\n"
                "Hazlo pequeño. Hazlo hoy. No mañana, no la próxima semana. Hoy. Porque cada día que pasa es un día que no viviste lo que pudiste haber vivido.\n\n"
                "Y cuando haces eso, cuando avanzas aunque sea un paso pequeño, la magia sucede. La constancia se encarga del resto. No es magia, es solo consistencia.\n\n"
                "Así que empieza ahora. No necesitas permiso. No necesitas estar listo. Solo necesitas comenzar."
            ),
            "documental": (
                "En los últimos años, en esta era de transformación constante, {prompt} se ha convertido en algo inevitable.\n\n"
                "No es casualidad. Es una señal clara de cómo cambia nuestra forma de vivir, de trabajar, de crear, de conectar.\n\n"
                "Detras de cada avance hay una historia. Una historia de tensión, de cambio, de oportunidad que emerge en el caos.\n\n"
                "Lo que ves hoy es el resultado de decisiones tomadas ayer. Y lo que haces hoy va a definir el mañana de otros.\n\n"
                "Por eso es importante entender no solo el qué, sino el por qué. Porque cuando comprendes la raíz, la consecuencia, el flujo completo, solo entonces entiendes realmente lo que está sucediendo.\n\n"
                "Y es precisamente en ese entendimiento donde nace la verdadera innovación."
            ),
            "dialogo": (
                "Persona uno: No entiendo por qué todos hablan de {prompt}. Parece más complicado que lo que vale.\n\n"
                "Persona dos: Pero eso es exactamente el problema. Todos piensan que es complicado porque no entienden la verdadera estructura detrás.\n\n"
                "Persona uno: Entonces está fuera de mi alcance.\n\n"
                "Persona dos: No. Está completamente a tu alcance. Solo que necesitas verlo desde otro ángulo. Una vez que lo haces, todo se vuelve simple.\n\n"
                "Persona uno: ¿Simple cómo?\n\n"
                "Persona dos: Tan simple que probablemente te arrepentirás de no haberlo entendido antes. Y eso es lo que hace que sea tan poderoso.\n\n"
                "Persona uno: Entonces necesito probarlo hoy mismo.\n\n"
                "Persona dos: Eso es. Porque esperar es el único lujo que no tenemos."
            ),
        }
        text = templates.get(style, templates["hook"]).format(prompt=prompt)
        return self._clean_output(text)

    def _infer_style(self, prompt: str) -> str:
        normalized = prompt.lower()
        if "terror" in normalized or "miedo" in normalized or "mister" in normalized:
            return "terror"
        if "dialog" in normalized or "gracioso" in normalized:
            return "dialogo"
        if "dato" in normalized or "curioso" in normalized:
            return "curioso"
        if "motiva" in normalized:
            return "motivacional"
        if "documental" in normalized:
            return "documental"
        if "intro" in normalized:
            return "intro"
        return "hook"

    def _clean_output(self, text: str) -> str:
        # Eliminar asteriscos manteniendo estructura
        normalized = text.replace("**", "").replace("*", "")
        # Limpiar espacios múltiples pero preservar saltos de línea
        lines = normalized.split("\n")
        lines = [" ".join(line.split()) for line in lines]
        normalized = "\n".join(lines)
        # Limitar a máximo de caracteres sin truncar una oración a mitad
        max_chars = self.settings.ai_max_output_chars
        if len(normalized) <= max_chars:
            return normalized
        # Truncar en el último punto completo antes del límite
        truncated = normalized[:max_chars]
        last_period = truncated.rfind(".")
        if last_period > (max_chars * 0.8):  # Si el último punto está en los últimos 20%
            return truncated[: last_period + 1]
        return truncated
