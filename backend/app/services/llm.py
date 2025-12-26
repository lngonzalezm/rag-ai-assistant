import os
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
    from openai import RateLimitError
except ImportError:
    OpenAI = None
    RateLimitError = Exception


MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")


def generate_response(context: str, question: str) -> str:
    """
    Genera respuesta usando OpenAI SIEMPRE.
    No existe modo mock ni respuestas simuladas.
    """

    if OpenAI is None:
        return (
            "El cliente de OpenAI no está instalado en este entorno. "
            "Instálalo con: pip install openai"
        )

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return (
            "No se encontró la variable de entorno OPENAI_API_KEY. "
            "Configúrala antes de ejecutar el backend."
        )

    client = OpenAI(api_key=api_key)

    prompt = f"""
            Eres un asistente para desarrolladores. Responde SOLO usando la información del CONTEXTO proporcionado.

            Trátame como a un compañero de trabajo: dame ideas técnicamente sólidas con explicaciones claras.
            Cuando sea útil, incluye sugerencias adicionales o posibles mejoras.

            En tus respuestas, céntrate especialmente en:
            - el significado de los términos técnicos mencionados,
            - las posibles acciones o decisiones derivadas,
            - y su impacto técnico.

            Si la respuesta no se encuentra en el contexto, indícalo de forma clara y amable diciendo
            que no cuentas con suficiente información para responder.

            Procura que tus respuestas sean breves, claras y útiles.

            CONTEXTO:
            {context}

            PREGUNTA:
            {question}
    """

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "Eres un asistente técnico para desarrolladores."
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        return response.choices[0].message.content

    except RateLimitError:
        return (
            "No puedo llamar al modelo de OpenAI porque la cuota de la API está agotada "
            "('insufficient_quota'). Configura billing o usa otra API Key."
        )

    except Exception as e:
        return f"Error llamando al LLM de OpenAI: {e}"
