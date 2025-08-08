import asyncio
from datetime import datetime
from typing import List
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.models.product import ProductWatch
from app.services.scraper import scraper
from app.services.notifier import notifier

class PriceScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.is_running = False
    
    def start(self):
        if not self.is_running and settings.SCHEDULER_ENABLED:
            self.scheduler.add_job(
                self.check_prices,
                trigger=IntervalTrigger(minutes=settings.SCHEDULER_INTERVAL_MINUTES),
                id="price_checker",
                name="Check product prices",
                replace_existing=True
            )
            self.scheduler.start()
            self.is_running = True
            print(f"Scheduler started - checking prices every {settings.SCHEDULER_INTERVAL_MINUTES} minutes")
    
    def stop(self):
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            print("Scheduler stopped")
    
    async def check_prices(self):
        print(f"Starting price check at {datetime.now()}")
        
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(ProductWatch).where(ProductWatch.is_active == True)
                )
                watches = result.scalars().all()
                
                print(f"Found {len(watches)} active watches to check")
                
                for watch in watches:
                    try:
                        await self._check_single_price(db, watch)
                    except Exception as e:
                        print(f"Error checking price for watch {watch.id}: {e}")
                        continue
                
                await db.commit()
        except Exception as e:
            print(f"Critical error in price check scheduler: {e}")
    
    async def _check_single_price(self, db: AsyncSession, watch: ProductWatch):
        print(f"Checking price for: {watch.name} ({watch.url})")
        
        current_price, error = await scraper.extract_price(watch.url, watch.css_selector)
        
        if error:
            print(f"Failed to extract price for {watch.name}: {error}")
            return
        
        if current_price is None:
            print(f"No price found for {watch.name}")
            return
        
        await db.execute(
            update(ProductWatch)
            .where(ProductWatch.id == watch.id)
            .values(
                current_price=current_price,
                last_checked=datetime.now().isoformat()
            )
        )
        
        print(f"Current price for {watch.name}: R$ {current_price:.2f}")
        
        if current_price <= watch.desired_price and not watch.is_notified:
            print(f"Price alert triggered for {watch.name}!")
            
            notification_results = await notifier.send_price_alert(
                product_name=watch.name,
                current_price=current_price,
                desired_price=watch.desired_price,
                url=watch.url,
                email=watch.notify_email,
                telegram_id=watch.notify_telegram_id
            )
            
            await db.execute(
                update(ProductWatch)
                .where(ProductWatch.id == watch.id)
                .values(is_notified=True)
            )
            
            print(f"Notification results for {watch.name}: {notification_results}")

scheduler = PriceScheduler()
