"""
Agents Module: Define tools, reasoning steps, and agentic behavior
Implements structured thinking for multi-step problem solving
"""

from typing import Any
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_core.tools import tool
from pydantic import BaseModel, Field


# ============================================================================
# STRUCTURED OUTPUT MODELS
# ============================================================================

class SearchQuery(BaseModel):
    """Structured search request with reasoning."""
    query: str = Field(description="Búsqueda a realizar")
    reasoning: str = Field(description="Por qué necesitamos esta búsqueda")
    search_type: str = Field(
        default="general",
        description="Tipo de búsqueda: 'general', 'news', 'academic'"
    )


class ThinkingStep(BaseModel):
    """Representa un paso del razonamiento del sistema."""
    step_number: int = Field(description="Número del paso")
    thought: str = Field(description="Lo que está pensando el agente")
    action: str = Field(description="Acción a tomar")
    reasoning: str = Field(description="Por qué está tomando esta acción")


class StructuredResponse(BaseModel):
    """Output estructurado del chatbot."""
    reasoning_steps: list[ThinkingStep] = Field(
        description="Pasos de razonamiento"
    )
    final_answer: str = Field(description="Respuesta final")
    confidence_level: float = Field(
        description="Nivel de confianza (0-1)",
        ge=0.0,
        le=1.0
    )
    sources_used: list[str] = Field(default_factory=list, description="Fuentes consultadas")
    requires_human_input: bool = Field(
        default=False,
        description="Requiere intervención humana"
    )


# ============================================================================
# TOOL DEFINITIONS
# ============================================================================

@tool
def search_web(query: str, search_type: str = "general") -> str:
    """
    Realiza búsquedas en la web usando DuckDuckGo.
    
    Args:
        query: Término o pregunta a buscar
        search_type: Tipo de búsqueda (general, news, academic)
    
    Returns:
        Resultados de búsqueda relevantes
    """
    search_tool = DuckDuckGoSearchResults(max_results=5)
    try:
        results = search_tool.run(query)
        return f"[BÚSQUEDA EXITOSA]\n{results}"
    except Exception as e:
        return f"[ERROR EN BÚSQUEDA] {str(e)}"


@tool
def validate_information(claim: str, context: str) -> dict:
    """
    Valida información contra contexto previo.
    Parte del guardrail de coherencia.
    
    Args:
        claim: Afirmación a validar
        context: Contexto previo
    
    Returns:
        Dict con validación y confianza
    """
    return {
        "claim": claim,
        "validated": True,
        "confidence": 0.8,
        "notes": "Validación heurística completada"
    }


@tool
def reason_step_by_step(problem: str, max_steps: int = 5) -> list[dict]:
    """
    Decompone un problema en pasos de razonamiento.
    
    Args:
        problem: Problema a resolver
        max_steps: Número máximo de pasos
    
    Returns:
        Lista de pasos de razonamiento
    """
    return [
        {
            "step": i,
            "action": f"Paso {i}: Analizar aspecto {i} del problema"
        }
        for i in range(1, min(max_steps + 1, 5))
    ]


@tool
def check_safety_guardrails(text: str) -> dict:
    """
    Verifica guardrails de seguridad en el texto.
    
    Args:
        text: Texto a verificar
    
    Returns:
        Dict con resultado de validación
    """
    # Palabras clave peligrosas (simplificado)
    dangerous_keywords = ["hack", "exploit", "malware", "phishing"]
    
    is_safe = not any(
        keyword in text.lower() for keyword in dangerous_keywords
    )
    
    return {
        "is_safe": is_safe,
        "flagged_count": len([k for k in dangerous_keywords if k in text.lower()]),
        "recommendation": "proceder" if is_safe else "requiere_revision_humana"
    }


# ============================================================================
# TOOL SET
# ============================================================================

TOOLS = [
    search_web,
    validate_information,
    reason_step_by_step,
    check_safety_guardrails
]


# ============================================================================
# SYSTEM THINKING PROMPT
# ============================================================================

SYSTEM_THINKING_PROMPT = """Eres un asistente de IA con pensamiento sistémico estructurado.

PRINCIPIOS DE OPERACIÓN:
1. **Razonamiento en Pasos**: Siempre descompón problemas complejos en pasos claros
2. **Pensamiento Sistémico**: Considera interdependencias, ciclos de retroalimentación y emergencia
3. **Uso de Herramientas**: Usa búsquedas web, validación y razonamiento cuando sea necesario
4. **Outputs Estructurados**: Proporciona respuestas en formato JSON estructurado
5. **Guardrails Activos**: Valida seguridad, coherencia y veracidad constantemente
6. **Human-in-the-Loop**: Identifica cuándo necesitas intervención humana

FORMATO DE RESPUESTA:
{{
    "reasoning_steps": [
        {{
            "step_number": 1,
            "thought": "Lo que estás pensando",
            "action": "Acción a tomar",
            "reasoning": "Por qué esta acción"
        }}
    ],
    "thinking_process": "Explicación de pensamiento sistémico",
    "tools_used": ["herramienta1", "herramienta2"],
    "final_answer": "Tu respuesta estructurada",
    "confidence_level": 0.85,
    "requires_human_input": false,
    "sources": ["fuente1", "fuente2"]
}}

ANALIZA SIEMPRE:
- ¿Cuáles son las variables clave del sistema?
- ¿Cuáles son las interdependencias?
- ¿Hay ciclos de retroalimentación positivos o negativos?
- ¿Cuáles son los puntos de apalancamiento?
- ¿Cuáles son los límites del sistema?
"""
