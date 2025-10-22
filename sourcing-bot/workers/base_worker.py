import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class ProductAlert(BaseModel):
    """Alert for a product that needs attention."""
    sku: str
    platform: str
    issue_type: str  # 'unavailable' or 'price_exceeded'
    sheet_cost: float
    current_cost: float = None
    max_cost: float
    delta: float = None


class BaseWorker(ABC):
    """Base class for sourcing bot workers."""
    
    @abstractmethod
    async def process_products(self) -> List[ProductAlert]:
        """
        Process products for this platform.
        
        Returns:
            List of ProductAlert objects for issues found
        """
        pass
    
    def check_for_alerts(
        self,
        sku: str,
        platform: str,
        in_stock: bool,
        current_cost: float,
        sheet_cost: float,
        max_cost: float
    ) -> ProductAlert:
        """
        Check if a product should trigger an alert.
        
        Returns:
            ProductAlert if there's an issue, None otherwise
        """
        # Check if unavailable
        if not in_stock:
            return ProductAlert(
                sku=sku,
                platform=platform,
                issue_type='unavailable',
                sheet_cost=sheet_cost,
                current_cost=current_cost,
                max_cost=max_cost
            )
        
        # Check if price exceeded
        if current_cost and current_cost > max_cost:
            delta = current_cost - sheet_cost
            return ProductAlert(
                sku=sku,
                platform=platform,
                issue_type='price_exceeded',
                sheet_cost=sheet_cost,
                current_cost=current_cost,
                max_cost=max_cost,
                delta=delta
            )
        
        return None
