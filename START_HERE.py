#!/usr/bin/env python3
"""
QUICKSTART INSTRUCTIONS
Instrucciones rápidas para comenzar inmediatamente
"""

INSTRUCTIONS = """
╔════════════════════════════════════════════════════════════════════════════╗
║                        INICIO RÁPIDO (5 MINUTOS)                        ║
╚════════════════════════════════════════════════════════════════════════════╝


PASO 1: PREPARACIÓN (2 minutos)
═══════════════════════════════════════════════════════════════════════════

1.1 Abrir terminal en el directorio del proyecto:
    cd langchain-ai-agent-google-gemini-main

1.2 Crear entorno virtual:
    python -m venv venv

1.3 Activar entorno (Windows):
    venv\Scripts\Activate.ps1

    (En Linux/Mac):
    source venv/bin/activate


PASO 2: DEPENDENCIAS Y CONFIGURACIÓN (2 minutos)
═══════════════════════════════════════════════════════════════════════════

2.1 Instalar paquetes:
    pip install -r requirements.txt

2.2 Obtener API key (gratis):
    - Ir a: https://aistudio.google.com/app/apikey
    - Click en "Create API Key"
    - Copiar tu clave

2.3 Crear archivo .env:
    Crear archivo .env en la raíz del proyecto con:
    
    GEMINI_API_KEY=tu_clave_aqui
    GEMINI_MODEL=gemini-2.5-flash


PASO 3: EJECUTAR (1 minuto)
═══════════════════════════════════════════════════════════════════════════

OPCIÓN A: Demo rápida (recomendado para primeros pasos)
    python quickstart.py
    
    → Te guía a través de ejemplos
    → Permite modo interactivo
    → Muestra estadísticas

OPCIÓN B: Modo interactivo directo
    python chatbot.py
    
    → Entra en sesión interactiva
    → Escribe tus preguntas
    → Escribe 'salir' para terminar

OPCIÓN C: Ver ejemplos básicos
    python index.py
    
    → Ejecuta 3 ejemplos demostrátivos
    → Muestra historial

OPCIÓN D: Ejemplos avanzados (temas complejos)
    python examples_advanced.py
    
    → 6 ejemplos de casos de uso avanzado
    → Menú interactivo
    → Demuestra características profundas


EJEMPLO RÁPIDO
═══════════════════════════════════════════════════════════════════════════

Desde Python:

    from chatbot import LangGraphChatbot
    
    bot = LangGraphChatbot()
    response = bot.chat("¿Cuál es el impacto sistémico de la IA?")
    
    print(response["response"]["final_answer"])
    print(f"Coherencia: {response['validation']['coherence_score']}")


DOCUMENTACIÓN
═══════════════════════════════════════════════════════════════════════════

README.md
  └─ Guía completa del sistema (LEER PRIMERO)

PROJECT_STRUCTURE.md
  └─ Estructura del proyecto

TECHNICAL_ARCHITECTURE.py
  └─ Detalles técnicos profundos

CONVERSION_SUMMARY.py
  └─ Resumen de qué se convirtió


PREGUNTAS FRECUENTES
═══════════════════════════════════════════════════════════════════════════

Q: ¿Dónde obtengo la API key?
A: https://aistudio.google.com/app/apikey (gratis)

Q: ¿Qué versión de Python necesito?
A: Python 3.10 o superior

Q: ¿Cómo desactivo los guardrails?
A: Edita config.py (no recomendado)

Q: ¿Puedo usar otro modelo LLM?
A: Sí, edita graph.py y cambia el modelo

Q: ¿Qué significa "pensamiento sistémico"?
A: Analizar sistemas considerando interdependencias y ciclos

Q: ¿Por qué me pide aprobación humana?
A: Escalación automática por seguridad o baja confianza

Q: ¿Cómo agrego más herramientas?
A: Edita agents.py y añade con @tool decorator


RECOMENDADO PARA PRINCIPIANTES
═══════════════════════════════════════════════════════════════════════════

1. Leer README.md (10 minutos)
2. Ejecutar: python quickstart.py (5 minutos)
3. Ejecutar: python examples_advanced.py (10 minutos)
4. Leer TECHNICAL_ARCHITECTURE.py (15 minutos)
5. Experimentar: python chatbot.py (sin límite)


CONSEJOS
═══════════════════════════════════════════════════════════════════════════

• El sistema es determinístico (mismo input = mismo output)
• Cada respuesta muestra pasos de razonamiento
• Todos los outputs están en JSON estructurado
• Los guardrails están activados por defecto
• El pensamiento sistémico ocurre automáticamente
• Los errores son trazables y explicables


SOLUCIÓN DE PROBLEMAS
═══════════════════════════════════════════════════════════════════════════

Error: "GEMINI_API_KEY not found"
  → Verifica que .env existe y tiene la clave

Error: "ModuleNotFoundError"
  → Ejecuta: pip install -r requirements.txt

Error: "Python version too old"
  → Instala Python 3.10+

Error: "API rate limit exceeded"
  → Espera unos minutos y reinicia

Error: "Connection timeout"
  → Verifica conexión a internet


VERIFICAR INSTALACIÓN
═══════════════════════════════════════════════════════════════════════════

Ejecuta en terminal:

    python -c "import langchain; import langgraph; print('OK')"

Si ves "OK", todo está correcto.


PRÓXIMOS PASOS
═══════════════════════════════════════════════════════════════════════════

1. Instalar dependencias
2. Configurar API key
3. Ejecutar quickstart.py
4. Leer README.md
5. Experimentar con tus propias preguntas
6. Revisar código fuente
7. Personalizar según tus necesidades


SOPORTE
═══════════════════════════════════════════════════════════════════════════

Archivos de ayuda:
  • README.md                   - Documentación principal
  • TECHNICAL_ARCHITECTURE.py   - Detalles técnicos
  • PROJECT_STRUCTURE.md        - Estructura del proyecto
  • Docstrings en código        - Ayuda inline

Ejemplos:
  • index.py                    - Ejemplos básicos
  • quickstart.py               - Demo interactiva
  • examples_advanced.py         - Casos avanzados


═════════════════════════════════════════════════════════════════════════════

¡LISTO PARA COMENZAR!

Ejecuta ahora: python quickstart.py

═════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(INSTRUCTIONS)
    
    # Intenta verificar instalación
    try:
        import langchain
        import langgraph
        print("\nDependencias verificadas correctamente")
    except ImportError as e:
        print(f"\n⚠️  Falta instalar: {e}")
        print("   Ejecuta: pip install -r requirements.txt")
