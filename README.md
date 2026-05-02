# Quick Start Guide

## Start the Container

```powershell
cd e:\Academics\sem_6\ML\prac7

# Build the image
podman build -t census-batch:latest .

# Run the container (syncs data to local ./data/ directory)
podman run -d --name census-batch -v "$(pwd)\data:/app/data" census-batch:latest
```

## Monitor the System

### View Container Logs
```powershell
# Real-time logs
podman logs -f census-batch

# Last 20 lines
podman logs census-batch | tail -20
```

### View Scheduler Log (Local File)
```powershell
# Watch in real-time
Get-Content -Path data\scheduler.log -Wait

# View recent activity
Get-Content data\scheduler.log | Select-Object -Last 20
```

### Check Database
```powershell
# Count predictions
python -c "import sqlite3; c=sqlite3.connect('data/census.db'); print(f'Predictions: {c.execute(\"SELECT COUNT(*) FROM predictions\").fetchone()[0]}')"

# View recent predictions
python -c "import sqlite3; c=sqlite3.connect('data/census.db'); [print(row) for row in c.execute('SELECT prediction_timestamp, COUNT(*) as cnt FROM predictions GROUP BY prediction_timestamp ORDER BY prediction_timestamp DESC LIMIT 3')]"
```

## Files Location

All data is synced to: **`./data/`**

- `census.db` - SQLite database with input data and predictions
- `model.pkl` - Trained ML model
- `scheduler.log` - Detailed execution log

## What's Happening

1. **Initial Setup** (~30 seconds):
   - Downloads Census Income dataset (48,842 rows)
   - Trains LogisticRegression model (85% accuracy)
   - Makes first prediction batch (1000 rows)

2. **Continuous Predictions**:
   - Scheduler runs every **5 minutes**
   - Each batch predicts up to 1000 unpredicted rows
   - All results logged to `scheduler.log`
   - Predictions stored in `census.db`

## Stop/Restart

```powershell
# Stop
podman stop census-batch

# Start again (data persists in ./data/)
podman start census-batch

# Remove (keep data)
podman rm census-batch

# Remove everything
podman stop census-batch
podman rm census-batch
rm -Recurse data\
```

## Troubleshooting

**No data in ./data/?**
- Container may still be initializing (takes ~30 sec)
- Check: `podman logs census-batch`

**Database locked?**
- Close any open connections and try again

- **Want to inspect database?**
- Use any SQLite viewer (DB Browser, VS Code extension, etc.)
- Path: `./data/census.db`

## Examples

Three batch predictions with 1000 rows each running with 5 minutes intervals
<img width="501" height="1437" alt="prediction_2" src="https://github.com/user-attachments/assets/97495f38-c818-4fa9-ba00-33e2d6fe16f6" />
<img width="449" height="1440" alt="prediction_1" src="https://github.com/user-attachments/assets/39adec0b-02d0-42f6-adcc-1ba416b06d15" />
<img width="469" height="1440" alt="prediction_3" src="https://github.com/user-attachments/assets/5b2a54ba-6d88-4295-a38f-1f40e3fd0d18" />

### Scheduler log example

```log
[2026-05-02T16:51:11] INFO - ============================================================
[2026-05-02T16:51:11] INFO - SCHEDULER STARTING - Fresh run
[2026-05-02T16:51:11] INFO - Log file: /app/data/scheduler.log
[2026-05-02T16:51:11] INFO - Time: 2026-05-02T16:51:11.439931+00:00
[2026-05-02T16:51:11] INFO - ============================================================
[2026-05-02T16:51:11] INFO - Main block started
[2026-05-02T16:51:11] INFO - Starting initialization...
[2026-05-02T16:51:11] INFO - Database not found. Running setup_db.py ...
[2026-05-02T16:51:11] INFO - Running setup_db.py...
[2026-05-02T16:51:24] INFO - setup_db.py completed
[2026-05-02T16:51:24] INFO - Model not found. Running train_model.py ...
[2026-05-02T16:51:24] INFO - Running train_model.py...
[2026-05-02T16:51:29] INFO - train_model.py completed
[2026-05-02T16:51:29] INFO - Initialization complete
[2026-05-02T16:51:29] INFO - Creating BlockingScheduler...
[2026-05-02T16:51:29] INFO - Adding job listeners...
[2026-05-02T16:51:29] INFO - Adding batch_predict job (5 minute interval for production)...
[2026-05-02T16:51:29] INFO - First scheduled run: 2026-05-02T16:56:29.512797+00:00
[2026-05-02T16:51:29] INFO - Adding job tentatively -- it will be properly scheduled when the scheduler starts
[2026-05-02T16:51:29] INFO - Scheduler configured. Running initial prediction pass...
[2026-05-02T16:51:29] INFO - [JOB_START] predict_job called at 2026-05-02T16:51:29.514010+00:00
[2026-05-02T16:51:29] INFO - [JOB] Imported run_predictions
[2026-05-02T16:51:29] INFO - [PREDICT] run_predictions() called
[2026-05-02T16:51:29] INFO - [PREDICT] Loading model...
[2026-05-02T16:51:30] INFO - [PREDICT] Model loaded
[2026-05-02T16:51:30] INFO - [PREDICT] Connecting to database...
[2026-05-02T16:51:30] INFO - [PREDICT] Querying unpredicted rows (limit 1000)...
[2026-05-02T16:51:30] INFO - [PREDICT] Found 1000 unpredicted rows
[2026-05-02T16:51:30] INFO - [PREDICT] Extracting 1000 rows, running model...
[2026-05-02T16:51:30] INFO - [PREDICT] Predictions made, preparing to insert 1000 rows...
[2026-05-02T16:51:30] INFO - [PREDICT] Inserting predictions into database...
[2026-05-02T16:51:30] INFO - [PREDICT] Committed 1000 rows to database
[2026-05-02T16:51:30] INFO - [PREDICT] SUCCESS - Predicted 1000 rows at 2026-05-02T16:51:30.702624+00:00
[2026-05-02T16:51:30] INFO - [JOB_END] predict_job completed at 2026-05-02T16:51:30.868972+00:00
[2026-05-02T16:51:30] INFO - ============================================================
[2026-05-02T16:51:30] INFO - SCHEDULER STARTING MAIN LOOP
[2026-05-02T16:51:30] INFO - Interval: 5 minutes
[2026-05-02T16:51:30] INFO - Start time: 2026-05-02T16:51:30.870327+00:00
[2026-05-02T16:51:30] INFO - Watch /app/data/scheduler.log for job executions
[2026-05-02T16:51:30] INFO - ============================================================
[2026-05-02T16:51:30] INFO - Entering scheduler.start() - this will block
[2026-05-02T16:51:30] INFO - Added job "predict_job" to job store "default"
[2026-05-02T16:51:30] INFO - Scheduler started
[2026-05-02T16:51:30] DEBUG - Looking for jobs to run
[2026-05-02T16:51:30] DEBUG - Next wakeup is due at 2026-05-02 16:56:29.512797+00:00 (in 298.638676 seconds)
[2026-05-02T16:56:29] DEBUG - Looking for jobs to run
[2026-05-02T16:56:29] INFO - Running job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 16:56:29 UTC)" (scheduled at 2026-05-02 16:56:29.512797+00:00)
[2026-05-02T16:56:29] DEBUG - Next wakeup is due at 2026-05-02 17:01:29.512797+00:00 (in 299.997326 seconds)
[2026-05-02T16:56:29] INFO - [JOB_START] predict_job called at 2026-05-02T16:56:29.515661+00:00
[2026-05-02T16:56:29] INFO - [JOB] Imported run_predictions
[2026-05-02T16:56:29] INFO - [PREDICT] run_predictions() called
[2026-05-02T16:56:29] INFO - [PREDICT] Loading model...
[2026-05-02T16:56:29] INFO - [PREDICT] Model loaded
[2026-05-02T16:56:29] INFO - [PREDICT] Connecting to database...
[2026-05-02T16:56:29] INFO - [PREDICT] Querying unpredicted rows (limit 1000)...
[2026-05-02T16:56:29] INFO - [PREDICT] Found 1000 unpredicted rows
[2026-05-02T16:56:29] INFO - [PREDICT] Extracting 1000 rows, running model...
[2026-05-02T16:56:29] INFO - [PREDICT] Predictions made, preparing to insert 1000 rows...
[2026-05-02T16:56:29] INFO - [PREDICT] Inserting predictions into database...
[2026-05-02T16:56:29] INFO - [PREDICT] Committed 1000 rows to database
[2026-05-02T16:56:29] INFO - [PREDICT] SUCCESS - Predicted 1000 rows at 2026-05-02T16:56:29.556042+00:00
[2026-05-02T16:56:29] INFO - [JOB_END] predict_job completed at 2026-05-02T16:56:29.905342+00:00
[2026-05-02T16:56:29] INFO - Job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 17:01:29 UTC)" executed successfully
[2026-05-02T16:56:29] INFO - [SCHEDULER_EVENT] Job 'batch_predict' executed successfully
[2026-05-02T17:01:29] DEBUG - Looking for jobs to run
[2026-05-02T17:01:29] DEBUG - Next wakeup is due at 2026-05-02 17:06:29.512797+00:00 (in 299.998091 seconds)
[2026-05-02T17:01:29] INFO - Running job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 17:06:29 UTC)" (scheduled at 2026-05-02 17:01:29.512797+00:00)
[2026-05-02T17:01:29] INFO - [JOB_START] predict_job called at 2026-05-02T17:01:29.515416+00:00
[2026-05-02T17:01:29] INFO - [JOB] Imported run_predictions
[2026-05-02T17:01:29] INFO - [PREDICT] run_predictions() called
[2026-05-02T17:01:29] INFO - [PREDICT] Loading model...
[2026-05-02T17:01:29] INFO - [PREDICT] Model loaded
[2026-05-02T17:01:29] INFO - [PREDICT] Connecting to database...
[2026-05-02T17:01:29] INFO - [PREDICT] Querying unpredicted rows (limit 1000)...
[2026-05-02T17:01:29] INFO - [PREDICT] Found 1000 unpredicted rows
[2026-05-02T17:01:29] INFO - [PREDICT] Extracting 1000 rows, running model...
[2026-05-02T17:01:29] INFO - [PREDICT] Predictions made, preparing to insert 1000 rows...
[2026-05-02T17:01:29] INFO - [PREDICT] Inserting predictions into database...
[2026-05-02T17:01:30] INFO - [PREDICT] Committed 1000 rows to database
[2026-05-02T17:01:30] INFO - [PREDICT] SUCCESS - Predicted 1000 rows at 2026-05-02T17:01:29.685948+00:00
[2026-05-02T17:01:30] INFO - [JOB_END] predict_job completed at 2026-05-02T17:01:30.082266+00:00
[2026-05-02T17:01:30] INFO - Job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 17:06:29 UTC)" executed successfully
[2026-05-02T17:01:30] INFO - [SCHEDULER_EVENT] Job 'batch_predict' executed successfully
[2026-05-02T17:06:29] DEBUG - Looking for jobs to run
[2026-05-02T17:06:29] DEBUG - Next wakeup is due at 2026-05-02 17:11:29.512797+00:00 (in 299.998276 seconds)
[2026-05-02T17:06:29] INFO - Running job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 17:11:29 UTC)" (scheduled at 2026-05-02 17:06:29.512797+00:00)
[2026-05-02T17:06:29] INFO - [JOB_START] predict_job called at 2026-05-02T17:06:29.515167+00:00
[2026-05-02T17:06:29] INFO - [JOB] Imported run_predictions
[2026-05-02T17:06:29] INFO - [PREDICT] run_predictions() called
[2026-05-02T17:06:29] INFO - [PREDICT] Loading model...
[2026-05-02T17:06:29] INFO - [PREDICT] Model loaded
[2026-05-02T17:06:29] INFO - [PREDICT] Connecting to database...
[2026-05-02T17:06:29] INFO - [PREDICT] Querying unpredicted rows (limit 1000)...
[2026-05-02T17:06:29] INFO - [PREDICT] Found 1000 unpredicted rows
[2026-05-02T17:06:29] INFO - [PREDICT] Extracting 1000 rows, running model...
[2026-05-02T17:06:29] INFO - [PREDICT] Predictions made, preparing to insert 1000 rows...
[2026-05-02T17:06:29] INFO - [PREDICT] Inserting predictions into database...
[2026-05-02T17:06:29] INFO - [PREDICT] Committed 1000 rows to database
[2026-05-02T17:06:29] INFO - [PREDICT] SUCCESS - Predicted 1000 rows at 2026-05-02T17:06:29.581105+00:00
[2026-05-02T17:06:29] INFO - [JOB_END] predict_job completed at 2026-05-02T17:06:29.701319+00:00
[2026-05-02T17:06:29] INFO - Job "predict_job (trigger: interval[0:05:00], next run at: 2026-05-02 17:11:29 UTC)" executed successfully
[2026-05-02T17:06:29] INFO - [SCHEDULER_EVENT] Job 'batch_predict' executed successfully
```



