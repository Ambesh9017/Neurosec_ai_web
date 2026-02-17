"""
Feature extraction and preprocessing module
"""
import logging
from typing import Dict, List, Any
import pandas as pd
import numpy as np
from datetime import datetime
from tsfresh import extract_features
from tsfresh.feature_extraction.settings import MinimalFCParameters
from scipy import stats
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """Extract features from raw events"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
    
    def extract_siem_features(self, user: str, time_window_minutes: int = 60) -> Dict[str, float]:
        """Extract features from SIEM logs for a user"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": user}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
                    ]
                }
            }
        }
        events = self.es_manager.search(settings.ES_SIEM_INDEX, query)
        return self._extract_basic_features(events, "siem")
    
    def extract_edr_features(self, host: str, time_window_minutes: int = 60) -> Dict[str, float]:
        """Extract features from EDR logs for a host"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"host": host}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
                    ]
                }
            }
        }
        events = self.es_manager.search(settings.ES_EDR_INDEX, query)
        return self._extract_basic_features(events, "edr")
    
    def extract_auth_features(self, user: str, time_window_minutes: int = 60) -> Dict[str, float]:
        """Extract features from auth logs for a user"""
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"username": user}},
                        {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
                    ]
                }
            }
        }
        events = self.es_manager.search(settings.ES_AUTH_INDEX, query)
        
        features = {
            "auth_event_count": len(events),
            "auth_failed_attempts": sum(1 for e in events if e.get("status") == "failed"),
            "auth_success_rate": len([e for e in events if e.get("status") == "success"]) / len(events) if events else 1.0,
        }
        
        # Unique IPs
        ips = set(e.get("source_ip", "") for e in events if e.get("source_ip"))
        features["auth_unique_ips"] = len(ips)
        
        # Privilege escalations
        high_priv = sum(1 for e in events if e.get("privilege_level") in ["root", "admin", "domain_admin"])
        features["auth_privilege_escalation_attempts"] = high_priv
        
        return features
    
    def extract_firewall_features(self, host: str, time_window_minutes: int = 60) -> Dict[str, float]:
        """Extract features from firewall logs for a host"""
        query = {
            "query": {
                "bool": {
                    "should": [
                        {"match": {"source_ip": host}},
                        {"match": {"dest_ip": host}}
                    ],
                    "minimum_should_match": 1,
                    "filter": [
                        {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
                    ]
                }
            }
        }
        events = self.es_manager.search(settings.ES_FIREWALL_INDEX, query)
        
        features = {
            "fw_event_count": len(events),
            "fw_blocked_count": sum(1 for e in events if e.get("action") == "block"),
            "fw_allowed_count": sum(1 for e in events if e.get("action") == "allow"),
            "fw_unique_destinations": len(set(e.get("dest_ip", "") for e in events if e.get("dest_ip"))),
            "fw_unique_sources": len(set(e.get("source_ip", "") for e in events if e.get("source_ip"))),
            "fw_total_bytes_in": sum(e.get("bytes_in", 0) for e in events),
            "fw_total_bytes_out": sum(e.get("bytes_out", 0) for e in events),
        }
        
        # Unusual port activity
        ports = [e.get("dest_port", 0) for e in events if e.get("dest_port")]
        if ports:
            features["fw_unusual_ports"] = len(set(p for p in ports if p > 10000))
        
        return features
    
    @staticmethod
    def _extract_basic_features(events: List[Dict[str, Any]], source: str) -> Dict[str, float]:
        """Extract basic statistical features from events"""
        if not events:
            return {
                f"{source}_event_count": 0,
                f"{source}_severity_high": 0,
                f"{source}_severity_critical": 0,
            }
        
        features = {
            f"{source}_event_count": len(events),
            f"{source}_severity_high": sum(1 for e in events if e.get("severity", "").lower() == "high"),
            f"{source}_severity_critical": sum(1 for e in events if e.get("severity", "").lower() == "critical"),
        }
        
        # Event type distribution
        event_types = {}
        for event in events:
            et = event.get("event_type", "unknown")
            event_types[et] = event_types.get(et, 0) + 1
        
        for et, count in event_types.items():
            key = f"{source}_events_{et}".lower()
            features[key] = count
        
        return features
    
    @staticmethod
    def extract_tsfresh_features(df: pd.DataFrame, id_column: str, sorted_by_time: bool = True) -> pd.DataFrame:
        """Extract advanced time-series features using tsfresh"""
        try:
            if sorted_by_time:
                df = df.sort_values("timestamp")
            
            # Use minimal parameters for speed
            features_df = extract_features(
                df,
                column_id=id_column,
                column_sort="timestamp",
                default_fc_parameters=MinimalFCParameters(),
                n_jobs=settings.TSFRESH_N_JOBS,
                show_warnings=False
            )
            
            logger.info(f"Extracted {features_df.shape[1]} tsfresh features")
            return features_df
        except Exception as e:
            logger.error(f"tsfresh extraction failed: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def aggregate_events_by_session(events: List[Dict[str, Any]], time_window_minutes: int = 10) -> List[Dict[str, Any]]:
        """Aggregate events into sessions based on time windows"""
        if not events:
            return []
        
        # Sort by timestamp
        events_sorted = sorted(events, key=lambda x: pd.to_datetime(x.get("timestamp", datetime.now())))
        
        sessions = []
        current_session = [events_sorted[0]]
        
        for event in events_sorted[1:]:
            current_ts = pd.to_datetime(current_session[-1].get("timestamp", datetime.now()))
            next_ts = pd.to_datetime(event.get("timestamp", datetime.now()))
            
            time_diff = (next_ts - current_ts).total_seconds() / 60
            
            if time_diff <= time_window_minutes:
                current_session.append(event)
            else:
                # Start new session
                sessions.append({
                    "event_count": len(current_session),
                    "start_time": current_session[0].get("timestamp"),
                    "end_time": current_session[-1].get("timestamp"),
                    "events": current_session,
                    "unique_hosts": len(set(e.get("host", "") for e in current_session if e.get("host"))),
                    "event_types": list(set(e.get("event_type", "") for e in current_session)),
                })
                current_session = [event]
        
        # Add final session
        if current_session:
            sessions.append({
                "event_count": len(current_session),
                "start_time": current_session[0].get("timestamp"),
                "end_time": current_session[-1].get("timestamp"),
                "events": current_session,
                "unique_hosts": len(set(e.get("host", "") for e in current_session if e.get("host"))),
                "event_types": list(set(e.get("event_type", "") for e in current_session)),
            })
        
        return sessions
