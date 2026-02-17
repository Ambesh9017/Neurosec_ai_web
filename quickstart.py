"""
Quick start script for NeuroSec AI
"""
import sys
import os

def main():
    print("""
╔═══════════════════════════════════════════════════════════════════════════╗
║                    NeuroSec AI - Quick Start Guide                         ║
║     Hybrid Cyber Incident Response + Neuro-Adaptive Threat Detection      ║
╚═══════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("""
STEP 1: Verify Environment
━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)
    
    # Check Python version
    print(f"✓ Python {sys.version.split()[0]} (required: 3.10+)")
    
    # Check if in venv
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    if in_venv:
        print("✓ Virtual environment active")
    else:
        print("⚠ Not in virtual environment (run: source venv/bin/activate)")
    
    # Try imports
    try:
        import elasticsearch
        print("✓ Elasticsearch client installed")
    except:
        print("✗ Elasticsearch client NOT installed (run: pip install elasticsearch)")
    
    try:
        from pyod.models.iforest import IForest
        print("✓ PyOD installed")
    except:
        print("✗ PyOD NOT installed")
    
    print("""
STEP 2: Start Infrastructure
━━━━━━━━━━━━━━━━━━━━━━━━━━
    
Option 1: Docker (Recommended)
    docker run -d \\
        -e discovery.type=single-node \\
        -e xpack.security.enabled=false \\
        -p 9200:9200 \\
        docker.elastic.co/elasticsearch/elasticsearch:8.11.0

Option 2: Local Elasticsearch
    # macOS: brew install elasticsearch && elasticsearch
    # Linux: sudo systemctl start elasticsearch
    # Windows: elasticsearch.bat

Verify: curl http://localhost:9200
    """)
    
    print("""
STEP 3: (Optional) Start Ollama for LLM Playbooks
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
Download: https://ollama.ai
    ollama pull mistral
    ollama serve

Runs on http://localhost:11434
    """)
    
    print("""
STEP 4: Run Demo
━━━━━━━━━━━━━━
    python demo.py
    
Should complete in 30-60 seconds and output demo_output.json
    """)
    
    print("""
STEP 5: Start API Server
━━━━━━━━━━━━━━━━━━━━━━━
    python -m app.api.server
    
API docs: http://localhost:8000/docs
Health: curl http://localhost:8000/health
    """)
    
    print("""
STEP 6: (Optional) Upload Your Own Logs
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
Sample commands:
    
    # Ingest SIEM logs
    curl -X POST http://localhost:8000/ingest/siem \\
        -F "file=@my_siem.json"
    
    # Ingest Auth logs
    curl -X POST http://localhost:8000/ingest/auth \\
        -F "file=@my_auth.csv"
    
    # Create incident
    curl -X POST http://localhost:8000/incidents/create \\
        -H "Content-Type: application/json" \\
        -d '{"title":"Test", "involved_users":["user1"]}'
    
    # Get playbook
    curl http://localhost:8000/playbook/{incident_id}
    """)
    
    print("""
TROUBLESHOOTING
━━━━━━━━━━━━━━

Elasticsearch connection failed:
    docker restart neurosec-elasticsearch

Ollama not found:
    Remove .env file or comment OLLAMA settings

Out of memory:
    docker run -e "ES_JAVA_OPTS=-Xms4g -Xmx4g" ...

PyTorch installation fails:
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    """)
    
    print("""
DOCUMENTATION
━━━━━━━━━━━━

README.md       - Project overview and architecture
docs/SETUP.md   - Detailed setup instructions
docs/API.md     - Complete API reference
demo.py         - Full pipeline demonstration

CONTACT & SUPPORT
━━━━━━━━━━━━━━━━

GitHub: https://github.com/yourusername/neurosec-ai
Issues: Check GitHub issues or README for troubleshooting
    """)

if __name__ == "__main__":
    main()
