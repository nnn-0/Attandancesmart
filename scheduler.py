import schedule
import time
import threading
from datetime import datetime, time as dt_time
import pytz
from enhanced_email_service import send_morning_absentee_alert, send_final_attendance_report
import logging

# Indian Standard Time
IST = pytz.timezone('Asia/Kolkata')

def should_send_email(hour, minute):
    """Check if it's time to send email in IST"""
    now_ist = datetime.now(IST)
    return now_ist.hour == hour and now_ist.minute == minute

def schedule_daily_email():
    """Schedule daily attendance reports:
    - 9:23 AM: Morning report (after morning window closes at 9:20 AM)
    - 6:03 PM: Full day report (after evening window closes at 6:00 PM)
    """
    # Track sent emails for each time slot per date
    sent_times = {}
    
    # Email schedule times (hour, minute, email_type)
    email_schedule = [
        (9, 23, 'morning'),   # 9:23 AM - Morning absentee alert
        (18, 3, 'evening')    # 6:03 PM - Full day attendance report
    ]
    
    while True:
        now_ist = datetime.now(IST)
        current_date = now_ist.date()
        current_time = (now_ist.hour, now_ist.minute)
        
        # Initialize tracking for new date
        if current_date not in sent_times:
            sent_times[current_date] = set()
        
        # Check if current time matches any email time and hasn't been sent today
        for hour, minute, email_type in email_schedule:
            if current_time == (hour, minute) and (hour, minute) not in sent_times[current_date]:
                time_str = f"{now_ist.hour:02d}:{now_ist.minute:02d}"
                logging.info(f"Sending {email_type} email at {now_ist.strftime('%Y-%m-%d')} {time_str} IST")
                
                success = False
                if email_type == 'morning':
                    success = send_morning_absentee_alert()
                elif email_type == 'evening':
                    success = send_final_attendance_report()
                
                if success:
                    sent_times[current_date].add((hour, minute))
                    logging.info(f"{email_type.title()} email sent successfully at {time_str}")
                else:
                    logging.error(f"Failed to send {email_type} email at {time_str}")
        
        # Clean up old date tracking (keep only last 7 days)
        if len(sent_times) > 7:
            oldest_date = min(sent_times.keys())
            del sent_times[oldest_date]
        
        time.sleep(60)  # Check every minute

def start_scheduler():
    """Start the scheduler in a separate thread"""
    scheduler_thread = threading.Thread(target=schedule_daily_email, daemon=True)
    scheduler_thread.start()
    logging.info("Email scheduler started")

# Auto-start scheduler when module is imported
if __name__ != '__main__':
    start_scheduler()
