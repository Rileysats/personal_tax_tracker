# personal_tax_tracker

See `DESIGN.md` for architecture and design decisions.

## Running the app

```
scripts/setup.sh      # first time only: creates backend/venv, installs dependencies
scripts/start.sh      # starts backend (:8000) and frontend (:5500) in the background
scripts/status.sh     # check whether they're running
scripts/stop.sh       # stop both
scripts/reset-db.sh   # wipe the local SQLite database (pass --force to skip the prompt)
```

Logs and PID files are written to `.run/` at the project root.
