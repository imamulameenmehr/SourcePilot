import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import random

from config import settings
from workers.samsclub_worker import SamsClubWorker
from workers.amazon_worker import AmazonWorker
from utils.logger import setup_logging


# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


async def run_sourcing_bot():
    """Main bot execution function."""
    logger.info("Starting sourcing bot run")
    
    try:
        # Run Sam's Club worker
        samsclub_worker = SamsClubWorker()
        samsclub_alerts = await samsclub_worker.process_products()
        logger.info(f"Sam's Club worker completed with {len(samsclub_alerts)} alerts")
        
        # Run Amazon worker
        amazon_worker = AmazonWorker()
        amazon_alerts = await amazon_worker.process_products()
        logger.info(f"Amazon worker completed with {len(amazon_alerts)} alerts")
        
        # Combine alerts and send email if any exist
        all_alerts = samsclub_alerts + amazon_alerts
        if all_alerts:
            logger.info(f"Sending alert email with {len(all_alerts)} total alerts")
            # TODO: Send email with alerts
        else:
            logger.info("No alerts to send")
        
        logger.info("Sourcing bot run completed successfully")
        
    except Exception as e:
        logger.error(f"Error during sourcing bot run: {e}", exc_info=True)


async def main():
    """Main entry point for the sourcing bot."""
    logger.info("Initializing sourcing bot")
    
    # Create scheduler
    scheduler = AsyncIOScheduler()
    
    # Calculate random interval between min and max
    interval_minutes = random.randint(
        settings.BOT_RUN_INTERVAL_MIN,
        settings.BOT_RUN_INTERVAL_MAX
    )
    
    logger.info(f"Scheduling bot to run every {interval_minutes} minutes")
    
    # Add job with interval trigger
    scheduler.add_job(
        run_sourcing_bot,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id='sourcing_bot',
        name='Sourcing Bot',
        replace_existing=True
    )
    
    # Start scheduler
    scheduler.start()
    logger.info("Sourcing bot scheduler started")
    
    # Run immediately on startup
    await run_sourcing_bot()
    
    # Keep the script running
    try:
        await asyncio.Event().wait()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down sourcing bot")
        scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
