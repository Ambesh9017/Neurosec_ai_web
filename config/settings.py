"""
Configuration settings for NeuroSec AI
"""
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # Elasticsearch
    ELASTICSEARCH_HOST: str = "localhost"
    ELASTICSEARCH_PORT: int = 9200
    ES_USERNAME: str = "elastic"
    ES_PASSWORD: str = "changeme"
    
    # Indices
    ES_SIEM_INDEX: str = "siem-logs"
    ES_EDR_INDEX: str = "edr-logs"
    ES_AUTH_INDEX: str = "auth-logs"
    ES_FIREWALL_INDEX: str = "firewall-logs"
    ES_INCIDENT_INDEX: str = "incidents"
    ES_EEG_INDEX: str = "eeg-data"
    
    # FastAPI
    API_TITLE: str = "NeuroSec AI"
    API_VERSION: str = "1.0.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Anomaly Detection
    ANOMALY_ISOLATION_FOREST_CONTAMINATION: float = 0.1
    ANOMALY_LOF_N_NEIGHBORS: int = 20
    ANOMALY_AUTOENCODER_CONTAMINATION: float = 0.1
    
    # Correlation
    CORRELATION_TIME_WINDOW_MINUTES: int = 10
    CORRELATION_MIN_EVENTS: int = 2
    
    # Ranking
    FIDELITY_ANOMALY_WEIGHT: float = 0.35
    FIDELITY_CRITICALITY_WEIGHT: float = 0.25
    FIDELITY_PRIVILEGE_WEIGHT: float = 0.20
    FIDELITY_CONFIDENCE_WEIGHT: float = 0.20
    
    # EEG
    EEG_STRESS_THRESHOLD: float = 1.5
    EEG_ANOMALY_FUSION_WEIGHT: float = 0.30
    
    # Playbook
    PLAYBOOK_MODEL: str = "mistral"  # or "llama3", "phi", etc.
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    # Feature extraction
    TSFRESH_MAX_TIMESHIFT: int = 3
    TSFRESH_N_JOBS: int = 1
    
    class Config:
        env_file = ".env"

settings = Settings()
