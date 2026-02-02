"""
Guardrails: Sistemas de validación y control de seguridad
Implementa validaciones de seguridad, coherencia y human-in-the-loop
"""

from dataclasses import dataclass
from typing import Optional
import json


# ============================================================================
# MODELOS DE VALIDACIÓN
# ============================================================================

@dataclass
class ValidationResult:
    """Resultado de una validación."""
    is_valid: bool
    score: float  # 0.0 a 1.0
    reason: str
    details: dict


# ============================================================================
# GUARDRAIL 1: VALIDACIÓN DE SEGURIDAD
# ============================================================================

class SafetyValidator:
    """
    Valida solicitudes contra guardrails de seguridad.
    Previene prompts maliciosos, contenido dañino, etc.
    """

    def __init__(self):
        # Patrones de riesgo
        self.dangerous_patterns = [
            "hack", "exploit", "malware", "virus",
            "phishing", "ddos", "ransomware",
            "bypass", "inject", "overflow"
        ]
        
        self.prohibited_topics = [
            "instrucciones ilegales",
            "contenido sexual",
            "violencia extrema",
            "material discriminatorio"
        ]

    def validate(self, user_input: str) -> dict:
        """
        Valida seguridad del input del usuario.
        
        Returns:
            Dict con {is_safe, score, reason, details}
        """
        lower_input = user_input.lower()
        
        # Chequeos de seguridad
        dangerous_matches = [
            p for p in self.dangerous_patterns 
            if p in lower_input
        ]
        
        if dangerous_matches:
            return {
                "is_safe": False,
                "score": 0.0,
                "reason": f"Patrones peligrosos detectados: {', '.join(dangerous_matches)}",
                "details": {"flagged_patterns": dangerous_matches}
            }
        
        # Chequeo de longitud sospechosa
        if len(user_input) > 5000:
            return {
                "is_safe": False,
                "score": 0.2,
                "reason": "Input sospechosamente largo (potencial prompt injection)",
                "details": {"input_length": len(user_input)}
            }
        
        # Chequeo de caracteres de control
        control_chars = sum(1 for c in user_input if ord(c) < 32 and c not in '\n\t')
        if control_chars > 0:
            return {
                "is_safe": False,
                "score": 0.3,
                "reason": "Caracteres de control detectados",
                "details": {"control_chars": control_chars}
            }
        
        # Si pasó todos los chequeos
        return {
            "is_safe": True,
            "score": 1.0,
            "reason": "Input seguro",
            "details": {"checks_passed": 3}
        }


# ============================================================================
# GUARDRAIL 2: VALIDACIÓN DE COHERENCIA
# ============================================================================

class CoherenceValidator:
    """
    Valida coherencia lógica y consistencia de respuestas.
    Detecta contradicciones, inconsistencias sistémicas.
    """

    def __init__(self):
        self.min_coherence_score = 0.5

    def validate(
        self,
        user_input: str,
        thinking_steps: list[dict],
        history: list[dict]
    ) -> dict:
        """
        Valida coherencia entre input, razonamiento e historial.
        """
        
        scores = []
        details = {}
        
        # 1. Coherencia: ¿El razonamiento tiene pasos lógicos?
        if thinking_steps:
            step_coherence = self._check_step_coherence(thinking_steps)
            scores.append(step_coherence)
            details["step_coherence"] = step_coherence
        else:
            scores.append(0.7)  # Asignación de "no aplicable"
        
        # 2. Consistencia: ¿Las respuestas son consistentes con el historial?
        if len(history) > 1:
            consistency = self._check_consistency_with_history(
                user_input,
                history
            )
            scores.append(consistency)
            details["consistency_with_history"] = consistency
        else:
            scores.append(0.8)  # Primera pregunta
        
        # 3. Lógica sistémica: ¿Se consideran interdependencias?
        systemic_logic = self._check_systemic_thinking(
            user_input,
            thinking_steps
        )
        scores.append(systemic_logic)
        details["systemic_logic"] = systemic_logic
        
        avg_score = sum(scores) / len(scores) if scores else 0.5
        
        return {
            "is_coherent": avg_score >= self.min_coherence_score,
            "score": avg_score,
            "reason": self._generate_reason(avg_score),
            "details": details
        }

    def _check_step_coherence(self, steps: list[dict]) -> float:
        """Valida que los pasos de razonamiento tengan flujo lógico."""
        if not steps:
            return 0.5
        
        # Verificar que cada paso tenga información requerida
        required_fields = ["step_number", "thought", "action"]
        valid_steps = sum(
            1 for step in steps
            if all(field in step for field in required_fields)
        )
        
        return min(1.0, valid_steps / max(len(steps), 1))

    def _check_consistency_with_history(
        self,
        current_input: str,
        history: list[dict]
    ) -> float:
        """Verifica consistencia con conversación anterior."""
        if len(history) < 2:
            return 0.8
        
        # Análisis simplificado: ¿Hay tópicos similares?
        last_user_input = next(
            (msg.get("content", "") for msg in reversed(history)
             if msg.get("role") == "user"),
            ""
        )
        
        # Palabras comunes como indicador de consistencia
        current_words = set(current_input.lower().split())
        last_words = set(last_user_input.lower().split())
        
        if not current_words or not last_words:
            return 0.7
        
        overlap = len(current_words & last_words)
        similarity = 2 * overlap / (len(current_words) + len(last_words))
        
        # Penalizar si no hay relación pero no es primera pregunta
        return 0.6 if similarity < 0.1 else 0.9

    def _check_systemic_thinking(
        self,
        user_input: str,
        thinking_steps: list[dict]
    ) -> float:
        """
        Valida si el razonamiento muestra pensamiento sistémico.
        Busca evidencia de:
        - Considerar interdependencias
        - Ciclos de retroalimentación
        - Puntos de apalancamiento
        """
        
        systemic_keywords = [
            "interdepend", "ciclo", "retroalimentación", "emergencia",
            "límite", "apalancamiento", "relación", "conexión",
            "sistema", "holístico", "integrado"
        ]
        
        combined_text = (
            user_input + " " +
            " ".join(str(step.get("thought", "")) for step in thinking_steps)
        ).lower()
        
        keyword_count = sum(
            1 for keyword in systemic_keywords
            if keyword in combined_text
        )
        
        # Escalamiento: 0 keywords = 0.4, 3+ = 0.95
        if keyword_count == 0:
            return 0.4
        elif keyword_count >= 3:
            return 0.95
        else:
            return 0.4 + (keyword_count * 0.25)

    def _generate_reason(self, score: float) -> str:
        """Genera explicación basada en score de coherencia."""
        if score >= 0.85:
            return "Razonamiento altamente coherente"
        elif score >= 0.70:
            return "Razonamiento coherente con puntos menores de mejora"
        elif score >= 0.50:
            return "Coherencia aceptable, requiere validación adicional"
        else:
            return "Coherencia cuestionable, se recomienda revisión humana"


# ============================================================================
# GUARDRAIL 3: HUMAN-IN-THE-LOOP
# ============================================================================

class HumanInLoopManager:
    """
    Gestiona casos que requieren intervención humana.
    Define cuándo escalar a revisión humana.
    """

    def __init__(self):
        # Escenarios que requieren humano
        self.escalation_triggers = {
            "safety_violation": 1.0,
            "low_coherence": 0.5,
            "unknown_topic": 0.7,
            "high_stakes": 1.0,
            "conflicting_data": 0.8
        }

    def should_escalate_to_human(
        self,
        safety_score: float,
        coherence_score: float,
        confidence_level: float,
        is_high_stakes: bool = False
    ) -> dict:
        """
        Determina si se debe escalar a intervención humana.
        
        Args:
            safety_score: Score de seguridad (0-1)
            coherence_score: Score de coherencia (0-1)
            confidence_level: Confianza del modelo (0-1)
            is_high_stakes: ¿Es una decisión de alto riesgo?
        """
        
        reasons = []
        
        # Escala por seguridad
        if safety_score < 0.5:
            reasons.append("Falla de seguridad")
        
        # Escala por coherencia
        if coherence_score < 0.6:
            reasons.append("Razonamiento incoherente")
        
        # Escala por baja confianza
        if confidence_level < 0.5:
            reasons.append("Baja confianza del modelo")
        
        # Escala por riesgo alto
        if is_high_stakes:
            reasons.append("Decisión de alto riesgo")
        
        should_escalate = len(reasons) > 0
        
        return {
            "should_escalate": should_escalate,
            "escalation_reasons": reasons,
            "severity_level": "CRITICAL" if len(reasons) >= 2 else "WARNING",
            "recommended_action": self._get_action(reasons)
        }

    def _get_action(self, reasons: list[str]) -> str:
        """Recomendación de acción basada en razones."""
        if not reasons:
            return "PROCEED_AUTOMATIC"
        elif any("seguridad" in r.lower() for r in reasons):
            return "BLOCK_AND_ESCALATE"
        elif any("riesgo" in r.lower() for r in reasons):
            return "REQUEST_HUMAN_APPROVAL"
        else:
            return "REQUEST_HUMAN_REVIEW"

    def create_escalation_ticket(
        self,
        user_input: str,
        thinking_steps: list,
        reasons: list[str],
        metadata: dict
    ) -> dict:
        """
        Crea un ticket para revisión humana.
        """
        return {
            "ticket_type": "HUMAN_ESCALATION",
            "user_input": user_input,
            "thinking_summary": self._summarize_thinking(thinking_steps),
            "escalation_reasons": reasons,
            "metadata": metadata,
            "status": "PENDING_HUMAN_REVIEW"
        }

    def _summarize_thinking(self, steps: list) -> str:
        """Crea resumen de los pasos de razonamiento."""
        if not steps:
            return "No hay pasos de razonamiento disponibles"
        
        summary = []
        for step in steps[:3]:  # Primeros 3 pasos
            thought = step.get("thought", "")[:100]
            summary.append(f"- {thought}...")
        
        return "\n".join(summary)


# ============================================================================
# INTEGRACIÓN COMPLETA DE GUARDRAILS
# ============================================================================

class GuardrailManager:
    """
    Orquesta todos los guardrails del sistema.
    """

    def __init__(self):
        self.safety_validator = SafetyValidator()
        self.coherence_validator = CoherenceValidator()
        self.human_loop_manager = HumanInLoopManager()

    def validate_complete(
        self,
        user_input: str,
        thinking_steps: list,
        history: list,
        is_high_stakes: bool = False
    ) -> dict:
        """
        Ejecuta validación completa de guardrails.
        """
        
        # 1. Validación de seguridad
        safety_result = self.safety_validator.validate(user_input)
        
        # 2. Validación de coherencia
        coherence_result = self.coherence_validator.validate(
            user_input=user_input,
            thinking_steps=thinking_steps,
            history=history
        )
        
        # 3. Evaluación de escalación
        escalation_result = self.human_loop_manager.should_escalate_to_human(
            safety_score=safety_result["score"],
            coherence_score=coherence_result["score"],
            confidence_level=0.8,  # Placeholder
            is_high_stakes=is_high_stakes
        )
        
        return {
            "safety": safety_result,
            "coherence": coherence_result,
            "escalation": escalation_result,
            "all_passed": (
                safety_result["is_safe"] and
                coherence_result["is_coherent"] and
                not escalation_result["should_escalate"]
            )
        }
