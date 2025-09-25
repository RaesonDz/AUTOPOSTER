from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
import asyncio
import logging
from typing import Optional, Callable
from datetime import datetime, timedelta
import os

logger = logging.getLogger(__name__)

class PostScheduler:
    def __init__(self, publish_callback: Callable):
        self.scheduler = AsyncIOScheduler()
        self.publish_callback = publish_callback
        self.is_running = False
        
        # Default interval from environment or 24 hours
        self.default_interval_hours = int(os.getenv('POSTING_INTERVAL_HOURS', '24'))
    
    def start(self):
        """Start the scheduler"""
        try:
            if not self.is_running:
                self.scheduler.start()
                self.is_running = True
                logger.info("Scheduler started successfully")
            else:
                logger.warning("Scheduler is already running")
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
    
    def shutdown(self):
        """Shutdown the scheduler"""
        try:
            if self.is_running:
                self.scheduler.shutdown(wait=True)
                self.is_running = False
                logger.info("Scheduler shutdown successfully")
            else:
                logger.warning("Scheduler is not running")
        except Exception as e:
            logger.error(f"Error shutting down scheduler: {e}")
    
    def schedule_interval_posting(self, hours: int = None) -> bool:
        """Schedule automatic posting at regular intervals"""
        try:
            interval_hours = hours or self.default_interval_hours
            
            # Remove existing interval job if any
            self.remove_job('interval_posting')
            
            # Add new interval job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=IntervalTrigger(hours=interval_hours),
                id='interval_posting',
                name=f'Auto Post Every {interval_hours} Hours',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled automatic posting every {interval_hours} hours")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling interval posting: {e}")
            return False
    
    def schedule_daily_posting(self, hour: int = 9, minute: int = 0) -> bool:
        """Schedule daily posting at a specific time"""
        try:
            # Remove existing daily job if any
            self.remove_job('daily_posting')
            
            # Add new daily job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=CronTrigger(hour=hour, minute=minute),
                id='daily_posting',
                name=f'Daily Post at {hour:02d}:{minute:02d}',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled daily posting at {hour:02d}:{minute:02d}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling daily posting: {e}")
            return False
    
    def schedule_weekly_posting(self, day_of_week: int, hour: int = 9, minute: int = 0) -> bool:
        """Schedule weekly posting on a specific day and time"""
        try:
            # Remove existing weekly job if any
            self.remove_job('weekly_posting')
            
            days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_name = days[day_of_week]
            
            # Add new weekly job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute),
                id='weekly_posting',
                name=f'Weekly Post on {day_name} at {hour:02d}:{minute:02d}',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled weekly posting on {day_name} at {hour:02d}:{minute:02d}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling weekly posting: {e}")
            return False
    
    def schedule_one_time_post(self, target_datetime: datetime) -> bool:
        """Schedule a one-time post at a specific datetime"""
        try:
            job_id = f"one_time_{target_datetime.strftime('%Y%m%d_%H%M%S')}"
            
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger='date',
                run_date=target_datetime,
                id=job_id,
                name=f'One-time Post at {target_datetime.strftime("%Y-%m-%d %H:%M:%S")}',
                max_instances=1
            )
            
            logger.info(f"Scheduled one-time post for {target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling one-time post: {e}")
            return False
    
    def remove_job(self, job_id: str) -> bool:
        """Remove a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)
                logger.info(f"Removed job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error removing job {job_id}: {e}")
            return False
    
    def pause_job(self, job_id: str) -> bool:
        """Pause a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.pause_job(job_id)
                logger.info(f"Paused job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error pausing job {job_id}: {e}")
            return False
    
    def resume_job(self, job_id: str) -> bool:
        """Resume a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.resume_job(job_id)
                logger.info(f"Resumed job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error resuming job {job_id}: {e}")
            return False
    
    def get_scheduled_jobs(self) -> list:
        """Get list of all scheduled jobs"""
        try:
            jobs = []
            for job in self.scheduler.get_jobs():
                job_info = {
                    'id': job.id,
                    'name': job.name,
                    'next_run_time': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else None,
                    'trigger': str(job.trigger),
                }
                jobs.append(job_info)
            
            return jobs
        except Exception as e:
            logger.error(f"Error getting scheduled jobs: {e}")
            return []
    
    def stop_all_jobs(self) -> bool:
        """Stop all scheduled jobs"""
        try:
            for job in self.scheduler.get_jobs():
                self.scheduler.remove_job(job.id)
            
            logger.info("All scheduled jobs stopped")
            return True
        except Exception as e:
            logger.error(f"Error stopping all jobs: {e}")
            return False
    
    def modify_interval(self, job_id: str, new_hours: int) -> bool:
        """Modify the interval of an existing job"""
        try:
            job = self.scheduler.get_job(job_id)
            if job:
                self.scheduler.modify_job(
                    job_id,
                    trigger=IntervalTrigger(hours=new_hours)
                )
                logger.info(f"Modified job {job_id} interval to {new_hours} hours")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error modifying job {job_id}: {e}")
            return False
    
    def get_next_post_time(self) -> Optional[datetime]:
        """Get the next scheduled post time"""
        try:
            next_times = []
            for job in self.scheduler.get_jobs():
                if job.next_run_time:
                    next_times.append(job.next_run_time)
            
            if next_times:
                return min(next_times)
            return None
        except Exception as e:
            logger.error(f"Error getting next post time: {e}")
            return None
    
    def is_job_scheduled(self, job_id: str) -> bool:
        """Check if a specific job is scheduled"""
        try:
            return self.scheduler.get_job(job_id) is not None
        except Exception as e:
            logger.error(f"Error checking if job is scheduled: {e}")
            return False