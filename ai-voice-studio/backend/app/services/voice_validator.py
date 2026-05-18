"""
Sistema de validación y pruebas previas para generación de voz.
Valida recursos disponibles y ejecuta pruebas antes de usar la API.
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Tuple
from app.core.config import get_settings

try:
    import psutil
except ImportError:
    psutil = None


class VoiceSystemValidator:
    """Validador de sistema de voz con pruebas previas."""

    def __init__(self):
        self.settings = get_settings()
        self.temp_dir = Path(tempfile.gettempdir())

    def test_sistema_voz(self) -> Dict[str, Any]:
        """
        Prueba integral del sistema de voz.
        Verifica recursos disponibles sin consumir datos reales.
        
        Returns:
            Dict con estado de: CPU, memoria, modelos disponibles, riesgos
        """
        cpu_status = self._check_cpu()
        memory_status = self._check_memory()
        edge_status = self._check_edge()
        piper_status = self._check_piper()
        coqui_status = self._check_coqui()
        disk_status = self._check_disk_space()
        
        # Evaluación de estado general (sin recursión)
        overall_status = "ADVERTENCIA - Sin modelos locales disponibles"
        if edge_status.get("available"):
            overall_status = "OK - Edge TTS listo"
        elif piper_status.get("installed"):
            overall_status = "OK - Sistema listo"
        elif coqui_status.get("available"):
            overall_status = "OK - Sistema listo (Coqui)"
        
        # Evaluación de nivel de riesgo (sin recursión)
        risks = 0
        if not cpu_status.get("ok"):
            risks += 2
        if not memory_status.get("ok"):
            risks += 2
        if not disk_status.get("ok"):
            risks += 1
        
        if risks >= 4:
            risk_level = "alto"
        elif risks >= 2:
            risk_level = "medio"
        else:
            risk_level = "bajo"
        
        return {
            "cpu_available": cpu_status,
            "memory_available": memory_status,
            "edge_available": edge_status,
            "piper_available": piper_status,
            "coqui_available": coqui_status,
            "disk_space": disk_status,
            "overall_status": overall_status,
            "risk_level": risk_level,
        }

    def _check_cpu(self) -> Dict[str, Any]:
        """Verifica disponibilidad de CPU."""
        if psutil is None:
            return {
                "available": False,
                "ok": False,
                "error": "psutil no esta instalado",
            }

        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()
            return {
                "available": True,
                "usage_percent": cpu_percent,
                "cores": cpu_count,
                "ok": cpu_percent < self.settings.max_cpu_usage_percent,
            }
        except Exception as e:
            return {"available": False, "ok": False, "error": str(e)}

    def _check_memory(self) -> Dict[str, Any]:
        """Verifica memoria disponible."""
        if psutil is None:
            return {
                "available": False,
                "ok": False,
                "error": "psutil no esta instalado",
            }

        try:
            memory = psutil.virtual_memory()
            return {
                "available": True,
                "total_gb": round(memory.total / (1024 ** 3), 2),
                "available_gb": round(memory.available / (1024 ** 3), 2),
                "percent_used": memory.percent,
                "ok": memory.available
                > self.settings.min_memory_gb * (1024 ** 3),
            }
        except Exception as e:
            return {"available": False, "ok": False, "error": str(e)}

    def _check_disk_space(self) -> Dict[str, Any]:
        """Verifica espacio en disco."""
        if psutil is None:
            return {
                "available": False,
                "ok": False,
                "error": "psutil no esta instalado",
            }

        try:
            disk = psutil.disk_usage(self.temp_dir)
            return {
                "available": True,
                "free_gb": round(disk.free / (1024 ** 3), 2),
                "total_gb": round(disk.total / (1024 ** 3), 2),
                "ok": disk.free
                > self.settings.min_disk_space_mb * (1024 ** 2),
            }
        except Exception as e:
            return {"available": False, "ok": False, "error": str(e)}

    def _check_piper(self) -> Dict[str, Any]:
        """Verifica disponibilidad de Piper TTS."""
        try:
            result = subprocess.run(
                [self._piper_command(), "--version"],
                capture_output=True,
                timeout=5,
            )
            available = result.returncode == 0
            return {
                "available": available,
                "installed": available,
                "reason": "OK" if available else "No instalado o error en PATH",
            }
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            return {"available": False, "installed": False, "reason": str(e)}

    def _check_edge(self) -> Dict[str, Any]:
        try:
            import edge_tts  # noqa: F401
            return {
                "available": True,
                "installed": True,
                "reason": "OK",
                "name": "Edge TTS",
            }
        except ImportError:
            return {
                "available": False,
                "installed": False,
                "reason": "edge-tts no instalado",
                "name": "Edge TTS",
            }

    def _check_coqui(self) -> Dict[str, Any]:
        """Verifica disponibilidad de Coqui TTS."""
        if not self.settings.enable_coqui:
            return {"available": False, "reason": "Desactivado en configuración"}

        try:
            import TTS  # noqa: F401
            return {"available": True, "reason": "OK"}
        except ImportError:
            return {"available": False, "reason": "TTS library no instalada"}

    def test_generation_dry_run(self, texto: str = "Test") -> Tuple[bool, str]:
        """
        Prueba de generación sin consumir recursos reales.
        Verifica que los modelos puedan cargarse correctamente.
        
        Returns:
            Tuple(success: bool, mensaje: str)
        """
        piper_status = self._check_piper()
        edge_status = self._check_edge()

        if edge_status.get("available"):
            return True, "Edge TTS disponible"
        
        if not piper_status.get("installed"):
            return False, "Piper TTS no disponible. Instala: pip install piper-tts"
        
        try:
            # Intenta una generación muy corta para verificar
            with tempfile.TemporaryDirectory() as tmp:
                output_wav = Path(tmp) / "test.wav"
                
                # Comando de prueba con Piper
                cmd = [
                    self._piper_command(),
                    "--model",
                    str(self.settings.PIPER_MODEL_PATH),
                    "--output_file",
                    str(output_wav),
                ]
                
                result = subprocess.run(
                    cmd,
                    input=texto.encode(),
                    capture_output=True,
                    timeout=30,
                )
                
                if result.returncode == 0 and output_wav.exists():
                    file_size_mb = output_wav.stat().st_size / (1024 ** 2)
                    return True, f"Prueba exitosa: {file_size_mb:.2f}MB generado"
                else:
                    return False, f"Error Piper: {result.stderr.decode()}"
        
        except subprocess.TimeoutExpired:
            return False, "Timeout en prueba de generación"
        except Exception as e:
            return False, f"Error en prueba: {str(e)}"

    def validate_before_generation(
        self, allow_external: bool = False
    ) -> Tuple[bool, str, Dict]:
        """
        Validación completa antes de generar audio.
        Verifica recursos y ejecuta dry-run si es necesario.
        
        Args:
            allow_external: Si se permitirá usar APIs externas
            
        Returns:
            Tuple(can_proceed: bool, message: str, status_dict: Dict)
        """
        status = self.test_sistema_voz()
        
        # Evaluar restricciones
        if not status["memory_available"].get("ok"):
            if not self.settings.safe_mode_enabled:
                return True, "Memoria baja; generacion permitida por modo flexible", status
            return (
                False,
                f"Memoria insuficiente (<{self.settings.min_memory_gb}GB disponible)",
                status,
            )
        
        if not status["disk_space"].get("ok"):
            if not self.settings.safe_mode_enabled:
                return True, "Espacio en disco bajo; generacion permitida por modo flexible", status
            return (
                False,
                f"Espacio en disco insuficiente (<{self.settings.min_disk_space_mb}MB disponible)",
                status,
            )
        
        cpu_usage = status["cpu_available"].get("usage_percent", 0)
        if cpu_usage > self.settings.max_cpu_usage_percent:
            if not self.settings.safe_mode_enabled:
                return True, "CPU alta; generacion permitida por modo flexible", status
            return (
                False,
                f"CPU en uso alto (>{self.settings.max_cpu_usage_percent}%). Espera a que baje.",
                status,
            )
        
        # Verificar disponibilidad de modelos
        edge_ok = status["edge_available"].get("available", False)
        piper_ok = status["piper_available"].get("installed", False)
        coqui_ok = status["coqui_available"].get("available", False)
        
        if not edge_ok and not piper_ok and not coqui_ok and allow_external:
            if not self.settings.tts_api_key:
                return (
                    False,
                    "Sin modelos locales y sin API key configurada",
                    status,
                )
        elif not edge_ok and not piper_ok and not coqui_ok:
            return (
                False,
                "Sin motores disponibles. Instala edge-tts o piper-tts",
                status,
            )
        
        # Ejecutar prueba de generación
        success, message = self.test_generation_dry_run()
        if not success:
            return False, f"Prueba de generación falló: {message}", status
        
        return True, "Sistema validado. OK para generar", status

    def _piper_command(self) -> str:
        if self.settings.piper_executable.exists():
            return str(self.settings.piper_executable)
        return "piper"
