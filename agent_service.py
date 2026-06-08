import requests
import json

API_KEY = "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"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
BACKEND_URL = "http://localhost:8080/api"

def classificar_solicitud_y_requisitos(text: str):
    # Obtener políticas activas desde el backend de Spring Boot
    politicas = []
    try:
        r = requests.get(f"{BACKEND_URL}/politicas/activas", timeout=5)
        if r.status_code == 200:
            politicas = r.json()
    except Exception as e:
        print(f"Error al obtener políticas activas: {e}")

    # Formatear políticas para el prompt del LLM
    politicas_context = ""
    if politicas:
        politicas_context = "\n".join([
            f"- ID: {p.get('id')}, Nombre: {p.get('nombre')}, Descripción: {p.get('descripcion')}"
            for p in politicas
        ])
    else:
        politicas_context = "No hay políticas activas registradas en este momento."

    system_prompt = f"""
    Eres un Agente Front-Desk inteligente experto en atención al cliente y clasificación de trámites para FLOWCORE IA.
    Tu objetivo es analizar la solicitud en lenguaje natural del cliente y clasificarla en una de las Políticas de Workflow activas.

    Políticas Activas Disponibles en el Sistema:
    {politicas_context}

    Analiza detalladamente la solicitud del cliente y genera un JSON con la siguiente estructura exacta:
    {{
      "politica_id": "ID de la política recomendada (debe coincidir con uno de los IDs de la lista si hay coincidencia clara, de lo contrario null)",
      "nombre_politica": "Nombre de la política clasificada (o 'No clasificado')",
      "confianza": 0.95,  // Puntuación de confianza de la clasificación de 0.0 a 1.0
      "resumen_solicitud": "Resumen amigable de la solicitud del usuario en una sola frase",
      "requisitos_extraidos": ["Lista de documentos, requisitos o información que el usuario menciona tener o que son necesarios para este trámite"],
      "datos_formulario_sugeridos": {{
         // Claves y valores de datos que se puedan extraer del texto (ej: nombre, cedula, telefono, monto, correo, etc.)
      }},
      "mensaje": "Mensaje cordial de respuesta al cliente en español explicando la clasificación y los siguientes pasos."
    }}
    """

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Solicitud del cliente: {text}"}
        ],
        "response_format": {"type": "json_object"}
    }

    res = requests.post(GROQ_URL, json=payload, headers=headers)
    if res.status_code == 200:
        content_str = res.json()["choices"][0]["message"]["content"]
        return json.loads(content_str)
    else:
        raise Exception(f"Error de API Groq: {res.text}")
