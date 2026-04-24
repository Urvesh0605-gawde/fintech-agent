"""
FinTech Intelligence Agent - Daily Scheduler
=============================================
Runs the agent every day at 09:00 AM IST.
Keeps running as a background process.

Usage:
    python scheduler.py              # Run scheduler (default 09:00)
    python scheduler.py --time 08:30 # Custom time
    python scheduler.py --now        # Run once immediately + schedule
"""

import argparse
import time
from datetime import datetime

import schedule
from main import run_agent


def job():
    print(f"\n[SCHEDULER] Triggering daily digest at {datetime.now().strftime('%H:%M:%S')}...")
    try:
        run_agent()
    except Exception as e:
        print(f"[SCHEDULER] Agent failed: {e}")
    print(f"[SCHEDULER] Next run at: {schedule.next_run()}\n")


def main():
    parser = argparse.ArgumentParser(description="FinTech Agent Scheduler")
    parser.add_argument(
        "--time", default="09:00",
        help="Time to run daily digest (HH:MM format, default: 09:00)"
    )
    parser.add_argument(
        "--now", action="store_true",
        help="Run the agent once immediately before starting the schedule"
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  FinTech Intelligence Agent - Scheduler")
    print(f"  Scheduled daily at: {args.time}")
    print(f"  Current time:       {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)

    # Schedule the daily job
    schedule.every().day.at(args.time).do(job)

    # Run immediately if requested
    if args.now:
        print("\n[SCHEDULER] --now flag set. Running immediately...\n")
        job()

    print(f"[SCHEDULER] Waiting for next run at {schedule.next_run()}...")
    print("[SCHEDULER] Press Ctrl+C to stop.\n")

    try:
        while True:
            schedule.run_pending()
            time.sleep(30)  # Check every 30 seconds
    except KeyboardInterrupt:
        print("\n[SCHEDULER] Stopped by user.")


if __name__ == "__main__":
    main()
