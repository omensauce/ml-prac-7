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

**Want to inspect database?**
- Use any SQLite viewer (DB Browser, VS Code extension, etc.)
- Path: `./data/census.db`
