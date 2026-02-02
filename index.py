"""
Main Entry Point: LangGraph Agentic Chatbot
Ejecuta el sistema completo de chatbot con control agentic
"""

from chatbot import LangGraphChatbot


def demonstrate_agentic_system():
    """
    Demuestra el sistema agentic con ejemplos prácticos.
    """
    
    try:
        # Inicializar chatbot
        chatbot = LangGraphChatbot()
        
        # ====================================================================
        # EJEMPLO 1: Consulta Geográfica Estructurada
        # ====================================================================
        print("\n" + "█"*70)
        print("█  EJEMPLO 1: Consulta Geográfica con Búsqueda Web")
        print("█"*70)
        
        query1 = "¿En qué provincia de España se encuentra Paterna? Proporciona análisis sistémico"
        response1 = chatbot.chat(query1)
        
        # ====================================================================
        # EJEMPLO 2: Consulta de Noticias Recientes
        # ====================================================================
        print("\n" + "█"*70)
        print("█  EJEMPLO 2: Información Deportiva Actual")
        print("█"*70)
        
        query2 = "¿Qué equipo de fútbol ganó La Liga en 2025? Analiza con pensamiento sistémico"
        response2 = chatbot.chat(query2)
        
        # ====================================================================
        # EJEMPLO 3: Análisis Sistémico Complejo
        # ====================================================================
        print("\n" + "█"*70)
        print("█  EJEMPLO 3: Problema Sistémico Complejo")
        print("█"*70)
        
        query3 = (
            "¿Cómo afectan los cambios en los tipos de interés a la economía? "
            "Considera interdependencias, ciclos de retroalimentación y puntos de apalancamiento"
        )
        response3 = chatbot.chat(query3)
        
        # ====================================================================
        # RESUMEN DE SESIÓN
        # ====================================================================
        chatbot.print_session_summary()
        
        # Mostrar historial
        print("\n" + "="*70)
        print(" HISTORIAL COMPLETO")
        print("="*70)
        history = chatbot.get_history()
        for i, msg in enumerate(history, 1):
            role = " Usuario" if msg["role"] == "user" else " Bot"
            content = msg["content"][:100]
            print(f"\n{i}. {role}: {content}...")
        
    except Exception as e:
        print(f"\n Error fatal: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    demonstrate_agentic_system()
    # Descomenta la siguiente línea para modo interactivo:
    # from chatbot import run_interactive_demo
    # run_interactive_demo()