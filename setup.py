#!/usr/bin/env python3
"""
Setup Script: Configuración e instalación del ambiente
Ejecutar una sola vez para configurar todo
"""

import os
import sys
import subprocess
from pathlib import Path


def print_section(title):
    """Imprime sección formateada."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def check_python_version():
    """Verifica versión de Python."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("Se requiere Python 3.10 o superior")
        print(f"   Tu versión: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_venv():
    """Verifica si estamos en un entorno virtual."""
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if not in_venv:
        print("No estás en un entorno virtual")
        print("   Recomendado: python -m venv venv")
        return False
    
    print("Entorno virtual activo")
    return True


def check_env_file():
    """Verifica archivo .env."""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("⚠️  Archivo .env no encontrado")
        print("   Creando .env de plantilla...")
        
        env_template = """# Configuration
GEMINI_API_KEY=tu_clave_api_aqui
GEMINI_MODEL=gemini-2.5-flash

# Safety & Control
SAFETY_THRESHOLD=0.5
COHERENCE_THRESHOLD=0.6
HUMAN_LOOP_ENABLED=true

# Logging
LOG_LEVEL=INFO
LOG_FILE=chatbot.log
"""
        
        with open(".env", "w") as f:
            f.write(env_template)
        
        print("   .env creado (configura tu API key)")
        return False
    else:
        print("Archivo .env encontrado")
        
        with open(".env", "r") as f:
            content = f.read()
            if "tu_clave_api_aqui" in content or "GEMINI_API_KEY=" in content and not any(c.isalnum() for c in content.split("GEMINI_API_KEY=")[1].split("\n")[0]):
                print("   ⚠️  GEMINI_API_KEY no configurada correctamente")
                return False
        
        return True


def install_dependencies():
    """Instala dependencias desde requirements.txt."""
    print_section("Instalando Dependencias")
    
    requirements_file = Path("requirements.txt")
    
    if not requirements_file.exists():
        print("requirements.txt no encontrado")
        return False
    
    try:
        print("Ejecutando: pip install -r requirements.txt")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]
        )
        print("\nDependencias instaladas")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error al instalar dependencias: {e}")
        return False


def test_imports():
    """Prueba que se puedan importar módulos."""
    print_section("Verificando Imports")
    
    modules = [
        "langchain",
        "langgraph",
        "langchain_google_genai",
        "dotenv"
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"{module}")
        except ImportError as e:
            print(f"{module}: {e}")
            all_ok = False
    
    return all_ok


def check_project_structure():
    """Verifica estructura de proyecto."""
    print_section("Verificando Estructura del Proyecto")
    
    required_files = [
        "agents.py",
        "graph.py",
        "guardrails.py",
        "chatbot.py",
        "index.py",
        "utils.py",
        "config.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
            print(f"{file}")
        else:
            print(f"{file}")
    
    return len(missing) == 0


def create_directories():
    """Crea directorios necesarios."""
    print_section("Creando Directorios")
    
    directories = [
        "logs",
        "data",
        "escalations"
    ]
    
    for dir_name in directories:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir()
            print(f"Creado: {dir_name}/")
        else:
            print(f"Ya existe: {dir_name}/")


def run_setup():
    """Ejecuta el setup completo."""
    
    print_section("SETUP DEL LANGGRAPH CHATBOT")
    
    checks = [
        ("Versión de Python", check_python_version),
        ("Entorno Virtual", check_venv),
        ("Estructura del Proyecto", check_project_structure),
    ]
    
    # Ejecutar checks previos
    all_passed = True
    for check_name, check_func in checks:
        print_section(check_name)
        if not check_func():
            all_passed = False
    
    if not all_passed:
        print("\n⚠️  Algunos checks fallaron. Por favor, corrige antes de continuar.")
        return False
    
    # Instalar dependencias
    if not install_dependencies():
        return False
    
    # Crear directorios
    create_directories()
    
    # Verificar imports
    if not test_imports():
        print("⚠️  Algunos módulos no se importan. Intenta reinstalar dependencias.")
    
    # Configurar .env
    print_section("Configuración del API Key")
    if not check_env_file():
        print("\n⚠️  Por favor, configura GEMINI_API_KEY en .env")
        print("   Obtén tu clave en: https://aistudio.google.com/app/apikey")
    
    return True


def main():
    """Función principal."""
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║        LangGraph Agentic Chatbot - Setup Script            ║
    ║                                                             ║
    ║  Este script configura tu ambiente de desarrollo          ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    try:
        if run_setup():
            print_section("SETUP COMPLETADO")
            print("""
    Tu ambiente está listo! Próximos pasos:
    
    1. Configura GEMINI_API_KEY en .env:
       - Obtén tu clave: https://aistudio.google.com/app/apikey
       - Actualiza .env con tu clave
    
    2. Ejecuta la demo:
       python quickstart.py
    
    3. O inicia sesión interactiva:
       python chatbot.py
    
    4. Ver ejemplos:
       python index.py
    
    Disfruta del LangGraph Chatbot!
            """)
            return 0
        else:
            print_section("SETUP FALLIDO")
            print("Por favor, verifica los errores anteriores y intenta de nuevo.")
            return 1
            
    except Exception as e:
        print(f"\nError inesperado: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
