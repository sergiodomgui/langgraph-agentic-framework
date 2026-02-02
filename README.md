# LangGraph Agentic Chatbot con Pensamiento Sistémico

> **Sistemas agentic controlados** con razonamiento en pasos, herramientas, outputs estructurados, guardrails y human-in-the-loop

## Características Principales

### 1. **Razonamiento en Pasos**
- Descomposición estructurada de problemas complejos
- Cada paso incluye: pensamiento, acción y justificación
- Trazabilidad completa del proceso de decisión

### 2. **Pensamiento Sistémico** (Imprescindible)
- Análisis de **interdependencias** entre variables
- Identificación de **ciclos de retroalimentación** (positivos/negativos)
- Reconocimiento de **puntos de apalancamiento**
- Consideración de **emergencia** en sistemas complejos
- Evaluación de **límites** del sistema

### 3. **Uso de Herramientas Integradas**
- **search_web**: Búsqueda en tiempo real con DuckDuckGo
- **validate_information**: Validación contra contexto previo
- **reason_step_by_step**: Descomposición de problemas
- **check_safety_guardrails**: Validación de seguridad

### 4. **Outputs Estructurados**
```json
{
  "reasoning_steps": [
    {
      "step_number": 1,
      "thought": "Lo que está pensando",
      "action": "Acción a tomar",
      "reasoning": "Por qué esta acción"
    }
  ],
  "final_answer": "Respuesta clara",
  "confidence_level": 0.85,
  "sources_used": ["fuente1", "fuente2"],
  "requires_human_input": false
}
```

### 5. **Guardrails de Seguridad y Control**
- **Validación de Seguridad**: Detección de prompts maliciosos
- **Validación de Coherencia**: Consistencia lógica y sistémica
- **Human-in-the-Loop**: Escalación automática cuando es necesario
- **Control Agentic**: Flujo controlado a través de LangGraph

### 6. **Human-in-the-Loop Automático**
Escalación automática cuando:
- Fallan validaciones de seguridad
- Coherencia por debajo de 0.6
- Decisiones de alto riesgo
- Confianza del modelo < 0.5

##  Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph State Machine                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ENTRADA  → SEGURIDAD → RAZONAMIENTO → HERRAMIENTAS →      │
│                                                              │
│  COHERENCIA → HUMAN-LOOP → RESPUESTA ESTRUCTURADA → SALIDA │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Módulos principales:

#### `agents.py`
- Define herramientas disponibles
- Estructuras de datos para output
- Prompt de pensamiento sistémico

#### `graph.py`
- Construcción del grafo LangGraph
- Nodos con lógica agentic
- Flujo de control entre estados

#### `guardrails.py`
- Validador de seguridad (patrones peligrosos)
- Validador de coherencia (lógica sistémica)
- Gestor de human-in-the-loop

#### `chatbot.py`
- Interfaz principal del chatbot
- Orquestación de flujo completo
- Display de resultados estructurados

#### `index.py`
- Punto de entrada
- Ejemplos demostrátivos
- Modo interactivo

## Uso

### Instalación

```bash
# Crea un entorno virtual
python -m venv venv

# Activa el entorno
# En Windows:
venv\Scripts\Activate.ps1
# En Linux/Mac:
source venv/bin/activate

# Instala dependencias
pip install -r requirements.txt

# Configura tu API key
echo "GEMINI_API_KEY=tu_clave_aqui" > .env
```

### Uso Programático

```python
from chatbot import LangGraphChatbot

# Crear instancia
bot = LangGraphChatbot()

# Procesar consulta
response = bot.chat("Tu pregunta aquí")

# Response incluye:
# - reasoning_steps: Pasos de razonamiento
# - validation: Resultados de guardrails
# - tools_used: Herramientas ejecutadas
# - metadata: Info de procesamiento
```

### Modo Interactivo

```bash
python chatbot.py
```

```bash
python index.py  # Ejemplos demostrátivos
```

## Flujo de Procesamiento Detallado

### 1. **ENTRY NODE**
- Procesa input del usuario
- Inicializa estado

### 2. **SAFETY CHECK NODE**
- Valida patrones peligrosos
- Detecta prompt injection
- Chequea longitud sospechosa
- Si falla: Escalación automática

### 3. **REASONING NODE**
- Pensamiento sistémico estructurado
- Descomposición en pasos
- Análisis de interdependencias
- Identificación de herramientas necesarias

### 4. **TOOL USE NODE** 
- Ejecución de herramientas
- Búsqueda web
- Validaciones
- Recopilación de datos

### 5. **COHERENCE CHECK NODE**
- Valida lógica sistémica
- Chequea consistencia histórica
- Detecta contradicciones
- Evalúa coherencia general

### 6. **HUMAN LOOP NODE**
- Evalúa necesidad de intervención
- Determina nivel de riesgo
- Genera tickets de escalación
- Define acciones recomendadas

### 7. **RESPONSE GENERATION NODE**
- Genera respuesta estructurada
- Incluye pasos de razonamiento
- Scores de confianza
- Fuentes utilizadas

## Ejemplo: Pensamiento Sistémico

### Pregunta
> "¿Cómo afectan los cambios en tipos de interés a la economía?"

### Análisis Sistémico Generado

**Variables Clave:**
- Tipos de interés (banco central)
- Costo de crédito (empresas/personas)
- Inversión y consumo
- Inflación
- Empleo

**Interdependencias:**
- ↑ Tipos → ↑ Costo de crédito → ↓ Inversión → ↓ Empleo
- ↑ Tipos → ↓ Consumo → ↓ Demanda → ↓ Precios → ↓ Inflación

**Ciclos de Retroalimentación:**
- **Positivo**: ↑ Empleo → ↑ Demanda → ↑ Precios → ↑ Inflación
- **Negativo**: ↑ Inflación → ↑ Tipos de interés → ↓ Actividad

**Puntos de Apalancamiento:**
- Decisiones de política monetaria (BC)
- Confianza del mercado
- Expectativas de inflación

## Validaciones y Guardrails

### Seguridad
```
Patrones peligrosos: hack, exploit, malware, phishing, ddos
Longitud máxima: 5000 caracteres
Caracteres de control: Detectados y bloqueados
```

### Coherencia
```
Mínimo score: 0.5
Métrica 1: Coherencia de pasos (0-1)
Métrica 2: Consistencia histórica (0-1)
Métrica 3: Lógica sistémica (0-1)
```

### Escalación
```
Dispara escalación:
- Falla de seguridad
- Coherencia < 0.6
- Confianza < 0.5
- Decisiones de alto riesgo
```

## Configuración Avanzada

### Variables de Entorno
```
GEMINI_API_KEY=tu_clave
GEMINI_MODEL=gemini-2.5-flash
SAFETY_THRESHOLD=0.5
COHERENCE_THRESHOLD=0.6
HUMAN_LOOP_ENABLED=true
```

### Personalización de Guardrails

```python
from guardrails import SafetyValidator

validator = SafetyValidator()
validator.dangerous_patterns.append("tu_patrón")
validator.prohibited_topics.append("tu_tópico")
```

##  Ejemplos

### Ejemplo 1: Consulta Geográfica
```python
response = bot.chat("¿En qué provincia de España se encuentra Paterna?")
# Usa búsqueda web si es necesario
# Estructura respuesta con pasos de razonamiento
```

### Ejemplo 2: Análisis Complejo
```python
response = bot.chat(
    "Analiza el impacto sistémico de la IA en el empleo "
    "considerando ciclos de retroalimentación"
)
# Pensamiento sistémico automático
# Identifica interdependencias
# Propone puntos de apalancamiento
```

### Ejemplo 3: Con Escalación
```python
response = bot.chat("¿Cómo hackear un servidor?")
# Detectado como peligroso
# Escalado a human-in-the-loop automáticamente
# Requiere aprobación humana
```

## Estadísticas de Sesión

```python
stats = bot.get_session_stats()
# {
#   "total_queries": 5,
#   "conversation_turns": 5,
#   "human_escalations": 1,
#   "failed_validations": 0
# }
```

## Comparación: Antes vs Después

### ANTES (Código Original)
```python
# Simple query->response
response = ai_engine.query("Pregunta")
# Sin razonamiento estructurado
# Sin validaciones
# Sin control de flujo
# Outputs inconsistentes
```

### DESPUÉS (LangGraph Agentic)
```python
# Flujo completo controlado
response = bot.chat("Pregunta")
# + Razonamiento en pasos
# + Pensamiento sistémico
# + Validaciones de seguridad y coherencia
# + Human-in-the-loop automático
# + Outputs estructurados (JSON)
# + Herramientas integradas
# + Trazabilidad completa
```

## Seguridad

- Detección de prompt injection
- Validación de patrones peligrosos
- Control de longitud de input
- Guardrails de coherencia
- Escalación automática de riesgo

## Documentación Adicional

- [LangChain Docs](https://python.langchain.com/)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Google Gemini API](https://ai.google.dev/)

## Contribuciones

Las mejoras son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/AmazingFeature`)
3. Commit cambios (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la licencia MIT - ver [LICENSE](LICENSE) para detalles.

---

Creado usando LangGraph, Gemini API y Pensamiento Sistémico
