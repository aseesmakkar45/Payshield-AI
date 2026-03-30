"""
PayShield AI - Graph Engine
Incremental transaction graph with cached centrality metrics.
Uses NetworkX for fraud cluster detection and risk scoring.
"""

import networkx as nx
import time
from collections import defaultdict
from typing import Dict, List, Set
from backend.cache import graph_cache

# Global persistent graph
_transaction_graph = nx.DiGraph()
_flagged_nodes: Set[str] = set()
_centrality_cache: Dict[str, float] = {}
_last_centrality_update = 0
CENTRALITY_UPDATE_INTERVAL = 30  # seconds


def initialize_graph(transactions: List[dict]):
    """Build initial graph from historical transactions."""
    global _transaction_graph, _last_centrality_update

    _transaction_graph.clear()

    for txn in transactions:
        sender = txn["user_id"]
        receiver = txn["receiver_id"]
        amount = float(txn.get("amount", 0))
        is_fraud = int(txn.get("is_fraud", 0))

        # Add or update edge
        if _transaction_graph.has_edge(sender, receiver):
            edge = _transaction_graph[sender][receiver]
            edge["weight"] = edge.get("weight", 0) + amount
            edge["count"] = edge.get("count", 0) + 1
        else:
            _transaction_graph.add_edge(sender, receiver, weight=amount, count=1)

        # Flag known fraud nodes
        if is_fraud:
            _flagged_nodes.add(sender)

    _update_centrality()
    print(f"[Graph Engine] Initialized: {_transaction_graph.number_of_nodes()} nodes, "
          f"{_transaction_graph.number_of_edges()} edges, {len(_flagged_nodes)} flagged nodes")


def add_transaction(txn: dict):
    """Incrementally add a new transaction to the graph."""
    sender = txn["user_id"]
    receiver = txn["receiver_id"]
    amount = float(txn.get("amount", 0))

    if _transaction_graph.has_edge(sender, receiver):
        edge = _transaction_graph[sender][receiver]
        edge["weight"] = edge.get("weight", 0) + amount
        edge["count"] = edge.get("count", 0) + 1
    else:
        _transaction_graph.add_edge(sender, receiver, weight=amount, count=1)

    # Refresh centrality if stale
    if time.time() - _last_centrality_update > CENTRALITY_UPDATE_INTERVAL:
        _update_centrality()


def flag_node(node_id: str):
    """Flag a node as suspicious."""
    _flagged_nodes.add(node_id)


def _update_centrality():
    """Recompute centrality metrics (called periodically, not per-request)."""
    global _centrality_cache, _last_centrality_update

    if _transaction_graph.number_of_nodes() == 0:
        return

    try:
        _centrality_cache = nx.degree_centrality(_transaction_graph)
        _last_centrality_update = time.time()
    except Exception:
        pass


def compute_graph_score(user_id: str, receiver_id: str) -> dict:
    """
    Compute graph-based risk score for a transaction.
    Returns score (0-1) and human-readable flags.
    """
    explanations = []
    sub_scores = []

    # 1. Check if sender is connected to flagged nodes
    flagged_neighbors = []
    if _transaction_graph.has_node(user_id):
        neighbors = set(_transaction_graph.successors(user_id)) | set(_transaction_graph.predecessors(user_id))
        flagged_neighbors = [n for n in neighbors if n in _flagged_nodes]

    if flagged_neighbors:
        flag_score = min(1.0, len(flagged_neighbors) * 0.3)
        sub_scores.append(flag_score * 0.4)
        explanations.append({
            "reason": f"Connected to {len(flagged_neighbors)} flagged account(s)",
            "source": "graph",
            "weight": round(flag_score * 0.4, 3),
        })

    # 2. Check if sender has high centrality (hub behavior)
    centrality = _centrality_cache.get(user_id, 0)
    if centrality > 0.05:
        hub_score = min(1.0, centrality * 10)
        sub_scores.append(hub_score * 0.2)
        explanations.append({
            "reason": f"Account is a high-activity hub (centrality: {centrality:.3f})",
            "source": "graph",
            "weight": round(hub_score * 0.2, 3),
        })

    # 3. Check if receiver is flagged
    if receiver_id in _flagged_nodes:
        sub_scores.append(0.8 * 0.3)
        explanations.append({
            "reason": f"Receiver is a flagged account",
            "source": "graph",
            "weight": round(0.8 * 0.3, 3),
        })

    # 4. Check for circular patterns (simplified)
    circular = False
    if _transaction_graph.has_node(receiver_id) and _transaction_graph.has_node(user_id):
        if _transaction_graph.has_edge(receiver_id, user_id):
            circular = True
            sub_scores.append(0.6 * 0.1)
            explanations.append({
                "reason": "Circular transaction pattern detected",
                "source": "graph",
                "weight": round(0.6 * 0.1, 3),
            })

    graph_score = sum(sub_scores) if sub_scores else 0.0
    graph_score = min(1.0, max(0.0, graph_score))

    explanations.sort(key=lambda x: x["weight"], reverse=True)

    return {
        "graph_score": round(graph_score, 4),
        "explanations": explanations[:3],
        "metadata": {
            "total_nodes": _transaction_graph.number_of_nodes(),
            "total_edges": _transaction_graph.number_of_edges(),
            "flagged_nodes_count": len(_flagged_nodes),
            "user_centrality": round(centrality, 4),
            "connected_flagged": len(flagged_neighbors),
            "circular_pattern": circular,
        },
    }


def get_graph_data(user_id: str = None) -> dict:
    """Get graph data for visualization (dashboard)."""
    nodes = []
    edges = []

    if user_id:
        # Get local subgraph (2 hops)
        if _transaction_graph.has_node(user_id):
            neighbors = set()
            for n in _transaction_graph.successors(user_id):
                neighbors.add(n)
            for n in _transaction_graph.predecessors(user_id):
                neighbors.add(n)
            # Second hop
            hop2 = set()
            for n in neighbors:
                for n2 in _transaction_graph.successors(n):
                    hop2.add(n2)
                for n2 in _transaction_graph.predecessors(n):
                    hop2.add(n2)

            relevant = {user_id} | neighbors | hop2
            subgraph = _transaction_graph.subgraph(relevant)
        else:
            subgraph = nx.DiGraph()
    else:
        # For dashboard: get top 100 nodes by degree
        top_nodes = sorted(
            _transaction_graph.degree(), key=lambda x: x[1], reverse=True
        )[:100]
        node_ids = [n[0] for n in top_nodes]
        subgraph = _transaction_graph.subgraph(node_ids)

    for node in subgraph.nodes():
        nodes.append({
            "id": node,
            "flagged": node in _flagged_nodes,
            "centrality": round(_centrality_cache.get(node, 0), 4),
            "degree": subgraph.degree(node),
        })

    for u, v, data in subgraph.edges(data=True):
        edges.append({
            "source": u,
            "target": v,
            "weight": round(data.get("weight", 0), 2),
            "count": data.get("count", 0),
        })

    return {"nodes": nodes, "edges": edges}
