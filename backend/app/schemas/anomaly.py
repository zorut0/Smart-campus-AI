"""
Pydantic schemas for Anomaly Detection API
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    """Risk level classification"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class CrowdData(BaseModel):
    """Crowd-related features"""
    count: int = Field(..., description="Number of people detected")
    density: float = Field(..., description="Crowd density (normalized)")


class EmotionData(BaseModel):
    """Emotion detection features"""
    angry: float = Field(0.0, ge=0.0, le=1.0)
    fear: float = Field(0.0, ge=0.0, le=1.0)
    disgust: float = Field(0.0, ge=0.0, le=1.0)
    happy: float = Field(0.0, ge=0.0, le=1.0)
    neutral: float = Field(0.0, ge=0.0, le=1.0)
    sad: float = Field(0.0, ge=0.0, le=1.0)
    surprise: float = Field(0.0, ge=0.0, le=1.0)


class EntryExitData(BaseModel):
    """Entry and exit counting features"""
    entries: int = Field(..., description="Number of entries")
    exits: int = Field(..., description="Number of exits")
    net_change: int = Field(..., description="Net change (entries - exits)")


class PeopleData(BaseModel):
    """People detection and movement features"""
    total_people: int = Field(..., description="Total number of people")
    movement_speed: float = Field(..., description="Average movement speed (m/s)")


class DataSnapshot(BaseModel):
    """Complete snapshot of campus activity data"""
    crowd: CrowdData
    emotions: EmotionData
    entry_exit: EntryExitData
    people: PeopleData


class AnomalyDetectionResponse(BaseModel):
    """Response from anomaly detection endpoint"""
    status: str = Field(..., description="Status of the request (success/error)")
    is_anomaly: bool = Field(..., description="Whether anomalous activity was detected")
    risk_level: RiskLevel = Field(..., description="Classified risk level")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score (0-100)")
    alert_message: str = Field(..., description="Human-readable alert message")
    classroom_id: Optional[str] = Field(None, description="ID of the classroom")
    reconstruction_error: Optional[float] = Field(None, description="Model reconstruction error")
    threshold: Optional[float] = Field(None, description="Anomaly detection threshold")
    detection_method: Optional[str] = Field(None, description="Detection method used (AI-based or rule-based)")
    reasons: Optional[List[str]] = Field(None, description="List of reasons for anomaly classification")
    data_snapshot: Optional[DataSnapshot] = Field(None, description="Snapshot of input data")
    features: Optional[List[float]] = Field(None, description="Raw feature values")
    timestamp: Optional[str] = Field(None, description="Timestamp of detection")


class AlertHistoryItem(BaseModel):
    """Single alert history record"""
    timestamp: str = Field(..., description="When the alert was generated")
    classroom_id: str = Field(..., description="Location of the anomaly")
    risk_level: RiskLevel = Field(..., description="Risk level")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score")
    alert_message: str = Field(..., description="Alert message")
    data_snapshot: Dict = Field(..., description="Data snapshot at time of alert")


class AlertHistoryResponse(BaseModel):
    """Response containing alert history"""
    status: str = "success"
    count: int = Field(..., description="Number of alerts returned")
    alerts: List[AlertHistoryItem] = Field(..., description="List of alert records")


class SystemStatusResponse(BaseModel):
    """Anomaly detection system status"""
    model_loaded: bool = Field(..., description="Whether AI model is loaded")
    detection_method: str = Field(..., description="Current detection method")
    cache_size: int = Field(..., description="Number of cached results")
    alert_history_count: int = Field(..., description="Number of alerts in history")
    status: str = Field(..., description="Overall system status")


class ClassroomAnomalyStatus(BaseModel):
    """Anomaly status for a single classroom"""
    classroom_id: str
    classroom_name: str
    anomaly_status: AnomalyDetectionResponse


class RiskSummary(BaseModel):
    """Summary of risk levels across campus"""
    Low: int = 0
    Medium: int = 0
    High: int = 0
    Critical: int = 0


class CampusWideMonitorResponse(BaseModel):
    """Response from campus-wide monitoring endpoint"""
    status: str = "success"
    total_classrooms: int = Field(..., description="Total number of classrooms monitored")
    total_anomalies: int = Field(..., description="Total number of anomalies detected")
    risk_summary: RiskSummary = Field(..., description="Breakdown by risk level")
    classrooms: List[ClassroomAnomalyStatus] = Field(..., description="Status for each classroom")


class ErrorResponse(BaseModel):
    """Error response"""
    status: str = "error"
    message: str = Field(..., description="Error message")
    is_anomaly: bool = False
    risk_level: str = "Unknown"
