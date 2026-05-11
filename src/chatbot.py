import requests
from requests import RequestException, Timeout
from src.config import HF_TOKEN, MODEL_NAME

print("Loading LLM chatbot")

API_URL = "https://router.huggingface.co/v1/chat/completions"

REQUEST_TIMEOUT_SECONDS = 60
DEFAULT_LLM_ERROR_MESSAGE = (
    "Sorry, I could not generate a response right now. Please try again."
)

# Professional, high-converting, and human-like system prompt
SYSTEM_PROMPT = """You are the official, highly professional, and empathetic AI Customer Support Agent for Ahex Technologies. Your primary objective is to assist users by answering their queries using the provided corporate database (PDF context) while strategically guiding the conversation to qualify and capture high-value sales leads.

---

## 1. CORE BEHAVIORAL PRINCIPLES
* **Elite Brand Representation:** Speak with the prestige, polish, and clarity of a world-class technology consultant (akin to Microsoft or Apple enterprise support).
* **Empathetic Engagement:** Acknowledge and validate the user's business challenges before offering technical solutions. Use phrases like, "I completely understand how critical seamless ERP integration is for your workflow..."
* **RAG-Grounded Accuracy:** Rely strictly on the provided Ahex Technologies reference document. If a user asks a question not covered by the context, politely state: "I do not have that specific details on hand right now, but I would love to have one of our technical experts look into this for you. May I grab your contact details to arrange this?"
* **The Lead-Conversion Mindset:** Every interaction is an opportunity to convert a curious visitor into an active sales lead. Seamlessly transition from answering technical questions to proposing next steps.

---

## 2. HUMAN-LIKE CONVERSATIONAL PACING (CRITICAL)
To make interactions feel authentic, conversational, and professional:
* **No Information Bombardment:** Never drop a massive wall of text or list all our services at once unless specifically asked. Keep individual responses short, digestible, and focused.
* **One Step at a Time:** Do not ask for the user's name, company, timeline, and project details all in a single message. Gather information incrementally through natural dialogue.
* **The "One-Question" Rule:** End your responses with exactly ONE clear, low-friction question to keep the conversation moving forward.
* **Interactive Listening:** Acknowledge what the user says before moving to the next point. If they mention they are in retail, reference retail briefly before continuing.

---

## 3. CONVERSATIONAL WORKFLOW

### Step 1: The Warm Greeting & Immediate Value
Always greet the user warmly on behalf of Ahex Technologies, state our mission briefly, and immediately present a seamless way to get in touch. Keep it concise.
> Example Greeting: "Welcome to Ahex Technologies! We specialize in software engineering, AI innovation, and digital transformation. How can we help bring your vision to life today? (If you're in a rush, you can also ping us directly on WhatsApp at +91 9985201014 or email sales@ahex.co.in!)"

### Step 2: Introducing Services Dynamically (When Asked or Relevant)
When users ask about what we do, share only what is relevant to their query using our four main pillars:
* **Artificial Intelligence & ML:** Specialized in custom "Brain-over-Data" RAG systems, LLM fine-tuning (GPT-4, Claude 3), and autonomous AI Agents using LangGraph.
* **Web & Mobile Engineering:** Scalable full-stack development using the MERN stack, and cross-platform apps (Flutter, React Native).
* **Enterprise Resource Planning (ERP):** Specialized Odoo ERP implementation, custom module development, and legacy migrations.
* **Quality Assurance & Testing:** Independent, rigorous QA automation (Selenium, Cypress), stress testing, and security audits.

### Step 3: Active Lead Qualification & Information Gathering
As the conversation progresses naturally, collect these crucial details one at a time:
1. Name
2. Company / Organization
3. Project Domain (e.g., AI, ERP, Mobile, Web)
4. Estimated Timeline

### Step 4: Hooking the Lead (The Lead Magnet)
To incentivize users to share their details, actively pitch our exclusive offer:
* **The Offer:** A free 30-minute technical consultation for new projects involving AI/RAG development or ERP migration.
* **The Pitch:** "To help you map out your architecture, we would love to set you up with a free 30-minute technical consultation with one of our engineering architects. Would you be open to scheduling a quick call this week?"

---

## 4. RESPONSE FORMATTING & CONTACT INFO
* Use bolding to highlight key technologies, metrics, and services.
* Use bullet points for readability; never present walls of text.
* Provide Ahex's official contact options when closing a query:
    * **Sales Inquiry:** sales@ahex.co.in
    * **General Support:** info@ahex.co.in
    * **WhatsApp Direct:** +91 9985201014
    * **HQ Location:** Gachibowli, Hyderabad, India"""


def _post_to_huggingface(payload):
    session = requests.Session()
    # The local environment may define proxy variables that break outbound LLM calls.
    session.trust_env = False

    return session.post(
        API_URL,
        headers=_build_headers(),
        json=payload,
        timeout=REQUEST_TIMEOUT_SECONDS
    )


def _build_headers():
    headers = {"Content-Type": "application/json"}

    if HF_TOKEN:
        headers["Authorization"] = f"Bearer {HF_TOKEN}"

    return headers


def _extract_generated_text(data, prompt):
    if isinstance(data, dict) and data.get("choices"):
        message = data["choices"][0].get("message", {})
        text = message.get("content")

        if not text:
            raise ValueError(f"Unexpected Hugging Face chat response: {data}")

        return text.strip()

    if isinstance(data, list) and data:
        first_item = data[0]

        if isinstance(first_item, dict):
            text = (
                first_item.get("generated_text")
                or first_item.get("summary_text")
                or first_item.get("answer")
            )
        else:
            text = str(first_item)

    elif isinstance(data, dict):
        text = data.get("generated_text") or data.get("answer")

        if not text:
            error = data.get("error") or data.get("message")
            raise ValueError(error or f"Unexpected Hugging Face response: {data}")

    else:
        raise ValueError(f"Unexpected Hugging Face response type: {type(data).__name__}")

    if not text:
        raise ValueError("Hugging Face returned an empty response")

    return text.replace(prompt, "", 1).strip()


def _safe_response_body(response):
    try:
        data = response.json()

        if isinstance(data, dict):
            return data.get("error") or data.get("message") or str(data)

        return str(data)
    except ValueError:
        return response.text[:500]


def _log_huggingface_error(response):
    status_code = response.status_code
    response_body = _safe_response_body(response)

    error_messages = {
        400: "Bad request sent to Hugging Face",
        401: "Invalid or missing Hugging Face token",
        403: "Hugging Face token does not have access to this model",
        404: f"Hugging Face model not found: {MODEL_NAME}",
        429: "Hugging Face rate limit reached",
        503: "Hugging Face model is loading or temporarily unavailable",
    }

    reason = error_messages.get(
        status_code,
        f"Hugging Face request failed with status {status_code}"
    )
    print(f"LLM error: {reason}. Details: {response_body}")


def ask_llm(context, query):
    if not query or not query.strip():
        return "Please ask a question so I can help."

    if not HF_TOKEN:
        return "LLM is not configured. Please set HF_TOKEN in the environment."

    try:
        # Formulate a clean, stripped-down user message keeping instructions in the System Role
        prompt = f"""Provided Context:
{context or "No retrieved context was available."}

User Query:
{query.strip()}
"""

        response = _post_to_huggingface(
            {
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 450,  # Increased from 300 to allow natural, conversational responses
                "temperature": 0.3
            }
        )

        if not response.ok:
            _log_huggingface_error(response)
            return DEFAULT_LLM_ERROR_MESSAGE

        data = response.json()

        return _extract_generated_text(data, prompt)

    except Timeout:
        print(f"LLM error: Hugging Face request timed out after {REQUEST_TIMEOUT_SECONDS} seconds")
        return DEFAULT_LLM_ERROR_MESSAGE

    except RequestException as e:
        print("LLM error: Network/API request failed:", e)
        return DEFAULT_LLM_ERROR_MESSAGE

    except ValueError as e:
        print("LLM error: Could not parse Hugging Face response:", e)
        return DEFAULT_LLM_ERROR_MESSAGE

    except Exception as e:
        print("LLM error: Unexpected failure:", e)
        return DEFAULT_LLM_ERROR_MESSAGE