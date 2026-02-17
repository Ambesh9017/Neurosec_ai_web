"""
EEG (Neuro-Adaptive) module for privileged user monitoring
"""
import logging
from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np
from pyod.models.iforest import IForest
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class EEGAnomalyDetector:
    """Detect cognitive anomalies from EEG data"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
    
    def ingest_eeg_data(self, username: str, eeg_records: List[Dict[str, Any]]) -> int:
        """Ingest EEG data for a user"""
        for record in eeg_records:
            record["username"] = username
            if "timestamp" in record:
                record["timestamp"] = pd.to_datetime(record["timestamp"])
        
        return self.es_manager.index_documents(settings.ES_EEG_INDEX, eeg_records)
    
    def detect_eeg_anomalies(self, username: str, time_window_minutes: int = 60) -> Tuple[float, Dict[str, Any]]:
        """Detect EEG-based anomalies for a user"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": username}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
                    ]
                }
            },
            "size": 10000
        }
        
        eeg_records = self.es_manager.search(settings.ES_EEG_INDEX, query)
        
        if not eeg_records or len(eeg_records) < 5:
            return 0.0, {"reason": "insufficient_data", "record_count": len(eeg_records) if eeg_records else 0}
        
        # Extract EEG features
        df = pd.DataFrame(eeg_records)
        
        # Check for required columns
        required_cols = ["alpha", "beta", "theta", "gamma"]
        available_cols = [col for col in required_cols if col in df.columns]
        
        if not available_cols:
            return 0.0, {"reason": "missing_eeg_columns"}
        
        # Calculate stress index
        if "alpha" in available_cols and "beta" in available_cols:
            df["stress_index"] = (df["beta"] / (df["alpha"] + 0.001)).fillna(0)
        else:
            df["stress_index"] = 0.0
        
        # Extract features for anomaly detection
        features = self._extract_eeg_features(df)
        
        if features.shape[0] < 5:
            return 0.0, {"reason": "insufficient_features"}
        
        # Detect anomalies
        anomaly_score, details = self._compute_eeg_anomaly_score(features, df)
        
        return anomaly_score, details
    
    def detect_stress_spike(self, username: str, threshold: float = None) -> Dict[str, Any]:
        """Detect stress spikes in EEG data"""
        if threshold is None:
            threshold = settings.EEG_STRESS_THRESHOLD
        
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": username}},
                        {"range": {"timestamp": {"gte": "now-2h"}}}
                    ]
                }
            },
            "size": 10000
        }
        
        eeg_records = self.es_manager.search(settings.ES_EEG_INDEX, query)
        
        if not eeg_records:
            return {"detected": False, "reason": "no_data"}
        
        df = pd.DataFrame(eeg_records)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")
        
        # Calculate stress index if not present
        if "stress_index" not in df.columns:
            if "alpha" in df.columns and "beta" in df.columns:
                df["stress_index"] = (df["beta"] / (df["alpha"] + 0.001)).fillna(0)
            else:
                return {"detected": False, "reason": "missing_columns"}
        
        # Find stress spikes
        mean_stress = df["stress_index"].mean()
        std_stress = df["stress_index"].std()
        
        spike_threshold = mean_stress + (std_stress * 2)
        stress_spikes = df[df["stress_index"] > spike_threshold]
        
        if len(stress_spikes) > 0:
            return {
                "detected": True,
                "username": username,
                "spike_count": len(stress_spikes),
                "mean_stress": float(mean_stress),
                "std_stress": float(std_stress),
                "spike_threshold": float(spike_threshold),
                "max_stress_index": float(df["stress_index"].max()),
                "spike_timestamps": stress_spikes["timestamp"].dt.isoformat().tolist(),
            }
        
        return {"detected": False, "reason": "no_spikes"}
    
    @staticmethod
    def _extract_eeg_features(df: pd.DataFrame) -> np.ndarray:
        """Extract statistical features from EEG data"""
        features = []
        
        for col in ["alpha", "beta", "theta", "gamma"]:
            if col in df.columns:
                col_data = df[col].fillna(0)
                features.append(col_data.mean())
                features.append(col_data.std())
                features.append(col_data.max())
                features.append(col_data.min())
        
        if "stress_index" in df.columns:
            stress_data = df["stress_index"].fillna(0)
            features.extend([
                stress_data.mean(),
                stress_data.std(),
                stress_data.max(),
                stress_data.min(),
            ])
        
        if len(features) == 0:
            features = [0] * 4  # Minimum features
        
        return np.array(features).reshape(1, -1)
    
    @staticmethod
    def _compute_eeg_anomaly_score(features: np.ndarray, df: pd.DataFrame) -> Tuple[float, Dict[str, Any]]:
        """Compute EEG anomaly score"""
        try:
            # Use Isolation Forest for anomaly detection
            model = IForest(contamination=0.1, random_state=42)
            model.fit(features)
            
            anomaly_score = float(model.decision_scores_[0])
            # Normalize to 0-1
            anomaly_score = max(0, min(1, (anomaly_score + 1) / 2))
            
            details = {
                "eeg_anomaly_score": anomaly_score,
                "record_count": len(df),
                "stress_spike_detected": False,
            }
            
            # Check for stress spike
            if "stress_index" in df.columns:
                mean_stress = df["stress_index"].mean()
                stress_spike = (mean_stress > 1.5)
                details["stress_spike_detected"] = stress_spike
                details["mean_stress_index"] = float(mean_stress)
                
                if stress_spike:
                    anomaly_score = min(anomaly_score + 0.3, 1.0)
            
            return anomaly_score, details
        except Exception as e:
            logger.error(f"EEG anomaly detection failed: {e}")
            return 0.0, {"error": str(e)}
