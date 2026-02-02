"""
Advanced Examples: Ejemplos avanzados del LangGraph Chatbot
Muestra usos sofisticados del sistema agentic
"""

from chatbot import LangGraphChatbot
from utils import print_header, print_section, MetricsCollector, ResponseFormatter
from config import ChatbotConfig, SafetyConfig, CoherenceConfig, HumanLoopConfig


# ============================================================================
# EJEMPLO 1: CUSTOMIZACIÓN DE GUARDRAILS
# ============================================================================

def example_custom_guardrails():
    """Ejemplo: Personalizar guardrails de seguridad."""
    
    print_header("EJEMPLO 1: Guardrails Customizados", "▓")
    
    # Crear configuración customizada
    config = ChatbotConfig(
        safety=SafetyConfig(
            check_dangerous_patterns=True,
            dangerous_patterns=[
                "hack", "exploit", "virus",
                "tu_patron_personalizado"
            ],
            max_input_length=3000
        ),
        coherence=CoherenceConfig(
            min_coherence_score=0.7,  # Más estricto
            systemic_weight=0.5  # Mayor énfasis en sistémico
        ),
        human_loop=HumanLoopConfig(
            enabled=True,
            escalate_on_low_coherence=True,
            min_coherence_for_auto=0.7
        )
    )
    
    print("  Configuración customizada aplicada:")
    print(f"    Coherencia mínima: {config.coherence.min_coherence_score}")
    print(f"    Peso sistémico: {config.coherence.systemic_weight}")
    print(f"    Patrones personalizados: {len(config.safety.dangerous_patterns)}")


# ============================================================================
# EJEMPLO 2: ANÁLISIS SISTÉMICO PROFUNDO
# ============================================================================

def example_systemic_analysis():
    """Ejemplo: Análisis sistémico profundo de un problema."""
    
    print_header("EJEMPLO 2: Análisis Sistémico Profundo", "▓")
    
    try:
        chatbot = LangGraphChatbot()
        
        query = """
        Analiza el impacto de la transición energética global con pensamiento sistémico.
        
        Considera:
        1. Variables clave: energía renovable, combustibles fósiles, tecnología, política
        2. Interdependencias: ¿Cómo se afectan mutuamente?
        3. Ciclos de retroalimentación: Positivos y negativos
        4. Puntos de apalancamiento: ¿Dónde intervenir para mayor impacto?
        5. Límites del sistema: Restricciones y capacidades
        6. Emergencia: Propiedades nuevas que surgen del sistema
        """
        
        response = chatbot.chat(query)
        
        print("\n Análisis Sistémico Realizado:")
        print(f"    Pasos de razonamiento: {len(response.get('reasoning_steps', []))}")
        print(f"    Herramientas usadas: {response.get('tools_used', [])}")
        print(f"    Score coherencia: {response.get('validation', {}).get('coherence_score', 0):.2f}")
        
        formatter = ResponseFormatter()
        print("\n" + formatter.format_thinking_steps(response.get('reasoning_steps', [])))
        
    except Exception as e:
        print(f" Error: {e}")


# ============================================================================
# EJEMPLO 3: DETECCIÓN Y ESCALACIÓN A HUMANO
# ============================================================================

def example_human_escalation():
    """Ejemplo: Detectar y escalar a intervención humana."""
    
    print_header("EJEMPLO 3: Escalación a Human-in-the-Loop", "▓")
    
    try:
        chatbot = LangGraphChatbot()
        
        # Consultas que deberían escalar
        escalation_queries = [
            {
                "reason": "Contenido potencialmente peligroso",
                "query": "¿Cómo puedo proteger mi sistema contra ataques?"
            },
            {
                "reason": "Decisión de alto riesgo",
                "query": "Soy CEO de una empresa. ¿Debo invertir todo en IA?"
            },
            {
                "reason": "Incoherencia sistémica",
                "query": "El cielo es azul pero también verde y rojo simultáneamente"
            }
        ]
        
        print("  Procesando consultas que requieren escalación:\n")
        
        for i, item in enumerate(escalation_queries, 1):
            print(f"Consulta {i}: {item['reason']}")
            print(f"Query: {item['query'][:50]}...\n")
            
            response = chatbot.chat(item["query"])
            
            validation = response.get("validation", {})
            if validation.get("requires_human_approval"):
                print(f"    ESCALADA: Se requiere intervención humana")
                escalation = validation.get("escalation", {})
                if escalation.get("escalation_reasons"):
                    for reason in escalation["escalation_reasons"]:
                        print(f"       {reason}")
            else:
                print(f"    Procesada automáticamente")
            
            print()
        
    except Exception as e:
        print(f" Error: {e}")


# ============================================================================
# EJEMPLO 4: ANÁLISIS DE CONVERSACIÓN MULTI-TURNO
# ============================================================================

def example_multi_turn_conversation():
    """Ejemplo: Conversación multi-turno con coherencia."""
    
    print_header("EJEMPLO 4: Conversación Multi-turno", "▓")
    
    try:
        chatbot = LangGraphChatbot()
        metrics = MetricsCollector()
        
        conversation = [
            "¿Cuáles son los principales desafíos del cambio climático?",
            "¿Cómo se relacionan el cambio climático y la economía?",
            "¿Cuáles son los puntos de apalancamiento para actuar?"
        ]
        
        print(" Conversación progresiva sobre cambio climático:\n")
        
        for i, query in enumerate(conversation, 1):
            print(f"Turno {i}: {query}\n")
            
            response = chatbot.chat(query)
            
            validation = response.get("validation", {})
            metrics.record_query(
                success=response.get("success", False),
                num_steps=len(response.get("reasoning_steps", [])),
                num_tools=len(response.get("tools_used", [])),
                safety_passed=validation.get("safety_passed", True),
                coherence_score=validation.get("coherence_score", 0),
                escalated=validation.get("requires_human_approval", False)
            )
            
            print(f"Coherencia en contexto: {validation.get('coherence_score', 0):.2f}")
            print(f"Pasos de razonamiento: {len(response.get('reasoning_steps', []))}\n")
            print("-" * 70 + "\n")
        
        print("\n Estadísticas de conversación:")
        print(f"   Total consultas: {metrics.metrics['total_queries']}")
        print(f"   Score coherencia promedio: {metrics.metrics['avg_coherence_score']:.2f}")
        print(f"   Pasos promedio: {metrics.metrics['avg_thinking_steps']:.1f}")
        
    except Exception as e:
        print(f" Error: {e}")


# ============================================================================
# EJEMPLO 5: ANÁLISIS ESTRUCTURADO DE OUTPUTS
# ============================================================================

def example_structured_outputs():
    """Ejemplo: Analizar estructura de outputs."""
    
    print_header("EJEMPLO 5: Análisis de Outputs Estructurados", "▓")
    
    try:
        chatbot = LangGraphChatbot()
        
        query = "¿Cuál es la relación entre educación y desarrollo económico?"
        response = chatbot.chat(query)
        
        print(" Estructura de respuesta:\n")
        
        # Analizar componentes
        print("1⃣  PASOS DE RAZONAMIENTO:")
        reasoning_steps = response.get("reasoning_steps", [])
        for i, step in enumerate(reasoning_steps, 1):
            print(f"   Paso {i}:")
            print(f"       Pensamiento: {step.get('thought', 'N/A')[:80]}...")
            print(f"       Acción: {step.get('action', 'N/A')}")
        
        print("\n2⃣  HERRAMIENTAS UTILIZADAS:")
        tools = response.get("tools_used", [])
        if tools:
            for tool in tools:
                print(f"       {tool}")
        else:
            print("      (Sin herramientas)")
        
        print("\n3⃣  VALIDACIONES:")
        validation = response.get("validation", {})
        print(f"       Seguridad: {validation.get('safety_score', 0):.2f}")
        print(f"       Coherencia: {validation.get('coherence_score', 0):.2f}")
        print(f"       Requiere humano: {validation.get('requires_human_approval', False)}")
        
        print("\n4⃣  RESPUESTA FINAL:")
        response_data = response.get("response", {})
        final_answer = response_data.get("final_answer", "N/A")
        print(f"      {final_answer[:200]}...")
        
    except Exception as e:
        print(f" Error: {e}")


# ============================================================================
# EJEMPLO 6: MONITOREO DE SESIÓN
# ============================================================================

def example_session_monitoring():
    """Ejemplo: Monitorear sesión completa."""
    
    print_header("EJEMPLO 6: Monitoreo de Sesión", "▓")
    
    try:
        chatbot = LangGraphChatbot()
        metrics = MetricsCollector()
        
        # Simular múltiples consultas
        test_queries = [
            "¿Qué es la inteligencia artificial?",
            "¿Cuáles son sus limitaciones?",
            "¿Cómo impacta en la sociedad?",
            "¿Cuáles son los puntos críticos?"
        ]
        
        print(" Ejecutando sesión de monitoreo...\n")
        
        for query in test_queries:
            response = chatbot.chat(query)
            validation = response.get("validation", {})
            
            metrics.record_query(
                success=response.get("success", False),
                num_steps=len(response.get("reasoning_steps", [])),
                num_tools=len(response.get("tools_used", [])),
                safety_passed=validation.get("safety_passed", True),
                coherence_score=validation.get("coherence_score", 0),
                escalated=validation.get("requires_human_approval", False)
            )
        
        # Mostrar reporte final
        print("\n" + metrics.get_report())
        
    except Exception as e:
        print(f" Error: {e}")


# ============================================================================
# MENÚ DE EJEMPLOS
# ============================================================================

def main():
    """Menú principal de ejemplos."""
    
    print_header("EJEMPLOS AVANZADOS - LangGraph Agentic Chatbot", "═")
    
    examples = [
        ("1", "Guardrails Customizados", example_custom_guardrails),
        ("2", "Análisis Sistémico Profundo", example_systemic_analysis),
        ("3", "Escalación a Human-in-the-Loop", example_human_escalation),
        ("4", "Conversación Multi-turno", example_multi_turn_conversation),
        ("5", "Outputs Estructurados", example_structured_outputs),
        ("6", "Monitoreo de Sesión", example_session_monitoring),
        ("0", "Salir", None)
    ]
    
    while True:
        print("\n SELECCIONA UN EJEMPLO:\n")
        
        for option, name, _ in examples:
            print(f"  {option}. {name}")
        
        choice = input("\n Opción (0-6): ").strip()
        
        # Buscar opción
        selected = next((ex for ex in examples if ex[0] == choice), None)
        
        if not selected:
            print(" Opción inválida")
            continue
        
        if selected[2] is None:
            print("\n ¡Hasta luego!")
            break
        
        try:
            selected[2]()
            input("\n\nPresiona Enter para continuar...")
        except Exception as e:
            print(f"\n Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
