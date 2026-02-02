"""
LangGraph Chatbot: Agentic Control Flow
Implementa un grafo de estado para orquestar razonamiento multi-paso
"""

import json
from typing import Any, TypedDict
from enum import Enum

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from agents import SYSTEM_THINKING_PROMPT, TOOLS, StructuredResponse
from guardrails import (
    SafetyValidator,
    CoherenceValidator,
    HumanInLoopManager
)


# ============================================================================
# STATE DEFINITION
# ============================================================================

class AgentState(TypedDict):
    """Estado del agente agentic."""
    user_input: str
    conversation_history: list[dict]
    thinking_steps: list[dict]
    current_step: int
    tool_calls: list[dict]
    safety_checks: dict
    coherence_checks: dict
    final_response: str
    requires_human_approval: bool
    human_feedback: str | None
    metadata: dict


class NodeType(Enum):
    """Tipos de nodos en el grafo."""
    ENTRY = "entry"
    SAFETY_CHECK = "safety_check"
    REASONING = "reasoning"
    TOOL_USE = "tool_use"
    COHERENCE_CHECK = "coherence_check"
    HUMAN_LOOP = "human_loop"
    RESPONSE_GENERATION = "response_generation"
    EXIT = "exit"


# ============================================================================
# NODE IMPLEMENTATIONS
# ============================================================================

class ChatbotGraphNodes:
    """Nodos del grafo de LangGraph para control agentic."""

    def __init__(self, model: ChatGoogleGenerativeAI):
        self.model = model
        self.safety_validator = SafetyValidator()
        self.coherence_validator = CoherenceValidator()
        self.human_loop_manager = HumanInLoopManager()

    # ========================================================================
    # NODO 1: ENTRADA Y ANÁLISIS INICIAL
    # ========================================================================

    def entry_node(self, state: AgentState) -> AgentState:
        """
        Nodo de entrada: Procesa input, inicializa estado.
        """
        print(f"\n[ENTRY] Procesando: '{state['user_input']}'")
        
        state["conversation_history"].append({
            "role": "user",
            "content": state["user_input"]
        })
        state["current_step"] = 0
        state["thinking_steps"] = []
        state["tool_calls"] = []
        state["metadata"] = {
            "entry_timestamp": None,
            "processing_time": 0
        }
        
        return state

    # ========================================================================
    # NODO 2: VALIDACIÓN DE SEGURIDAD (GUARDRAIL 1)
    # ========================================================================

    def safety_check_node(self, state: AgentState) -> AgentState:
        """
        Valida seguridad del input según guardrails.
        """
        print("\n[SAFETY CHECK] Validando seguridad...")
        
        safety_result = self.safety_validator.validate(state["user_input"])
        state["safety_checks"] = safety_result
        
        if not safety_result["is_safe"]:
            print(f"  [FLAGGED] {safety_result['reason']}")
            state["requires_human_approval"] = True
            state["final_response"] = (
                f"Solicitud bloqueada por guardrail de seguridad: "
                f"{safety_result['reason']}"
            )
        
        return state

    # ========================================================================
    # NODO 3: RAZONAMIENTO ESTRUCTURADO
    # ========================================================================

    def reasoning_node(self, state: AgentState) -> AgentState:
        """
        Realiza razonamiento en pasos con pensamiento sistémico.
        """
        print("\n[REASONING] Pensamiento sistémico en pasos...")
        
        # Construir contexto con historial completo
        history_context = ""
        if len(state["conversation_history"]) > 1:
            history_context = "\n\nHistorial de conversación:\n"
            for msg in state["conversation_history"][-6:]:  # Últimas 6 mensajes
                role = "Usuario" if msg["role"] == "user" else "Asistente"
                history_context += f"{role}: {msg['content'][:200]}\n"
        
        # Crear prompt con pensamiento sistémico
        messages = [SystemMessage(content=SYSTEM_THINKING_PROMPT)]
        
        # Agregar historial reciente como contexto
        if len(state["conversation_history"]) > 1:
            for msg in state["conversation_history"][-6:-1]:  # Excluir último (es el actual)
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
        
        # Agregar pregunta actual
        messages.append(
            HumanMessage(
                content=(
                    f"Pregunta actual: {state['user_input']}\n"
                    f"{history_context}\n"
                    "Realiza análisis sistémico considerando el contexto de la conversación "
                    "y proporciona respuesta JSON estructurada."
                )
            )
        )
        
        try:
            response = self.model.invoke(messages)
            
            # Intentar parsear respuesta como JSON
            response_text = response.content
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "{" in response_text:
                json_str = response_text[response_text.find("{"):response_text.rfind("}")+1]
            else:
                json_str = None
            
            if json_str:
                try:
                    thinking = json.loads(json_str)
                    state["thinking_steps"] = thinking.get("reasoning_steps", [])
                    state["tool_calls"] = [
                        {"tool": tool, "status": "needed"}
                        for tool in thinking.get("tools_used", [])
                    ]
                except json.JSONDecodeError:
                    state["thinking_steps"] = [
                        {
                            "step_number": 1,
                            "thought": response_text[:200],
                            "action": "analyze"
                        }
                    ]
            
            print(f" Razonamiento completado: {len(state['thinking_steps'])} pasos")
            
        except Exception as e:
            print(f" Error en razonamiento: {str(e)}")
            state["requires_human_approval"] = True
        
        state["current_step"] = 1
        return state

    # ========================================================================
    # NODO 4: USO DE HERRAMIENTAS
    # ========================================================================

    def tool_use_node(self, state: AgentState) -> AgentState:
        """
        Ejecuta herramientas necesarias según razonamiento.
        """
        if not state["tool_calls"]:
            print("\n[TOOLS] No se requieren herramientas")
            return state
        
        print(f"\n[TOOLS] Ejecutando {len(state['tool_calls'])} herramientas...")
        
        tool_results = []
        for tool_call in state["tool_calls"]:
            tool_name = tool_call.get("tool", "").lower()
            
            if "search" in tool_name:
                from agents import search_web
                result = search_web.invoke({"query": state["user_input"]})
                tool_results.append({
                    "tool": "search_web",
                    "result": result
                })
                print(f"   Búsqueda completada")
            
            elif "validate" in tool_name:
                from agents import validate_information
                result = validate_information.invoke({
                    "claim": state["user_input"],
                    "context": str(state["conversation_history"][-3:])
                })
                tool_results.append({
                    "tool": "validate_information",
                    "result": result
                })
                print(f"   Validación completada")
        
        state["tool_calls"] = tool_results
        state["current_step"] = 2
        return state

    # ========================================================================
    # NODO 5: VALIDACIÓN DE COHERENCIA
    # ========================================================================

    def coherence_check_node(self, state: AgentState) -> AgentState:
        """
        Valida coherencia lógica y consistencia.
        """
        print("\n[COHERENCE] Verificando coherencia...")
        
        coherence_result = self.coherence_validator.validate(
            user_input=state["user_input"],
            thinking_steps=state["thinking_steps"],
            history=state["conversation_history"]
        )
        
        state["coherence_checks"] = coherence_result
        
        if not coherence_result["is_coherent"]:
            print(f"  [COHERENCE] Inconsistencia detectada: {coherence_result['reason']}")
        else:
            print(f" Coherencia validada (score: {coherence_result['score']:.2f})")
        
        state["current_step"] = 3
        return state

    # ========================================================================
    # NODO 6: EVALUACIÓN HUMAN-IN-THE-LOOP
    # ========================================================================

    def human_loop_node(self, state: AgentState) -> AgentState:
        """
        Determina si se requiere aprobación humana.
        """
        print("\n[HUMAN-LOOP] Evaluando si se requiere intervención humana...")
        
        needs_human = (
            state["requires_human_approval"] or
            any(
                check.get("requires_human_input", False)
                for check in state["thinking_steps"]
            ) or
            state["coherence_checks"].get("score", 1.0) < 0.6
        )
        
        if needs_human:
            print("  [HUMAN-LOOP] Se requiere intervención humana")
            state["requires_human_approval"] = True
            # En producción, aquí iría a una cola de espera humano
        else:
            print(" Puede proceder automáticamente")
        
        state["current_step"] = 4
        return state

    # ========================================================================
    # NODO 7: GENERACIÓN DE RESPUESTA ESTRUCTURADA
    # ========================================================================

    def response_generation_node(self, state: AgentState) -> AgentState:
        """
        Genera respuesta final estructurada.
        """
        print("\n[RESPONSE] Generando respuesta estructurada...")
        
        # Construir mensajes con historial
        messages = [
            SystemMessage(
                content=(
                    "Eres un asistente que genera respuestas claras y bien estructuradas, "
                    "considerando el contexto de la conversación."
                )
            )
        ]
        
        # Agregar historial reciente
        if len(state["conversation_history"]) > 1:
            for msg in state["conversation_history"][-6:-1]:  # Últimas interacciones
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    # Parsear si es JSON
                    try:
                        content_json = json.loads(msg["content"])
                        answer = content_json.get("final_answer", msg["content"])
                    except Exception:
                        answer = msg["content"]
                    messages.append(AIMessage(content=answer))
        
        # Agregar contexto de procesamiento actual
        messages.append(
            HumanMessage(
                content=(
                    f"Pregunta actual: {state['user_input']}\n"
                    f"Pasos de razonamiento: {len(state['thinking_steps'])}\n"
                    f"Herramientas usadas: {[t.get('tool') for t in state['tool_calls']]}\n"
                    f"Validaciones pasadas: Safety={state['safety_checks'].get('is_safe')}, "
                    f"Coherencia={state['coherence_checks'].get('is_coherent')}\n\n"
                    "Por favor, proporciona una respuesta final clara y bien estructurada "
                    "que tenga en cuenta el contexto de nuestra conversación."
                )
            )
        )
        
        try:
            response = self.model.invoke(messages)
            final_answer = response.content
            
            # Construir respuesta estructurada
            structured = {
                "reasoning_steps": state["thinking_steps"],
                "final_answer": final_answer,
                "confidence_level": 0.85,
                "tools_used": [t.get("tool") for t in state["tool_calls"] if isinstance(t, dict)],
                "requires_human_input": state["requires_human_approval"],
                "safety_validated": state["safety_checks"].get("is_safe", True),
                "coherence_score": state["coherence_checks"].get("score", 1.0)
            }
            
            state["final_response"] = json.dumps(structured, ensure_ascii=False, indent=2)
            print(" Respuesta generada")
            
        except Exception as e:
            print(f" Error generando respuesta: {str(e)}")
            state["final_response"] = f"Error al procesar respuesta: {str(e)}"
        
        state["current_step"] = 5
        return state


# ============================================================================
# COMPILACIÓN DEL GRAFO
# ============================================================================

def build_langgraph_chatbot(model: ChatGoogleGenerativeAI) -> Any:
    """
    Construye el grafo de LangGraph con flujo agentic controlado.
    
    Flujo:
    ENTRY -> SAFETY_CHECK -> REASONING -> TOOL_USE -> 
    COHERENCE_CHECK -> HUMAN_LOOP -> RESPONSE -> EXIT
    """
    
    nodes = ChatbotGraphNodes(model)
    
    # Crear StateGraph
    graph = StateGraph(AgentState)
    
    # Registrar nodos
    graph.add_node("entry", nodes.entry_node)
    graph.add_node("safety_check", nodes.safety_check_node)
    graph.add_node("reasoning", nodes.reasoning_node)
    graph.add_node("tool_use", nodes.tool_use_node)
    graph.add_node("coherence_check", nodes.coherence_check_node)
    graph.add_node("human_loop", nodes.human_loop_node)
    graph.add_node("response_generation", nodes.response_generation_node)
    
    # Conectar nodos (flujo secuencial con condicionales)
    graph.add_edge(START, "entry")
    graph.add_edge("entry", "safety_check")
    
    # Si falló validación de seguridad, ir a respuesta
    graph.add_conditional_edges(
        "safety_check",
        lambda state: "response_generation" if not state["safety_checks"].get("is_safe", True) else "reasoning"
    )
    
    graph.add_edge("reasoning", "tool_use")
    graph.add_edge("tool_use", "coherence_check")
    graph.add_edge("coherence_check", "human_loop")
    graph.add_edge("human_loop", "response_generation")
    graph.add_edge("response_generation", END)
    
    # Compilar grafo
    compiled_graph = graph.compile()
    
    return compiled_graph
