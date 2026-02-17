# SETUP INSTRUCTIONS - NeuroSec AI

Complete step-by-step guide to set up NeuroSec AI on your system.

## Prerequisites

- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.10 or higher
- **RAM**: Minimum 8GB (16GB recommended)
- **Disk**: 10GB free space
- **Docker** (optional but recommended for Elasticsearch)

## Step 1: Install Python Dependencies

### 1.1 Create Virtual Environment

**Windows:**
```powershell
cd neurosec_ai
python -m venv venv
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
cd neurosec_ai
python3 -m venv venv
source venv/bin/activate
```

### 1.2 Install Python Packages

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

**Installation time**: ~5-10 minutes

Note: PyTorch installation may take longer. Be patient.

## Step 2: Set Up Elasticsearch

### Option A: Docker (Recommended)

**Prerequisites**: Install Docker from https://www.docker.com/

**Start Elasticsearch container:**

```bash
docker run -d \
  --name neurosec-elasticsearch \
  -e discovery.type=single-node \
  -e xpack.security.enabled=false \
  -e "ES_JAVA_OPTS=-Xms2g -Xmx2g" \
  -p 9200:9200 \
  -p 9300:9300 \
  docker.elastic.co/elasticsearch/elasticsearch:8.11.0
```

**Verify connection:**
```bash
curl http://localhost:9200
# Should return JSON with version info
```

**Stop container:**
```bash
docker stop neurosec-elasticsearch
```

### Option B: Local Elasticsearch Installation

**macOS (Homebrew):**
```bash
brew tap elastic/tap
brew install elastic-stack
elasticsearch
```

**Windows (Chocolatey):**
```powershell
choco install elasticsearch
```

**Linux (Ubuntu):**
```bash
curl -fsSL https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo apt-key add -
echo "deb https://artifacts.elastic.co/packages/8.x/apt stable main" | sudo tee /etc/apt/sources.list.d/elastic-8.x.list
sudo apt-get update
sudo apt-get install elasticsearch
sudo systemctl start elasticsearch
```

**Verify**: Open browser to http://localhost:9200

## Step 3: Set Up Ollama (Optional - for LLM Playbook Generation)

### 3.1 Install Ollama

Download from https://ollama.ai/ and install for your OS.

### 3.2 Pull LLM Models

```bash
# Fast model (2GB)
ollama pull mistral

# Alternative: Lightweight model (1.3GB)
ollama pull phi

# High quality model (7GB)
ollama pull llama3
```

### 3.3 Run Ollama Service

```bash
ollama serve
# Runs on http://localhost:11434 by default
```

**Test:**
```bash
curl -X POST http://localhost:11434/api/generate \
  -d '{"model": "mistral", "prompt": "What is cybersecurity?", "stream": false}'
```

**Note**: First run downloads ~2GB. Subsequent runs are instant.

## Step 4: Configure NeuroSec AI

### 4.1 Create Configuration File (Optional)

Create `.env` file in project root:

```
# Elasticsearch Settings
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200
ES_USERNAME=elastic
ES_PASSWORD=changeme

# Ollama Settings (if using LLM)
PLAYBOOK_MODEL=mistral
OLLAMA_BASE_URL=http://localhost:11434

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
```

### 4.2 Default Configuration

NeuroSec AI uses built-in defaults if `.env` not provided:
- Elasticsearch: localhost:9200
- Ollama: localhost:11434
- Model: mistral
- API: 0.0.0.0:8000

## Step 5: Verify Installation

### 5.1 Run Health Check

```bash
python -c "
from app.storage.es_manager import ElasticsearchManager
es = ElasticsearchManager()
print('✓ Elasticsearch connected')
"
```

### 5.2 Run Test Suite

```bash
python tests/test_suite.py
```

Expected output:
```
Ran X tests in Xs
OK
```

## Step 6: Run Demo

### 6.1 Full Pipeline Demo

```bash
python demo.py
```

Expected output: Full pipeline with sample data

**Time**: 30-60 seconds

### 6.2 Check Demo Output

```bash
ls -la demo_output.json  # Demo results
cat demo_output.json | python -m json.tool  # Pretty print
```

## Step 7: Start API Server

### 7.1 Start FastAPI Server

```bash
python -m app.api.server
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### 7.2 Access API

**Swagger Documentation:**
- Browser: http://localhost:8000/docs

**Health Check:**
```bash
curl http://localhost:8000/health
```

### 7.3 Example Request

```bash
# Get all incidents
curl http://localhost:8000/incidents

# Get user anomalies
curl "http://localhost:8000/anomalies/user/john_smith?hours=24"
```

## Step 8: Ingest Real Data (Optional)

### 8.1 Prepare Your Logs

Create JSON/CSV files matching sample format:
- `my_siem.json` - SIEM logs
- `my_edr.json` - EDR logs
- `my_auth.csv` - Auth logs (CSV)
- `my_firewall.json` - Firewall logs
- `my_eeg.csv` - EEG data (CSV)

### 8.2 Ingest Via API

```bash
# SIEM logs
curl -X POST http://localhost:8000/ingest/siem \
  -F "file=@my_siem.json"

# Auth logs
curl -X POST http://localhost:8000/ingest/auth \
  -F "file=@my_auth.csv"

# Firewall logs
curl -X POST http://localhost:8000/ingest/firewall \
  -F "file=@my_firewall.json"

# EEG data
curl -X POST http://localhost:8000/ingest/eeg \
  -d '{"username": "user1", "records": [...]}' \
  -H "Content-Type: application/json"
```

### 8.3 Create Incident

```bash
curl -X POST http://localhost:8000/incidents/create \
  -d '{
    "title": "Suspicious activity detected",
    "description": "User escalation and data access",
    "involved_users": ["john_smith"],
    "involved_hosts": ["user-desktop-01"]
  }' \
  -H "Content-Type: application/json"
```

## Troubleshooting

### Issue: Elasticsearch Connection Failed

**Solution:**
```bash
# Check if running
docker ps | grep elasticsearch
# or
ps aux | grep elasticsearch

# Restart
docker restart neurosec-elasticsearch
# or
sudo systemctl restart elasticsearch
```

### Issue: Out of Memory

**Solutions:**
```bash
# Increase Elasticsearch heap
docker run ... -e "ES_JAVA_OPTS=-Xms4g -Xmx4g" ...

# Or reduce sample size in code
```

### Issue: Ollama Not Found

**Solution:**
1. Check if running: `curl http://localhost:11434`
2. If not, start service: `ollama serve`
3. If error persists, remove `.env` and use fallback template-based playbooks

### Issue: PyTorch Installation Fails

**Solution:**
```bash
# CPU-only installation (smaller, slower)
pip install --upgrade torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## Performance Tuning

### For Large Log Volumes

1. **Increased Elasticsearch heap:**
   ```bash
   docker run ... -e "ES_JAVA_OPTS=-Xms8g -Xmx8g" ...
   ```

2. **Parallel feature extraction:**
   Edit `config/settings.py`:
   ```python
   TSFRESH_N_JOBS = 4  # Increase from 1
   ```

3. **Batch ingestion:**
   Use bulk APIs instead of individual documents

### For Better Accuracy

1. **Increase anomaly contamination:**
   ```python
   ANOMALY_ISOLATION_FOREST_CONTAMINATION = 0.05  # More strict
   ```

2. **Enable AutoEncoder:**
   Increase minimum event count threshold

## Cleanup

### Stop All Services

```bash
# Stop API server (Ctrl+C in terminal)

# Docker
docker stop neurosec-elasticsearch

# Ollama (Ctrl+C in terminal)

# Virtual environment
deactivate
```

### Remove Docker Containers

```bash
docker rm neurosec-elasticsearch
docker rmi docker.elastic.co/elasticsearch/elasticsearch:8.11.0
```

### Clean Up Virtual Environment

```bash
rm -rf venv  # macOS/Linux
rmdir venv  # Windows
```

## Next Steps

1. ✅ Complete setup
2. ✅ Run demo to verify
3. 📊 Upload your security logs
4. 🔍 Create incidents from real data
5. 📈 Monitor API server in production
6. 🚀 Integrate with SIEM/SOC platform

---

**Estimated Total Setup Time**: 15-30 minutes (depending on internet speed for downloads)

**Total Disk Usage**: ~5-10GB
**Memory Usage at Runtime**: ~2-4GB

For support: Check README.md or raise an issue.
