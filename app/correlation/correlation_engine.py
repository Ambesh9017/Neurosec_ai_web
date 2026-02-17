"""
Correlation engine module
"""
import logging
from typing import Dict, List, Set, Tuple, Any
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class CorrelationEngine:
    """Correlate events across systems"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
        self.time_window = timedelta(minutes=settings.CORRELATION_TIME_WINDOW_MINUTES)
    
    def correlate_incident(self, incident_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Correlate multiple security events into an incident"""
        if not incident_events:
            return {}
        
        # Normalize timestamps
        events = sorted(incident_events, key=lambda x: pd.to_datetime(x.get("timestamp", datetime.now())))
        
        # Extract involved entities
        users = set(e.get("username", "") for e in events if e.get("username"))
        hosts = set(e.get("host", "") for e in events if e.get("host"))
        ips = set()
        
        for e in events:
            if e.get("source_ip"):
                ips.add(e.get("source_ip"))
            if e.get("dest_ip"):
                ips.add(e.get("dest_ip"))
        
        # Timeline
        first_event = pd.to_datetime(events[0].get("timestamp", datetime.now()))
        last_event = pd.to_datetime(events[-1].get("timestamp", datetime.now()))
        duration_seconds = (last_event - first_event).total_seconds()
        
        # Attack stages
        stages = self._classify_attack_stages(events)
        
        correlation = {
            "involved_users": list(users),
            "involved_hosts": list(hosts),
            "involved_ips": list(ips),
            "event_count": len(events),
            "attack_stages": stages,
            "start_time": first_event.isoformat(),
            "end_time": last_event.isoformat(),
            "duration_seconds": duration_seconds,
            "events": events,
        }
        
        return correlation
    
    def find_related_events(self, user: str = None, host: str = None, ip: str = None, time_window_minutes: int = None) -> List[Dict[str, Any]]:
        """Find events related by user, host, or IP within a time window"""
        if time_window_minutes is None:
            time_window_minutes = settings.CORRELATION_TIME_WINDOW_MINUTES
        
        related_events = []
        
        # Search across all indices
        indices = [
            settings.ES_SIEM_INDEX,
            settings.ES_EDR_INDEX,
            settings.ES_AUTH_INDEX,
            settings.ES_FIREWALL_INDEX,
        ]
        
        for index in indices:
            query = self._build_correlation_query(user, host, ip, time_window_minutes)
            events = self.es_manager.search(index, query)
            related_events.extend(events)
        
        # Remove duplicates and sort by timestamp
        unique_events = {id(e): e for e in related_events}
        related_events = sorted(
            list(unique_events.values()),
            key=lambda x: pd.to_datetime(x.get("timestamp", datetime.now()))
        )
        
        return related_events
    
    def find_user_sessions(self, user: str, time_window_minutes: int = None) -> List[Dict[str, Any]]:
        """Find all sessions for a user"""
        if time_window_minutes is None:
            time_window_minutes = settings.CORRELATION_TIME_WINDOW_MINUTES
        
        events = self.find_related_events(user=user, time_window_minutes=time_window_minutes * 24)  # 24-hour sessions
        
        if not events:
            return []
        
        sessions = []
        current_session = [events[0]]
        
        for event in events[1:]:
            current_ts = pd.to_datetime(current_session[-1].get("timestamp", datetime.now()))
            next_ts = pd.to_datetime(event.get("timestamp", datetime.now()))
            
            time_diff = (next_ts - current_ts).total_seconds() / 60
            
            if time_diff <= time_window_minutes:
                current_session.append(event)
            else:
                sessions.append(self.correlate_incident(current_session))
                current_session = [event]
        
        if current_session:
            sessions.append(self.correlate_incident(current_session))
        
        return sessions
    
    def find_host_activity(self, host: str, time_window_minutes: int = None) -> Dict[str, Any]:
        """Find all activity on a host"""
        if time_window_minutes is None:
            time_window_minutes = settings.CORRELATION_TIME_WINDOW_MINUTES
        
        events = self.find_related_events(host=host, time_window_minutes=time_window_minutes * 24)
        
        return {
            "host": host,
            "total_events": len(events),
            "timeframe_minutes": time_window_minutes * 24,
            "events": events,
            "correlation": self.correlate_incident(events) if events else {},
        }
    
    def cluster_events_by_time(self, events: List[Dict[str, Any]], cluster_window_minutes: int = None) -> List[List[Dict[str, Any]]]:
        """Cluster events by time window"""
        if cluster_window_minutes is None:
            cluster_window_minutes = settings.CORRELATION_TIME_WINDOW_MINUTES
        
        if not events:
            return []
        
        cluster_window = timedelta(minutes=cluster_window_minutes)
        sorted_events = sorted(events, key=lambda x: pd.to_datetime(x.get("timestamp", datetime.now())))
        
        clusters = []
        current_cluster = [sorted_events[0]]
        
        for event in sorted_events[1:]:
            current_ts = pd.to_datetime(current_cluster[-1].get("timestamp", datetime.now()))
            next_ts = pd.to_datetime(event.get("timestamp", datetime.now()))
            
            if next_ts - current_ts <= cluster_window:
                current_cluster.append(event)
            else:
                if len(current_cluster) >= settings.CORRELATION_MIN_EVENTS:
                    clusters.append(current_cluster)
                current_cluster = [event]
        
        if len(current_cluster) >= settings.CORRELATION_MIN_EVENTS:
            clusters.append(current_cluster)
        
        return clusters
    
    def detect_lateral_movement(self, user: str, time_window_hours: int = 24) -> Dict[str, Any]:
        """Detect lateral movement by a user"""
        events = self.find_related_events(user=user, time_window_minutes=time_window_hours * 60)
        
        if not events:
            return {"detected": False, "reason": "no_events"}
        
        # Lateral movement: same user on multiple hosts
        hosts_accessed = set(e.get("host", "") for e in events if e.get("host"))
        
        # Connection events between hosts
        connection_events = [e for e in events if e.get("event_type") in ["connection", "network_connection", "process_create"]]
        
        if len(hosts_accessed) > 1 and len(connection_events) > 0:
            return {
                "detected": True,
                "user": user,
                "hosts_accessed": list(hosts_accessed),
                "host_count": len(hosts_accessed),
                "connection_events": len(connection_events),
                "risk_score": min(len(hosts_accessed) / 5.0, 1.0),  # Normalize to 0-1
            }
        
        return {"detected": False, "reason": "insufficient_movement"}
    
    def detect_data_exfiltration(self, time_window_hours: int = 24) -> List[Dict[str, Any]]:
        """Detect potential data exfiltration patterns"""
        exfiltration_candidates = []
        
        # Search for high-volume outbound traffic
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"range": {"timestamp": {"gte": f"now-{time_window_hours}h"}}},
                        {"range": {"bytes_out": {"gte": 1000000}}}  # > 1MB
                    ]
                }
            },
            "size": 1000
        }
        
        fw_events = self.es_manager.search(settings.ES_FIREWALL_INDEX, query)
        
        # Group by source IP
        by_source = defaultdict(list)
        for event in fw_events:
            source = event.get("source_ip", "unknown")
            by_source[source].append(event)
        
        for source_ip, events in by_source.items():
            total_bytes = sum(e.get("bytes_out", 0) for e in events)
            unique_destinations = len(set(e.get("dest_ip") for e in events if e.get("dest_ip")))
            
            # Heuristic: high volume + many destinations = potential exfiltration
            if total_bytes > 100000000 and unique_destinations > 3:  # > 100MB to many IPs
                exfiltration_candidates.append({
                    "source_ip": source_ip,
                    "total_bytes": total_bytes,
                    "unique_destinations": unique_destinations,
                    "event_count": len(events),
                    "risk_score": min((total_bytes / 1000000000) * (unique_destinations / 10), 1.0),  # Normalize
                })
        
        return sorted(exfiltration_candidates, key=lambda x: x["risk_score"], reverse=True)
    
    @staticmethod
    def _build_correlation_query(user: str = None, host: str = None, ip: str = None, time_window_minutes: int = 60) -> Dict:
        """Build Elasticsearch query for correlation"""
        must_clauses = [
            {"range": {"timestamp": {"gte": f"now-{time_window_minutes}m"}}}
        ]
        
        should_clauses = []
        
        if user:
            should_clauses.append({"match": {"username": user}})
        if host:
            should_clauses.append({"match": {"host": host}})
        if ip:
            should_clauses.append({"match": {"source_ip": ip}})
            should_clauses.append({"match": {"dest_ip": ip}})
        
        if not should_clauses:
            should_clauses = [{"match_all": {}}]
        
        return {
            "query": {
                "bool": {
                    "must": must_clauses,
                    "should": should_clauses,
                    "minimum_should_match": 1
                }
            }
        }
    
    @staticmethod
    def _classify_attack_stages(events: List[Dict[str, Any]]) -> List[str]:
        """Classify events into attack stages"""
        stages = []
        
        event_types = set(e.get("event_type", "").lower() for e in events)
        
        # Reconnaissance
        if any(x in event_types for x in ["scan", "reconnaissance", "enumeration"]):
            stages.append("reconnaissance")
        
        # Initial access
        if any(x in event_types for x in ["login", "auth", "access"]):
            stages.append("initial_access")
        
        # Execution
        if any(x in event_types for x in ["process_create", "execution", "command", "powershell"]):
            stages.append("execution")
        
        # Privilege escalation
        high_priv_events = [e for e in events if e.get("privilege_level") in ["root", "admin", "domain_admin"]]
        if len(high_priv_events) > 0:
            stages.append("privilege_escalation")
        
        # Defense evasion
        if any(x in event_types for x in ["disabledecurity", "defense_evasion", "uninstall"]):
            stages.append("defense_evasion")
        
        # Data access/exfiltration
        if any("data" in str(x).lower() or "exfil" in str(x).lower() for x in event_types):
            stages.append("data_access_exfiltration")
        
        return stages if stages else ["unknown"]
