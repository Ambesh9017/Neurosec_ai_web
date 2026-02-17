"""
Attack graph module using NetworkX
"""
import logging
from typing import Dict, List, Any, Tuple
import networkx as nx
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class AttackGraphBuilder:
    """Build and analyze attack graphs from correlated incidents"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
    
    def build_graph_from_incident(self, incident: Dict[str, Any]) -> nx.DiGraph:
        """Build attack graph from correlated incident"""
        self.graph.clear()
        
        events = incident.get("events", [])
        if not events:
            return self.graph
        
        # Sort by timestamp
        sorted_events = sorted(events, key=lambda x: x.get("timestamp", ""))
        
        # Add nodes for users, hosts, IPs
        users = set()
        hosts = set()
        ips = set()
        
        for event in sorted_events:
            if event.get("username"):
                users.add(event.get("username"))
            if event.get("host"):
                hosts.add(event.get("host"))
            if event.get("source_ip"):
                ips.add(event.get("source_ip"))
            if event.get("dest_ip"):
                ips.add(event.get("dest_ip"))
        
        # Add user nodes
        for user in users:
            self.graph.add_node(user, node_type="user", label=f"User: {user}")
        
        # Add host nodes
        for host in hosts:
            self.graph.add_node(host, node_type="host", label=f"Host: {host}")
        
        # Add IP nodes
        for ip in ips:
            self.graph.add_node(ip, node_type="ip", label=f"IP: {ip}")
        
        # Add edges representing attack flow
        for i, event in enumerate(sorted_events):
            source_node = None
            target_node = None
            
            # Determine source and target
            if event.get("username"):
                source_node = event.get("username")
            
            if event.get("host"):
                if source_node:
                    target_node = event.get("host")
                else:
                    source_node = event.get("host")
            
            if event.get("source_ip") and event.get("dest_ip"):
                # Network connection
                source_node = event.get("source_ip")
                target_node = event.get("dest_ip")
            
            # Add edge if we have both endpoints
            if source_node and target_node and source_node != target_node:
                edge_label = event.get("event_type", "connection")
                self.graph.add_edge(
                    source_node,
                    target_node,
                    event_type=edge_label,
                    timestamp=event.get("timestamp"),
                    sequence=i
                )
        
        return self.graph
    
    def analyze_attack_paths(self) -> List[List[str]]:
        """Analyze all possible attack paths in the graph"""
        paths = []
        
        # Find all nodes with no incoming edges (entry points)
        entry_points = [node for node in self.graph.nodes() if self.graph.in_degree(node) == 0]
        
        # Find all nodes with no outgoing edges (exit points / targets)
        exit_points = [node for node in self.graph.nodes() if self.graph.out_degree(node) == 0]
        
        # Find all simple paths from entry to exit
        for source in entry_points:
            for target in exit_points:
                if source != target:
                    try:
                        simple_paths = list(nx.all_simple_paths(self.graph, source, target, cutoff=10))
                        paths.extend(simple_paths)
                    except nx.NetworkXNoPath:
                        pass
        
        # If no entry/exit pattern found, find all connected paths
        if not paths and len(self.graph.nodes()) > 0:
            # Get connected components
            for component in nx.weakly_connected_components(self.graph):
                subgraph = self.graph.subgraph(component)
                if len(subgraph.nodes()) > 1:
                    # Try to find any path within component
                    nodes_list = list(subgraph.nodes())
                    try:
                        path = nx.shortest_path(subgraph, nodes_list[0], nodes_list[-1])
                        paths.append(path)
                    except:
                        pass
        
        return paths
    
    def detect_lateral_movement_chains(self) -> List[Dict[str, Any]]:
        """Detect lateral movement chains in the graph"""
        chains = []
        
        # Look for patterns: User -> Host1 -> Host2 -> Host3 ...
        for node in self.graph.nodes():
            if self.graph.nodes[node].get("node_type") == "host":
                # Check if this host has connections from users and to other hosts
                incoming = list(self.graph.predecessors(node))
                outgoing = list(self.graph.successors(node))
                
                if incoming and outgoing:
                    # Possible lateral movement
                    chains.append({
                        "source_node": incoming[0],
                        "pivot_host": node,
                        "target_hosts": outgoing,
                        "chain_length": len([n for n in outgoing if self.graph.nodes[n].get("node_type") == "host"])
                    })
        
        return chains
    
    def get_critical_nodes(self, top_n: int = 5) -> List[Tuple[str, float]]:
        """Identify critical nodes by centrality measures"""
        if len(self.graph.nodes()) == 0:
            return []
        
        # Calculate betweenness centrality (nodes that connect different parts of graph)
        centrality = nx.betweenness_centrality(self.graph)
        
        # Sort and return top N
        critical_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        return critical_nodes
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary representation"""
        nodes = []
        edges = []
        
        for node in self.graph.nodes(data=True):
            nodes.append({
                "id": node[0],
                "type": node[1].get("node_type", "unknown"),
                "label": node[1].get("label", str(node[0]))
            })
        
        for edge in self.graph.edges(data=True):
            edges.append({
                "source": edge[0],
                "target": edge[1],
                "event_type": edge[2].get("event_type", "connection"),
                "timestamp": str(edge[2].get("timestamp", "")),
                "sequence": edge[2].get("sequence", -1)
            })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges),
        }
    
    def to_json(self) -> str:
        """Export graph as JSON"""
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get statistics about the graph"""
        if len(self.graph.nodes()) == 0:
            return {"nodes": 0, "edges": 0}
        
        return {
            "nodes": len(self.graph.nodes()),
            "edges": len(self.graph.edges()),
            "density": float(nx.density(self.graph)),
            "is_connected": nx.is_strongly_connected(self.graph),
            "number_of_connected_components": nx.number_weakly_connected_components(self.graph),
            "avg_degree": float(2 * len(self.graph.edges()) / len(self.graph.nodes())) if len(self.graph.nodes()) > 0 else 0,
        }
