#!/usr/bin/env python
"""
AI Voice Studio - Backend Startup Script
Inicia el servidor FastAPI con uvicorn
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    print("\n" + "="*50)
    print("  AI Voice Studio Backend Startup")
    print("="*50 + "\n")
    
    # Get the backend directory
    current_dir = Path(__file__).parent
    backend_dir = current_dir / "backend"
    
    print(f"📁 Directorio actual: {current_dir}")
    print(f"🔧 Directorio backend: {backend_dir}")
    
    if not backend_dir.exists():
        print(f"❌ Error: No se encontró el directorio {backend_dir}")
        return 1
    
    # Change to backend directory
    os.chdir(backend_dir)
    print(f"✓ Directorio actual: {os.getcwd()}\n")
    
    # Check Python version
    print(f"🐍 Python: {sys.version}")
    print()
    
    # Show server info
    print("="*50)
    print("  Servidor FastAPI iniciándose...")
    print("="*50)
    print("\n📡 URLs disponibles:")
    print("   • Principal: http://localhost:8000")
    print("   • API Docs: http://localhost:8000/docs")
    print("   • ReDoc: http://localhost:8000/redoc")
    print("   • Health: http://localhost:8000/health")
    print("\n💡 Presiona Ctrl+C para detener\n")
    
    try:
        # Start the server
        cmd = [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000",
        ]
        
        print(f"Ejecutando: {' '.join(cmd)}\n")
        result = subprocess.run(cmd, check=False)
        return result.returncode
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Servidor detenido por usuario")
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
