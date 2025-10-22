from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Optional, Literal


class ScraperResult(BaseModel):
    """Result from a scraping operation."""
    available: bool
    price: Optional[float] = None
    fulfillment_mode: Optional[Literal['pickup', 'delivery']] = None
    error: Optional[str] = None


class BaseScraper(ABC):
    """Base class for product scrapers."""
    
    @abstractmethod
    async def check_availability(self, url: str, **kwargs) -> ScraperResult:
        """
        Check product availability and price.
        
        Args:
            url: Product URL to scrape
            **kwargs: Additional scraper-specific parameters
            
        Returns:
            ScraperResult with availability, price, and fulfillment info
        """
        pass
