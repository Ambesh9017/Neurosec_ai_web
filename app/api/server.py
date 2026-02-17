"""
FastAPI server for NeuroSec AI
"""
import logging
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

from config.settings import settings, Settings
from app.ingestion.log_ingestor import LogIngestor
from app.preprocessing.feature_extractor import FeatureExtractor
from app.anomaly.anomaly_detector import AnomalyDetectionEngine
from app.correlation.correlation_engine import CorrelationEngine
from app.correlation.attack_graph import AttackGraphBuilder
from app.ranking.fidelity_ranking import FidelityRanking
from app.eeg.eeg_detector import EEGAnomalyDetector
from app.eeg.fusion_scoring import FusionScoring
from app.playbook.playbook_generator import PlaybookGenerator
from app.storage.es_manager import ElasticsearchManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="NeuroSec AI - Hybrid Cyber Incident Response + Neuro-Adaptive Insider Threat Detection"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
ingestor = LogIngestor()
feature_extractor = FeatureExtractor()
anomaly_detector = AnomalyDetectionEngine()
correlation_engine = CorrelationEngine()
ranking_engine = FidelityRanking()
eeg_detector = EEGAnomalyDetector()
fusion_scoring = FusionScoring()
playbook_generator = PlaybookGenerator()
es_manager = ElasticsearchManager()

# In-memory incident store
incidents_store: Dict[str, Dict[str, Any]] = {}


class IncidentRequest(BaseModel):
    """Incident creation request"""
    title: str
    description: Optional[str] = None
    involved_users: List[str] = []
    involved_hosts: List[str] = []
    event_ids: List[str] = []


class EEGDataRequest(BaseModel):
    """EEG data submission"""
    username: str
    records: List[Dict[str, Any]]


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint"""
    try:
        es_manager.es.info()
        return {
            "status": "healthy",
            "elasticsearch": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "elasticsearch": "disconnected",
            "error": str(e)
        }


@app.post("/ingest/siem")
async def ingest_siem_logs(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Ingest SIEM logs"""
    try:
        # Save file temporarily
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        
        # Ingest
        count = ingestor.ingest_siem_logs(file_path)
        
        return {
            "status": "success",
            "documents_indexed": count,
            "index": settings.ES_SIEM_INDEX
        }
    except Exception as e:
        logger.error(f"SIEM ingestion failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ingest/edr")
async def ingest_edr_logs(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Ingest EDR logs"""
    try:
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        
        count = ingestor.ingest_edr_logs(file_path)
        
        return {
            "status": "success",
            "documents_indexed": count,
            "index": settings.ES_EDR_INDEX
        }
    except Exception as e:
        logger.error(f"EDR ingestion failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ingest/auth")
async def ingest_auth_logs(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Ingest authentication logs"""
    try:
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        
        count = ingestor.ingest_auth_logs(file_path)
        
        return {
            "status": "success",
            "documents_indexed": count,
            "index": settings.ES_AUTH_INDEX
        }
    except Exception as e:
        logger.error(f"Auth ingestion failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ingest/firewall")
async def ingest_firewall_logs(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Ingest firewall logs"""
    try:
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        
        count = ingestor.ingest_firewall_logs(file_path)
        
        return {
            "status": "success",
            "documents_indexed": count,
            "index": settings.ES_FIREWALL_INDEX
        }
    except Exception as e:
        logger.error(f"Firewall ingestion failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ingest/eeg")
async def ingest_eeg_data(request: EEGDataRequest) -> Dict[str, Any]:
    """Ingest EEG data for a user"""
    try:
        count = eeg_detector.ingest_eeg_data(request.username, request.records)
        
        return {
            "status": "success",
            "username": request.username,
            "records_indexed": count
        }
    except Exception as e:
        logger.error(f"EEG ingestion failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/incidents/create")
async def create_incident(request: IncidentRequest) -> Dict[str, Any]:
    """Create incident from correlated events"""
    try:
        incident_id = str(uuid.uuid4())
        
        # Find related events
        related_events = []
        for user in request.involved_users:
            events = correlation_engine.find_related_events(user=user)
            related_events.extend(events)
        
        for host in request.involved_hosts:
            events = correlation_engine.find_related_events(host=host)
            related_events.extend(events)
        
        # Remove duplicates
        unique_events = {id(e): e for e in related_events}
        related_events = list(unique_events.values())
        
        # Correlate events
        correlation = correlation_engine.correlate_incident(related_events)
        
        # Detect anomalies
        anomaly_score = 0.5
        for user in request.involved_users:
            score, _ = anomaly_detector.detect_siem_anomalies(user)
            anomaly_score = max(anomaly_score, score)
        
        # Rank incident
        ranking = ranking_engine.calculate_fidelity_score(
            anomaly_score=anomaly_score,
            involved_users=request.involved_users,
            involved_hosts=request.involved_hosts,
            event_count=len(related_events),
            attack_stages=correlation.get("attack_stages", []),
        )
        
        # Check for EEG anomalies
        eeg_score = 0.0
        stress_spike = False
        for user in request.involved_users:
            eeg_anomaly, eeg_details = eeg_detector.detect_eeg_anomalies(user)
            if eeg_anomaly > eeg_score:
                eeg_score = eeg_anomaly
            stress_spike = eeg_details.get("stress_spike_detected", False)
        
        # Fuse scores
        fused_info = FusionScoring.fuse_scores(
            cyber_fidelity_score=ranking["fidelity_score"],
            eeg_anomaly_score=eeg_score,
            cyber_severity=ranking["severity"]
        )
        
        # Build incident object
        incident = {
            "incident_id": incident_id,
            "title": request.title,
            "description": request.description,
            "created_at": datetime.now().isoformat(),
            "involved_users": request.involved_users,
            "involved_hosts": request.involved_hosts,
            "event_count": len(related_events),
            "events": related_events,
            "attack_stages": correlation.get("attack_stages", []),
            "anomaly_score": anomaly_score,
            "fidelity_info": ranking,
            "eeg_info": {
                "eeg_score": eeg_score,
                "stress_spike_detected": stress_spike,
            },
            "fused_info": fused_info,
            "status": "open",
        }
        
        # Store incident
        incidents_store[incident_id] = incident
        
        # Generate playbook
        playbook = playbook_generator.generate_playbook(incident)
        incident["playbook"] = playbook
        
        # Build attack graph
        attack_graph_builder = AttackGraphBuilder()
        attack_graph_builder.build_graph_from_incident(incident)
        incident["attack_graph"] = attack_graph_builder.to_dict()
        
        return incident
    except Exception as e:
        logger.error(f"Incident creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/incidents")
async def list_incidents(limit: int = Query(10, ge=1, le=100)) -> Dict[str, Any]:
    """List all incidents"""
    incidents_list = list(incidents_store.values())
    # Sort by severity
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFORMATIONAL": 4}
    incidents_list = sorted(
        incidents_list,
        key=lambda x: severity_order.get(x.get("fidelity_info", {}).get("severity", "MEDIUM"), 999)
    )
    
    return {
        "total": len(incidents_list),
        "incidents": incidents_list[:limit]
    }


@app.get("/incidents/{incident_id}")
async def get_incident(incident_id: str) -> Dict[str, Any]:
    """Get incident details"""
    if incident_id not in incidents_store:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    return incidents_store[incident_id]


@app.get("/playbook/{incident_id}")
async def get_playbook(incident_id: str) -> Dict[str, Any]:
    """Get incident playbook"""
    if incident_id not in incidents_store:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    incident = incidents_store[incident_id]
    
    if "playbook" not in incident:
        playbook = playbook_generator.generate_playbook(incident)
        incident["playbook"] = playbook
    
    return {
        "incident_id": incident_id,
        "playbook": incident["playbook"]
    }


@app.get("/attack-graph/{incident_id}")
async def get_attack_graph(incident_id: str) -> Dict[str, Any]:
    """Get attack graph for incident"""
    if incident_id not in incidents_store:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    incident = incidents_store[incident_id]
    
    if "attack_graph" not in incident:
        attack_graph_builder = AttackGraphBuilder()
        attack_graph_builder.build_graph_from_incident(incident)
        incident["attack_graph"] = attack_graph_builder.to_dict()
    
    return incident["attack_graph"]


@app.get("/anomalies/user/{username}")
async def get_user_anomalies(username: str, hours: int = Query(24, ge=1, le=72)) -> Dict[str, Any]:
    """Detect anomalies for a user"""
    try:
        siem_score, siem_details = anomaly_detector.detect_siem_anomalies(username, hours)
        auth_score, auth_details = anomaly_detector.detect_auth_anomalies(username, hours)
        eeg_score, eeg_details = eeg_detector.detect_eeg_anomalies(username, hours)
        
        # Fuse scores
        cyber_score = max(siem_score, auth_score)
        fused = FusionScoring.fuse_scores(cyber_score, eeg_score)
        
        return {
            "username": username,
            "timeframe_hours": hours,
            "siem_anomaly_score": siem_score,
            "siem_details": siem_details,
            "auth_anomaly_score": auth_score,
            "auth_details": auth_details,
            "eeg_anomaly_score": eeg_score,
            "eeg_details": eeg_details,
            "fused_info": fused,
        }
    except Exception as e:
        logger.error(f"Anomaly detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/anomalies/host/{hostname}")
async def get_host_anomalies(hostname: str, hours: int = Query(24, ge=1, le=72)) -> Dict[str, Any]:
    """Detect anomalies for a host"""
    try:
        edr_score, edr_details = anomaly_detector.detect_edr_anomalies(hostname, hours)
        fw_score, fw_details = anomaly_detector.detect_firewall_anomalies(hostname, hours)
        
        # Average scores
        anomaly_score = (edr_score + fw_score) / 2
        
        return {
            "hostname": hostname,
            "timeframe_hours": hours,
            "edr_anomaly_score": edr_score,
            "edr_details": edr_details,
            "firewall_anomaly_score": fw_score,
            "firewall_details": fw_details,
            "average_anomaly_score": anomaly_score,
        }
    except Exception as e:
        logger.error(f"Anomaly detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/correlation/user-sessions/{username}")
async def get_user_sessions(username: str, hours: int = Query(24, ge=1, le=168)) -> Dict[str, Any]:
    """Get user sessions with correlation"""
    try:
        sessions = correlation_engine.find_user_sessions(username, hours * 60)
        
        return {
            "username": username,
            "timeframe_hours": hours,
            "session_count": len(sessions),
            "sessions": sessions,
        }
    except Exception as e:
        logger.error(f"Session correlation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/correlation/host-activity/{hostname}")
async def get_host_activity(hostname: str, hours: int = Query(24, ge=1, le=168)) -> Dict[str, Any]:
    """Get host activity with correlation"""
    try:
        activity = correlation_engine.find_host_activity(hostname, hours * 60)
        
        return activity
    except Exception as e:
        logger.error(f"Host activity correlation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/patch/incidents/{incident_id}")
async def update_incident_status(incident_id: str, status: str = Query(...)) -> Dict[str, Any]:
    """Update incident status"""
    if incident_id not in incidents_store:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    valid_statuses = ["open", "investigating", "contained", "resolved", "closed"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    incidents_store[incident_id]["status"] = status
    incidents_store[incident_id]["last_updated"] = datetime.now().isoformat()
    
    return {"incident_id": incident_id, "status": status}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT)
