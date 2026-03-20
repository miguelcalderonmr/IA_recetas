import requests
import random
import re

# -------------------------
# UI
# -------------------------
preguntas_iniciales = [
    "¡Hola! ¿Qué deseas cocinar hoy? 🍳",
    "¡Bienvenido! 😄 Dime los ingredientes que tienes.",
    "¡Hora del desafío culinario! 😎 ¿Qué tienes en tu cocina?",
]

print(random.choice(preguntas_iniciales))
ingredientes_input = input(">>> ").strip().lower()

# Normalizar ingredientes
ingredientes_lista = [i.strip() for i in re.split(r"[,\sy]+", ingredientes_input) if i.strip()]
ingredientes = ", ".join(ingredientes_lista)

# -------------------------
# PROMPT ULTRA ESTRICTO
# -------------------------
prompt = f"""
Eres un chef profesional.

REGLAS ESTRICTAS:
- SOLO usa estos ingredientes: {ingredientes}
- NO añadas ingredientes extra
- NO inventes ingredientes
- NO uses técnicas irreales
- NO repitas recetas

TAREA:
Genera EXACTAMENTE 2 recetas diferentes.

IMPORTANTE:
- Las recetas deben ser reales y comunes
- Nada de cosas raras o inventadas

FORMATO:

Receta 1:
Nombre:
Ingredientes:
- ...
Pasos:
1.
2.
3.

Receta 2:
Nombre:
Ingredientes:
- ...
Pasos:
1.
2.
3.

Al final escribe:
¿Cuál deseas preparar primero?

Responde SOLO en español.
"""

# -------------------------
# LLAMADA A OLLAMA
# -------------------------
try:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2",  # modelo recomendado
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.05,   # 🔥 mínimo error
                "top_p": 0.5,
                "repeat_penalty": 1.2,
                "num_predict": 900
            }
        },
        timeout=120
    )

    data = response.json()
    recetas = data.get("response", "").strip()

    # -------------------------
    # VALIDACIÓN BÁSICA
    # -------------------------
    if not recetas:
        print("\n❌ Error: respuesta vacía del modelo.\n")
        exit()

    if "ERROR" in recetas:
        print("\n❌ El modelo no pudo generar recetas válidas.\n")
        exit()

    # Validación de formato mínimo
    if "Receta" not in recetas:
        print("\n⚠️ Respuesta con formato incorrecto:\n")
    
    print("\n--- 🍽️ RECETAS GENERADAS ---\n")
    print(recetas)

except requests.exceptions.RequestException as e:
    print("\n❌ Error de conexión con Ollama:")
    print(e)

except Exception as e:
    print("\n❌ Error inesperado:")
    print(e)