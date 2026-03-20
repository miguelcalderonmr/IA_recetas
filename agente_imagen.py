import requests
import base64
import os

# -----------------------------
# CONFIGURACIÓN
# -----------------------------
API_KEY = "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"
RUTA_IMAGEN = "pollo_patatas.jpg"

# Modelo con visión (mejor opción)
MODELO = "openai/gpt-4o-mini"

URL = "https://openrouter.ai/api/v1/chat/completions"

# -----------------------------
# VERIFICAR IMAGEN
# -----------------------------
if not os.path.exists(RUTA_IMAGEN):
    raise FileNotFoundError(f"No se encontró la imagen: {RUTA_IMAGEN}")

# -----------------------------
# CONVERTIR A BASE64
# -----------------------------
with open(RUTA_IMAGEN, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode("utf-8")

# -----------------------------
# PROMPT ULTRA MEJORADO
# -----------------------------
prompt = """
Eres un sistema de visión artificial experto en análisis de alimentos.

OBLIGATORIO:
- Debes analizar la imagen.
- Describe SOLO lo que ves.
- Identifica ingredientes visibles con alta precisión.
- NO digas que no puedes ver la imagen.
- NO inventes ingredientes.
- Si algo no se ve claramente, indícalo como "no identificable".

Luego:

Explica cómo preparar EXACTAMENTE ese plato paso a paso.

FORMATO OBLIGATORIO:
1. Ingredientes visibles
2. Preparación
3. Cocinado
4. Emplatado

Sé preciso, técnico y realista.
"""

# -----------------------------
# PETICIÓN A OPENROUTER
# -----------------------------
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
            "temperature": 0.2  # 🔥 reduce inventos
        },
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    # -----------------------------
    # VALIDACIÓN
    # -----------------------------
    if "choices" not in data:
        print("❌ Error en respuesta:")
        print(data)
    else:
        contenido = data["choices"][0]["message"]["content"].strip()

        if not contenido:
            print("⚠️ Respuesta vacía del modelo.")
        else:
            print("\n--- 🍽️ RESULTADO ---\n")
            print(contenido)

except requests.exceptions.RequestException as e:
    print("\n❌ Error de conexión:")
    print(e)

except Exception as e:
    print("\n❌ Error inesperado:")
    print(e)