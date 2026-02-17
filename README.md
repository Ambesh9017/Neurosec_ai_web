# NeuroSec AI - Hybrid Cyber Incident Response + Neuro-Adaptive Insider Threat Detection

> A fully offline, modular Python system for advanced cybersecurity incident response and insider threat detection, enhanced with neuro-cognitive analysis.

## 🎯 Overview

NeuroSec AI is a cutting-edge prototype that combines:

1. **Cyber Incident Response Core**: Multi-source log aggregation, anomaly detection, event correlation, and fidelity ranking
2. **Neuro-Adaptive Layer**: EEG-based cognitive anomaly detection for privileged users
3. **Intelligent Fusion**: Combines cyber and neuro-cognitive scores for adaptive threat assessment
4. **Automated Response**: Generates incident response playbooks using local LLMs

All processing is **100% offline** with no external API calls.

---

## 🏗️ Architecture

### System Components

```
NeuroSec AI
├── Ingestion Layer
│   └── Multi-source log parsing (SIEM, EDR, Auth, Firewall, EEG)
│
├── Preprocessing Layer
│   ├── Feature extraction (tsfresh, statistical)
│   └── Session aggregation & time-series analysis
│
├── Anomaly Detection Layer
│   ├── Isolation Forest (cyber events)
│   ├── Local Outlier Factor (cyber events)
│   ├── AutoEncoder (cyber events)
│   └── PyOD ensemble scoring
│
├── Correlation Engine
│   ├── User-based correlation
│   ├── Host-based correlation
│   ├── Time-window clustering (10 min default)
│   ├── Lateral movement detection
│   └── Data exfiltration detection
│
├── Ranking Engine
│   └── Fidelity Score = f(anomaly, criticality, privilege, confidence)
│
├── Neuro-Adaptive Layer (EEG)
│   ├── EEG band power extraction
│   ├── Stress index calculation
│   └── Cognitive anomaly detection
│
├── Fusion Scoring
│   └── Cyber-Neuro adaptive fusion with escalation rules
│
├── Attack Graph
│   ├── NetworkX graph construction
│   ├── Attack path analysis
│   └── Critical node identification
│
├── Playbook Generator
│   ├── Ollama LLM (local)
│   └── Template-based fallback
│
└── FastAPI Service
    └── RESTful API with 15+ endpoints
```

### Data Flow

```
[Raw Logs] 
    ↓
[Ingestion] → Elasticsearch
    ↓
[Preprocessing] → Features
    ↓
[Anomaly Detection] → Scores
    ↓
[Correlation] → Incidents
    ↓
[Fidelity Ranking] → Severity
    ↓
[EEG Analysis] → Cognitive Score
    ↓
[Fusion Scoring] → Final Risk Level
    ↓
[Playbook Generation] → Response Plan
```

---

## 📊 Fidelity Score Formula

```
Fidelity = (Anomaly × 0.35) + (Criticality × 0.25) + (Privilege × 0.20) + (Confidence × 0.20)

Where:
- Anomaly: PyOD ensemble score [0-1]
- Criticality: Asset classification [0-1]
- Privilege: User privilege level [0-1]
- Confidence: Event count confidence [0-1]

Final Severity = Fidelity × Attack_Stage_Multiplier × EEG_Boost
```

### EEG Fusion Rules

| Cyber Severity | EEG Score | Action | Result |
|---|---|---|---|
| MEDIUM | > 0.7 | ESCALATE | HIGH |
| LOW | < 0.3 | DOWNGRADE | LOW |
| HIGH | Stress Spike | ESCALATE | CRITICAL |
| CRITICAL | Any | MAINTAIN | CRITICAL |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Docker (for Elasticsearch) or local Elasticsearch 8.0+
- Docker (optional, for Ollama) or local Ollama installation

### Installation

1. **Clone/setup project:**
   ```bash
   cd neurosec_ai
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Start Elasticsearch (Docker):**
   ```bash
   docker run -d \
     -e discovery.type=single-node \
     -e xpack.security.enabled=false \
     -p 9200:9200 \
     docker.elastic.co/elasticsearch/elasticsearch:8.11.0
   ```

3. **Start Ollama (optional, for LLM playbooks):**
   ```bash
   # Download and install from ollama.ai
   ollama pull mistral
   ollama serve  # Runs on http://localhost:11434
   ```

4. **Configure settings (optional):**
   Create `.env` file:
   ```
   ELASTICSEARCH_HOST=localhost
   ELASTICSEARCH_PORT=9200
   OLLAMA_BASE_URL=http://localhost:11434
   ```

### Running the Demo

```bash
# Full pipeline demo
python demo.py

# Output shows:
# ✓ Event ingestion from 5 sources
# ✓ Anomaly scores calculated
# ✓ Events correlated into incident
# ✓ Fidelity ranking computed
# ✓ EEG analysis performed
# ✓ Cyber-neuro fusion applied
# ✓ Attack graph generated
# ✓ Incident playbook created
```

### Running Tests

```bash
python tests/test_suite.py
```

### Starting the API Server

```bash
python -m app.api.server
# API runs on http://localhost:8000
# Swagger docs: http://localhost:8000/docs
```

---

## 📡 API Endpoints

### Health & Status
- `GET /health` - System health check

### Log Ingestion
- `POST /ingest/siem` - Ingest SIEM logs
- `POST /ingest/edr` - Ingest EDR logs
- `POST /ingest/auth` - Ingest auth logs
- `POST /ingest/firewall` - Ingest firewall logs
- `POST /ingest/eeg` - Ingest EEG data

### Incident Management
- `POST /incidents/create` - Create incident from events
- `GET /incidents` - List all incidents
- `GET /incidents/{incident_id}` - Get incident details
- `PATCH /incidents/{incident_id}` - Update incident status

### Analysis & Playbooks
- `GET /playbook/{incident_id}` - Get response playbook
- `GET /attack-graph/{incident_id}` - Get attack graph visualization
- `GET /anomalies/user/{username}` - Get user anomalies
- `GET /anomalies/host/{hostname}` - Get host anomalies
- `GET /correlation/user-sessions/{username}` - Get user sessions
- `GET /correlation/host-activity/{hostname}` - Get host activity

---

## 📁 Project Structure

```
neurosec_ai/
├── app/
│   ├── ingestion/           # Log parsing & ingestion
│   │   └── log_ingestor.py
│   ├── preprocessing/       # Feature extraction
│   │   └── feature_extractor.py
│   ├── anomaly/            # Anomaly detection (PyOD)
│   │   └── anomaly_detector.py
│   ├── correlation/        # Event correlation & attack graphs
│   │   ├── correlation_engine.py
│   │   └── attack_graph.py
│   ├── ranking/            # Fidelity ranking
│   │   └── fidelity_ranking.py
│   ├── eeg/               # EEG neuro-adaptive analysis
│   │   ├── eeg_detector.py
│   │   └── fusion_scoring.py
│   ├── playbook/          # Incident response playbooks
│   │   └── playbook_generator.py
│   ├── storage/           # Elasticsearch integration
│   │   └── es_manager.py
│   └── api/              # FastAPI server
│       └── server.py
├── config/
│   └── settings.py        # Configuration & settings
├── sample_data/           # Sample logs & EEG data
│   ├── siem.json
│   ├── edr.json
│   ├── auth.csv
│   ├── firewall.json
│   └── eeg.csv
├── tests/
│   └── test_suite.py      # Unit tests
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── DEMO.md
├── demo.py               # Full pipeline demo
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

---

## 🔍 Example Incident

### Input
User "john_smith" performs:
1. **08:00** - Login from office (ok)
2. **08:15** - Access sensitive financial data (suspicious)
3. **08:30** - Privilege escalation attempt (high risk)
4. **08:45** - Large data transfer to external IP (critical)
5. **09:00** - Lateral movement to database server (critical)

**EEG Data** (08:15 to 09:00):
- Alpha waves: 12.5 → 4.5 (stress increase: ↑ 63%)
- Beta waves: 8.3 → 35.2 (stress index 7.8 = CRITICAL)
- Stress spike detected at 08:30

### Processing

```
1. ANOMALY DETECTION
   - SIEM Score: 0.85 (critical events)
   - Auth Score: 0.70 (privilege escalation)
   - EDR Score: 0.80 (suspicious processes)
   - Firewall Score: 0.90 (large data transfer)
   - EEG Score: 0.88 (cognitive stress)
   → Ensemble: 0.82

2. CORRELATION
   - Events: 5 correlated
   - Duration: 60 minutes
   - Stages: [lateral_movement, privilege_escalation, data_exfiltration]

3. FIDELITY RANKING
   - Anomaly Component: 0.287 (0.82 × 0.35)
   - Criticality Component: 0.200 (0.8 × 0.25, database server)
   - Privilege Component: 0.190 (0.95 × 0.20, admin attempts)
   - Confidence Component: 0.160 (0.8 × 0.20)
   - Subtotal: 0.837
   - Attack Stages: ×1.3 multiplier
   → Fidelity Score: 1.0 (capped)
   → Severity: CRITICAL

4. CYBER-NEURO FUSION
   - Cyber Score: 1.0 (CRITICAL)
   - EEG Score: 0.88 (stress spike detected)
   - Fusion: (1.0 × 0.7) + (0.88 × 0.3) = 0.964
   → Fused Severity: CRITICAL
   → Justification: "CRITICAL: Cyber incident + EEG stress confirms insider threat"

5. ATTACK GRAPH
   - Nodes: 6 (2 users, 2 hosts, 2 IPs)
   - Edges: 5 (attack path: user → desktop → database)
   - Lateral movement detected

6. PLAYBOOK GENERATED
   - Immediate Actions: Isolate desktop & database
   - Investigation: 10-step forensic plan
   - Remediation: Password reset, MFA enforcement
```

### Output Playbook

```json
{
  "incident_summary": "Insider attempt to exfiltrate financial data with privilege escalation",
  "attack_stage": "data_exfiltration",
  "severity": "CRITICAL",
  "containment_steps": [
    "Isolate user-desktop-01 from network",
    "Reset john_smith credentials immediately",
    "Revoke all active VPN sessions",
    "Block database server access",
    "Enable enhanced monitoring"
  ],
  "investigation_steps": [
    "Preserve all logs from past 72 hours",
    "Analyze process execution on compromised hosts",
    "Review 7z archive contents",
    "Check for lateral movement patterns",
    "Interview user about unusual activities"
  ],
  "remediation_steps": [
    "Apply latest security patches",
    "Implement privileged access management (PAM)",
    "Deploy file integrity monitoring",
    "Conduct security awareness training",
    "Review and enforce data classification"
  ],
  "reporting_notes": [
    "Fidelity Score: 1.00",
    "EEG Stress Indicators: Elevated",
    "Estimated data at risk: ~500MB",
    "Notify leadership immediately"
  ]
}
```

---

## 🧪 Testing Checklist

- [ ] **Ingestion**: All 5 log sources indexed correctly
- [ ] **Preprocessing**: Features extracted without errors
- [ ] **Anomaly Detection**: Scores computed for all domains
- [ ] **Correlation**: Events grouped into incidents
- [ ] **Ranking**: Fidelity scores calculated
- [ ] **EEG**: Stress detection working
- [ ] **Fusion**: Cyber-neuro integration applied
- [ ] **Attack Graphs**: Graphs built with correct nodes/edges
- [ ] **Playbooks**: Generated in valid JSON format
- [ ] **API**: All endpoints responding
- [ ] **Performance**: Demo completes in < 60 seconds
- [ ] **Offline**: No external API calls made

---

## 🎬 Demo Narration

### 1-Minute Demo

"NeuroSec AI detects a sophisticated insider threat in under 60 seconds. Here's how:

A user logs in normally, accesses sensitive data, escalates privileges, compresses files, and attempts exfiltration. Our system correlates these five events into a single incident.

Multiple anomaly detectors flag the activity as high-risk. The fidelity engine weighs asset criticality and user privilege - this is a high-value target.

EEG sensors detect elevated stress and cognitive anomaly - not normal work behavior. This triggers escalation to CRITICAL severity.

The system generates an attack graph showing the kill chain, then automatically produces a detailed incident response playbook: isolate systems, reset credentials, investigate, and remediate.

All offline. All local. Instantly actionable."

### 3-Minute Demo

"Welcome to NeuroSec AI - the future of insider threat detection.

**Phase 1: Event Ingestion (15 seconds)**
We ingest logs from five sources: SIEM, EDR, Auth, Firewall, and EEG sensors. Over 14 events loaded into Elasticsearch.

**Phase 2: Anomaly Detection (20 seconds)**
Four independent detection engines - Isolation Forest, LOF, and AutoEncoder - analyze each event source. SIEM shows 0.85 score, Auth 0.70, EDR 0.80, Firewall 0.90. Ensemble: 0.82 risk.

**Phase 3: Event Correlation (25 seconds)**
Despite different log sources, we trace 5 events to one user over 60 minutes. Timeline shows clear progression:
- 08:00 Normal login
- 08:15 Data access (suspicious)
- 08:30 Privilege escalation (high-risk)
- 08:45 Massive exfiltration (critical)
- 09:00 Lateral movement (critical)

**Phase 4: Fidelity Ranking (20 seconds)**
Our proprietary formula considers:
- Anomaly confidence: 82%
- Asset criticality: Database server (highest)
- User privilege: Admin escalation (highest)
- Event confidence: 5 correlated events
- Attack stages multiplier: 3 stages detected
Result: Fidelity = 1.0 (CRITICAL)

**Phase 5: Neuro-Adaptive Analysis (20 seconds)**
Real-time EEG monitoring reveals the user's cognitive state. Alpha waves drop from 12.5 to 4.5 (63% increase in stress). Stress index 7.8 = CRITICAL anxiety. Spikes at exactly 08:30 during privilege escalation.

**Phase 6: Cyber-Neuro Fusion (15 seconds)**
System fuses cyber score (1.0) with EEG score (0.88):
- Cyber alone: CRITICAL
- EEG confirms: Elevated stress during incident
- Fusion verdict: CRITICAL + Conscious malicious intent suspected
- Confidence: 96.4%

**Phase 7: Attack Graph Analysis (15 seconds)**
NetworkX builds kill chain visualization. 6 nodes (users, hosts, IPs), 5 connections. Lateral movement detected: Desktop → Database. Critical nodes identified by centrality. Attack path: User → Desktop → Database Server.

**Phase 8: Automated Playbook (20 seconds)**
Ollama LLM generates incident response plan in seconds:
- Containment: Isolate systems, reset passwords, disable sessions
- Investigation: 10-step forensic plan
- Remediation: PAM deployment, training
- Reporting: Executive summary ready

**Result: Complete incident response, fully automated, completely offline, under 3 minutes.**"

---

## 🔧 Configuration

Edit `config/settings.py` or `.env` file:

```python
# Elasticsearch
ELASTICSEARCH_HOST = "localhost"
ELASTICSEARCH_PORT = 9200

# Anomaly Detection
ANOMALY_ISOLATION_FOREST_CONTAMINATION = 0.1
ANOMALY_LOF_N_NEIGHBORS = 20

# Correlation
CORRELATION_TIME_WINDOW_MINUTES = 10

# Fidelity Ranking Weights
FIDELITY_ANOMALY_WEIGHT = 0.35
FIDELITY_CRITICALITY_WEIGHT = 0.25
FIDELITY_PRIVILEGE_WEIGHT = 0.20
FIDELITY_CONFIDENCE_WEIGHT = 0.20

# EEG
EEG_STRESS_THRESHOLD = 1.5
EEG_ANOMALY_FUSION_WEIGHT = 0.30

# LLM
PLAYBOOK_MODEL = "mistral"
OLLAMA_BASE_URL = "http://localhost:11434"
```

---

## 🚨 Limitations & Future Work

### Current Limitations
- EEG data is CSV-based simulation (not real signals)
- Ollama LLMs require manual installation
- Single-node Elasticsearch (no clustering)
- In-memory incident store (not persistent)

### Future Enhancements
- Real EEG device integration (OpenBCI, Muse, etc.)
- Persistent incident database with SQL backend
- Multi-node Elasticsearch clustering
- Real-time streaming data (Kafka/Kinesis)
- Advanced ML: LSTM anomaly detection, graph neural networks
- Multi-language playbook generation
- Dashboard visualization (Kibana, Grafana)
- Threat intelligence integration

---

## 📚 References

- PyOD: https://pyod.readthedocs.io/
- Elasticsearch: https://www.elastic.co/
- tsfresh: https://tsfresh.readthedocs.io/
- NetworkX: https://networkx.org/
- Ollama: https://ollama.ai/
- MITRE ATT&CK Framework

---

## 📝 License

MIT License - Open for research and commercial use

---

## 👥 Author

**Security Researcher & ML Engineer**
NeuroSec AI Project - February 2026

---

**"Security through comprehensive intelligence—cyber and cognitive."**
