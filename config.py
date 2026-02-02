"""
Configuration: Configuración centralizada del sistema
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class LLMConfig:
    """Configuración del modelo LLM."""
    
    model_name: str = "gemini-2.5-flash"
    temperature: float = 0.7
    top_p: float = 0.9
    max_tokens: Optional[int] = None
    api_key: Optional[str] = None


@dataclass
class SafetyConfig:
    """Configuración de guardrails de seguridad."""
    
    # Validación de seguridad
    check_dangerous_patterns: bool = True
    check_length: bool = True
    check_control_chars: bool = True
    
    # Umbrales
    max_input_length: int = 5000
    dangerous_patterns: list[str] = None
    
    def __post_init__(self):
        if self.dangerous_patterns is None:
            self.dangerous_patterns = [
                "hack", "exploit", "malware", "virus",
                "phishing", "ddos", "ransomware",
                "bypass", "inject", "overflow"
            ]


@dataclass
class CoherenceConfig:
    """Configuración de validación de coherencia."""
    
    min_coherence_score: float = 0.5
    check_step_logic: bool = True
    check_historical_consistency: bool = True
    check_systemic_thinking: bool = True
    
    # Ponderación de métricas
    step_logic_weight: float = 0.33
    consistency_weight: float = 0.33
    systemic_weight: float = 0.34


@dataclass
class HumanLoopConfig:
    """Configuración de human-in-the-loop."""
    
    enabled: bool = True
    escalate_on_low_coherence: bool = True
    escalate_on_low_confidence: bool = True
    escalate_on_high_risk: bool = True
    
    # Umbrales de escalación
    min_coherence_for_auto: float = 0.6
    min_confidence_for_auto: float = 0.5
    
    # Cola de escalación
    save_escalation_tickets: bool = True
    escalation_log_file: str = "escalations.log"


@dataclass
class ToolsConfig:
    """Configuración de herramientas."""
    
    enable_web_search: bool = True
    enable_validation: bool = True
    enable_reasoning: bool = True
    enable_safety_checks: bool = True
    
    # Límites de herramientas
    max_search_results: int = 5
    search_timeout: int = 10


@dataclass
class LoggingConfig:
    """Configuración de logging."""
    
    level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    log_to_file: bool = True
    log_file: str = "chatbot.log"
    log_to_console: bool = True
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


@dataclass
class ChatbotConfig:
    """Configuración completa del chatbot."""
    
    llm: LLMConfig = None
    safety: SafetyConfig = None
    coherence: CoherenceConfig = None
    human_loop: HumanLoopConfig = None
    tools: ToolsConfig = None
    logging: LoggingConfig = None
    
    # Flags generales
    verbose: bool = True
    debug_mode: bool = False
    save_conversation_history: bool = True
    history_file: str = "conversation_history.json"
    
    def __post_init__(self):
        """Inicializa sub-configuraciones con valores por defecto."""
        if self.llm is None:
            self.llm = LLMConfig()
        if self.safety is None:
            self.safety = SafetyConfig()
        if self.coherence is None:
            self.coherence = CoherenceConfig()
        if self.human_loop is None:
            self.human_loop = HumanLoopConfig()
        if self.tools is None:
            self.tools = ToolsConfig()
        if self.logging is None:
            self.logging = LoggingConfig()

    def to_dict(self) -> dict:
        """Convierte configuración a diccionario."""
        return {
            "llm": self.llm.__dict__,
            "safety": self.safety.__dict__,
            "coherence": self.coherence.__dict__,
            "human_loop": self.human_loop.__dict__,
            "tools": self.tools.__dict__,
            "logging": self.logging.__dict__,
            "verbose": self.verbose,
            "debug_mode": self.debug_mode,
            "save_conversation_history": self.save_conversation_history,
            "history_file": self.history_file
        }

    @classmethod
    def from_dict(cls, config_dict: dict) -> "ChatbotConfig":
        """Crea configuración desde diccionario."""
        return cls(
            llm=LLMConfig(**config_dict.get("llm", {})),
            safety=SafetyConfig(**config_dict.get("safety", {})),
            coherence=CoherenceConfig(**config_dict.get("coherence", {})),
            human_loop=HumanLoopConfig(**config_dict.get("human_loop", {})),
            tools=ToolsConfig(**config_dict.get("tools", {})),
            logging=LoggingConfig(**config_dict.get("logging", {})),
            verbose=config_dict.get("verbose", True),
            debug_mode=config_dict.get("debug_mode", False),
            save_conversation_history=config_dict.get("save_conversation_history", True),
            history_file=config_dict.get("history_file", "conversation_history.json")
        )


# Instancia global de configuración
DEFAULT_CONFIG = ChatbotConfig()


def get_config() -> ChatbotConfig:
    """Obtiene configuración global."""
    return DEFAULT_CONFIG


def set_config(config: ChatbotConfig) -> None:
    """Establece configuración global."""
    global DEFAULT_CONFIG
    DEFAULT_CONFIG = config
