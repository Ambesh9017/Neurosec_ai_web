"""
Anomaly detection module using PyOD
"""
import logging
from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np
from pyod.models.iforest import IForest
from pyod.models.lof import LOF
from pyod.models.auto_encoder import AutoEncoder
from sklearn.preprocessing import StandardScaler
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class AnomalyDetectionEngine:
    """Detect anomalies in security events using multiple algorithms"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
        self.scaler = StandardScaler()
        self.isolation_forest = None
        self.lof_model = None
        self.autoencoder = None
    
    def detect_siem_anomalies(self, user: str, time_window_hours: int = 24) -> Tuple[float, Dict[str, Any]]:
        """Detect anomalies in SIEM logs for a user"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": user}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_hours}h"}}}
                    ]
                }
            },
            "size": 1000
        }
        
        events = self.es_manager.search(settings.ES_SIEM_INDEX, query)
        
        if not events or len(events) < 5:
            return 0.0, {"reason": "insufficient_data"}
        
        # Extract time-series data
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        
        # Build feature matrix
        features = self._build_feature_matrix_siem(df)
        
        if features.shape[0] < 5:
            return 0.0, {"reason": "insufficient_features"}
        
        # Compute anomaly scores
        if_score, lof_score, ae_score = self._compute_anomaly_scores(features)
        
        # Ensemble: average of models
        ensemble_score = np.mean([if_score, lof_score])
        
        details = {
            "isolation_forest_score": float(if_score),
            "lof_score": float(lof_score),
            "autoencoder_score": float(ae_score) if ae_score else 0.0,
            "ensemble_score": float(ensemble_score),
            "event_count": len(events),
            "time_span_hours": time_window_hours,
        }
        
        return ensemble_score, details
    
    def detect_edr_anomalies(self, host: str, time_window_hours: int = 24) -> Tuple[float, Dict[str, Any]]:
        """Detect anomalies in EDR logs for a host"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"host": host}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_hours}h"}}}
                    ]
                }
            },
            "size": 1000
        }
        
        events = self.es_manager.search(settings.ES_EDR_INDEX, query)
        
        if not events or len(events) < 5:
            return 0.0, {"reason": "insufficient_data"}
        
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        
        features = self._build_feature_matrix_edr(df)
        
        if features.shape[0] < 5:
            return 0.0, {"reason": "insufficient_features"}
        
        if_score, lof_score, ae_score = self._compute_anomaly_scores(features)
        ensemble_score = np.mean([if_score, lof_score])
        
        details = {
            "isolation_forest_score": float(if_score),
            "lof_score": float(lof_score),
            "autoencoder_score": float(ae_score) if ae_score else 0.0,
            "ensemble_score": float(ensemble_score),
            "event_count": len(events),
            "time_span_hours": time_window_hours,
        }
        
        return ensemble_score, details
    
    def detect_auth_anomalies(self, user: str, time_window_hours: int = 24) -> Tuple[float, Dict[str, Any]]:
        """Detect anomalies in auth logs for a user"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": user}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_hours}h"}}}
                    ]
                }
            },
            "size": 1000
        }
        
        events = self.es_manager.search(settings.ES_AUTH_INDEX, query)
        
        if not events or len(events) < 3:
            return 0.0, {"reason": "insufficient_data"}
        
        # Auth anomalies: failed attempts, unusual IPs, privilege escalations
        score = 0.0
        reasons = []
        
        failed_attempts = sum(1 for e in events if e.get("status") == "failed")
        if failed_attempts > 5:
            score += min(failed_attempts / 10.0, 1.0) * 0.3
            reasons.append(f"Multiple failed attempts: {failed_attempts}")
        
        unique_ips = len(set(e.get("source_ip", "") for e in events if e.get("source_ip")))
        if unique_ips > 3:
            score += min((unique_ips - 3) / 5.0, 1.0) * 0.3
            reasons.append(f"Multiple unique IPs: {unique_ips}")
        
        priv_escalations = sum(1 for e in events if e.get("privilege_level") in ["root", "admin", "domain_admin"])
        if priv_escalations > 1:
            score += min(priv_escalations / 3.0, 1.0) * 0.4
            reasons.append(f"Privilege escalation attempts: {priv_escalations}")
        
        details = {
            "anomaly_score": float(min(score, 1.0)),
            "failed_attempts": failed_attempts,
            "unique_ips": unique_ips,
            "privilege_escalations": priv_escalations,
            "reasons": reasons,
            "event_count": len(events),
        }
        
        return min(score, 1.0), details
    
    def detect_firewall_anomalies(self, host: str, time_window_hours: int = 24) -> Tuple[float, Dict[str, Any]]:
        """Detect anomalies in firewall logs for a host"""
        query = {
            "query": {
                "bool": {
                    "should": [
                        {"match": {"source_ip": host}},
                        {"match": {"dest_ip": host}}
                    ],
                    "minimum_should_match": 1,
                    "filter": [
                        {"range": {"timestamp": {"gte": f"now-{time_window_hours}h"}}}
                    ]
                }
            },
            "size": 1000
        }
        
        events = self.es_manager.search(settings.ES_FIREWALL_INDEX, query)
        
        if not events or len(events) < 5:
            return 0.0, {"reason": "insufficient_data"}
        
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        
        features = self._build_feature_matrix_firewall(df)
        
        if features.shape[0] < 5:
            return 0.0, {"reason": "insufficient_features"}
        
        if_score, lof_score, ae_score = self._compute_anomaly_scores(features)
        ensemble_score = np.mean([if_score, lof_score])
        
        details = {
            "isolation_forest_score": float(if_score),
            "lof_score": float(lof_score),
            "autoencoder_score": float(ae_score) if ae_score else 0.0,
            "ensemble_score": float(ensemble_score),
            "event_count": len(events),
            "blocked_percent": len([e for e in events if e.get("action") == "block"]) / len(events) * 100,
        }
        
        return ensemble_score, details
    
    def _compute_anomaly_scores(self, features: np.ndarray) -> Tuple[float, float, float]:
        """Compute anomaly scores using multiple algorithms"""
        try:
            # Normalize features
            features_scaled = self.scaler.fit_transform(features)
            
            # Isolation Forest
            if_model = IForest(contamination=settings.ANOMALY_ISOLATION_FOREST_CONTAMINATION, random_state=42)
            if_model.fit(features_scaled)
            if_scores = if_model.decision_scores_
            if_final = np.mean(if_scores) if len(if_scores) > 0 else 0.0
            
            # LOF
            lof_model = LOF(n_neighbors=min(settings.ANOMALY_LOF_N_NEIGHBORS, features_scaled.shape[0] - 1))
            lof_model.fit(features_scaled)
            lof_scores = lof_model.decision_scores_
            lof_final = np.mean(lof_scores) if len(lof_scores) > 0 else 0.0
            
            # AutoEncoder (optional, skip if dataset too small)
            ae_final = 0.0
            if features_scaled.shape[0] > 20:
                try:
                    ae_model = AutoEncoder(contamination=settings.ANOMALY_AUTOENCODER_CONTAMINATION)
                    ae_model.fit(features_scaled)
                    ae_scores = ae_model.decision_scores_
                    ae_final = np.mean(ae_scores) if len(ae_scores) > 0 else 0.0
                except:
                    ae_final = 0.0
            
            # Normalize to [0, 1]
            if_final = (if_final + 1) / 2 if if_final >= -1 else 0.0
            lof_final = max(0, min(1, (lof_final - 1) / 2)) if lof_final > 1 else 0.0
            ae_final = max(0, min(1, ae_final)) if ae_final else 0.0
            
            return float(min(if_final, 1.0)), float(min(lof_final, 1.0)), float(ae_final)
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            return 0.0, 0.0, 0.0
    
    @staticmethod
    def _build_feature_matrix_siem(df: pd.DataFrame) -> np.ndarray:
        """Build feature matrix from SIEM data"""
        features = []
        for _, row in df.iterrows():
            f = [
                1.0 if row.get("severity") == "critical" else (0.5 if row.get("severity") == "high" else 0.0),
                1.0 if "malware" in str(row.get("event_type", "")).lower() else 0.0,
                1.0 if "unauthorized" in str(row.get("description", "")).lower() else 0.0,
            ]
            features.append(f)
        
        return np.array(features) if features else np.array([[0, 0, 0]])
    
    @staticmethod
    def _build_feature_matrix_edr(df: pd.DataFrame) -> np.ndarray:
        """Build feature matrix from EDR data"""
        features = []
        for _, row in df.iterrows():
            f = [
                1.0 if "suspicious" in str(row.get("event_type", "")).lower() else 0.0,
                1.0 if row.get("command_line") and any(x in str(row.get("command_line")).lower() for x in ["cmd", "powershell", "psexec"]) else 0.0,
                1.0 if row.get("file_access") and any(x in str(row.get("file_access")).lower() for x in ["system32", "windir"]) else 0.0,
            ]
            features.append(f)
        
        return np.array(features) if features else np.array([[0, 0, 0]])
    
    @staticmethod
    def _build_feature_matrix_firewall(df: pd.DataFrame) -> np.ndarray:
        """Build feature matrix from firewall data"""
        features = []
        for _, row in df.iterrows():
            blocked = 1.0 if row.get("action") == "block" else 0.0
            bytes_level = min(1.0, (row.get("bytes_out", 0) or 0) / 100000.0)
            unusual_port = 1.0 if (row.get("dest_port", 0) or 0) > 10000 else 0.0
            f = [blocked, bytes_level, unusual_port]
            features.append(f)
        
        return np.array(features) if features else np.array([[0, 0, 0]])
