import requests
import json

API_KEY = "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"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
BACKEND_URL = "http://localhost:8080/api"

def procesar_prompt_reporte(prompt: str):
    # Paso 1: Extraer las 3 variables obligatorias utilizando LLM (procesamiento NLP)
    extraction_prompt = """
    Analiza la solicitud del usuario en lenguaje natural y extrae exactamente las siguientes tres variables obligatorias para la generación del reporte:
    1. 'departamento': El departamento o proceso del que se piden datos (ej: 'Legal', 'Finanzas', 'Operaciones', 'Todos'). Si no se menciona o está implícito, debe ser null.
    2. 'rango_tiempo': El rango de tiempo o periodo evaluado solicitado (ej: 'último mes', 'últimos 3 meses', 'este año', etc.). Si no se menciona, debe ser null.
    3. 'formato': El formato de exportación del reporte solicitado (ej: 'Markdown', 'PDF', 'HTML', 'CSV'). Si no se menciona, debe ser null.

    Responde ÚNICAMENTE con un objeto JSON estructurado con estas tres claves. Ejemplo:
    {
      "departamento": "Legal",
      "rango_tiempo": "últimos 3 meses",
      "formato": "PDF"
    }
    """

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": extraction_prompt},
            {"role": "user", "content": f"Solicitud del usuario: {prompt}"}
        ],
        "response_format": {"type": "json_object"}
    }

    # Llamada a Groq para extraer las variables de control
    res = requests.post(GROQ_URL, json=payload, headers=headers)
    if res.status_code != 200:
        raise Exception(f"Error de API Groq (Extracción): {res.text}")

    extracted_data = json.loads(res.json()["choices"][0]["message"]["content"])
    
    dept = extracted_data.get("departamento")
    rango = extracted_data.get("rango_tiempo")
    formato = extracted_data.get("formato")

    # Limpieza estándar por si el LLM devuelve textos que equivalen a nulo
    nulos = ["null", "none", "ninguno", "no especificado", "no mencionado", ""]
    if dept and str(dept).lower().strip() in nulos:
        dept = None
    if rango and str(rango).lower().strip() in nulos:
        rango = None
    if formato and str(formato).lower().strip() in nulos:
        formato = None

    # Paso 2: Estructura de validación estricta (Las 3 variables obligatorias)
    variables_faltantes = []
    preguntas = []
    
    if not dept:
        variables_faltantes.append("departamento")
        preguntas.append("¿De qué departamento o proceso deseas generar el reporte? (Ejemplo: Legal, Finanzas, Operaciones o Todos)")
    if not rango:
        variables_faltantes.append("rango_tiempo")
        preguntas.append("¿Qué rango de tiempo o período deseas evaluar? (Ejemplo: último mes, últimos 3 meses, este año)")
    if not formato:
        variables_faltantes.append("formato")
        preguntas.append("¿En qué formato deseas que se exporte el reporte? (Ejemplo: Markdown, PDF, HTML, CSV)")

    # Si falta al menos una variable, retornamos el JSON con preguntas interactivas de aclaración
    if variables_faltantes:
        mensaje_aclaracion = "Hola. Para generar el reporte ejecutivo correcto, necesito que definamos:\n" + \
                             "\n".join([f"- {p}" for p in preguntas])
        return {
            "falta_informacion": True,
            "variables_faltantes": variables_faltantes,
            "preguntas_aclaracion": preguntas,
            "departamento": dept,
            "rango_tiempo": rango,
            "formato": formato,
            "mensaje": mensaje_aclaracion
        }

    # Paso 3: Si están todas las variables obligatorias, generamos el reporte dinámico
    analytics_data = {}
    try:
        r = requests.get(f"{BACKEND_URL}/analytics/departamentos", timeout=5)
        if r.status_code == 200:
            analytics_data = r.json()
    except Exception as e:
        print(f"Error al obtener analíticas reales del backend: {e}")

    report_prompt = f"""
    Eres un Generador Dinámico de Reportes Ejecutivos de FLOWCORE IA.
    Tu trabajo es redactar el reporte de rendimiento solicitado utilizando los datos reales del sistema.

    Parámetros de Reporte:
    - Departamento/Proceso: {dept}
    - Período: {rango}
    - Formato de salida: {formato}

    Datos Históricos de Tiempos Promedio por Departamento (en minutos):
    {json.dumps(analytics_data, indent=2)}

    Responde ÚNICAMENTE con un JSON que tenga exactamente la siguiente estructura, redactando el contenido de forma formal y detallada adaptado al formato {formato}:
    {{
      "falta_informacion": false,
      "departamento": "{dept}",
      "rango_tiempo": "{rango}",
      "formato": "{formato}",
      "titulo": "Reporte de Rendimiento - {dept} ({rango})",
      "introduccion": "Introducción formal sobre las actividades del departamento {dept} durante el período {rango}.",
      "contenido_markdown": "Cuerpo detallado del reporte formateado en base a {formato} (utiliza títulos, listas y tablas markdown si aplica. Usa los datos reales de tiempos de duración para las comparaciones)",
      "metodologia": "Extracción de métricas de workflow a través del motor de base de datos y procesamiento de lenguaje natural con Llama 3.3.",
      "conclusiones": [
         "Conclusión sobre la eficiencia basada en los tiempos de duración",
         "Conclusión cualitativa sobre cuellos de botella"
      ],
      "sugerencias_optimizacion": [
         "Recomendación para agilizar las tareas en {dept}",
         "Propuesta de optimización general"
      ]
    }}
    """

    payload_report = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": report_prompt},
            {"role": "user", "content": f"Genera el reporte definitivo para el prompt: {prompt}"}
        ],
        "response_format": {"type": "json_object"}
    }

    res_report = requests.post(GROQ_URL, json=payload_report, headers=headers)
    if res_report.status_code == 200:
        content_str = res_report.json()["choices"][0]["message"]["content"]
        return json.loads(content_str)
    else:
        raise Exception(f"Error de API Groq (Generación de Reporte): {res_report.text}")
