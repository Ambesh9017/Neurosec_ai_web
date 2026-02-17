# NeuroSec AI - API Reference

Complete API documentation for NeuroSec AI FastAPI server.

## Base URL

```
http://localhost:8000
```

## Health & Status

### GET /health

Check system health and Elasticsearch connection.

**Response:**
```json
{
  "status": "healthy",
  "elasticsearch": "connected",
  "timestamp": "2026-02-15T14:30:00Z"
}
```

**Status Codes:**
- 200: System healthy
- 503: Elasticsearch disconnected

---

## Log Ingestion

### POST /ingest/siem

Ingest SIEM logs from JSON file.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest/siem \
  -F "file=@siem.json"
```

**Response:**
```json
{
  "status": "success",
  "documents_indexed": 42,
  "index": "siem-logs"
}
```

### POST /ingest/edr

Ingest EDR logs from JSON file.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest/edr \
  -F "file=@edr.json"
```

**Response:**
```json
{
  "status": "success",
  "documents_indexed": 35,
  "index": "edr-logs"
}
```

### POST /ingest/auth

Ingest authentication logs from CSV file.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest/auth \
  -F "file=@auth.csv"
```

**Response:**
```json
{
  "status": "success",
  "documents_indexed": 28,
  "index": "auth-logs"
}
```

### POST /ingest/firewall

Ingest firewall/network logs from JSON file.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest/firewall \
  -F "file=@firewall.json"
```

**Response:**
```json
{
  "status": "success",
  "documents_indexed": 55,
  "index": "firewall-logs"
}
```

### POST /ingest/eeg

Ingest EEG data for a user.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest/eeg \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_smith",
    "records": [
      {
        "timestamp": "2026-02-15T08:00:00Z",
        "alpha": 12.5,
        "beta": 8.3,
        "theta": 5.2,
        "gamma": 3.1
      }
    ]
  }'
```

**Response:**
```json
{
  "status": "success",
  "username": "john_smith",
  "records_indexed": 14
}
```

---

## Incident Management

### POST /incidents/create

Create incident from correlated events.

**Request:**
```bash
curl -X POST http://localhost:8000/incidents/create \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Suspicious privilegeescalation detected",
    "description": "User attempting admin access",
    "involved_users": ["john_smith"],
    "involved_hosts": ["user-desktop-01"],
    "event_ids": []
  }'
```

**Response:**
```json
{
  "incident_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Suspicious privilege escalation detected",
  "created_at": "2026-02-15T14:30:00Z",
  "involved_users": ["john_smith"],
  "involved_hosts": ["user-desktop-01"],
  "event_count": 5,
  "attack_stages": ["privilege_escalation", "data_exfiltration"],
  "anomaly_score": 0.85,
  "fidelity_info": {
    "fidelity_score": 0.92,
    "severity": "HIGH",
    "anomaly_component": 0.297,
    "criticality_component": 0.188,
    "privilege_component": 0.180,
    "confidence_component": 0.152
  },
  "eeg_info": {
    "eeg_score": 0.78,
    "stress_spike_detected": true
  },
  "fused_info": {
    "fused_score": 0.898,
    "fused_severity": "HIGH",
    "justification": "..."
  },
  "playbook": { },
  "attack_graph": { },
  "status": "open"
}
```

**Status Codes:**
- 200: Incident created successfully
- 400: Invalid request
- 500: Processing error

### GET /incidents

List all incidents.

**Query Parameters:**
- `limit` (integer, default 10): Maximum incidents to return (1-100)

**Request:**
```bash
curl "http://localhost:8000/incidents?limit=20"
```

**Response:**
```json
{
  "total": 42,
  "incidents": [
    {
      "incident_id": "...",
      "title": "...",
      "severity": "CRITICAL",
      ...
    }
  ]
}
```

### GET /incidents/{incident_id}

Get specific incident details.

**Request:**
```bash
curl http://localhost:8000/incidents/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "incident_id": "550e8400-e29b-41d4-a716-446655440000",
  ...
}
```

**Status Codes:**
- 200: Success
- 404: Incident not found

### PATCH /incidents/{incident_id}

Update incident status.

**Query Parameters:**
- `status` (string, required): One of "open", "investigating", "contained", "resolved", "closed"

**Request:**
```bash
curl -X PATCH "http://localhost:8000/incidents/550e8400-e29b-41d4-a716-446655440000?status=investigating"
```

**Response:**
```json
{
  "incident_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "investigating"
}
```

---

## Analysis & Intelligence

### GET /playbook/{incident_id}

Get incident response playbook.

**Request:**
```bash
curl http://localhost:8000/playbook/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "incident_id": "550e8400-e29b-41d4-a716-446655440000",
  "playbook": {
    "incident_summary": "Security incident involving john_smith on user-desktop-01...",
    "attack_stage": "privilege_escalation",
    "severity": "HIGH",
    "containment_steps": [
      "Isolate affected hosts from network",
      "Reset passwords for affected users",
      "...
    ],
    "investigation_steps": [
      "Collect all relevant logs",
      "Analyze process execution history",
      "..."
    ],
    "remediation_steps": [
      "Patch all systems",
      "..."
    ],
    "reporting_notes": [
      "Incident Severity: HIGH",
      "..."
    ]
  }
}
```

### GET /attack-graph/{incident_id}

Get attack graph visualization data.

**Request:**
```bash
curl http://localhost:8000/attack-graph/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "nodes": [
    {
      "id": "john_smith",
      "type": "user",
      "label": "User: john_smith"
    },
    {
      "id": "user-desktop-01",
      "type": "host",
      "label": "Host: user-desktop-01"
    },
    ...
  ],
  "edges": [
    {
      "source": "john_smith",
      "target": "user-desktop-01",
      "event_type": "login",
      "timestamp": "2026-02-15T08:00:00Z",
      "sequence": 0
    },
    ...
  ],
  "node_count": 6,
  "edge_count": 5
}
```

### GET /anomalies/user/{username}

Get anomaly scores for a user across all domains.

**Query Parameters:**
- `hours` (integer, default 24): Time window in hours (1-72)

**Request:**
```bash
curl "http://localhost:8000/anomalies/user/john_smith?hours=24"
```

**Response:**
```json
{
  "username": "john_smith",
  "timeframe_hours": 24,
  "siem_anomaly_score": 0.85,
  "siem_details": {
    "isolation_forest_score": 0.87,
    "lof_score": 0.83,
    ...
  },
  "auth_anomaly_score": 0.70,
  "auth_details": {
    "anomaly_score": 0.70,
    "failed_attempts": 6,
    "unique_ips": 4,
    "privilege_escalations": 2,
    ...
  },
  "eeg_anomaly_score": 0.78,
  "eeg_details": {
    "eeg_anomaly_score": 0.78,
    "record_count": 14,
    "stress_spike_detected": true,
    ...
  },
  "fused_info": {
    "fused_score": 0.844,
    "cyber_severity": "HIGH",
    "fused_severity": "HIGH",
    "justification": "..."
  }
}
```

### GET /anomalies/host/{hostname}

Get anomaly scores for a host.

**Query Parameters:**
- `hours` (integer, default 24): Time window in hours (1-72)

**Request:**
```bash
curl "http://localhost:8000/anomalies/host/user-desktop-01?hours=24"
```

**Response:**
```json
{
  "hostname": "user-desktop-01",
  "timeframe_hours": 24,
  "edr_anomaly_score": 0.80,
  "edr_details": { },
  "firewall_anomaly_score": 0.90,
  "firewall_details": {
    "isolation_forest_score": 0.88,
    "lof_score": 0.92,
    "event_count": 55,
    "blocked_percent": 18.2
  },
  "average_anomaly_score": 0.85
}
```

### GET /correlation/user-sessions/{username}

Get all sessions for a user with correlation.

**Query Parameters:**
- `hours` (integer, default 24): Time window in hours (1-168)

**Request:**
```bash
curl "http://localhost:8000/correlation/user-sessions/john_smith?hours=24"
```

**Response:**
```json
{
  "username": "john_smith",
  "timeframe_hours": 24,
  "session_count": 3,
  "sessions": [
    {
      "event_count": 5,
      "start_time": "2026-02-15T08:00:00Z",
      "end_time": "2026-02-15T09:00:00Z",
      "events": [...],
      "unique_hosts": 2,
      "event_types": ["login", "file_access", "privilege_escalation"]
    }
  ]
}
```

### GET /correlation/host-activity/{hostname}

Get all activity on a host with correlation.

**Query Parameters:**
- `hours` (integer, default 24): Time window in hours (1-168)

**Request:**
```bash
curl "http://localhost:8000/correlation/host-activity/user-desktop-01?hours=24"
```

**Response:**
```json
{
  "host": "user-desktop-01",
  "total_events": 42,
  "timeframe_minutes": 1440,
  "events": [...],
  "correlation": {
    "involved_users": ["john_smith"],
    "involved_hosts": ["user-desktop-01"],
    "event_count": 42,
    ...
  }
}
```

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error description"
}
```

### Common Status Codes

| Code | Meaning | Solution |
|------|---------|----------|
| 200 | OK | Request successful |
| 400 | Bad Request | Check request format |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Check server logs |
| 503 | Service Unavailable | Elasticsearch not running |

---

## Examples

### Complete Workflow

```bash
# 1. Ingest logs
curl -X POST http://localhost:8000/ingest/siem \
  -F "file=@siem.json"

# 2. Create incident
INCIDENT_ID=$(curl -X POST http://localhost:8000/incidents/create \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Incident",
    "involved_users": ["john_smith"],
    "involved_hosts": ["user-desktop-01"]
  }' | jq -r '.incident_id')

# 3. Get playbook
curl http://localhost:8000/playbook/$INCIDENT_ID

# 4. Update status
curl -X PATCH "http://localhost:8000/incidents/$INCIDENT_ID?status=investigating"
```

### Monitor User

```bash
# Get continuous updates
watch -n 5 'curl -s http://localhost:8000/anomalies/user/john_smith | jq .'
```

### Export Results

```bash
# Get all incidents and save
curl http://localhost:8000/incidents?limit=1000 > incidents.json

# Pretty print
cat incidents.json | jq .
```

---

## Rate Limiting

Currently no rate limiting. Implement as needed:

```python
# In production, add:
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
```

---

## WebSocket Support

Not yet implemented. Planned for real-time incident streaming.

---

For implementation details, see `app/api/server.py`.
