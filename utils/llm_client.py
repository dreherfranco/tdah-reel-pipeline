"""
utils/llm_client.py — Cliente LLM unificado.

Proveedores soportados:
  groq       → Llama 3.3 70B (GRATIS, sin restricciones regionales)
  gemini     → Gemini 1.5 Flash (gratis via Google AI Studio)
  anthropic  → Claude (requiere credito)
  openai     → GPT-4o (requiere credito)
"""
import json
import config


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
    provider = config.LLM_PROVIDER.lower()
    if provider == "groq":
        return _call_groq(system_prompt, user_prompt, temperature)
    elif provider == "gemini":
        return _call_gemini(system_prompt, user_prompt, temperature)
    elif provider == "anthropic":
        return _call_anthropic(system_prompt, user_prompt, temperature)
    elif provider == "openai":
        return _call_openai(system_prompt, user_prompt, temperature)
    else:
        raise ValueError(f"Proveedor no reconocido: '{provider}'. Usar groq | gemini | anthropic | openai")


def call_llm_json(system_prompt: str, user_prompt: str) -> dict:
    raw = call_llm(system_prompt, user_prompt, temperature=0.1)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Respuesta no es JSON valido.\nError: {e}\nRespuesta:\n{raw[:500]}")


def _call_groq(system_prompt: str, user_prompt: str, temperature: float) -> str:
    from groq import Groq
    client = Groq(api_key=config.GROQ_API_KEY)
    response = client.chat.completions.create(
        model=config.GROQ_MODEL,
        temperature=temperature,
        max_tokens=2048,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
    )
    return response.choices[0].message.content

def _call_gemini(system_prompt: str, user_prompt: str, temperature: float) -> str:
    """Llama a Gemini via google-genai SDK."""
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        raise ImportError("Ejecutar: pip install google-genai")

    if not config.GEMINI_API_KEY:
        raise EnvironmentError("GEMINI_API_KEY no configurada en .env")

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
            max_output_tokens=2048,
        ),
    )
    return response.text


def _call_anthropic(system_prompt: str, user_prompt: str, temperature: float) -> str:
    try:
        import anthropic
    except ImportError:
        raise ImportError("Instalar: pip install anthropic")
    if not config.ANTHROPIC_API_KEY:
        raise EnvironmentError("ANTHROPIC_API_KEY no configurada en .env")
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=2048,
        temperature=temperature,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text


def _call_openai(system_prompt: str, user_prompt: str, temperature: float) -> str:
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("Instalar: pip install openai")
    if not config.OPENAI_API_KEY:
        raise EnvironmentError("OPENAI_API_KEY no configurada en .env")
    client = OpenAI(api_key=config.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
    )
    return response.choices[0].message.content
