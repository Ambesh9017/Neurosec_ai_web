# NeuroSec AI - Complete Implementation Guide

## Executive Summary

**NeuroSec AI** is a production-grade prototype demonstrating a hybrid approach to cybersecurity incident response that combines:

1. **Multi-source threat correlation** (SIEM, EDR, Auth, Firewall)
2. **Ensemble anomaly detection** (Isolation Forest, LOF, AutoEncoder via PyOD)
3. **Intelligent fidelity ranking** (weighted by asset criticality, user privilege, confidence)
4. **Neuro-adaptive threat assessment** (EEG-based cognitive anomaly detection)
5. **Cyber-neuro fusion scoring** (adaptive escalation rules)
6. **Automated incident response** (playbook generation via local LLM)
7. **Attack path analysis** (graph-based visualization and analysis)

All processing is **100% offline** with no external API dependencies.

---

## Part 1: Architecture Deep Dive

### 1.1 Data Ingestion Pipeline

```
Raw Logs → Parse → Normalize → Elasticsearch Index
                      ↓
                    Schema
                   Mapping
```

**Supported Log Formats:**
- **SIEM**: JSON events with timestamp, severity, event_type
- **EDR**: JSON process/file events from endpoint detection & response
- **Auth**: CSV authentication logs with attempts, methods, privilege levels
- **Firewall**: JSON network events with traffic patterns
- **EEG**: CSV biosignal data (alpha, beta, theta, gamma bands)

**Key Design Decision**: Direct Elasticsearch indexing enables full-text search, time-series queries, and real-time updates.

### 1.2 Feature Extraction

```python
Event → Features (20-50 dimensions)
          ├── Basic (count, sum, max)
          ├── Statistical (mean, std, quartiles)
          ├── Time-series (tsfresh: 760+ features)
          └── Domain-specific (failed attempts, unique hosts)
```

**tsfresh Integration**:
- Automatic time-series feature extraction
- Minimal parameter set for speed
- ~760 features automatically computed per sequence

**Session Aggregation**:
- Events clustered into sessions (default 10-min window)
- Enables detection of multi-stage attacks
- Example: 5 events → login, escalation, data access, exfil, lateral move

### 1.3 Anomaly Detection Engine

**Ensemble Approach** (3 algorithms):

1. **Isolation Forest**
   - Fast, scalable
   - Good for sparse/diverse anomalies
   - Score: distance from tree leaves

2. **Local Outlier Factor (LOF)**
   - Density-based detection
   - Parameters: k-nearest neighbors (default 20)
   - Score: local reachability density

3. **AutoEncoder** (optional)
   - Neural network reconstruction
   - Enabled only for n > 20 samples
   - Score: reconstruction error

**Scoring**:
```
Raw Score (ISF or LOF) ∈ [-1, 1]
Normalized Score = (raw + 1) / 2 ∈ [0, 1]
Final = average(ISF, LOF, AE) ∈ [0, 1]
```

**Decision**: Ensemble voting reduces false positives while maintaining sensitivity.

### 1.4 Event Correlation

**Correlation Dimensions**:
1. **User-based**: Same user across hosts/logs
2. **Host-based**: Same host across users/events
3. **IP-based**: Same IP address (source/dest)
4. **Time-based**: Events within 10-min window
5. **Lateral movement**: User→Host1→Host2 chains
6. **Exfiltration**: High-volume outbound to external IPs

**Attack Stage Classification**:
- Reconnaissance
- Initial Access
- Execution
- Persistence
- Privilege Escalation
- Defense Evasion
- Credential Access
- Discovery
- Lateral Movement
- Collection
- Exfiltration
- Impact

**Design Pattern**: Each event categorized into attack stages, enabling phase-specific response playbooks.

### 1.5 Fidelity Ranking Algorithm

**Formula**:
```
Fidelity = (Anomaly × 0.35) 
         + (Criticality × 0.25) 
         + (Privilege × 0.20) 
         + (Confidence × 0.20)

Final = min(Fidelity × Stage_Multiplier × EEG_Boost, 1.0)
```

**Component Details**:

| Component | Range | Calculation | Example |
|-----------|-------|-------------|---------|
| Anomaly | [0,1] | PyOD ensemble | 0.82 |
| Criticality | [0,1] | Asset class pattern match | 0.80 (DB server) |
| Privilege | [0,1] | User role keywords | 0.95 (admin attempt) |
| Confidence | [0,1] | Event count normalized | 0.80 (5 events/10) |

**Stage Multiplier**: 1.0 + (0.1 × #stages)
- Single stage: ×1.0
- Two stages: ×1.1
- Three stages: ×1.2

**EEG Boost**: +0.3 if stress spike detected

**Severity Mapping**:
- CRITICAL: ≥ 0.80
- HIGH: 0.60-0.79
- MEDIUM: 0.40-0.59
- LOW: 0.20-0.39
- INFORMATIONAL: 0.00-0.19

### 1.6 Neuro-Adaptive Layer (EEG)

**EEG Features**:
```
Raw Signal (1 Hz sampling) → Band Pass Filters
                              ├── Alpha (8-12 Hz): Relaxation
                              ├── Beta (12-30 Hz): Alertness/Anxiety
                              ├── Theta (4-8 Hz): Drowsiness
                              └── Gamma (30-100 Hz): Cognition
                              
                           → Feature Extraction
                              ├── Band power (mean, std, max)
                              ├── Stress index = Beta/Alpha
                              └── Anomaly Score (via Isolation Forest)
```

**Stress Index Thresholds**:
- Normal: < 1.0
- Elevated: 1.0 - 1.5
- High Stress: 1.5 - 2.5
- Critical Stress: > 2.5

**Interpretation**:
- High stress during normal work: false positive
- High stress during suspicious activity: confirms intent

### 1.7 Cyber-Neuro Fusion

**Fusion Rules** (Adaptive):

```
IF (Cyber = MEDIUM AND EEG > 0.7)
   THEN Escalate to HIGH
   -- User is stressed during suspicious activity = conscious malicious intent

IF (Cyber = LOW AND EEG < 0.3)
   THEN Downgrade to LOW
   -- Isolated incident, user relaxed = likely false positive

IF (Cyber = HIGH AND Stress_Spike = TRUE)
   THEN Escalate to CRITICAL
   -- Major incident + cognitive stress = urgent response needed

IF (Cyber = CRITICAL)
   THEN Keep CRITICAL
   -- Already at maximum
```

**Final Score**:
```
Fused = (Cyber × 0.7) + (EEG × 0.3)
Justification = Human-readable explanation
```

### 1.8 Attack Graph Analysis

**Network Structure**:
```graph
Users ──→ Hosts ──→ IPs
 ↓         ↓        ↓
User1   Host1    192.168.1.1
User2   Host2    10.0.0.1
         ...
```

**Graph Algorithms**:
1. **Betweenness Centrality**: Identifies critical nodes
2. **All Simple Paths**: Extracts complete attack paths
3. **Weakly Connected Components**: Finds isolated attack chains
4. **Lateral Movement Detection**: Multi-host sequences

**Visualization**: Export as D3.js-compatible JSON for interactive dashboards

### 1.9 Playbook Generation

**Two-Tier Approach**:

1. **LLM-based** (Ollama)
   - Generate context-aware playbooks
   - Leverages mistral/llama3/phi models
   - Runs locally on CPU/GPU
   - First-time download: ~2GB

2. **Template-based** (Fallback)
   - Pre-built response templates
   - Phase-specific (containment, investigation, remediation)
   - Zero overhead fallback

**Playbook Structure**:
```json
{
  "incident_summary": "...",
  "attack_stage": "privilege_escalation",
  "severity": "HIGH",
  "containment_steps": ["step1", "step2", ...],
  "investigation_steps": ["step1", "step2", ...],
  "remediation_steps": ["step1", "step2", ...],
  "reporting_notes": ["note1", "note2", ...]
}
```

---

## Part 2: Code Architecture

### 2.1 Module Organization

```
app/
├── ingestion/
│   └── log_ingestor.py
│       ├── parse_file() - Detect JSON/CSV
│       ├── _normalize_* - Format-specific logic
│       └── ingest_* - Per-source ingestion
│
├── preprocessing/
│   └── feature_extractor.py
│       ├── extract_*_features() - Domain-specific
│       ├── aggregate_events_by_session() - Temporal grouping
│       └── extract_tsfresh_features() - Advanced features
│
├── anomaly/
│   └── anomaly_detector.py
│       ├── detect_*_anomalies() - Per-source detection
│       ├── _compute_anomaly_scores() - Ensemble voting
│       ├── _build_feature_matrix_* - Feature construction
│
├── correlation/
│   ├── correlation_engine.py
│   │   ├── find_related_events() - Multi-attribute search
│   │   ├── correlate_incident() - Event clustering
│   │   ├── cluster_events_by_time() - Temporal aggregation
│   │   ├── detect_lateral_movement() - Chain detection
│   │   └── detect_data_exfiltration() - Traffic analysis
│   │
│   └── attack_graph.py
│       ├── build_graph_from_incident() - NetworkX construction
│       ├── analyze_attack_paths() - Path enumeration
│       ├── detect_lateral_movement_chains() - Pivot detection
│       ├── get_critical_nodes() - Centrality analysis
│       └── to_json() - Export for visualization
│
├── ranking/
│   └── fidelity_ranking.py
│       ├── calculate_fidelity_score() - Main ranking
│       ├── _calculate_asset_criticality() - Resource scoring
│       ├── _calculate_user_privilege() - Role mapping
│       └── _fidelity_to_severity() - Score translation
│
├── eeg/
│   ├── eeg_detector.py
│   │   ├── detect_eeg_anomalies() - Cognitive scoring
│   │   ├── detect_stress_spike() - Threshold-based detection
│   │   └── _extract_eeg_features() - Band power extraction
│   │
│   └── fusion_scoring.py
│       ├── fuse_scores() - Cyber-Neuro integration
│       ├── apply_eeg_rules() - Adaptive escalation
│       └── _generate_justification() - Explanation generation
│
├── playbook/
│   └── playbook_generator.py
│       ├── generate_playbook() - Main orchestration
│       ├── _generate_with_ollama() - LLM path
│       ├── _generate_with_templates() - Fallback path
│       └── _generate_*_steps() - Template builders
│
├── storage/
│   └── es_manager.py
│       ├── __init__ - Connection & index creation
│       ├── index_documents() - Bulk ingestion
│       ├── search() - Query interface
│       ├── get_by_id() - Direct lookup
│       └── _get_*_mapping() - Schema definitions
│
└── api/
    └── server.py
        ├── FastAPI setup & middleware
        ├── /ingest/* endpoints (5 log types)
        ├── /incidents/* endpoints (CRUD)
        ├── /anomalies/* endpoints (scoring)
        ├── /correlation/* endpoints (grouping)
        ├── /playbook/* endpoints (response)
        └── /attack-graph/* endpoints (visualization)
```

### 2.2 Data Flow Diagram

```
HTTP Request
    ↓
FastAPI Server
    ├─→ /ingest/* ──→ LogIngestor ──→ ES Index
    │
    ├─→ /incidents/create
    │   ├─→ CorrelationEngine (find related)
    │   ├─→ AnomalyDetector (score events)
    │   ├─→ FidelityRanking (rank incident)
    │   ├─→ EEGAnomalyDetector (neuro analysis)
    │   ├─→ FusionScoring (fuse scores)
    │   ├─→ AttackGraphBuilder (build graph)
    │   ├─→ PlaybookGenerator (create response)
    │   └─→ Store & Return Incident
    │
    ├─→ /anomalies/user/* ──→ Multi-detector ──→ FusionScoring
    │
    ├─→ /correlation/* ──→ CorrelationEngine
    │
    ├─→ /playbook/* ──→ PlaybookGenerator
    │
    └─→ /attack-graph/* ──→ AttackGraphBuilder

    ↓
JSON Response
```

### 2.3 Key Design Patterns

**Pattern 1: Adapter** (LogIngestor)
- Multiple parsers (JSON, CSV) behind single interface
- Format detection automatic
- Normalization per data source

**Pattern 2: Strategy** (AnomalyDetector)
- Multiple detection algorithms
- Ensemble voting for final score
- Swappable algorithms (add more PyOD models)

**Pattern 3: Chain of Responsibility** (Incident Creation)
- Each component enriches incident
- Modular, testable stages
- Easy to add new analyzers

**Pattern 4: Decorator** (FusionScoring)
- Wraps cyber score with neuro layer
- Adaptive weighting
- Clean separation of concerns

---

## Part 3: Running the System

### 3.1 Complete Workflow

```bash
# 1. Setup (15-30 min)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Start Elasticsearch (in another terminal)
docker run -d -e discovery.type=single-node -e xpack.security.enabled=false -p 9200:9200 docker.elastic.co/elasticsearch/elasticsearch:8.11.0

# 3. (Optional) Start Ollama for LLM (in another terminal)
ollama serve

# 4. Run demo
python demo.py

# 5. Start API server (in yet another terminal)
python -m app.api.server

# 6. In new terminal, test API
curl http://localhost:8000/health
curl "http://localhost:8000/incidents?limit=10"

# 7. Upload your logs
curl -X POST http://localhost:8000/ingest/siem -F "file=@my_siem.json"

# 8. Create incident
curl -X POST http://localhost:8000/incidents/create \
  -H "Content-Type: application/json" \
  -d '{"title":"Test", "involved_users":["alice"]}'

# 9. View playbook
curl http://localhost:8000/playbook/{incident_id}
```

### 3.2 API Overview

**Health**: `GET /health` - Check system status

**Ingestion** (POST):
- `/ingest/siem` - Ingest SIEM logs
- `/ingest/edr` - Ingest EDR logs
- `/ingest/auth` - Ingest auth logs
- `/ingest/firewall` - Ingest firewall logs
- `/ingest/eeg` - Ingest EEG data

**Incidents** (POST/GET/PATCH):
- `POST /incidents/create` - Create from logs
- `GET /incidents` - List all
- `GET /incidents/{id}` - Get details
- `PATCH /incidents/{id}?status=...` - Update

**Analysis** (GET):
- `/anomalies/user/{user}?hours=24`
- `/anomalies/host/{host}?hours=24`
- `/correlation/user-sessions/{user}?hours=24`
- `/correlation/host-activity/{host}?hours=24`
- `/playbook/{incident_id}`
- `/attack-graph/{incident_id}`

### 3.3 Example: End-to-End Incident

```
# Scenario: User "alice" shows suspicious behavior

1. Data ingestion:
   - SIEM: 45 events
   - EDR: 32 events
   - Auth: 8 events
   - Firewall: 12 events
   Total: 97 events indexed

2. Anomaly detection:
   - SIEM score: 0.78 (high activity)
   - Auth score: 0.85 (failed attempts, escalation)
   - EDR score: 0.72 (suspicious processes)
   - FW score: 0.88 (large outbound transfer)

3. Correlation:
   - Group 97 events into incident
   - Identify 5 key events over 90 minutes
   - Attack stages: [initial_access, privilege_escalation, data_exfiltration]

4. Fidelity ranking:
   - Anomaly component: 0.78 × 0.35 = 0.273
   - Criticality: 0.75 × 0.25 = 0.188 (workstation)
   - Privilege: 0.90 × 0.20 = 0.180 (attempted domain_admin)
   - Confidence: 0.80 × 0.20 = 0.160
   - Subtotal: 0.801
   - Stage multiplier: ×1.3
   - Final Fidelity: 1.0 (capped)
   - Severity: CRITICAL

5. EEG analysis:
   - EEG score: 0.82 (elevated stress)
   - Stress spike at 14:35 (during escalation)

6. Fusion:
   - Cyber (1.0) × 0.7 = 0.70
   - EEG (0.82) × 0.3 = 0.246
   - Fused: 0.946
   - Final: CRITICAL

7. Attack graph:
   - Nodes: Alice (user), Desktop (host), DC (host), 3 IPs
   - Edges: 5 connections
   - Path: Alice → Desktop → DC

8. Playbook:
   - Containment: Isolate systems, reset credentials
   - Investigation: 10-step forensic plan
   - Remediation: Update policies, train user

Result: CRITICAL incident with automated response ready in ~2 seconds
```

---

## Part 4: Deployment & Operations

### 4.1 Production Checklist

- [ ] Elasticsearch clustering (multi-node)
- [ ] Persistent incident database
- [ ] Authentication/authorization
- [ ] Rate limiting & DDoS protection
- [ ] Logging & monitoring
- [ ] Backup & recovery
- [ ] Performance tuning
- [ ] Load testing
- [ ] Security hardening
- [ ] Documentation

### 4.2 Scaling Considerations

**Single Node** (current):
- ~10,000 events/day
- One Elasticsearch node
- ~2GB memory
- In-memory incident store

**Scaled** (enterprise):
- Multi-node Elasticsearch cluster
- Persistent database (PostgreSQL/MongoDB)
- Kafka for log streaming
- Multiple API instances (load balanced)
- Redis for caching
- Kubernetes orchestration

### 4.3 Integration Points

**Incoming Data**:
- Elasticsearch cluster
- Kafka topics
- SIEM APIs (Splunk, QRadar)
- EDR APIs (CrowdStrike, Microsoft Defender)

**Outgoing Integration**:
- SOAR platforms (Demisto, Phantom)
- Ticketing systems (Jira, ServiceNow)
- Slack/Teams notifications
- Webhook callbacks

---

## Part 5: Testing & Validation

### 5.1 Unit Tests

**Covered Components**:
```python
test_feature_extraction.py
test_anomaly_detection.py
test_correlation_engine.py
test_fidelity_ranking.py
test_fusion_scoring.py
test_attack_graph.py
```

**Run Tests**:
```bash
python tests/test_suite.py
```

### 5.2 Integration Tests

**Demo Script**:
```bash
python demo.py
```

Validates:
- Log ingestion
- Anomaly detection
- Correlation
- Ranking
- Fidelity calculation
- EEG analysis
- Fusion scoring
- Playbook generation

### 5.3 Performance Tests

Measure:
- Event ingestion rate
- Query latency (p50, p95, p99)
- Playbook generation time
- Memory usage
- CPU usage

---

## Part 6: Future Enhancements

### Short Term (1-3 months)
- [ ] Real EEG device integration (OpenBCI, Muse)
- [ ] Persistent incident database
- [ ] Web UI/Dashboard
- [ ] Alerting engine

### Medium Term (3-6 months)
- [ ] LSTM-based anomaly detection
- [ ] Graph neural networks for attack patterns
- [ ] Threat intelligence enrichment
- [ ] Multi-language support

### Long Term (6-12 months)
- [ ] Behavior profiling per user
- [ ] Zero-trust architecture
- [ ] Federated learning across organizations
- [ ] Quantum-resistant encryption

---

## References & Resources

**Papers**:
- PyOD: https://arxiv.org/abs/1901.01588
- tsfresh: https://arxiv.org/abs/1610.07717
- Insider Threat Detection: CERT/CC publications

**Libraries**:
- PyOD: https://pyod.readthedocs.io/
- Elasticsearch: https://www.elastic.co/
- tsfresh: https://tsfresh.readthedocs.io/
- NetworkX: https://networkx.org/
- FastAPI: https://fastapi.tiangolo.com/

**Frameworks**:
- MITRE ATT&CK Framework
- NIST Cybersecurity Framework
- Cyber Kill Chain (Lockheed Martin)

---

## Conclusion

NeuroSec AI demonstrates how modern security operations can integrate:
- **Multi-source correlation** for comprehensive situational awareness
- **Ensemble ML** for robust anomaly detection
- **Neuro-cognitive insights** for behavioral confirmation
- **Automated response** for faster incident management

The modular architecture enables rapid integration with existing SOC infrastructure while remaining 100% offline and transparent in decision-making.

**Key Differentiators**:
1. **Offline first** - No cloud dependencies
2. **Explainable** - Every decision documented
3. **Modular** - Swap/add components easily
4. **Scalable** - From prototype to enterprise
5. **Neuro-enhanced** - First system combining cyber + EEG

---

*For questions or contributions, please refer to the GitHub repository or contact the development team.*

**Build Date**: February 2026
**Version**: 1.0.0 (Prototype)
**License**: MIT
