"""
LangGraph Chatbot: Interfaz principal
Orquesta el flujo del chatbot agentic con control de estado
"""

import os
import json
from typing import Optional
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from graph import build_langgraph_chatbot, AgentState
from guardrails import GuardrailManager


# ============================================================================
# CONFIGURACIÓN
# ============================================================================

def load_config() -> str:
    """Carga configuración de variables de entorno."""
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            " GEMINI_API_KEY no encontrada. "
            "Configure la variable en .env"
        )
    
    return api_key


# ============================================================================
# CHATBOT PRINCIPAL
# ============================================================================

class LangGraphChatbot:
    """
    Chatbot basado en LangGraph con control agentic.
    
    Características:
    - Razonamiento en pasos con pensamiento sistémico
    - Uso de herramientas (búsqueda, validación)
    - Outputs estructurados
    - Guardrails de seguridad y coherencia
    - Human-in-the-loop cuando es necesario
    """

    def __init__(self, model_name: str = "gemini-2.5-flash"):
        """
        Inicializa el chatbot LangGraph.
        
        Args:
            model_name: Nombre del modelo Gemini a usar
        """
        api_key = load_config()
        
        print("\n" + "="*70)
        print("  LANGGRAPH CHATBOT - SISTEMA AGENTIC CONTROLADO")
        print("="*70)
        
        # Inicializar modelo
        print("\n[INIT] Inicializando modelo LLM...")
        self.model = ChatGoogleGenerativeAI(
            model=model_name,
            api_key=api_key,
            temperature=0.7
        )
        print(f" Modelo {model_name} listo")
        
        # Construir grafo
        print("\n[INIT] Construyendo grafo de LangGraph...")
        self.graph = build_langgraph_chatbot(self.model)
        print(" Grafo compilado y listo")
        
        # Inicializar guardrails
        print("\n[INIT] Configurando guardrails...")
        self.guardrail_manager = GuardrailManager()
        print(" Guardrails de seguridad activados")
        
        # Estado de conversación
        self.conversation_history = []
        self.session_metadata = {
            "total_queries": 0,
            "human_escalations": 0,
            "failed_validations": 0
        }
        
        print("\n" + "="*70)
        print("  ¡SISTEMA LISTO!")
        print("="*70 + "\n")

    # ========================================================================
    # MÉTODO PRINCIPAL: PROCESAR CONSULTA
    # ========================================================================

    def chat(self, user_input: str, human_feedback: Optional[str] = None) -> dict:
        """
        Procesa una consulta del usuario a través del grafo completo.
        
        Args:
            user_input: Pregunta/solicitud del usuario
            human_feedback: Feedback humano si hay escalación pendiente
        
        Returns:
            Dict con respuesta estructurada, pasos de razonamiento, y metadata
        """
        
        print(f"\n{'='*70}")
        print(f" ENTRADA: {user_input}")
        print(f"{'='*70}\n")
        
        self.session_metadata["total_queries"] += 1
        
        # ====================================================================
        # PASO 1: INICIALIZAR ESTADO
        # ====================================================================
        
        initial_state: AgentState = {
            "user_input": user_input,
            "conversation_history": self.conversation_history.copy(),
            "thinking_steps": [],
            "current_step": 0,
            "tool_calls": [],
            "safety_checks": {},
            "coherence_checks": {},
            "final_response": "",
            "requires_human_approval": False,
            "human_feedback": human_feedback,
            "metadata": {}
        }
        
        # ====================================================================
        # PASO 2: EJECUTAR GRAFO
        # ====================================================================
        
        print("\n[EXECUTION] Ejecutando grafo LangGraph...\n")
        
        try:
            result_state = self.graph.invoke(initial_state)
        except Exception as e:
            print(f"\n Error en ejecución del grafo: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "final_answer": f"Error al procesar la solicitud: {str(e)}"
            }
        
        # ====================================================================
        # PASO 3: POST-PROCESAMIENTO Y VALIDACIÓN
        # ====================================================================
        
        print("\n[POST-PROCESS] Validando resultado...")
        
        # Ejecutar guardrails completos
        guardrail_validation = self.guardrail_manager.validate_complete(
            user_input=user_input,
            thinking_steps=result_state["thinking_steps"],
            history=self.conversation_history,
            is_high_stakes=False
        )
        
        # Contar validaciones fallidas
        if not guardrail_validation["all_passed"]:
            self.session_metadata["failed_validations"] += 1
        
        # ====================================================================
        # PASO 4: CONSTRUCCIÓN DE RESPUESTA FINAL
        # ====================================================================
        
        final_response = result_state["final_response"]
        
        # Intentar parsear como JSON
        try:
            if isinstance(final_response, str) and final_response.startswith("{"):
                response_json = json.loads(final_response)
            else:
                response_json = {"final_answer": final_response}
        except json.JSONDecodeError:
            response_json = {"final_answer": final_response}
        
        # Construir respuesta completa
        complete_response = {
            "success": True,
            "user_input": user_input,
            "response": response_json,
            "reasoning_steps": result_state["thinking_steps"],
            "tools_used": [
                t.get("tool") if isinstance(t, dict) else t
                for t in result_state["tool_calls"]
            ],
            "validation": {
                "safety_passed": guardrail_validation["safety"]["is_safe"],
                "coherence_passed": guardrail_validation["coherence"]["is_coherent"],
                "safety_score": guardrail_validation["safety"]["score"],
                "coherence_score": guardrail_validation["coherence"]["score"],
                "requires_human_approval": result_state["requires_human_approval"]
            },
            "metadata": {
                "processing_steps": result_state["current_step"],
                "escalation_info": guardrail_validation["escalation"]
            }
        }
        
        # ====================================================================
        # PASO 5: ACTUALIZAR HISTORIAL Y MOSTRAR RESULTADO
        # ====================================================================
        
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        self.conversation_history.append({
            "role": "assistant",
            "content": json.dumps(response_json, ensure_ascii=False)
        })
        
        # Mostrar resultado
        self._display_result(complete_response)
        
        return complete_response

    # ========================================================================
    # HELPER: MOSTRAR RESULTADO DE FORMA AMIGABLE
    # ========================================================================

    def _display_result(self, response: dict) -> None:
        """Muestra el resultado de forma estructurada y legible."""
        
        if not response.get("success"):
            print(f"\n ERROR: {response.get('error')}")
            return
        
        print("\n" + "="*70)
        print("RESPUESTA ESTRUCTURADA")
        print("="*70)
        
        # Razonamiento
        if response.get("reasoning_steps"):
            print("\n RAZONAMIENTO EN PASOS:")
            for i, step in enumerate(response["reasoning_steps"], 1):
                print(f"\n  Paso {step.get('step_number', i)}:")
                print(f"     Pensamiento: {step.get('thought', 'N/A')}")
                print(f"     Acción: {step.get('action', 'N/A')}")
        
        # Herramientas utilizadas
        if response.get("tools_used"):
            print(f"\n  HERRAMIENTAS USADAS: {', '.join(response['tools_used'])}")
        
        # Validaciones
        validation = response.get("validation", {})
        print("\n  VALIDACIONES:")
        print(f"   Seguridad: {' PASS' if validation.get('safety_passed') else ' FAIL'} "
              f"({validation.get('safety_score', 0):.2f})")
        print(f"   Coherencia: {' PASS' if validation.get('coherence_passed') else ' FAIL'} "
              f"({validation.get('coherence_score', 0):.2f})")
        print(f"   Human-in-Loop: {'  REQUERIDO' if validation.get('requires_human_approval') else ' Automático'}")
        
        # Respuesta final
        print("\n RESPUESTA FINAL:")
        resp_data = response.get("response", {})
        final_answer = resp_data.get("final_answer", "Sin respuesta")
        
        # Limitar longitud para display
        if len(final_answer) > 500:
            print(f"  {final_answer[:500]}...\n  [continúa...]")
        else:
            print(f"  {final_answer}")
        
        print("\n" + "="*70 + "\n")

    # ========================================================================
    # MÉTODOS DE UTILIDAD
    # ========================================================================

    def get_history(self) -> list[dict]:
        """Retorna el historial de conversación."""
        return self.conversation_history.copy()

    def clear_history(self) -> None:
        """Limpia el historial de conversación."""
        self.conversation_history = []
        print(" Historial limpiado")

    def get_session_stats(self) -> dict:
        """Retorna estadísticas de la sesión."""
        return {
            "total_queries": self.session_metadata["total_queries"],
            "conversation_turns": len(self.conversation_history) // 2,
            "human_escalations": self.session_metadata["human_escalations"],
            "failed_validations": self.session_metadata["failed_validations"]
        }

    def print_session_summary(self) -> None:
        """Imprime resumen de la sesión."""
        stats = self.get_session_stats()
        
        print("\n" + "="*70)
        print(" RESUMEN DE SESIÓN")
        print("="*70)
        print(f"  Consultas totales: {stats['total_queries']}")
        print(f"  Turnos de conversación: {stats['conversation_turns']}")
        print(f"  Escalaciones humanas: {stats['human_escalations']}")
        print(f"  Validaciones fallidas: {stats['failed_validations']}")
        print("="*70 + "\n")


# ============================================================================
# DEMO INTERACTIVO
# ============================================================================

def run_interactive_demo():
    """Ejecuta demo interactiva del chatbot."""
    
    try:
        chatbot = LangGraphChatbot()
    except ValueError as e:
        print(f"\n Error de configuración: {e}")
        return
    
    print("\n" + "!"*70)
    print("  DEMO INTERACTIVO DEL CHATBOT")
    print("  Escribe 'salir' para terminar")
    print("!"*70 + "\n")
    
    while True:
        try:
            user_input = input("\n Tú: ").strip()
            
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("\n ¡Hasta luego!")
                chatbot.print_session_summary()
                break
            
            if not user_input:
                print("  Por favor, ingresa una pregunta")
                continue
            
            # Procesar con chatbot
            response = chatbot.chat(user_input)
            
        except KeyboardInterrupt:
            print("\n\n Sesión interrumpida")
            chatbot.print_session_summary()
            break
        except Exception as e:
            print(f"\n Error inesperado: {e}")
            continue


if __name__ == "__main__":
    run_interactive_demo()
