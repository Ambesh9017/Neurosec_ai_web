"""
Fidelity ranking module
"""
import logging
from typing import Dict, Any, List
import numpy as np
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class FidelityRanking:
    """Calculate Fidelity scores for incidents"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
        
        # Asset criticality mapping (you can extend this)
        self.asset_criticality = {
            "domain-controller": 1.0,
            "exchange-server": 0.95,
            "ad-server": 0.95,
            "database-server": 0.9,
            "web-server": 0.7,
            "workstation": 0.4,
            "development": 0.3,
        }
        
        # User privilege mapping
        self.privilege_levels = {
            "domain_admin": 1.0,
            "admin": 0.95,
            "root": 0.95,
            "power_user": 0.6,
            "user": 0.3,
            "guest": 0.1,
        }
    
    def calculate_fidelity_score(
        self,
        anomaly_score: float,
        involved_users: List[str],
        involved_hosts: List[str],
        event_count: int,
        attack_stages: List[str],
        confidence: float = 0.8
    ) -> Dict[str, Any]:
        """
        Calculate fidelity score using the formula:
        Fidelity = (Anomaly * w1) + (Criticality * w2) + (Privilege * w3) + (Confidence * w4)
        """
        
        # 1. Anomaly score (0-1) - already weighted
        anomaly_component = anomaly_score * settings.FIDELITY_ANOMALY_WEIGHT
        
        # 2. Asset criticality (0-1)
        criticality = self._calculate_asset_criticality(involved_hosts)
        criticality_component = criticality * settings.FIDELITY_CRITICALITY_WEIGHT
        
        # 3. User privilege (0-1)
        privilege = self._calculate_user_privilege(involved_users)
        privilege_component = privilege * settings.FIDELITY_PRIVILEGE_WEIGHT
        
        # 4. Event count confidence
        event_confidence = min(event_count / 10.0, 1.0)  # Normalize to 0-1
        confidence_score = confidence * event_confidence
        confidence_component = confidence_score * settings.FIDELITY_CONFIDENCE_WEIGHT
        
        # Total fidelity score
        total_fidelity = min(
            anomaly_component + criticality_component + privilege_component + confidence_component,
            1.0
        )
        
        # Attack stage multiplier (more stages = higher risk)
        stage_multiplier = 1.0 + (len(attack_stages) * 0.1)
        adjusted_fidelity = min(total_fidelity * stage_multiplier, 1.0)
        
        # Determine severity level
        severity = self._fidelity_to_severity(adjusted_fidelity)
        
        return {
            "fidelity_score": float(adjusted_fidelity),
            "anomaly_component": float(anomaly_component),
            "criticality_component": float(criticality_component),
            "privilege_component": float(privilege_component),
            "confidence_component": float(confidence_component),
            "asset_criticality": float(criticality),
            "user_privilege_level": float(privilege),
            "event_confidence": float(event_confidence),
            "stage_multiplier": float(stage_multiplier),
            "severity": severity,
            "breakdown": {
                "anomaly_weight": settings.FIDELITY_ANOMALY_WEIGHT,
                "criticality_weight": settings.FIDELITY_CRITICALITY_WEIGHT,
                "privilege_weight": settings.FIDELITY_PRIVILEGE_WEIGHT,
                "confidence_weight": settings.FIDELITY_CONFIDENCE_WEIGHT,
            }
        }
    
    def _calculate_asset_criticality(self, hosts: List[str]) -> float:
        """Calculate average criticality of involved hosts"""
        if not hosts:
            return 0.5  # Default medium criticality
        
        criticalities = []
        for host in hosts:
            # Check host name patterns
            host_lower = str(host).lower()
            
            criticality = 0.5  # Default
            for pattern, crit_value in self.asset_criticality.items():
                if pattern in host_lower:
                    criticality = crit_value
                    break
            
            criticalities.append(criticality)
        
        return np.mean(criticalities) if criticalities else 0.5
    
    def _calculate_user_privilege(self, users: List[str]) -> float:
        """Calculate average privilege level of involved users"""
        if not users:
            return 0.3  # Default low privilege
        
        privileges = []
        for user in users:
            user_lower = str(user).lower()
            
            privilege = 0.3  # Default
            for level_name, level_value in self.privilege_levels.items():
                if level_name.replace("_", "-") in user_lower or level_name in user_lower:
                    privilege = level_value
                    break
            
            privileges.append(privilege)
        
        return np.mean(privileges) if privileges else 0.3
    
    @staticmethod
    def _fidelity_to_severity(fidelity_score: float) -> str:
        """Convert fidelity score to severity level"""
        if fidelity_score >= 0.8:
            return "CRITICAL"
        elif fidelity_score >= 0.6:
            return "HIGH"
        elif fidelity_score >= 0.4:
            return "MEDIUM"
        elif fidelity_score >= 0.2:
            return "LOW"
        else:
            return "INFORMATIONAL"
    
    def rank_incidents(self, incidents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank multiple incidents by fidelity score"""
        ranked = []
        
        for incident in incidents:
            fidelity_info = self.calculate_fidelity_score(
                anomaly_score=incident.get("anomaly_score", 0.5),
                involved_users=incident.get("involved_users", []),
                involved_hosts=incident.get("involved_hosts", []),
                event_count=incident.get("event_count", 1),
                attack_stages=incident.get("attack_stages", []),
                confidence=incident.get("confidence", 0.8)
            )
            
            incident["fidelity_info"] = fidelity_info
            ranked.append(incident)
        
        # Sort by fidelity score descending
        ranked = sorted(ranked, key=lambda x: x["fidelity_info"]["fidelity_score"], reverse=True)
        
        return ranked
