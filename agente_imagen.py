import requests
import base64
import os

API_KEY = "" #<-- Aqui va la clave de OpenRouter (no pongo la mia por razones obvias)
RUTA_IMAGEN = "pollo_patatas.jpg"
MODELO = "openai/gpt-4o-mini"
URL = "https://openrouter.ai/api/v1/chat/completions"

if not os.path.exists(RUTA_IMAGEN):
    raise FileNotFoundError(f"No se encontró la imagen: {RUTA_IMAGEN}")

with open(RUTA_IMAGEN, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode("utf-8")

# -----------------------------
# PROMPT PRO 🔥
# -----------------------------
prompt = """
Eres un experto en nutrición y cocina.

TAREAS:

1. Identifica el plato de la imagen
2. Lista ingredientes visibles
3. Explica cómo prepararlo
4. Calcula valores nutricionales aproximados:
   - Calorías
   - Proteínas
   - Carbohidratos
   - Grasas

5. Sugiere MEJORAS:
   - Más saludable
   - Más proteína
   - Menos calorías

FORMATO:

1. Plato identificado
2. Ingredientes
3. Preparación
4. Nutrición aproximada
5. Mejoras

Sé preciso y realista.
"""

print("🔍 Analizando imagen...\n")

try:
    response = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODELO,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "temperature": 0.3
        },
        timeout=60
    )

    data = response.json()
    contenido = data["choices"][0]["message"]["content"]

    print("\n--- 🍽️ RESULTADO ---\n")
    print(contenido)

except Exception as e:
    print("❌ Error:", e)
