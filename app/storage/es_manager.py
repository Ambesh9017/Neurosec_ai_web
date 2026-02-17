"""
Elasticsearch storage and indexing module
"""
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from config.settings import settings

logger = logging.getLogger(__name__)


class ElasticsearchManager:
    """Manages Elasticsearch connections and indexing"""
    
    def __init__(self):
        """Initialize Elasticsearch connection"""
        self.es = Elasticsearch(
            [f"http://{settings.ELASTICSEARCH_HOST}:{settings.ELASTICSEARCH_PORT}"],
            basic_auth=(settings.ES_USERNAME, settings.ES_PASSWORD),
            verify_certs=False,
            request_timeout=30
        )
        self._ensure_connected()
        self._create_indices()
    
    def _ensure_connected(self):
        """Verify Elasticsearch connection"""
        try:
            info = self.es.info()
            logger.info(f"Connected to Elasticsearch: {info['version']['number']}")
        except Exception as e:
            logger.error(f"Failed to connect to Elasticsearch: {e}")
            raise
    
    def _create_indices(self):
        """Create all necessary indices"""
        indices_config = {
            settings.ES_SIEM_INDEX: self._get_siem_mapping(),
            settings.ES_EDR_INDEX: self._get_edr_mapping(),
            settings.ES_AUTH_INDEX: self._get_auth_mapping(),
            settings.ES_FIREWALL_INDEX: self._get_firewall_mapping(),
            settings.ES_INCIDENT_INDEX: self._get_incident_mapping(),
            settings.ES_EEG_INDEX: self._get_eeg_mapping(),
        }
        
        for index_name, mapping in indices_config.items():
            try:
                if not self.es.indices.exists(index=index_name):
                    self.es.indices.create(index=index_name, body=mapping)
                    logger.info(f"Created index: {index_name}")
            except Exception as e:
                logger.warning(f"Index {index_name} may already exist: {e}")
    
    def index_documents(self, index: str, documents: List[Dict[str, Any]]) -> int:
        """Bulk index documents"""
        actions = [
            {"_index": index, "_source": doc}
            for doc in documents
        ]
        try:
            success, failed = bulk(self.es, actions, raise_on_error=False)
            logger.info(f"Indexed {success} documents to {index}, {failed} failed")
            return success
        except Exception as e:
            logger.error(f"Failed to index documents: {e}")
            return 0
    
    def search(self, index: str, query: Dict[str, Any], size: int = 10000) -> List[Dict]:
        """Search documents"""
        try:
            results = self.es.search(index=index, body=query, size=size)
            return [hit["_source"] for hit in results["hits"]["hits"]]
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def get_by_id(self, index: str, doc_id: str) -> Optional[Dict]:
        """Get document by ID"""
        try:
            result = self.es.get(index=index, id=doc_id)
            return result["_source"]
        except Exception as e:
            logger.warning(f"Document not found: {e}")
            return None
    
    def update_document(self, index: str, doc_id: str, doc_body: Dict[str, Any]):
        """Update document"""
        try:
            self.es.update(index=index, id=doc_id, body={"doc": doc_body})
        except Exception as e:
            logger.error(f"Failed to update document: {e}")
    
    def delete_index(self, index: str):
        """Delete entire index"""
        try:
            self.es.indices.delete(index=index)
            logger.info(f"Deleted index: {index}")
        except Exception as e:
            logger.warning(f"Failed to delete index: {e}")
    
    @staticmethod
    def _get_siem_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "source_ip": {"type": "ip"},
                    "dest_ip": {"type": "ip"},
                    "username": {"type": "keyword"},
                    "event_type": {"type": "keyword"},
                    "severity": {"type": "keyword"},
                    "description": {"type": "text"},
                    "raw_message": {"type": "text"},
                    "host": {"type": "keyword"},
                    "process_name": {"type": "keyword"},
                    "process_id": {"type": "keyword"},
                }
            }
        }
    
    @staticmethod
    def _get_edr_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "host": {"type": "keyword"},
                    "username": {"type": "keyword"},
                    "process_name": {"type": "keyword"},
                    "process_id": {"type": "keyword"},
                    "parent_pid": {"type": "keyword"},
                    "command_line": {"type": "text"},
                    "event_type": {"type": "keyword"},
                    "file_access": {"type": "keyword"},
                    "network_activity": {"type": "nested"},
                }
            }
        }
    
    @staticmethod
    def _get_auth_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "username": {"type": "keyword"},
                    "source_ip": {"type": "ip"},
                    "source_hostname": {"type": "keyword"},
                    "dest_host": {"type": "keyword"},
                    "auth_method": {"type": "keyword"},
                    "status": {"type": "keyword"},
                    "privilege_level": {"type": "keyword"},
                }
            }
        }
    
    @staticmethod
    def _get_firewall_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "source_ip": {"type": "ip"},
                    "dest_ip": {"type": "ip"},
                    "source_port": {"type": "integer"},
                    "dest_port": {"type": "integer"},
                    "protocol": {"type": "keyword"},
                    "action": {"type": "keyword"},
                    "bytes_in": {"type": "integer"},
                    "bytes_out": {"type": "integer"},
                }
            }
        }
    
    @staticmethod
    def _get_incident_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "incident_id": {"type": "keyword"},
                    "title": {"type": "text"},
                    "description": {"type": "text"},
                    "severity": {"type": "keyword"},
                    "status": {"type": "keyword"},
                    "fidelity_score": {"type": "float"},
                    "involved_users": {"type": "keyword"},
                    "involved_hosts": {"type": "keyword"},
                    "correlated_events": {"type": "keyword"},
                }
            }
        }
    
    @staticmethod
    def _get_eeg_mapping() -> Dict:
        return {
            "settings": {"number_of_shards": 1, "number_of_replicas": 0},
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "username": {"type": "keyword"},
                    "alpha": {"type": "float"},
                    "beta": {"type": "float"},
                    "theta": {"type": "float"},
                    "gamma": {"type": "float"},
                    "stress_index": {"type": "float"},
                    "anomaly_score": {"type": "float"},
                }
            }
        }
