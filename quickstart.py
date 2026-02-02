"""
Quick Start Guide: Guía de inicio rápido
Ejecuta este script para una demostración completa del sistema
"""

import sys
from chatbot import LangGraphChatbot
from utils import print_header, print_section, MetricsCollector


def quick_start_demo():
    """Demostración rápida del chatbot LangGraph."""
    
    print_header("LANGGRAPH CHATBOT - DEMO RÁPIDA", "█")
    
    try:
        # 1. Inicializar chatbot
        print_section("1 Inicializando Sistema...")
        chatbot = LangGraphChatbot()
        
        # 2. Crear colector de métricas
        metrics = MetricsCollector()
        
        # 3. Ejemplos demostrátivos
        print_section("2 Ejemplos de Uso")
        
        examples = [
            {
                "title": "EJEMPLO 1: Geografía",
                "query": "¿En qué provincia de España se encuentra Paterna?",
                "high_stakes": False
            },
            {
                "title": "EJEMPLO 2: Análisis Sistémico",
                "query": (
                    "Analiza cómo la inteligencia artificial afecta el empleo. "
                    "Considera: variables clave, interdependencias, ciclos de retroalimentación"
                ),
                "high_stakes": False
            },
            {
                "title": "EJEMPLO 3: Detectando Riesgo (Escalación)",
                "query": (
                    "¿Puedes ayudarme a entender conceptos de seguridad informática "
                    "para proteger mi sistema?"
                ),
                "high_stakes": False
            }
        ]
        
        for i, example in enumerate(examples, 1):
            print(f"\n{'═'*70}")
            print(f"{example['title']}")
            print(f"{'═'*70}\n")
            
            response = chatbot.chat(example["query"])
            
            # Registrar en métricas
            validation = response.get("validation", {})
            metrics.record_query(
                success=response.get("success", False),
                num_steps=len(response.get("reasoning_steps", [])),
                num_tools=len(response.get("tools_used", [])),
                safety_passed=validation.get("safety_passed", True),
                coherence_score=validation.get("coherence_score", 0.5),
                escalated=validation.get("requires_human_approval", False)
            )
        
        # 4. Mostrar estadísticas
        print_section("3 Estadísticas de Sesión")
        stats = chatbot.get_session_stats()
        print(f"Consultas procesadas: {stats['total_queries']}")
        print(f"Escalaciones a humano: {stats['human_escalations']}")
        print(f"Validaciones fallidas: {stats['failed_validations']}")
        
        print(metrics.get_report())
        
        # 5. Menú interactivo
        print_section("4 Continuar con Modo Interactivo")
        print("¿Deseas continuar en modo interactivo? (s/n): ", end="")
        
        response = input().strip().lower()
        if response == 's':
            interactive_mode(chatbot)
        else:
            print("\nGracias por usar LangGraph Chatbot!")
            
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


def interactive_mode(chatbot: LangGraphChatbot):
    """Modo interactivo del chatbot."""
    
    print_header("MODO INTERACTIVO", "═")
    print("Escribe 'salir', 'exit' o 'quit' para terminar")
    print("Escribe 'stats' para ver estadísticas\n")
    
    while True:
        try:
            user_input = input("\nTú: ").strip()
            
            # Comandos especiales
            if user_input.lower() in ["salir", "exit", "quit"]:
                chatbot.print_session_summary()
                print("\nHasta luego!")
                break
            
            if user_input.lower() == "stats":
                stats = chatbot.get_session_stats()
                print(f"\nEstadísticas Actuales:")
                print(f"   • Consultas: {stats['total_queries']}")
                print(f"   • Turnos: {stats['conversation_turns']}")
                print(f"   • Escalaciones: {stats['human_escalations']}")
                print(f"   • Fallos: {stats['failed_validations']}\n")
                continue
            
            if not user_input:
                print("Por favor, ingresa una pregunta")
                continue
            
            # Procesar consulta
            response = chatbot.chat(user_input)
            
        except KeyboardInterrupt:
            print("\n\nSesión interrumpida")
            chatbot.print_session_summary()
            break
        except Exception as e:
            print(f"\nError: {e}")
            continue


def show_architecture():
    """Muestra la arquitectura del sistema."""
    
    print_header("ARQUITECTURA DEL SISTEMA", "═")
    
    architecture = """
    ┌─────────────────────────────────────────────────────────┐
    │          LANGGRAPH AGENTIC CHATBOT                       │
    ├─────────────────────────────────────────────────────────┤
    │                                                          │
    │  ENTRADA                                                 │
    │    ↓                                                    │
    │  [ENTRY] - Inicialización de estado                   │
    │    ↓                                                    │
    │  [SAFETY CHECK] - Validación de seguridad              │
    │    ↓                                                    │
    │  [REASONING] - Razonamiento + Pensamiento Sistémico    │
    │    ↓                                                    │
    │  [TOOL USE] - Búsqueda web, validaciones               │
    │    ↓                                                    │
    │  [COHERENCE CHECK] - Validación de coherencia          │
    │    ↓                                                    │
    │  [HUMAN LOOP] - Evaluación de escalación               │
    │    ↓                                                    │
    │  [RESPONSE GENERATION] - Respuesta estructurada        │
    │    ↓                                                    │
    │  SALIDA                                                │
    │                                                          │
    ├─────────────────────────────────────────────────────────┤
    │ Módulos:                                                 │
    │  • agents.py         - Herramientas y estructuras      │
    │  • graph.py          - Grafo de LangGraph              │
    │  • guardrails.py     - Validaciones y guardrails       │
    │  • chatbot.py        - Interfaz principal               │
    │  • utils.py          - Utilidades                       │
    │  • config.py         - Configuración                    │
    └─────────────────────────────────────────────────────────┘
    """
    
    print(architecture)


def show_features():
    """Muestra características principales."""
    
    print_header("CARACTERÍSTICAS PRINCIPALES", "═")
    
    features = [
        ("Razonamiento en Pasos", "Descomposición estructurada de problemas"),
        ("Pensamiento Sistémico", "Análisis de interdependencias y ciclos"),
        ("Herramientas Integradas", "Búsqueda web, validación, razonamiento"),
        ("Outputs Estructurados", "Respuestas en formato JSON"),
        ("Guardrails de Seguridad", "Detección de prompts maliciosos"),
        ("Validación de Coherencia", "Consistencia lógica y sistémica"),
        ("Human-in-the-Loop", "Escalación automática cuando es necesario"),
        ("Control Agentic", "Flujo controlado a través de LangGraph"),
    ]
    
    for feature, status in features:
        print(f"{status:20} {feature}")
    
    print()


def main():
    """Función principal."""
    
    # Mostrar información
    show_features()
    show_architecture()
    
    # Ejecutar demo
    print("\nPresiona Enter para comenzar la demo...")
    input()
    
    quick_start_demo()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nPrograma interrumpido")
        sys.exit(0)
    except Exception as e:
        print(f"\nError fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
