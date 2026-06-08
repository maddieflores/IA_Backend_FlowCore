import requests
import json

API_KEY = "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"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

def evaluar_riesgo_y_ruta(procedure_id: str, current_node: str, historical_times: list[float]):
    if not historical_times:
        historical_times = []
        
    n = len(historical_times)
    promedio = sum(historical_times) / n if n > 0 else 0.0
    max_t = max(historical_times) if n > 0 else 0.0
    min_t = min(historical_times) if n > 0 else 0.0

    # Clasificación heurística inicial
    riesgo_sugerido = "BAJO"
    if promedio > 48.0:
        riesgo_sugerido = "ALTO"
    elif promedio > 24.0:
        riesgo_sugerido = "MEDIO"

    system_prompt = """
    Eres un Analista de Riesgos y Consultor de Procesos BPM experto en FLOWCORE IA.
    Tu tarea es evaluar el riesgo de retrasos o fallas en el nodo actual de un trámite en ejecución.
    Debes generar un JSON estructurado con la evaluación cuantitativa y cualitativa del riesgo, además de recomendaciones.
    """

    user_prompt = f"""
    Evaluación para:
    - Trámite ID: {procedure_id}
    - Nodo Actual: {current_node}
    - Historial de Tiempos de Ejecución (en horas): {historical_times}
    - Número de ejecuciones históricas: {n}
    - Tiempo Promedio: {promedio:.2f} horas
    - Tiempo Máximo: {max_t:.2f} horas
    - Tiempo Mínimo: {min_t:.2f} horas
    - Riesgo Heurístico Preliminar: {riesgo_sugerido}

    Por favor, genera una evaluación formal de riesgos detallada.
    El formato de respuesta JSON debe ser exactamente:
    {{
      "riesgo": "BAJO" | "MEDIO" | "ALTO",
      "tiempo_promedio_horas": {promedio:.2f},
      "alerta_cuello_botella": true | false,  // true si promedio supera las 24 horas o hay mucha desviación
      "analisis_detallado": "Explicación detallada en español sobre la probabilidad de retraso en este nodo basándote en los datos.",
      "recomendaciones": [
         "Recomendación / Acción correctiva 1",
         "Recomendación / Acción correctiva 2",
         "Recomendación / Acción correctiva 3"
      ]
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
            {"role": "user", "content": user_prompt}
        ],
        "response_format": {"type": "json_object"}
    }

    res = requests.post(GROQ_URL, json=payload, headers=headers)
    if res.status_code == 200:
        content_str = res.json()["choices"][0]["message"]["content"]
        return json.loads(content_str)
    else:
        raise Exception(f"Error de API Groq: {res.text}")
