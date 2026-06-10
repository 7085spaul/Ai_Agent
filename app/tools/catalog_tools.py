import json
from typing import List, Dict, Any
import os


class CatalogTools:
    """Tools for searching and retrieving product catalog information"""
    
    def __init__(self, catalog_path: str = "catalog.json"):
        self.catalog_path = catalog_path
        self._catalog = None
    
    def _load_catalog(self) -> Dict[str, Any]:
        """Load catalog from JSON file"""
        if self._catalog is None:
            with open(self.catalog_path, 'r') as f:
                self._catalog = json.load(f)
        return self._catalog
    
    def search_catalog(self, query: str) -> str:
        """
        Search the product catalog for relevant information.
        
        Args:
            query: Search query (e.g., "enterprise pricing", "SSO features")
        
        Returns:
            String with relevant catalog information
        """
        catalog = self._load_catalog()
        query_lower = query.lower()
        
        results = []
        
        # Search through plans
        for plan in catalog.get("plans", []):
            plan_name = plan.get("name", "").lower()
            plan_price = plan.get("price", "").lower()
            features = [f.lower() for f in plan.get("features", [])]
            
            # Check if query matches plan name, price, or features
            if (query_lower in plan_name or 
                query_lower in plan_price or 
                any(query_lower in feature for feature in features)):
                
                results.append(f"{plan['name']}: {plan['price']}")
                results.append(f"  Features: {', '.join(plan['features'])}")
        
        if results:
            return "\n".join(results)
        else:
            return f"No results found for '{query}'. Available plans: {', '.join(p['name'] for p in catalog['plans'])}"
    
    def get_catalog(self) -> Dict[str, Any]:
        """Get the full catalog"""
        return self._load_catalog()
