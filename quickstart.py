"""
Quick Start Script - God Mode
Inicialização rápida do sistema
"""

import os
import sys


def check_environment():
    """Verifica se o ambiente está configurado"""
    if not os.path.exists(".env"):
        print("⚠️  Arquivo .env não encontrado!")
        print("📝 Copiando .env.example para .env...")
        
        if os.path.exists(".env.example"):
            with open(".env.example", "r") as src:
                with open(".env", "w") as dst:
                    dst.write(src.read())
            print("✅ Arquivo .env criado!")
            print("📝 Por favor, edite o arquivo .env com suas credenciais.")
            return False
        else:
            print("❌ Arquivo .env.example não encontrado!")
            return False
    
    return True


def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    try:
        import aiohttp
        import fastapi
        import pydantic
        print("✅ Dependências verificadas!")
        return True
    except ImportError as e:
        print(f"⚠️  Dependência não encontrada: {e}")
        print("📦 Execute: pip install -r requirements.txt")
        return False


def main():
    """Função principal"""
    print("=" * 60)
    print("🚀 God Mode Task System - Quick Start")
    print("=" * 60)
    print()
    
    # Verifica ambiente
    if not check_environment():
        sys.exit(1)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("✅ Sistema pronto para uso!")
    print("=" * 60)
    print()
    print("📚 Opções de uso:")
    print()
    print("1️⃣  API REST (Recomendado):")
    print("   python -m uvicorn godmode.api.server:app --reload")
    print("   Acesse: http://localhost:8000/docs")
    print()
    print("2️⃣  Executar exemplos:")
    print("   python examples.py")
    print()
    print("3️⃣  Importar em seu código:")
    print("   from godmode.core.executor import TaskExecutor")
    print()
    print("=" * 60)
    print("🎯 God Mode Ativado! Boa sorte! 🚀")
    print("=" * 60)


if __name__ == "__main__":
    main()
