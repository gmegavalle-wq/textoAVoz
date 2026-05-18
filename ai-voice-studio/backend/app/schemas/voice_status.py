"""
Esquemas para estado del sistema de voz.
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional


class ResourceStatus(BaseModel):
    """Estado de recursos del sistema."""
    
    model_config = ConfigDict(extra="allow")

    available: bool
    ok: bool
    usage_percent: Optional[float] = None
    total_gb: Optional[float] = None
    available_gb: Optional[float] = None
    cores: Optional[int] = None
    percent_used: Optional[float] = None
    free_gb: Optional[float] = None
    error: Optional[str] = None


class VoiceEngineStatus(BaseModel):
    """Estado de un motor de generación de voz."""
    
    model_config = ConfigDict(extra="allow")

    available: bool
    installed: bool = False
    reason: Optional[str] = None
    name: Optional[str] = None


class SystemStatus(BaseModel):
    """Estado general del sistema de voz."""

    cpu_available: ResourceStatus
    memory_available: ResourceStatus
    disk_space: ResourceStatus
    edge_available: VoiceEngineStatus | None = None
    piper_available: VoiceEngineStatus
    coqui_available: VoiceEngineStatus
    overall_status: str
    risk_level: str  # "bajo", "medio", "alto"


class TestGenerationResult(BaseModel):
    """Resultado de prueba de generación."""

    success: bool
    message: str
    status: Optional[SystemStatus] = None


class ValidationResponse(BaseModel):
    """Respuesta de validación previo a generación."""

    can_proceed: bool
    message: str
    risk_level: str
    status: SystemStatus
