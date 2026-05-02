import os
import sys
import subprocess
import logging
from datetime import datetime, timezone
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR

DATA_DIR = os.environ.get("DATA_DIR", "./data")
DB_PATH = os.path.join(DATA_DIR, "census.db")
MODEL_PATH = os.path.join(DATA_DIR, "model.pkl")
LOG_FILE = os.path.join(DATA_DIR, "scheduler.log")

os.makedirs(DATA_DIR, exist_ok=True)

# Configure logging - file only (predict.py will handle stdout)
logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S',
    filename=LOG_FILE,
    filemode='w'  # Overwrite on start for fresh logs
)

logger = logging.getLogger(__name__)
logger.info("=" * 60)
logger.info("SCHEDULER STARTING - Fresh run")
logger.info(f"Log file: {LOG_FILE}")
logger.info(f"Time: {datetime.now(timezone.utc).isoformat()}")
logger.info("=" * 60)


def run_script(script):
    logger.info(f"Running {script}...")
    result = subprocess.run(
        [sys.executable, script],
        check=True,
        capture_output=False,
    )
    logger.info(f"{script} completed")


def startup():
    logger.info("Starting initialization...")
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(DB_PATH):
        logger.info("Database not found. Running setup_db.py ...")
        run_script("setup_db.py")
    else:
        logger.info(f"Database already exists at {DB_PATH}")

    if not os.path.exists(MODEL_PATH):
        logger.info("Model not found. Running train_model.py ...")
        run_script("train_model.py")
    else:
        logger.info(f"Model already exists at {MODEL_PATH}")

    logger.info("Initialization complete")


def predict_job():
    """This is the job that runs on a schedule"""
    job_time = datetime.now(timezone.utc).isoformat()
    logger.info(f"[JOB_START] predict_job called at {job_time}")

    try:
        from predict import run_predictions
        logger.info("[JOB] Imported run_predictions")

        run_predictions()

        logger.info(f"[JOB_END] predict_job completed at {datetime.now(timezone.utc).isoformat()}")
    except Exception as e:
        logger.error(f"[JOB_ERROR] {type(e).__name__}: {str(e)}", exc_info=True)


def job_executed_listener(event):
    """Called when a scheduled job executes successfully"""
    logger.info(f"[SCHEDULER_EVENT] Job '{event.job_id}' executed successfully")


def job_error_listener(event):
    """Called when a scheduled job raises an error"""
    logger.error(f"[SCHEDULER_EVENT] Job '{event.job_id}' raised error: {event.exception}")


if __name__ == "__main__":
    logger.info("Main block started")
    startup()

    logger.info("Creating BlockingScheduler...")
    scheduler = BlockingScheduler(timezone="UTC")

    logger.info("Adding job listeners...")
    scheduler.add_listener(job_executed_listener, EVENT_JOB_EXECUTED)
    scheduler.add_listener(job_error_listener, EVENT_JOB_ERROR)

    logger.info("Adding batch_predict job (5 minute interval for production)...")
    from datetime import timedelta
    next_run = datetime.now(timezone.utc) + timedelta(minutes=5)
    logger.info(f"First scheduled run: {next_run.isoformat()}")

    scheduler.add_job(
        predict_job,
        trigger="interval",
        minutes=5,
        id="batch_predict",
        next_run_time=next_run,
    )

    logger.info("Scheduler configured. Running initial prediction pass...")
    print("\n" + "=" * 60)
    print("Running initial prediction pass...")
    print("=" * 60)
    predict_job()

    logger.info("=" * 60)
    logger.info("SCHEDULER STARTING MAIN LOOP")
    logger.info("Interval: 5 minutes")
    logger.info(f"Start time: {datetime.now(timezone.utc).isoformat()}")
    logger.info("Watch /app/data/scheduler.log for job executions")
    logger.info("=" * 60)
    print("\n" + "=" * 60)
    print("SCHEDULER RUNNING")
    print("Interval: 5 minutes")
    print(f"Log file: {LOG_FILE}")
    print("=" * 60 + "\n")

    try:
        logger.info("Entering scheduler.start() - this will block")
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted by user")
        print("\nScheduler stopped by user")
    except Exception as e:
        logger.error(f"Scheduler error: {type(e).__name__}: {str(e)}", exc_info=True)
