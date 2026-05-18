"""Script de setup para crear estructura de tests"""
import os
from pathlib import Path

# Crear directorio tests
tests_dir = Path("backend/tests")
tests_dir.mkdir(exist_ok=True)

print(f"✓ Directorio {tests_dir} creado")
