"""
ARQUITECTURA TÉCNICA: LangGraph Agentic Chatbot
Documentación detallada de la arquitectura y diseño
"""

# ============================================================================
# 1. VISIÓN GENERAL DEL SISTEMA
# ============================================================================

"""
El LangGraph Agentic Chatbot es un sistema de IA conversacional que implementa
control agentic completo mediante un grafo de estado explícito.

PRINCIPIOS CLAVE:
- Razonamiento en pasos explícitos y trazables
- Pensamiento sistémico como requisito fundamental
- Control agentic mediante LangGraph StateGraph
- Validaciones múltiples (seguridad, coherencia, lógica)
- Escalación automática a human-in-the-loop cuando sea necesario
- Outputs completamente estructurados en JSON

STACK TECNOLÓGICO:
- LangChain: Orquestación de LLMs
- LangGraph: Control agentic y flujo de estado
- Google Gemini: Modelo de lenguaje
- DuckDuckGo: Búsqueda web integrada
- Pydantic: Validación de datos estructurados
"""


# ============================================================================
# 2. ARQUITECTURA DE CAPAS
# ============================================================================

"""
┌─────────────────────────────────────────────────────────────┐
│                    APLICACIÓN (UI/API)                      │
│  ├─ chatbot.py: Interfaz principal                          │
│  ├─ index.py: Punto de entrada                              │
│  ├─ quickstart.py: Demo rápida                              │
│  └─ examples_advanced.py: Ejemplos avanzados                │
├─────────────────────────────────────────────────────────────┤
│                  ORQUESTACIÓN (graph.py)                     │
│  ├─ StateGraph: Definición del grafo                        │
│  ├─ Nodos: Lógica de procesamiento                          │
│  └─ Transiciones: Flujo de control                          │
├─────────────────────────────────────────────────────────────┤
│               AGENTES Y HERRAMIENTAS (agents.py)             │
│  ├─ Definición de tools (search, validate, reason, safety)  │
│  ├─ Modelos de datos estructurados                          │
│  └─ Prompts del sistema                                     │
├─────────────────────────────────────────────────────────────┤
│               GUARDRAILS (guardrails.py)                     │
│  ├─ SafetyValidator: Detección de riesgos                   │
│  ├─ CoherenceValidator: Lógica sistémica                    │
│  └─ HumanInLoopManager: Escalación automática                │
├─────────────────────────────────────────────────────────────┤
│              UTILIDADES (utils.py, config.py)               │
│  ├─ Logging y métrica                                       │
│  ├─ Formateo de outputs                                     │
│  ├─ Configuración centralizada                              │
│  └─ Helpers y decoradores                                   │
├─────────────────────────────────────────────────────────────┤
│              INFRAESTRUCTURA EXTERNA                         │
│  ├─ LangChain: Abstracción de LLMs                          │
│  ├─ LangGraph: Control de flujo estatal                     │
│  ├─ Google Gemini: Modelo de lenguaje                       │
│  └─ DuckDuckGo: Búsqueda web                                │
└─────────────────────────────────────────────────────────────┘
"""


# ============================================================================
# 3. FLUJO DE PROCESAMIENTO DETALLADO
# ============================================================================

"""
ENTRADA: "¿Cómo afecta X a Y?"

┌────────────────────────────────────────────────────────────┐
│ NODO 1: ENTRY                                              │
├────────────────────────────────────────────────────────────┤
│ • Procesa input del usuario                                │
│ • Inicializa AgentState vacío                              │
│ • Prepara historial de conversación                        │
└────────────┬───────────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────────────────────────┐
│ NODO 2: SAFETY CHECK                                       │
├────────────────────────────────────────────────────────────┤
│ Validaciones:                                              │
│  • Detección de patrones peligrosos                        │
│  • Control de longitud de input                            │
│  • Chequeo de caracteres de control                        │
│ Output: safety_checks (is_safe, score, reason)            │
│ CondEdge: Si falla → go to RESPONSE_GENERATION            │
└────────────┬───────────────────────────────────────────────┘
             ↓ (si pasó)
┌────────────────────────────────────────────────────────────┐
│ NODO 3: REASONING                                          │
├────────────────────────────────────────────────────────────┤
│ • Pensamiento sistémico estructurado                       │
│ • Descomposición en pasos lógicos                          │
│ • Identificación de herramientas necesarias                │
│ Output: thinking_steps[], tool_calls[]                     │
│                                                            │
│ Pensamiento Sistémico Incluye:                            │
│  - Variables clave del sistema                             │
│  - Interdependencias                                       │
│  - Ciclos de retroalimentación                             │
│  - Puntos de apalancamiento                                │
│  - Límites del sistema                                     │
└────────────┬───────────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────────────────────────┐
│ NODO 4: TOOL USE                                           │
├────────────────────────────────────────────────────────────┤
│ Ejecuta herramientas identificadas:                        │
│  • search_web: Búsqueda en tiempo real                     │
│  • validate_information: Validación contra contexto        │
│  • reason_step_by_step: Descomposición adicional           │
│  • check_safety_guardrails: Chequeos secundarios           │
│ Output: tool_calls[] con resultados                        │
└────────────┬───────────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────────────────────────┐
│ NODO 5: COHERENCE CHECK                                    │
├────────────────────────────────────────────────────────────┤
│ Validaciones:                                              │
│  • Coherencia de pasos (0-1)                               │
│  • Consistencia histórica (0-1)                            │
│  • Lógica sistémica (0-1)                                  │
│ Score final: promedio ponderado                           │
│ Output: coherence_checks (is_coherent, score, details)    │
└────────────┬───────────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────────────────────────┐
│ NODO 6: HUMAN LOOP                                         │
├────────────────────────────────────────────────────────────┤
│ Evalúa necesidad de intervención humana:                  │
│  • Fallos de seguridad                                     │
│  • Coherencia < threshold                                  │
│  • Confianza baja                                          │
│  • Riesgo alto                                             │
│ Output: requires_human_approval (bool)                     │
│ Action: BLOCK_AND_ESCALATE | REQUEST_APPROVAL | PROCEED   │
└────────────┬───────────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────────────────────────┐
│ NODO 7: RESPONSE GENERATION                                │
├────────────────────────────────────────────────────────────┤
│ Genera respuesta final estructurada:                       │
│ {                                                          │
│   "reasoning_steps": [...],                                │
│   "final_answer": "...",                                   │
│   "confidence_level": 0.85,                                │
│   "sources_used": [...],                                   │
│   "requires_human_input": false                            │
│ }                                                          │
│ Output: final_response (JSON string)                       │
└────────────┬───────────────────────────────────────────────┘
             ↓
           SALIDA: Respuesta estructurada
"""


# ============================================================================
# 4. MODELOS DE DATOS
# ============================================================================

"""
AgentState (TypedDict):
├─ user_input: str                    # Input original del usuario
├─ conversation_history: list[dict]   # Historial de conversación
├─ thinking_steps: list[dict]         # Pasos de razonamiento
├─ current_step: int                  # Nodo actual en ejecución
├─ tool_calls: list[dict]             # Herramientas ejecutadas
├─ safety_checks: dict                # Resultado de validación seguridad
├─ coherence_checks: dict             # Resultado de validación coherencia
├─ final_response: str                # Respuesta final (JSON)
├─ requires_human_approval: bool      # Flag de escalación
├─ human_feedback: str | None         # Feedback humano (si aplica)
└─ metadata: dict                     # Información de procesamiento

ThinkingStep:
├─ step_number: int
├─ thought: str          # Lo que está pensando
├─ action: str           # Acción a tomar
└─ reasoning: str        # Por qué esta acción

StructuredResponse:
├─ reasoning_steps: list[ThinkingStep]
├─ final_answer: str
├─ confidence_level: float (0-1)
├─ sources_used: list[str]
└─ requires_human_input: bool
"""


# ============================================================================
# 5. GUARDRAILS EN DETALLE
# ============================================================================

"""
GUARDRAIL 1: SEGURIDAD (SafetyValidator)
───────────────────────────────────────
Checks:
  • Patrones peligrosos: hack, exploit, malware, phishing, ddos, etc.
  • Longitud sospechosa: > 5000 caracteres → prompt injection
  • Caracteres de control: bytes < 32 → inyección de comandos

Output: {is_safe, score, reason, details}

Acciones si falla:
  • Log de seguridad
  • Escalación automática a humano
  • Bloqueo de procesamiento


GUARDRAIL 2: COHERENCIA (CoherenceValidator)
──────────────────────────────────────────────
Métricas:
  1. Coherencia de pasos (0-1): ¿Tiene estructura lógica?
  2. Consistencia histórica (0-1): ¿Es consistente con historial?
  3. Lógica sistémica (0-1): ¿Considera interconexiones?

Score final: (coherencia + consistencia + sistémico) / 3

Output: {is_coherent, score, reason, details}

Acciones si falla (score < 0.6):
  • Flag para human-in-the-loop
  • Log de incoherencia
  • Información de escalación


GUARDRAIL 3: HUMAN-IN-THE-LOOP (HumanInLoopManager)
────────────────────────────────────────────────────
Triggers de escalación:
  • Safety violation: score < 0.5
  • Low coherence: score < 0.6
  • Low confidence: confianza < 0.5
  • High stakes: decisiones críticas

Output: {should_escalate, escalation_reasons, severity_level, recommended_action}

Acciones recomendadas:
  • PROCEED_AUTOMATIC: Procesar sin intervención
  • REQUEST_HUMAN_REVIEW: Revisión humana sugerida
  • REQUEST_HUMAN_APPROVAL: Aprobación humana requerida
  • BLOCK_AND_ESCALATE: Bloquear y escalar inmediatamente
"""


# ============================================================================
# 6. PENSAMIENTO SISTÉMICO
# ============================================================================

"""
El pensamiento sistémico es IMPRESCINDIBLE en todo razonamiento.

Elementos clave que el sistema busca:

1. VARIABLES CLAVE
   Pregunta: ¿Cuáles son los componentes principales del sistema?
   Ejemplo: Educación → [ingresos, empleo, estabilidad, innovación]

2. INTERDEPENDENCIAS
   Pregunta: ¿Cómo se afectan mutuamente las variables?
   Ejemplo: ↑ Educación → ↑ Empleo → ↑ Ingresos → ↑ Consumo

3. CICLOS DE RETROALIMENTACIÓN
   Pregunta: ¿Qué bucles de causalidad existen?
   Tipos:
   • Positivos (refuerzan): ↑ Educación → ↑ Ingresos → ↑ Inversión en Educación
   • Negativos (estabilizan): ↑ Precios → ↓ Consumo → ↓ Precios

4. PUNTOS DE APALANCAMIENTO
   Pregunta: ¿Dónde intervenir para máximo impacto?
   Ejemplo: Políticas educativas → Cambia múltiples variables

5. LÍMITES DEL SISTEMA
   Pregunta: ¿Cuáles son las restricciones?
   Ejemplo: Recursos finitos, capacidad humana limitada

6. EMERGENCIA
   Pregunta: ¿Qué propiedades nuevas surgen del sistema?
   Ejemplo: La inteligencia colectiva emerge de interacciones individuales

DETECCIÓN AUTOMÁTICA:
El sistema busca keywords sistémicas en reasoning:
- "interdependencia", "ciclo", "retroalimentación"
- "emergencia", "límite", "apalancamiento"
- "relación", "conexión", "sistema", "holístico"

Score sistémico:
  • 0 keywords: 0.4
  • 1 keyword: 0.65
  • 2+ keywords: 0.95
"""


# ============================================================================
# 7. EXTENSIBILIDAD
# ============================================================================

"""
El sistema está diseñado para ser extensible:

AGREGAR NUEVAS HERRAMIENTAS:
1. Definir función con @tool decorator en agents.py
2. Agregarla a TOOLS list
3. Automáticamente disponible en el grafo

AGREGAR VALIDACIONES:
1. Crear subclase de Validator en guardrails.py
2. Implementar método validate()
3. Integrar en GuardrailManager.validate_complete()

PERSONALIZAR PROMPTS:
1. Editar SYSTEM_THINKING_PROMPT en agents.py
2. Agregar instrucciones específicas del dominio
3. Cambiar temperatura/parámetros del modelo en config.py

AGREGAR NODOS AL GRAFO:
1. Crear método en ChatbotGraphNodes
2. Agregar node con graph.add_node()
3. Conectar con edges y conditional_edges
"""


# ============================================================================
# 8. CONSIDERACIONES DE PRODUCCIÓN
# ============================================================================

"""
Para desplegar en producción:

1. SEGURIDAD:
   • Usar variables de entorno para API keys
   • Implementar rate limiting
   • Agregar autenticación/autorización
   • Loguear y monitorear todas las operaciones
   • Implementar CORS y validación de origen

2. ESCALABILIDAD:
   • Usar cola de tareas (Celery, RQ)
   • Cachear respuestas frecuentes
   • Usar base de datos para persistencia
   • Implementar load balancing

3. CONFIABILIDAD:
   • Agregar retry logic
   • Implementar fallbacks
   • Usar circuit breaker pattern
   • Monitoring y alertas

4. OBSERVABILIDAD:
   • Logging estructurado (JSON)
   • Tracing distribuido (Jaeger)
   • Métricas (Prometheus)
   • Dashboards (Grafana)

5. CUMPLIMIENTO:
   • Privacidad: GDPR, CCPA
   • Auditoría: logs de decisiones críticas
   • Explicabilidad: trazabilidad completa
   • Bias: monitoreo y mitigation
"""


# ============================================================================
# 9. LIMITACIONES CONOCIDAS
# ============================================================================

"""
1. Coherencia heurística: Los chequeos de coherencia son heurísticos,
   no perfectos. Pueden haber falsos positivos/negativos.

2. Límites de contexto: El modelo tiene límites de tokens.
   Conversaciones muy largas pueden perder contexto.

3. Alucinaciones: El LLM puede generar información falsa.
   Los guardrails mitigan pero no eliminan completamente.

4. Dependencia de API: Requiere conexión a Google Gemini API.
   Fallos de API resultan en degradación de servicio.

5. Costos: Cada consulta incurre en costos de API.
   Para uso intensivo, considerar modelos locales.

6. Latencia: Las búsquedas web agregan latencia.
   Respuestas pueden tardar 2-5 segundos.
"""


# ============================================================================
# 10. PERFORMANCE Y OPTIMIZACIÓN
# ============================================================================

"""
Benchmarks típicos (en segundos):
- ENTRY node: 0.01s
- SAFETY CHECK: 0.02s
- REASONING: 2-5s (incluye llamada a Gemini)
- TOOL USE: 1-3s (incluye búsqueda si aplica)
- COHERENCE CHECK: 0.05s
- HUMAN LOOP: 0.01s
- RESPONSE GENERATION: 1-2s
TOTAL: 4-13s por consulta

OPTIMIZACIONES:
1. Caching: Guardar respuestas frecuentes
2. Lazy loading: Cargar herramientas bajo demanda
3. Async: Ejecutar operaciones en paralelo
4. Compression: Comprimir conversación larga
5. Pruning: Eliminar historial antiguo
"""


print(__doc__)  # Mostrar esta documentación
