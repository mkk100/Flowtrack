#!/bin/bash
# Probe one URL. From the project root, run these as two separate commands:
#   ./scripts/health-check.sh http://localhost:4000/
#   echo $?
# You can also run: bash scripts/health-check.sh http://localhost:4000/
#
# "$1" is the first argument (the URL). curl sends an HTTP GET.
# -f fails on HTTP errors such as 404 or 500. -s hides the progress meter.
# -S shows error messages even with -s. --max-time 3 caps the request at 3 seconds.
# The body prints on success. FlowTrack's "/" answers without querying MySQL.
# curl is the last command, so the script returns curl's exit code to its caller.
curl -fsS --max-time 3 "$1"

# Terminal reference — run individual examples yourself from the project root.
#
# Compare HTTP status (from the server) with exit status (from curl):
#   curl -i --max-time 3 http://localhost:4000/
#   echo $?
# -i includes response headers. Expect HTTP 200 and exit 0 with FlowTrack running.
#   curl -i --max-time 3 http://localhost:4000/no-such-route
#   echo $?
# Expect HTTP 404 and exit 0: curl received a response.
#   curl -f --max-time 3 http://localhost:4000/no-such-route
#   echo $?
# Expect exit 22: -f makes the HTTP error fail the check.
#   ./scripts/health-check.sh http://localhost:4001/
#   echo $?
# Expect exit 7 if the connection is refused. A timeout gives exit 28.
# Read $? immediately: it holds only the most recent command's exit status.
#
# Identify the process listening on port 4000 (macOS):
#   lsof -nP -iTCP:4000 -sTCP:LISTEN
# -nP shows numeric addresses and ports. Look at COMMAND, PID, and NAME.
#   ps -p 12345 -o pid,ppid,comm
# Replace 12345 with the PID you just found. PPID is its parent's PID.
#
# Practice stopping a disposable process in the same terminal:
#   sleep 300 &
#   practice_pid=$!
#   ps -p "$practice_pid" -o pid,comm
#   kill -TERM "$practice_pid"
#   ps -p "$practice_pid" -o pid,comm
# & starts a background job; $! is its PID. Verify it is sleep before sending
# TERM. Once sleep exits, ps shows no matching row.
#
# Trace a timer save in the source (grep works on macOS):
#   grep -nF -e 'submitPost' -e 'axios.post' -e 'alert(' frontend/src/app/track/page.tsx
#   grep -nF -e 'app.get("/"' -e 'app.post("/posts"' -e 'app.post("/deepWorkLogs"' -e 'prisma.post.create' -e 'prisma.deepWorkLog.create' backend/index.js
# -n prints line numbers, -F treats patterns literally, and each -e adds a pattern.
# If ripgrep is installed, rg -nF accepts the same patterns.
#
# Compare printed output with an actual pass/fail result:
#   node -e 'console.log(false)'
#   echo $?
# Prints false but exits 0 because printing succeeded.
#   node scripts/check-session.js
#   echo $?
# The sample-data check exits 0 for a matching session and 1 for a mismatch.
