import logging
from typing import List
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from config import settings
from workers.base_worker import ProductAlert

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending alert emails."""
    
    def __init__(self):
        if settings.EMAIL_SERVICE == "sendgrid":
            self.client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        # TODO: Add Gmail support
    
    def format_alert_email(self, alerts: List[ProductAlert]) -> str:
        """
        Format alerts into an HTML email.
        
        Args:
            alerts: List of ProductAlert objects
            
        Returns:
            HTML email content
        """
        unavailable = [a for a in alerts if a.issue_type == 'unavailable']
        price_exceeded = [a for a in alerts if a.issue_type == 'price_exceeded']
        
        html = f"""
        <html>
        <body>
            <h2>Sourcing Alert - {len(alerts)} Products Need Attention</h2>
            <p>Hi,</p>
            <p>The sourcing bot found {len(alerts)} products that need your attention:</p>
        """
        
        if unavailable:
            html += """
            <h3>UNAVAILABLE PRODUCTS:</h3>
            <table border="1" cellpadding="5" cellspacing="0">
                <tr>
                    <th>SKU</th>
                    <th>Platform</th>
                    <th>Last Price</th>
                    <th>Status</th>
                </tr>
            """
            for alert in unavailable:
                html += f"""
                <tr>
                    <td>{alert.sku}</td>
                    <td>{alert.platform}</td>
                    <td>${alert.sheet_cost:.2f}</td>
                    <td>Out of Stock</td>
                </tr>
                """
            html += "</table><br>"
        
        if price_exceeded:
            html += """
            <h3>PRICE ALERTS (Exceeded max_cost):</h3>
            <table border="1" cellpadding="5" cellspacing="0">
                <tr>
                    <th>SKU</th>
                    <th>Platform</th>
                    <th>Sheet Cost</th>
                    <th>Current Cost</th>
                    <th>Delta</th>
                    <th>Max Cost</th>
                </tr>
            """
            for alert in price_exceeded:
                html += f"""
                <tr>
                    <td>{alert.sku}</td>
                    <td>{alert.platform}</td>
                    <td>${alert.sheet_cost:.2f}</td>
                    <td>${alert.current_cost:.2f}</td>
                    <td>+${alert.delta:.2f}</td>
                    <td>${alert.max_cost:.2f}</td>
                </tr>
                """
            html += "</table><br>"
        
        html += """
            <p>- eBay Listing Manager Bot</p>
        </body>
        </html>
        """
        
        return html
    
    async def send_alert_email(self, alerts: List[ProductAlert]) -> bool:
        """
        Send alert email with product issues.
        
        Args:
            alerts: List of ProductAlert objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not alerts:
                logger.info("No alerts to send")
                return True
            
            html_content = self.format_alert_email(alerts)
            
            message = Mail(
                from_email=settings.ALERT_EMAIL_FROM,
                to_emails=settings.ALERT_EMAIL_TO,
                subject=f'Sourcing Alert - {len(alerts)} Products Need Attention',
                html_content=html_content
            )
            
            if settings.EMAIL_SERVICE == "sendgrid":
                response = self.client.send(message)
                logger.info(f"Alert email sent successfully (status: {response.status_code})")
                return True
            
            # TODO: Add Gmail support
            
        except Exception as e:
            logger.error(f"Error sending alert email: {e}", exc_info=True)
            return False


email_service = EmailService()
