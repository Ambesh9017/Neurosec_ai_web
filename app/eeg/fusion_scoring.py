"""
Fusion scoring module - combines cyber and neuro-adaptive scores
"""
import logging
from typing import Dict, Any
from config.settings import settings

logger = logging.getLogger(__name__)


class FusionScoring:
    """Fuse cyber incident scores with EEG anomaly scores"""
    
    @staticmethod
    def fuse_scores(
        cyber_fidelity_score: float,
        eeg_anomaly_score: float = 0.0,
        cyber_severity: str = "MEDIUM"
    ) -> Dict[str, Any]:
        """
        Fuse cyber and EEG scores using adaptive weighting:
        
        Fusion Logic:
        1. If cyber_score is MEDIUM but EEG_anomaly_score is HIGH → UPGRADE to HIGH
        2. If cyber_score is LOW and EEG_anomaly_score is NORMAL → DOWNGRADE to LOW
        3. If both are HIGH → CRITICAL
        4. EEG weight: settings.EEG_ANOMALY_FUSION_WEIGHT
        """
        
        cyber_weight = 1.0 - settings.EEG_ANOMALY_FUSION_WEIGHT
        eeg_weight = settings.EEG_ANOMALY_FUSION_WEIGHT
        
        # Compute fused score
        fused_score = (cyber_fidelity_score * cyber_weight) + (eeg_anomaly_score * eeg_weight)
        fused_score = min(fused_score, 1.0)
        
        # Adaptive severity determination
        fused_severity = FusionScoring._compute_fused_severity(
            cyber_severity,
            cyber_fidelity_score,
            eeg_anomaly_score
        )
        
        # Justification
        justification = FusionScoring._generate_justification(
            cyber_severity,
            cyber_fidelity_score,
            eeg_anomaly_score,
            fused_severity
        )
        
        return {
            "fused_score": float(fused_score),
            "cyber_score": float(cyber_fidelity_score),
            "eeg_score": float(eeg_anomaly_score),
            "cyber_weight": float(cyber_weight),
            "eeg_weight": float(eeg_weight),
            "cyber_severity": cyber_severity,
            "fused_severity": fused_severity,
            "justification": justification,
        }
    
    @staticmethod
    def _compute_fused_severity(
        cyber_severity: str,
        cyber_score: float,
        eeg_score: float
    ) -> str:
        """Compute fused severity with adaptive logic"""
        
        cyber_severity_map = {
            "CRITICAL": 1.0,
            "HIGH": 0.75,
            "MEDIUM": 0.5,
            "LOW": 0.25,
            "INFORMATIONAL": 0.0,
        }
        
        cyber_severity_value = cyber_severity_map.get(cyber_severity, 0.5)
        
        # EEG boost: if high stress during incident, escalate
        eeg_boost = 0.0
        if eeg_score > 0.7:
            eeg_boost = 0.2
        
        combined_severity_value = cyber_severity_value + eeg_boost
        combined_severity_value = min(combined_severity_value, 1.0)
        
        # Map back to severity names
        if combined_severity_value >= 0.9:
            return "CRITICAL"
        elif combined_severity_value >= 0.65:
            return "HIGH"
        elif combined_severity_value >= 0.45:
            return "MEDIUM"
        elif combined_severity_value >= 0.25:
            return "LOW"
        else:
            return "INFORMATIONAL"
    
    @staticmethod
    def _generate_justification(
        cyber_severity: str,
        cyber_score: float,
        eeg_score: float,
        fused_severity: str
    ) -> str:
        """Generate human-readable justification for fused score"""
        
        reasons = []
        
        # Cyber incident justification
        reasons.append(f"Cyber incident severity: {cyber_severity} (score: {cyber_score:.2f})")
        
        # EEG contribution
        if eeg_score > 0.7:
            reasons.append(f"High EEG stress detected (score: {eeg_score:.2f}) - User exhibiting stress behavior")
            if fused_severity != cyber_severity:
                reasons.append(f"Severity escalated from {cyber_severity} to {fused_severity} due to EEG anomaly")
        elif eeg_score > 0.4:
            reasons.append(f"Moderate EEG stress detected (score: {eeg_score:.2f}) - Contributing to incident severity")
        else:
            reasons.append(f"Normal EEG pattern (score: {eeg_score:.2f}) - No stress indication")
        
        # Final assessment
        if fused_severity == "CRITICAL":
            reasons.append("CRITICAL: Immediate incident response required")
        elif fused_severity == "HIGH":
            reasons.append("HIGH: Urgent incident response needed")
        elif fused_severity == "MEDIUM":
            reasons.append("MEDIUM: Route for investigation queue")
        else:
            reasons.append("LOW-INF: Monitor for escalation")
        
        return " | ".join(reasons)
    
    @staticmethod
    def apply_eeg_rules(
        fidelity_score: float,
        fidelity_severity: str,
        eeg_anomaly_score: float,
        stress_spike_detected: bool = False
    ) -> Dict[str, Any]:
        """Apply the neuro-adaptive fusion rules"""
        
        # Rule 1: Medium cyber + High EEG stress → HIGH severity
        if fidelity_severity == "MEDIUM" and eeg_anomaly_score > 0.7:
            new_severity = "HIGH"
            new_score = min(fidelity_score + 0.15, 1.0)
            decision = "ESCALATE"
        
        # Rule 2: Low cyber + Normal EEG → LOW severity
        elif fidelity_severity == "LOW" and eeg_anomaly_score < 0.3:
            new_severity = "LOW"
            new_score = max(fidelity_score - 0.05, 0.0)
            decision = "DOWNGRADE"
        
        # Rule 3: High cyber + Stress spike → CRITICAL
        elif fidelity_severity == "HIGH" and stress_spike_detected:
            new_severity = "CRITICAL"
            new_score = min(fidelity_score + 0.2, 1.0)
            decision = "ESCALATE_TO_CRITICAL"
        
        # Rule 4: Critical cyber (always stays critical)
        elif fidelity_severity == "CRITICAL":
            new_severity = "CRITICAL"
            new_score = fidelity_score
            decision = "MAINTAIN"
        
        # Default: Keep as is
        else:
            new_severity = fidelity_severity
            new_score = fidelity_score
            decision = "MAINTAIN"
        
        return {
            "original_severity": fidelity_severity,
            "original_score": float(fidelity_score),
            "final_severity": new_severity,
            "final_score": float(new_score),
            "decision": decision,
            "eeg_anomaly_score": float(eeg_anomaly_score),
            "stress_spike_detected": stress_spike_detected,
        }
