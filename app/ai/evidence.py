"""
Evidence & Source Management
Track and reference all evidence used in AI outputs.
"""

import logging
from typing import Optional, Dict, Any, List, Set
from datetime import datetime
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class EvidenceItem:
    """Single piece of evidence for an AI output."""
    
    id: str
    source_type: str  # price_history, sentiment, onchain, etc.
    source_name: str  # CoinGecko, Twitter, etc.
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    url: Optional[str] = None
    reliability_score: float = 0.5  # 0.0-1.0


@dataclass
class EvidenceChain:
    """Collection of evidence supporting a conclusion."""
    
    insight_id: str
    conclusion: str
    evidence_items: List[EvidenceItem] = field(default_factory=list)
    reasoning: str = ""
    contradictions: List[str] = field(default_factory=list)


class EvidenceManager:
    """
    Manage evidence collection and validation.
    Ensures all AI outputs are traceable to sources.
    """
    
    def __init__(self):
        logger.info("? Evidence manager initialized")
        self.evidence_store: Dict[str, EvidenceChain] = {}
    
    def create_evidence_chain(
        self,
        insight_id: str,
        conclusion: str,
    ) -> EvidenceChain:
        """
        Create new evidence chain for an insight.
        """
        chain = EvidenceChain(
            insight_id=insight_id,
            conclusion=conclusion,
        )
        self.evidence_store[insight_id] = chain
        logger.info(f"Created evidence chain: {insight_id}")
        return chain
    
    def add_evidence(
        self,
        chain_id: str,
        source_type: str,
        source_name: str,
        data: Dict[str, Any],
        url: Optional[str] = None,
        reliability_score: float = 0.5,
    ) -> EvidenceItem:
        """
        Add evidence item to chain.
        """
        if chain_id not in self.evidence_store:
            raise ValueError(f"Evidence chain not found: {chain_id}")
        
        evidence = EvidenceItem(
            id=f"{chain_id}_{len(self.evidence_store[chain_id].evidence_items)}",
            source_type=source_type,
            source_name=source_name,
            data=data,
            url=url,
            reliability_score=reliability_score,
        )
        
        self.evidence_store[chain_id].evidence_items.append(evidence)
        logger.debug(f"Added evidence to {chain_id}: {source_name}")
        
        return evidence
    
    def get_evidence_chain(self, chain_id: str) -> Optional[EvidenceChain]:
        """Retrieve evidence chain."""
        return self.evidence_store.get(chain_id)
    
    def validate_evidence_chain(self, chain_id: str) -> Dict[str, Any]:
        """
        Validate consistency of evidence chain.
        
        Returns:
            Validation results
        """
        chain = self.evidence_store.get(chain_id)
        if not chain:
            return {"valid": False, "error": "Chain not found"}
        
        validation = {
            "valid": True,
            "evidence_count": len(chain.evidence_items),
            "avg_reliability": self._avg_reliability(chain),
            "contradictions": len(chain.contradictions),
            "sources": self._get_source_list(chain),
        }
        
        return validation
    
    def generate_evidence_report(self, chain_id: str) -> Dict[str, Any]:
        """
        Generate human-readable evidence report.
        """
        chain = self.evidence_store.get(chain_id)
        if not chain:
            return {}
        
        report = {
            "conclusion": chain.conclusion,
            "reasoning": chain.reasoning,
            "evidence": [
                {
                    "source": item.source_name,
                    "type": item.source_type,
                    "reliability": f"{item.reliability_score:.0%}",
                    "timestamp": item.timestamp.isoformat(),
                    "url": item.url,
                }
                for item in chain.evidence_items
            ],
            "contradictions": chain.contradictions,
            "citation_sources": list(self._get_unique_sources(chain)),
        }
        
        return report
    
    def get_source_citations(self, chain_id: str) -> List[str]:
        """
        Get formatted citations for evidence sources.
        """
        chain = self.evidence_store.get(chain_id)
        if not chain:
            return []
        
        citations = []
        seen_urls: Set[str] = set()
        
        for item in chain.evidence_items:
            if item.url and item.url not in seen_urls:
                citations.append(f"{item.source_name}: {item.url}")
                seen_urls.add(item.url)
        
        return citations
    
    def _avg_reliability(self, chain: EvidenceChain) -> float:
        """Calculate average reliability of evidence."""
        if not chain.evidence_items:
            return 0.0
        
        total = sum(item.reliability_score for item in chain.evidence_items)
        return total / len(chain.evidence_items)
    
    def _get_source_list(self, chain: EvidenceChain) -> List[str]:
        """Get list of unique source names."""
        return list(set(item.source_name for item in chain.evidence_items))
    
    def _get_unique_sources(self, chain: EvidenceChain) -> set:
        """Get unique source names from chain."""
        return set(item.source_name for item in chain.evidence_items)
    
    def audit_trail(self) -> Dict[str, Any]:
        """
        Get audit trail of all evidence chains.
        """
        return {
            "total_chains": len(self.evidence_store),
            "chains": {
                chain_id: {
                    "evidence_items": len(chain.evidence_items),
                    "conclusion": chain.conclusion[:100],  # Truncate
                }
                for chain_id, chain in self.evidence_store.items()
            },
        }


# Global instance
_evidence_manager: Optional[EvidenceManager] = None


def get_evidence_manager() -> EvidenceManager:
    """Get or create global evidence manager."""
    global _evidence_manager
    if _evidence_manager is None:
        _evidence_manager = EvidenceManager()
    return _evidence_manager
