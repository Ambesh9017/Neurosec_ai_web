# Sample Data Guide - NeuroSec AI

This directory contains pre-configured sample data files for testing and demonstration of the NeuroSec AI platform.

## 📁 Sample Files

### 1. **sample-logs.json** (Recommended Starting Point)
The main sample file containing 6 complete incidents with all required fields.

**Contents:**
- 3 Critical severity incidents (INC-2026-001, 002, 003)
- 2 High severity incidents (INC-2026-004, 005)
- 1 Low severity incident (INC-2026-006)
- Complete threat scores (Fidelity, Cyber, Neuro)
- Affected hosts and users

**Use Case:** Upload to dashboard to see incidents populated

```json
{
  "incidents": [
    {
      "id": "INC-2026-001",
      "severity": "critical",
      "title": "Unauthorized Credential Access",
      "fidelity_score": 0.92,
      "cyber_score": 0.89,
      "neuro_score": 0.88,
      ...
    }
  ]
}
```

### 2. **sample-logs.csv** (Raw Security Events)
14 individual CSV-formatted security events from various sources.

**Columns:**
- timestamp: Event time
- source: SIEM, EDR, Firewall, Auth
- event_type: Type of security event
- severity: critical, high, medium, low
- user: Affected user account
- host: Affected system
- description: Event summary
- details: Additional context

**Use Case:** Upload for event correlation

### 3. **sample-events.json** (Detailed Event Data)
Comprehensive JSON with 6 detailed events and statistics.

**Contains:**
- Detailed event objects with anomaly scores
- Network information (IPs, ports)
- Process information
- Threat intelligence matches
- Statistics section

**Use Case:** For development and testing detailed event processing

### 4. **sample-eeg.csv** (Cognitive Data)
EEG signal data from users showing stress index progression.

**Columns:**
- timestamp: Recording time
- user_id: User email
- channel: EEG channel (fp1, fp2, f3, f4, etc.)
- frequency: Brain wave frequency (alpha, beta, theta, delta)
- power: Signal power (μV²)
- stress_index: 0.0-1.0 stress level
- anomaly_score: Cognitive anomaly detection score

**Contains:**
- Data from 3 users (john.doe, jane.smith, robert.wilson)
- Progressive stress increase correlating with cyber incidents
- Multiple EEG channels for 3-minute windows

**Use Case:** For neuro-adaptive threat detection testing

## 🚀 How to Use

### Option 1: Download from Dashboard
1. Click the "📥 Sample Logs" button
2. This downloads `sample-logs.json` to your computer
3. Upload it using the "📤 Upload Logs" button

### Option 2: Download via Script
```bash
# Linux/Mac
bash download-samples.sh

# Or manually curl
curl -O http://localhost:3000/sample-logs.json
curl -O http://localhost:3000/sample-logs.csv
curl -O http://localhost:3000/sample-events.json
curl -O http://localhost:3000/sample-eeg.csv
```

### Option 3: Direct Upload
1. Click "📤 Upload Logs" button on dashboard
2. Drag and drop any `.json` or `.csv` file
3. Click "Upload" to process

### Option 4: Backend Direct Upload
```bash
# Upload to FastAPI backend
curl -X POST -F "files=@sample-logs.json" http://localhost:8000/ingest
```

## 📊 Sample Data Statistics

| Metric | Value |
|--------|-------|
| Total Incidents | 6 |
| Critical | 3 |
| High | 3 |
| Medium | 1 |
| Low | 1 |
| Total Events | 14 |
| EEG Records | 42 |
| Users | 4 |
| Hosts | 9 |

## 🎯 What Happens After Upload

After uploading sample data, the dashboard will show:

1. **Statistics Cards Updated**
   - Total Incidents: 6
   - Critical Count: 3
   - Avg Fidelity Score: ~0.73 (average of all scores)
   - Response Time: Updated

2. **Threat Level Overview**
   - Critical: 3
   - High: 3
   - Medium: 1
   - Low: 1

3. **Incident Cards**
   - Filterable by severity
   - Color-coded by threat level
   - Show fidelity, cyber, neuro scores
   - Click to view details

## 🔬 Incident Details in Sample Data

### Critical Incidents

**INC-2026-001: Unauthorized Credential Access**
- Multiple failed logins → successful access
- 3 affected hosts
- Score: 0.92 fidelity (highest)
- Status: Active

**INC-2026-002: Lateral Movement Detected**
- Privilege escalation and lateral movement
- 3 affected hosts
- Multiple suspicious processes
- Status: Investigating

**INC-2026-003: Data Exfiltration Pattern**
- Large data transfer to external IP
- 2.3 GB transferred
- Off-hours activity
- Status: Investigating

## 📈 Stress Index Progression in EEG Data

The EEG sample data shows realistic stress progression:

**John Doe** (INC-2026-001 victim):
- T=0: Normal (0.45 stress)
- T=1min: Elevated (0.62 stress)
- T=2min: High (0.88 stress)
- T=2.5min: Critical (0.95 stress)

This correlates with the cyber incident timeline!

## 🔄 Creating Your Own Sample Data

### JSON Format Template
```json
{
  "incidents": [
    {
      "id": "INC-YYYY-###",
      "severity": "critical|high|medium|low",
      "status": "Active|Investigating|Monitoring|Closed",
      "title": "Brief incident title",
      "description": "Detailed description",
      "timestamp": "2026-02-16T14:32:00Z",
      "affected_hosts": ["HOST1", "HOST2"],
      "affected_users": ["user@company.com"],
      "fidelity_score": 0.92,
      "cyber_score": 0.89,
      "neuro_score": 0.88
    }
  ]
}
```

### CSV Format Template
```csv
timestamp,source,event_type,severity,user,host,description,details
2026-02-16T14:32:00Z,SIEM,Event Type,critical,user@company.com,HOSTNAME,"Short description","Extended details"
```

## ✅ Validation

Sample data is already validated and ready to use. However, ensure:

- `fidelity_score`, `cyber_score`, `neuro_score` are 0.0-1.0
- `timestamp` is ISO 8601 format
- `severity` is one of: critical, high, medium, low
- Arrays (`affected_hosts`, `affected_users`) are valid

## 🐛 Troubleshooting

### Files Not Uploading
- ✓ Ensure backend is running: `curl http://localhost:8000/incidents`
- ✓ Check file format (must be .json or .csv)
- ✓ Check browser console for errors

### No Incidents After Upload
- ✓ Backend may need time to process (~2 seconds)
- ✓ Click another severity filter, then "All"
- ✓ Refresh dashboard page

### Incorrect Scores
- ✓ Scores must be between 0.0 and 1.0
- ✓ Check sample data format in browser console

## 📚 Additional Resources

- Backend API: http://localhost:8000/docs
- Dashboard: http://localhost:3000/dashboard
- Website Guide: See `WEBSITE_GUIDE.md`
- API Documentation: See `README.md`

## 🎓 Learning Scenarios

### Scenario 1: Multi-Step Attack
Upload `sample-logs.json` to see:
- Initial compromise (credential access)
- Privilege escalation
- Lateral movement
- Data exfiltration

Follow through the incidents in timeline order.

### Scenario 2: Stress Correlation
Upload `sample-eeg.csv` + events to see:
- How cyber events correlate with EEG stress
- Neuro score composition
- Cognitive anomaly detection

### Scenario 3: Alert Triage
Use scoring to prioritize:
- High fidelity (0.85+) = Deal first
- Low fidelity (< 0.45) = Moderate priority
- Medium (0.45-0.85) = Investigate

## 🔗 Next Steps

1. ✅ Download sample files
2. ✅ Upload to dashboard
3. ✅ Explore incident details
4. ✅ Review attack chains
5. ✅ Generate response playbooks
6. ✅ Create your own data

---

**Need help?** Check the dashboard or website documentation guides.
