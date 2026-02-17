"""
Demo script showing the complete NeuroSec AI pipeline
"""
import sys
sys.path.insert(0, '/app')

from pathlib import Path
import json
from datetime import datetime
from config.settings import settings
from app.ingestion.log_ingestor import LogIngestor
from app.anomaly.anomaly_detector import AnomalyDetectionEngine
from app.correlation.correlation_engine import CorrelationEngine
from app.correlation.attack_graph import AttackGraphBuilder
from app.ranking.fidelity_ranking import FidelityRanking
from app.eeg.eeg_detector import EEGAnomalyDetector
from app.eeg.fusion_scoring import FusionScoring
from app.playbook.playbook_generator import PlaybookGenerator

def print_section(title):
    """Print formatted section header"""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def demo_full_pipeline():
    """Run complete demo of NeuroSec AI"""
    
    print_section("NEUROSEC AI - COMPLETE DEMO")
    
    # Initialize components
    print("[1] Initializing components...")
    ingestor = LogIngestor()
    anomaly_detector = AnomalyDetectionEngine()
    correlation_engine = CorrelationEngine()
    ranking_engine = FidelityRanking()
    eeg_detector = EEGAnomalyDetector()
    playbook_generator = PlaybookGenerator()
    print("✓ All components initialized\n")
    
    # Step 1: Ingest sample data
    print_section("STEP 1: INGESTING SAMPLE LOGS")
    
    sample_dir = Path("/neurosec_ai/sample_data")
    
    print(f"[1.1] Ingesting SIEM logs from {sample_dir / 'siem.json'}...")
    siem_count = ingestor.ingest_siem_logs(str(sample_dir / "siem.json"))
    print(f"✓ Indexed {siem_count} SIEM events\n")
    
    print(f"[1.2] Ingesting EDR logs from {sample_dir / 'edr.json'}...")
    edr_count = ingestor.ingest_edr_logs(str(sample_dir / "edr.json"))
    print(f"✓ Indexed {edr_count} EDR events\n")
    
    print(f"[1.3] Ingesting Auth logs from {sample_dir / 'auth.csv'}...")
    auth_count = ingestor.ingest_auth_logs(str(sample_dir / "auth.csv"))
    print(f"✓ Indexed {auth_count} Auth events\n")
    
    print(f"[1.4] Ingesting Firewall logs from {sample_dir / 'firewall.json'}...")
    fw_count = ingestor.ingest_firewall_logs(str(sample_dir / "firewall.json"))
    print(f"✓ Indexed {fw_count} Firewall events\n")
    
    print(f"[1.5] Ingesting EEG data from {sample_dir / 'eeg.csv'}...")
    eeg_count = ingestor.ingest_eeg_data(str(sample_dir / "eeg.csv"))
    print(f"✓ Indexed {eeg_count} EEG records\n")
    
    # Step 2: Detect anomalies
    print_section("STEP 2: ANOMALY DETECTION")
    
    target_user = "john_smith"
    
    print(f"[2.1] Detecting SIEM anomalies for {target_user}...")
    siem_score, siem_details = anomaly_detector.detect_siem_anomalies(target_user, 24)
    print(f"✓ SIEM Anomaly Score: {siem_score:.3f}")
    print(f"  Details: {json.dumps(siem_details, indent=4)}\n")
    
    print(f"[2.2] Detecting Auth anomalies for {target_user}...")
    auth_score, auth_details = anomaly_detector.detect_auth_anomalies(target_user, 24)
    print(f"✓ Auth Anomaly Score: {auth_score:.3f}")
    print(f"  Details: {json.dumps(auth_details, indent=4)}\n")
    
    target_host = "user-desktop-01"
    print(f"[2.3] Detecting EDR anomalies for {target_host}...")
    edr_score, edr_details = anomaly_detector.detect_edr_anomalies(target_host, 24)
    print(f"✓ EDR Anomaly Score: {edr_score:.3f}")
    print(f"  Details: {json.dumps(edr_details, indent=4)}\n")
    
    # Step 3: Correlation
    print_section("STEP 3: EVENT CORRELATION")
    
    print(f"[3.1] Finding related events for {target_user}...")
    related_events = correlation_engine.find_related_events(user=target_user, time_window_minutes=600)
    print(f"✓ Found {len(related_events)} related events\n")
    
    print("[3.2] Correlating events into incident...")
    incident_correlation = correlation_engine.correlate_incident(related_events)
    print(f"✓ Correlated incident:")
    print(f"  - Users: {incident_correlation.get('involved_users')}")
    print(f"  - Hosts: {incident_correlation.get('involved_hosts')}")
    print(f"  - Attack Stages: {incident_correlation.get('attack_stages')}")
    print(f"  - Duration: {incident_correlation.get('duration_seconds')} seconds\n")
    
    # Step 4: Fidelity Ranking
    print_section("STEP 4: FIDELITY RANKING")
    
    anomaly_score = max(siem_score, auth_score, edr_score)
    print(f"[4.1] Calculating fidelity score...")
    ranking = ranking_engine.calculate_fidelity_score(
        anomaly_score=anomaly_score,
        involved_users=incident_correlation.get("involved_users", []),
        involved_hosts=incident_correlation.get("involved_hosts", []),
        event_count=len(related_events),
        attack_stages=incident_correlation.get("attack_stages", []),
    )
    print(f"✓ Fidelity Score: {ranking['fidelity_score']:.3f}")
    print(f"  Severity: {ranking['severity']}")
    print(f"  Components:")
    print(f"    - Anomaly: {ranking['anomaly_component']:.3f}")
    print(f"    - Criticality: {ranking['criticality_component']:.3f}")
    print(f"    - Privilege: {ranking['privilege_component']:.3f}")
    print(f"    - Confidence: {ranking['confidence_component']:.3f}\n")
    
    # Step 5: EEG Analysis
    print_section("STEP 5: NEURO-ADAPTIVE ANALYSIS (EEG)")
    
    print(f"[5.1] Detecting EEG anomalies for {target_user}...")
    eeg_score, eeg_details = eeg_detector.detect_eeg_anomalies(target_user, 60)
    print(f"✓ EEG Anomaly Score: {eeg_score:.3f}")
    print(f"  Details: {json.dumps(eeg_details, indent=4)}\n")
    
    print(f"[5.2] Detecting stress spikes...")
    stress_result = eeg_detector.detect_stress_spike(target_user)
    print(f"✓ Stress Spike Detected: {stress_result.get('detected')}")
    if stress_result.get('detected'):
        print(f"  Spike Count: {stress_result.get('spike_count')}")
        print(f"  Max Stress Index: {stress_result.get('max_stress_index'):.2f}\n")
    
    # Step 6: Fusion Scoring
    print_section("STEP 6: CYBER-NEURO FUSION SCORING")
    
    print("[6.1] Fusing cyber and EEG scores...")
    fused_info = FusionScoring.fuse_scores(
        cyber_fidelity_score=ranking['fidelity_score'],
        eeg_anomaly_score=eeg_score,
        cyber_severity=ranking['severity']
    )
    print(f"✓ Fused Score: {fused_info['fused_score']:.3f}")
    print(f"  Original Severity: {fused_info['cyber_severity']}")
    print(f"  Fused Severity: {fused_info['fused_severity']}")
    print(f"  Justification: {fused_info['justification']}\n")
    
    # Step 7: Attack Graph
    print_section("STEP 7: ATTACK GRAPH GENERATION")
    
    incident = {
        "events": related_events,
        "involved_users": incident_correlation.get("involved_users", []),
        "involved_hosts": incident_correlation.get("involved_hosts", []),
        "attack_stages": incident_correlation.get("attack_stages", []),
    }
    
    print("[7.1] Building attack graph...")
    graph_builder = AttackGraphBuilder()
    graph_builder.build_graph_from_incident(incident)
    graph_dict = graph_builder.to_dict()
    print(f"✓ Attack graph created:")
    print(f"  - Nodes: {graph_dict['node_count']}")
    print(f"  - Edges: {graph_dict['edge_count']}\n")
    
    print("[7.2] Analyzing attack paths...")
    attack_paths = graph_builder.analyze_attack_paths()
    print(f"✓ Found {len(attack_paths)} attack paths:")
    for i, path in enumerate(attack_paths[:3], 1):
        print(f"  Path {i}: {' -> '.join(path)}\n")
    
    critical_nodes = graph_builder.get_critical_nodes(5)
    print(f"[7.3] Critical nodes (by centrality):")
    for node, centrality in critical_nodes:
        print(f"  - {node}: {centrality:.3f}\n")
    
    # Step 8: Playbook Generation
    print_section("STEP 8: INCIDENT RESPONSE PLAYBOOK")
    
    incident["fidelity_info"] = ranking
    incident["eeg_info"] = {"eeg_score": eeg_score, "stress_spike_detected": stress_result.get('detected')}
    
    print("[8.1] Generating playbook...")
    playbook = playbook_generator.generate_playbook(incident)
    print(f"✓ Playbook generated:")
    print(f"  - Incident Summary: {playbook['incident_summary'][:100]}...")
    print(f"  - Attack Stage: {playbook['attack_stage']}")
    print(f"  - Severity: {playbook['severity']}")
    print(f"  - Containment Steps: {len(playbook['containment_steps'])}")
    print(f"  - Investigation Steps: {len(playbook['investigation_steps'])}")
    print(f"  - Remediation Steps: {len(playbook['remediation_steps'])}\n")
    
    # Step 9: Summary
    print_section("INCIDENT SUMMARY")
    
    summary = {
        "incident_id": "demo-001",
        "timestamp": datetime.now().isoformat(),
        "user_affected": target_user,
        "host_affected": target_host,
        "total_events_correlated": len(related_events),
        "attack_stages": incident_correlation.get("attack_stages", []),
        "anomaly_scores": {
            "siem": round(siem_score, 3),
            "auth": round(auth_score, 3),
            "edr": round(edr_score, 3),
            "eeg": round(eeg_score, 3),
        },
        "fidelity_score": round(ranking['fidelity_score'], 3),
        "fused_score": round(fused_info['fused_score'], 3),
        "cybersecurity_severity": ranking['severity'],
        "neuro_adaptive_severity": fused_info['fused_severity'],
        "playbook_generated": True,
        "attack_graph_nodes": graph_dict['node_count'],
        "attack_graph_edges": graph_dict['edge_count'],
    }
    
    print(json.dumps(summary, indent=2))
    
    # Export results
    print_section("EXPORTING RESULTS")
    
    output_file = "/neurosec_ai/demo_output.json"
    with open(output_file, 'w') as f:
        json.dump({
            "summary": summary,
            "incident_correlation": incident_correlation,
            "fidelity_ranking": ranking,
            "fused_scoring": fused_info,
            "playbook": playbook,
            "attack_graph": graph_dict,
        }, f, indent=2, default=str)
    
    print(f"✓ Demo results exported to {output_file}\n")
    print_section("DEMO COMPLETE")

if __name__ == "__main__":
    try:
        demo_full_pipeline()
    except Exception as e:
        error_msg = str(e)
        # Check if it's an Elasticsearch connection error
        if "Connection refused" in error_msg or "connection" in error_msg.lower() or "9200" in error_msg:
            print(f"\n⚠️  Elasticsearch not available on localhost:9200")
            print(f"Falling back to standalone demo (no external dependencies needed)...\n")
            import subprocess
            result = subprocess.run([sys.executable, "demo_standalone.py"])
            sys.exit(result.returncode)
        else:
            print(f"\n✗ Demo failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
