import requests
import re
import os

# ==========================================
# CONFIGURACIÓN
# ==========================================
API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = ""  # <-- PON TU CLAVE AQUÍ
MODEL = "meta-llama/llama-3.1-70b-instruct"

def agente_ia(prompt, system_prompt):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1 
    }
    try:
        res = requests.post(API_URL, headers=headers, json=data, timeout=40)
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error en la conexión: {e}"

# ==========================================
# LÓGICA DE EXTRACCIÓN Y VALIDACIÓN
# ==========================================
def extraer_calorias_flexible(texto):
    """Detecta patrones de calorías ignorando el total final para no duplicar."""
    patrones = [
        r"(?:CAL|Calorías|Calorias)[:\s]*(\d+)",
        r"(\d+)\s*kcal"
    ]
    
    encontrados = []
    for p in patrones:
        matches = re.findall(p, texto, re.IGNORECASE)
        if matches:
            for m in matches:
                encontrados.append(int(m))
    
    if not encontrados:
        return 0
        
    # Si la IA puso una lista de comidas y luego un 'Total: 2000'
    # el 2000 será la suma de los anteriores. Lo detectamos para no sumarlo dos veces.
    if len(encontrados) > 1:
        suma_previa = sum(encontrados[:-1])
        if suma_previa == encontrados[-1]:
            return suma_previa # Retornamos la suma de las partes
            
    return sum(encontrados)

# ==========================================
# GENERACIÓN DEL PLAN (AGENTE 1)
# ==========================================
def generar_plan_nutricional(c_obj, p_obj):
    system_prompt = f"""Eres un Nutricionista Matemático Riguroso.
    Tu misión: Crear un menú donde la suma de calorías sea EXACTAMENTE {c_obj}.
    
    FORMATO OBLIGATORIO:
    - Plato: [Nombre]
    - Calorías: CAL: [número]
    - Proteína: PROT: [número]g
    
    Sé directo, sin introducciones innecesarias."""

    prompt = f"Genera un plan de 4 comidas para un total de {c_obj} kcal y {p_obj}g de proteína."
    
    for intento in range(3):
        print(f"🔄 Intentando cuadrar calorías (Intento {intento+1})...")
        plan = agente_ia(prompt, system_prompt)
        suma = extraer_calorias_flexible(plan)
        
        print(f"📊 Suma detectada por el script: {suma} kcal")
        
        if abs(suma - c_obj) <= 20:
            print("✅ Plan verificado matemáticamente.")
            return plan
        
        prompt = f"El plan anterior sumaba {suma} kcal. AJUSTA las calorías de cada plato para que sumen EXACTAMENTE {c_obj}. Usa el formato CAL: [número]."
        
    return plan

# ==========================================
# MAIN - EJECUCIÓN
# ==========================================
print("🍎 ASISTENTE NUTRICIONAL INTELIGENTE V4\n")

try:
    c_target = int(input("Introduce las calorías objetivo (ej. 2000): "))
    p_target = int(input("Introduce la proteína objetivo (ej. 120): "))

    # 1. Generar el plan base
    plan_final = generar_plan_nutricional(c_target, p_target)
    print("\n" + "="*40)
    print("📋 PLAN DIARIO")
    print("="*40)
    print(plan_final)

    # 2. Generar las recetas con gramajes coherentes (AGENTE 2)
    print("\n🍳 Generando recetas con gramajes precisos...")
    
    prompt_recetas = f"""
    Actúa como un Chef Nutricionista. Basándote en este plan:
    {plan_final}

    TAREA:
    1. Escribe la receta para cada plato.
    2. Calcula y escribe los GRAMOS EXACTOS de cada ingrediente (ej. 185g de pollo) para que las calorías de la receta coincidan con el plan.
    3. No digas 'una pieza' o 'un puñado', usa GRAMOS.
    4. Al final de cada receta, pon una tabla pequeña con: Ingrediente | Peso (g) | Calorías.
    """
    
    recetas_detalladas = agente_ia(prompt_recetas, "Eres un chef experto en nutrición y pesaje.")
    print("\n" + "="*40)
    print("🍳 RECETAS PASO A PASO")
    print("="*40)
    print(recetas_detalladas)

    # 3. Guardar en archivo
    with open("plan_nutricional.txt", "w", encoding="utf-8") as f:
        f.write(f"PLAN NUTRICIONAL - OBJETIVO {c_target} KCAL\n")
        f.write("="*30 + "\n")
        f.write(plan_final)
        f.write("\n\n" + "="*30 + "\n")
        f.write("RECETAS DETALLADAS\n")
        f.write(recetas_detalladas)
    
    print(f"\n💾 ¡Todo listo! He guardado tu plan y recetas en 'plan_nutricional.txt'")

except ValueError:
    print("❌ Error: Por favor introduce solo números enteros.")
