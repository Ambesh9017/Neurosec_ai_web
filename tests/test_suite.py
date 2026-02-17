"""
Unit tests for NeuroSec AI components
"""
import unittest
import sys
sys.path.insert(0, '/app')

from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime

from app.preprocessing.feature_extractor import FeatureExtractor
from app.anomaly.anomaly_detector import AnomalyDetectionEngine
from app.correlation.correlation_engine import CorrelationEngine
from app.ranking.fidelity_ranking import FidelityRanking
from app.eeg.eeg_detector import EEGAnomalyDetector
from app.eeg.fusion_scoring import FusionScoring
from app.correlation.attack_graph import AttackGraphBuilder


class TestFeatureExtraction(unittest.TestCase):
    """Test feature extraction module"""
    
    def test_aggregate_events_by_session(self):
        """Test session aggregation"""
        events = [
            {"timestamp": "2026-02-15T08:00:00Z", "host": "host1", "event_type": "type1"},
            {"timestamp": "2026-02-15T08:05:00Z", "host": "host1", "event_type": "type1"},
            {"timestamp": "2026-02-15T09:00:00Z", "host": "host1", "event_type": "type1"},
        ]
        
        sessions = FeatureExtractor.aggregate_events_by_session(events, time_window_minutes=10)
        
        self.assertEqual(len(sessions), 2)
        self.assertEqual(sessions[0]['event_count'], 2)
        self.assertEqual(sessions[1]['event_count'], 1)


class TestAnomalyDetection(unittest.TestCase):
    """Test anomaly detection module"""
    
    def test_build_feature_matrix_siem(self):
        """Test SIEM feature matrix building"""
        df = pd.DataFrame([
            {"severity": "critical", "event_type": "malware", "description": "malware detected"},
            {"severity": "high", "event_type": "unauthorized", "description": "unauthorized access"},
        ])
        
        features = AnomalyDetectionEngine._build_feature_matrix_siem(df)
        
        self.assertEqual(features.shape[0], 2)
        self.assertEqual(features.shape[1], 3)


class TestFidelityRanking(unittest.TestCase):
    """Test fidelity ranking module"""
    
    def test_fidelity_to_severity_mapping(self):
        """Test fidelity score to severity mapping"""
        self.assertEqual(FidelityRanking._fidelity_to_severity(0.9), "CRITICAL")
        self.assertEqual(FidelityRanking._fidelity_to_severity(0.7), "HIGH")
        self.assertEqual(FidelityRanking._fidelity_to_severity(0.5), "MEDIUM")
        self.assertEqual(FidelityRanking._fidelity_to_severity(0.3), "LOW")
        self.assertEqual(FidelityRanking._fidelity_to_severity(0.1), "INFORMATIONAL")


class TestFusionScoring(unittest.TestCase):
    """Test fusion scoring module"""
    
    def test_fuse_scores_upgrades_medium_to_high(self):
        """Test score upgrade when EEG is high"""
        result = FusionScoring.fuse_scores(
            cyber_fidelity_score=0.5,
            eeg_anomaly_score=0.8,
            cyber_severity="MEDIUM"
        )
        
        self.assertEqual(result['fused_severity'], "HIGH")
        self.assertGreater(result['fused_score'], result['cyber_score'])
    
    def test_apply_eeg_rules_escalate(self):
        """Test EEG rule escalation"""
        result = FusionScoring.apply_eeg_rules(
            fidelity_score=0.5,
            fidelity_severity="MEDIUM",
            eeg_anomaly_score=0.8,
            stress_spike_detected=True
        )
        
        self.assertEqual(result['decision'], "ESCALATE")
        self.assertEqual(result['final_severity'], "HIGH")


class TestAttackGraph(unittest.TestCase):
    """Test attack graph module"""
    
    def test_build_attack_graph(self):
        """Test attack graph building"""
        incident = {
            "events": [
                {
                    "timestamp": "2026-02-15T08:00:00Z",
                    "username": "user1",
                    "host": "host1",
                    "source_ip": "192.168.1.1",
                    "dest_ip": "10.0.0.1",
                    "event_type": "login"
                },
                {
                    "timestamp": "2026-02-15T08:05:00Z",
                    "username": "user1",
                    "host": "host2",
                    "source_ip": "10.0.0.1",
                    "dest_ip": "10.0.0.2",
                    "event_type": "connection"
                },
            ]
        }
        
        builder = AttackGraphBuilder()
        graph = builder.build_graph_from_incident(incident)
        
        self.assertGreater(len(graph.nodes()), 0)
        self.assertGreater(len(graph.edges()), 0)


class TestCorrelationEngine(unittest.TestCase):
    """Test correlation engine module"""
    
    def test_cluster_events_by_time(self):
        """Test event clustering by time"""
        engine = CorrelationEngine()
        
        events = [
            {"timestamp": "2026-02-15T08:00:00Z", "event_type": "type1"},
            {"timestamp": "2026-02-15T08:05:00Z", "event_type": "type1"},
            {"timestamp": "2026-02-15T09:00:00Z", "event_type": "type1"},
            {"timestamp": "2026-02-15T09:05:00Z", "event_type": "type1"},
        ]
        
        clusters = engine.cluster_events_by_time(events, cluster_window_minutes=10)
        
        self.assertGreaterEqual(len(clusters), 2)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == "__main__":
    print("Running NeuroSec AI Test Suite...\n")
    run_tests()
