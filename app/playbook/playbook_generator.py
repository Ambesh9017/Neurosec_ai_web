"""
Playbook generation module using offline LLM
"""
import json
import logging
from typing import Dict, Any, Optional
from config.settings import settings

logger = logging.getLogger(__name__)


class PlaybookGenerator:
    """Generate incident response playbooks using offline LLM"""
    
    def __init__(self):
        self.model_provider = self._detect_model_provider()
    
    def _detect_model_provider(self) -> str:
        """Detect which model provider to use"""
        try:
            import ollama
            # Try to connect to Ollama
            try:
                # Attempt to list models from Ollama
                client = ollama.Client(host=settings.OLLAMA_BASE_URL)
                logger.info(f"Using Ollama provider at {settings.OLLAMA_BASE_URL}")
                return "ollama"
            except:
                pass
        except ImportError:
            pass
        
        # Fallback to template-based generation
        logger.info("Using template-based playbook generation")
        return "template"
    
    def generate_playbook(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """Generate incident response playbook"""
        
        if self.model_provider == "ollama":
            return self._generate_with_ollama(incident)
        else:
            return self._generate_with_templates(incident)
    
    def _generate_with_ollama(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """Generate playbook using Ollama local LLM"""
        try:
            import ollama
            
            # Prepare incident context
            incident_summary = self._prepare_incident_summary(incident)
            
            # Create prompt for playbook generation
            prompt = f"""You are a senior cybersecurity incident response expert. 
            
Given the following security incident:

{incident_summary}

Generate a structured incident response playbook in JSON format with the following fields:
- incident_summary: Executive summary of the incident
- attack_stage: Current stage of the attack (reconnaissance, initial_access, execution, persistence, privilege_escalation, defense_evasion, credential_access, discovery, lateral_movement, collection, exfiltration, impact, etc.)
- severity: CRITICAL, HIGH, MEDIUM, LOW
- containment_steps: Immediate steps to contain the threat (as a list)
- investigation_steps: Steps to investigate the incident (as a list)
- remediation_steps: Long-term remediation steps (as a list)
- reporting_notes: Key points for incident reporting (as a list)

Respond ONLY with the JSON object, no other text.
"""
            
            # Call Ollama API
            client = ollama.Client(host=settings.OLLAMA_BASE_URL)
            
            response = client.generate(
                model=settings.PLAYBOOK_MODEL,
                prompt=prompt,
                stream=False,
                options={
                    "num_predict": 1024,
                    "temperature": 0.3,
                }
            )
            
            # Parse response
            response_text = response.get("response", "")
            
            # Extract JSON from response
            playbook = self._extract_json_from_response(response_text)
            
            if playbook:
                return playbook
            else:
                return self._generate_with_templates(incident)
        
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}, falling back to templates")
            return self._generate_with_templates(incident)
    
    def _generate_with_templates(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """Generate playbook using templates (offline fallback)"""
        
        severity = incident.get("fidelity_info", {}).get("severity", "MEDIUM")
        attack_stages = incident.get("attack_stages", ["unknown"])
        involved_hosts = incident.get("involved_hosts", [])
        involved_users = incident.get("involved_users", [])
        event_count = incident.get("event_count", 0)
        
        # Build playbook from templates
        playbook = {
            "incident_summary": self._generate_incident_summary(incident),
            "attack_stage": self._classify_attack_stage(attack_stages),
            "severity": severity,
            "containment_steps": self._generate_containment_steps(severity, attack_stages, involved_hosts, involved_users),
            "investigation_steps": self._generate_investigation_steps(incident),
            "remediation_steps": self._generate_remediation_steps(severity, attack_stages),
            "reporting_notes": self._generate_reporting_notes(incident),
        }
        
        return playbook
    
    @staticmethod
    def _prepare_incident_summary(incident: Dict[str, Any]) -> str:
        """Prepare incident summary for LLM"""
        summary = []
        
        summary.append(f"Severity: {incident.get('fidelity_info', {}).get('severity', 'UNKNOWN')}")
        summary.append(f"Event Count: {incident.get('event_count', 0)}")
        
        if incident.get("involved_users"):
            summary.append(f"Affected Users: {', '.join(incident.get('involved_users', []))}")
        
        if incident.get("involved_hosts"):
            summary.append(f"Affected Hosts: {', '.join(incident.get('involved_hosts', []))}")
        
        if incident.get("attack_stages"):
            summary.append(f"Attack Stages: {', '.join(incident.get('attack_stages', []))}")
        
        if incident.get("fidelity_info", {}).get("fidelity_score"):
            summary.append(f"Fidelity Score: {incident.get('fidelity_info', {}).get('fidelity_score'):.2f}")
        
        return "\n".join(summary)
    
    @staticmethod
    def _generate_incident_summary(incident: Dict[str, Any]) -> str:
        """Generate incident summary"""
        users = ", ".join(incident.get("involved_users", ["unknown"]))
        hosts = ", ".join(incident.get("involved_hosts", ["unknown"]))
        stages = ", ".join(incident.get("attack_stages", ["unknown"]))
        severity = incident.get("fidelity_info", {}).get("severity", "MEDIUM")
        
        return f"Security incident involving user(s) {users} on host(s) {hosts}. Attack stages: {stages}. Severity: {severity}."
    
    @staticmethod
    def _classify_attack_stage(stages: list) -> str:
        """Classify primary attack stage"""
        stage_priority = {
            "execution": 1,
            "privilege_escalation": 2,
            "data_access_exfiltration": 3,
            "lateral_movement": 4,
            "defense_evasion": 5,
            "initial_access": 6,
            "reconnaissance": 7,
        }
        
        for stage_name, priority in sorted(stage_priority.items(), key=lambda x: x[1]):
            if any(s.lower() == stage_name or stage_name in s.lower() for s in stages):
                return stage_name
        
        return stages[0] if stages else "unknown"
    
    @staticmethod
    def _generate_containment_steps(severity: str, stages: list, hosts: list, users: list) -> list:
        """Generate containment steps"""
        steps = []
        
        # Immediate actions
        steps.append("1. Isolate affected hosts from network to prevent lateral movement")
        
        if "privilege_escalation" in str(stages).lower():
            steps.append("2. Reset passwords for affected privileged accounts immediately")
            steps.append("3. Revoke all active sessions for affected users")
        
        if "data_access_exfiltration" in str(stages).lower():
            steps.append("4. Block all outbound network connections to unknown IPs")
            steps.append("5. Monitor and block data transfer to external destinations")
        
        if severity in ["CRITICAL", "HIGH"]:
            steps.append("6. Activate incident response team and notify management")
            steps.append("7. Enable enhanced logging and monitoring on affected systems")
        
        return steps
    
    @staticmethod
    def _generate_investigation_steps(incident: Dict[str, Any]) -> list:
        """Generate investigation steps"""
        steps = [
            "1. Collect and preserve all relevant log files from affected systems",
            "2. Analyze process execution history on affected hosts",
            "3. Review network traffic logs for communication patterns",
            "4. Check for unauthorized user accounts or privilege changes",
            "5. Scan affected systems for malware and persistence mechanisms",
            "6. Review system files for unauthorized modifications",
            "7. Analyze file access logs for data sensitivity classification",
            "8. Interview users about unusual system behavior or access",
            "9. Trace command execution history and scripts executed",
            "10. Document timeline of all suspicious activities in chronological order",
        ]
        return steps
    
    @staticmethod
    def _generate_remediation_steps(severity: str, stages: list) -> list:
        """Generate remediation steps"""
        steps = [
            "1. Patch all systems with latest security updates",
            "2. Update all antivirus/endpoint protection signatures",
            "3. Review and enforce network segmentation policies",
        ]
        
        if "privilege_escalation" in str(stages).lower():
            steps.append("4. Implement principle of least privilege across the environment")
            steps.append("5. Deploy privileged access management (PAM) solutions")
        
        if "lateral_movement" in str(stages).lower():
            steps.append("6. Implement network microsegmentation")
            steps.append("7. Deploy intrusion prevention systems (IPS)")
        
        steps.extend([
            "8. Conduct security awareness training for end users",
            "9. Review and update incident response procedures",
            "10. Implement continuous monitoring and threat hunting",
        ])
        
        return steps
    
    @staticmethod
    def _generate_reporting_notes(incident: Dict[str, Any]) -> list:
        """Generate reporting notes"""
        notes = []
        
        fidelity_info = incident.get("fidelity_info", {})
        notes.append(f"Incident Severity: {fidelity_info.get('severity', 'UNKNOWN')}")
        notes.append(f"Fidelity Score: {fidelity_info.get('fidelity_score', 0):.2f}")
        notes.append(f"Total Events Correlated: {incident.get('event_count', 0)}")
        
        if incident.get("involved_users"):
            notes.append(f"Users Affected: {len(incident.get('involved_users'))}")
        
        if incident.get("involved_hosts"):
            notes.append(f"Systems Affected: {len(incident.get('involved_hosts'))}")
        
        if incident.get("attack_stages"):
            notes.append(f"Attack Stages Identified: {', '.join(incident.get('attack_stages', []))}")
        
        notes.append("Recommended Actions: Immediate containment and forensic analysis required")
        
        return notes
    
    @staticmethod
    def _extract_json_from_response(response_text: str) -> Optional[Dict]:
        """Extract JSON object from LLM response"""
        try:
            # Try to find JSON object in response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
        except Exception as e:
            logger.error(f"Failed to extract JSON: {e}")
        
        return None
