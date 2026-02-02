"""
Utilities: Funciones auxiliares para el sistema agentic
"""

import json
from datetime import datetime
from typing import Any


class SessionLogger:
    """Logger para sesiones del chatbot."""

    def __init__(self, session_name: str = None):
        self.session_name = session_name or datetime.now().isoformat()
        self.logs = []

    def log_event(
        self,
        event_type: str,
        message: str,
        data: dict = None,
        level: str = "INFO"
    ) -> None:
        """Registra un evento."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "message": message,
            "level": level,
            "data": data or {}
        }
        self.logs.append(log_entry)

    def export_logs(self, filepath: str = None) -> str:
        """Exporta logs a JSON."""
        logs_json = json.dumps(self.logs, ensure_ascii=False, indent=2)
        
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(logs_json)
        
        return logs_json


class ThinkingAnalyzer:
    """Analiza y resume pasos de razonamiento."""

    @staticmethod
    def summarize_thinking(steps: list[dict]) -> str:
        """Crea resumen de pensamiento."""
        if not steps:
            return "Sin pasos de razonamiento"
        
        summary_lines = [f"Análisis en {len(steps)} pasos:"]
        
        for step in steps:
            step_num = step.get("step_number", "?")
            thought = step.get("thought", "")[:80]
            action = step.get("action", "")
            summary_lines.append(
                f"  {step_num}. [{action}] {thought}..."
            )
        
        return "\n".join(summary_lines)

    @staticmethod
    def extract_key_insights(steps: list[dict]) -> list[str]:
        """Extrae insights clave del razonamiento."""
        insights = []
        
        for step in steps:
            reasoning = step.get("reasoning", "")
            if reasoning and len(reasoning) > 20:
                insights.append(reasoning[:150])
        
        return insights[:3]  # Top 3


class MetricsCollector:
    """Colecta métricas del sistema."""

    def __init__(self):
        self.metrics = {
            "total_queries": 0,
            "successful_responses": 0,
            "failed_responses": 0,
            "avg_thinking_steps": 0,
            "avg_tools_used": 0,
            "safety_violations": 0,
            "human_escalations": 0,
            "avg_coherence_score": 0.0
        }

    def record_query(
        self,
        success: bool,
        num_steps: int,
        num_tools: int,
        safety_passed: bool,
        coherence_score: float,
        escalated: bool
    ) -> None:
        """Registra métrica de una consulta."""
        self.metrics["total_queries"] += 1
        
        if success:
            self.metrics["successful_responses"] += 1
            self.metrics["avg_thinking_steps"] = (
                (self.metrics["avg_thinking_steps"] * 
                 (self.metrics["successful_responses"] - 1) + 
                 num_steps) / 
                self.metrics["successful_responses"]
            )
            self.metrics["avg_tools_used"] = (
                (self.metrics["avg_tools_used"] * 
                 (self.metrics["successful_responses"] - 1) + 
                 num_tools) / 
                self.metrics["successful_responses"]
            )
            self.metrics["avg_coherence_score"] = (
                (self.metrics["avg_coherence_score"] * 
                 (self.metrics["successful_responses"] - 1) + 
                 coherence_score) / 
                self.metrics["successful_responses"]
            )
        else:
            self.metrics["failed_responses"] += 1
        
        if not safety_passed:
            self.metrics["safety_violations"] += 1
        
        if escalated:
            self.metrics["human_escalations"] += 1

    def get_report(self) -> str:
        """Genera reporte de métricas."""
        report = [
            "\nREPORTE DE MÉTRICAS",
            "=" * 50,
            f"Consultas totales: {self.metrics['total_queries']}",
            f"Exitosas: {self.metrics['successful_responses']}",
            f"Fallidas: {self.metrics['failed_responses']}",
            f"Paso promedio de pensamiento: {self.metrics['avg_thinking_steps']:.1f}",
            f"Herramientas promedio: {self.metrics['avg_tools_used']:.1f}",
            f"Violaciones de seguridad: {self.metrics['safety_violations']}",
            f"Escalaciones humanas: {self.metrics['human_escalations']}",
            f"Score coherencia promedio: {self.metrics['avg_coherence_score']:.2f}",
            "=" * 50
        ]
        return "\n".join(report)


class ResponseFormatter:
    """Formatea respuestas para display."""

    @staticmethod
    def format_thinking_steps(steps: list[dict]) -> str:
        """Formatea pasos de pensamiento."""
        if not steps:
            return "Sin pasos de razonamiento"
        
        formatted = []
        for i, step in enumerate(steps, 1):
            formatted.append(f"\nPaso {i}:")
            formatted.append(f"   {step.get('thought', 'N/A')}")
            formatted.append(f"   {step.get('action', 'N/A')}")
        
        return "\n".join(formatted)

    @staticmethod
    def format_validation_summary(validation: dict) -> str:
        """Formatea resumen de validaciones."""
        safety = validation.get("safety_passed", False)
        coherence = validation.get("coherence_passed", False)
        safety_score = validation.get("safety_score", 0)
        coherence_score = validation.get("coherence_score", 0)
        
        return (
            f"Seguridad: {'OK' if safety else 'FALLO'} ({safety_score:.2f})\n"
            f"Coherencia: {'OK' if coherence else 'FALLO'} ({coherence_score:.2f})"
        )

    @staticmethod
    def format_final_answer(answer: str, max_length: int = 500) -> str:
        """Formatea respuesta final."""
        if isinstance(answer, dict):
            answer = answer.get("final_answer", str(answer))
        
        answer = str(answer)
        
        if len(answer) > max_length:
            return f"{answer[:max_length]}...\n[continúa...]"
        
        return answer


# ============================================================================
# DECORADORES Y HELPERS
# ============================================================================

def measure_performance(func):
    """Decorador para medir tiempo de ejecución."""
    import time
    
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        
        print(f"⏱️  {func.__name__} ejecutado en {elapsed:.2f}s")
        
        return result
    
    return wrapper


def validate_input(min_length: int = 3, max_length: int = 5000):
    """Decorador para validar input del usuario."""
    def decorator(func):
        def wrapper(self, user_input: str, *args, **kwargs):
            if not user_input or len(user_input.strip()) < min_length:
                raise ValueError(
                    f"Input muy corto (mínimo {min_length} caracteres)"
                )
            
            if len(user_input) > max_length:
                raise ValueError(
                    f"Input muy largo (máximo {max_length} caracteres)"
                )
            
            return func(self, user_input, *args, **kwargs)
        
        return wrapper
    
    return decorator


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def print_header(text: str, char: str = "=", width: int = 70) -> None:
    """Imprime encabezado formateado."""
    border = char * width
    padding = (width - len(text) - 2) // 2
    print(f"\n{border}")
    print(f"{char} {text.center(width - 4)} {char}")
    print(f"{border}\n")


def print_section(title: str) -> None:
    """Imprime sección formateada."""
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}\n")


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Carga JSON de forma segura."""
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return default


def truncate_text(text: str, length: int = 100, suffix: str = "...") -> str:
    """Trunca texto a longitud máxima."""
    if len(text) > length:
        return text[:length - len(suffix)] + suffix
    return text
