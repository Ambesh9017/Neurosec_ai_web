"""
Log ingestion and parsing module
"""
import json
import csv
import logging
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path
import pandas as pd
from app.storage.es_manager import ElasticsearchManager
from config.settings import settings

logger = logging.getLogger(__name__)


class LogIngestor:
    """Ingest and parse various log formats"""
    
    def __init__(self):
        self.es_manager = ElasticsearchManager()
    
    def ingest_siem_logs(self, file_path: str) -> int:
        """Ingest SIEM logs from JSON/CSV"""
        documents = self._parse_file(file_path)
        documents = [self._normalize_siem(doc) for doc in documents]
        return self.es_manager.index_documents(settings.ES_SIEM_INDEX, documents)
    
    def ingest_edr_logs(self, file_path: str) -> int:
        """Ingest EDR logs"""
        documents = self._parse_file(file_path)
        documents = [self._normalize_edr(doc) for doc in documents]
        return self.es_manager.index_documents(settings.ES_EDR_INDEX, documents)
    
    def ingest_auth_logs(self, file_path: str) -> int:
        """Ingest authentication logs"""
        documents = self._parse_file(file_path)
        documents = [self._normalize_auth(doc) for doc in documents]
        return self.es_manager.index_documents(settings.ES_AUTH_INDEX, documents)
    
    def ingest_firewall_logs(self, file_path: str) -> int:
        """Ingest firewall/network logs"""
        documents = self._parse_file(file_path)
        documents = [self._normalize_firewall(doc) for doc in documents]
        return self.es_manager.index_documents(settings.ES_FIREWALL_INDEX, documents)
    
    def ingest_eeg_data(self, file_path: str) -> int:
        """Ingest EEG data"""
        df = pd.read_csv(file_path)
        documents = df.to_dict('records')
        for doc in documents:
            if 'timestamp' in doc:
                doc['timestamp'] = pd.to_datetime(doc['timestamp'])
        return self.es_manager.index_documents(settings.ES_EEG_INDEX, documents)
    
    @staticmethod
    def _parse_file(file_path: str) -> List[Dict[str, Any]]:
        """Parse JSON or CSV file"""
        path = Path(file_path)
        
        if not path.exists():
            logger.error(f"File not found: {file_path}")
            return []
        
        if file_path.endswith('.json'):
            with open(file_path, 'r') as f:
                return json.load(f)
        elif file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
            return df.to_dict('records')
        else:
            logger.error(f"Unsupported file format: {file_path}")
            return []
    
    @staticmethod
    def _normalize_timestamp(ts: Any) -> datetime:
        """Normalize timestamp to datetime"""
        if isinstance(ts, datetime):
            return ts
        if isinstance(ts, str):
            try:
                return pd.to_datetime(ts)
            except:
                return datetime.now()
        return datetime.now()
    
    @staticmethod
    def _normalize_siem(doc: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize SIEM log format"""
        normalized = {
            "timestamp": LogIngestor._normalize_timestamp(doc.get("timestamp", doc.get("time"))),
            "source_ip": doc.get("source_ip", doc.get("src_ip", "")),
            "dest_ip": doc.get("dest_ip", doc.get("dst_ip", "")),
            "username": doc.get("username", doc.get("user", "")),
            "event_type": doc.get("event_type", doc.get("type", "")),
            "severity": doc.get("severity", "medium"),
            "description": doc.get("description", doc.get("message", "")),
            "raw_message": json.dumps(doc),
            "host": doc.get("host", doc.get("hostname", "")),
            "process_name": doc.get("process_name", doc.get("process", "")),
            "process_id": doc.get("process_id", doc.get("pid", "")),
        }
        return {k: v for k, v in normalized.items() if v}
    
    @staticmethod
    def _normalize_edr(doc: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize EDR log format"""
        normalized = {
            "timestamp": LogIngestor._normalize_timestamp(doc.get("timestamp", doc.get("time"))),
            "host": doc.get("host", doc.get("hostname", "")),
            "username": doc.get("username", doc.get("user", "")),
            "process_name": doc.get("process_name", doc.get("process", "")),
            "process_id": doc.get("process_id", doc.get("pid", "")),
            "parent_pid": doc.get("parent_pid", doc.get("ppid", "")),
            "command_line": doc.get("command_line", doc.get("cmd", "")),
            "event_type": doc.get("event_type", doc.get("type", "")),
            "file_access": doc.get("file_access", doc.get("file", "")),
        }
        return {k: v for k, v in normalized.items() if v}
    
    @staticmethod
    def _normalize_auth(doc: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize authentication log format"""
        normalized = {
            "timestamp": LogIngestor._normalize_timestamp(doc.get("timestamp", doc.get("time"))),
            "username": doc.get("username", doc.get("user", "")),
            "source_ip": doc.get("source_ip", doc.get("src_ip", "")),
            "source_hostname": doc.get("source_hostname", doc.get("src_host", "")),
            "dest_host": doc.get("dest_host", doc.get("dst_host", "")),
            "auth_method": doc.get("auth_method", doc.get("method", "password")),
            "status": doc.get("status", "unknown"),
            "privilege_level": doc.get("privilege_level", doc.get("privilege", "user")),
        }
        return {k: v for k, v in normalized.items() if v}
    
    @staticmethod
    def _normalize_firewall(doc: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize firewall log format"""
        normalized = {
            "timestamp": LogIngestor._normalize_timestamp(doc.get("timestamp", doc.get("time"))),
            "source_ip": doc.get("source_ip", doc.get("src_ip", "")),
            "dest_ip": doc.get("dest_ip", doc.get("dst_ip", "")),
            "source_port": int(doc.get("source_port", doc.get("src_port", 0))) if doc.get("source_port") or doc.get("src_port") else 0,
            "dest_port": int(doc.get("dest_port", doc.get("dst_port", 0))) if doc.get("dest_port") or doc.get("dst_port") else 0,
            "protocol": doc.get("protocol", "unknown"),
            "action": doc.get("action", "allow"),
            "bytes_in": int(doc.get("bytes_in", 0)) if doc.get("bytes_in") else 0,
            "bytes_out": int(doc.get("bytes_out", 0)) if doc.get("bytes_out") else 0,
        }
        return {k: v for k, v in normalized.items() if v}
