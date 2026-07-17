import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from config.settings import Settings
from agent.orchestrator import run_research_cycle

logger = logging.getLogger(__name__)


class ResearchScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.settings = Settings()

    def start(self):
        for topic in self.settings.topics:
            schedule = topic.get("schedule", "daily")
            trigger = self._parse_schedule(schedule)
            self.scheduler.add_job(
                self._run_topic,
                trigger=trigger,
                args=[topic],
                id=f"topic_{topic['name']}",
                replace_existing=True
            )
            logger.info(f"Scheduled topic '{topic['name']}' with schedule '{schedule}'")
        self.scheduler.start()

    def _parse_schedule(self, schedule: str):
        schedule_map = {
            "hourly": IntervalTrigger(hours=1),
            "daily": CronTrigger(hour=8),
            "weekly": CronTrigger(day_of_week="mon", hour=9),
            "biweekly": CronTrigger(day_of_week="mon", week="*/2", hour=9),
            "monthly": CronTrigger(day=1, hour=10),
        }
        return schedule_map.get(schedule, CronTrigger(hour=8))

    async def _run_topic(self, topic):
        logger.info(f"Running scheduled research for topic: {topic['name']}")
        await run_research_cycle([topic])

    async def stop(self):
        self.scheduler.shutdown(wait=False)


if __name__ == "__main__":
    scheduler = ResearchScheduler()
    scheduler.start()
    try:
        asyncio.get_event_loop().run_forever()
    except KeyboardInterrupt:
        asyncio.get_event_loop().run_until_complete(scheduler.stop())
