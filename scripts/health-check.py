#!/usr/bin/env python3
"""Check HTTP reachability and measure response-header latency.

Run from the project root:
    python3 scripts/health-check.py http://localhost:4001/
    echo $?

Try a failure:
    python3 scripts/health-check.py http://localhost:4001/no-such-route
    echo $?

Optional arguments:
    python3 scripts/health-check.py http://localhost:4001/ --timeout 2 --retries 1
    python3 scripts/health-check.py --help

Exit codes:
    0 = a final HTTP 2xx response was received.
    1 = all request attempts failed.
    2 = invalid command-line arguments (reported by argparse).

This checks the response headers, not the body or database. urllib follows
ordinary HTTP redirects. A 200 from FlowTrack's root does not prove a save works.
Latency is reported for observation; there is no pass/fail latency threshold.
The timeout applies to blocking socket operations. Unlike curl --max-time,
it is not a strict deadline for the entire check, including DNS and retries.
"""

# All imports are from Python's standard library; no pip install is needed.
import argparse
import math
import sys
from http.client import HTTPException
from time import perf_counter, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import urlopen


def main():
    # argparse reads sys.argv, documents options, and rejects missing arguments.
    # A function keeps the work together and lets us return an exit code.
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("url", help="HTTP or HTTPS URL to check")
    parser.add_argument("--timeout", type=float, default=3, help="Socket timeout in seconds (default: 3)")
    parser.add_argument("--retries", type=int, default=0, help="Extra attempts after failure (default: 0)")
    args = parser.parse_args()

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a finite number greater than zero")
    if args.retries < 0:
        parser.error("--retries must be zero or greater")

    # Limit the exercise to web URLs. urlopen also supports other protocols.
    try:
        address = urlsplit(args.url)
        address.port  # Accessing this property validates an explicitly given port.
        if address.scheme not in ("http", "https") or not address.hostname:
            parser.error("url must be an HTTP or HTTPS URL with a hostname")
    except ValueError:
        parser.error("url has an invalid hostname or port")

    # range generates each attempt number. One retry means two total attempts.
    attempts = args.retries + 1
    for attempt in range(1, attempts + 1):
        started = perf_counter()  # Monotonic clock, suitable for elapsed time.
        try:
            # with closes the response, even if the block raises an exception.
            # Indentation determines which statements belong to this block.
            with urlopen(args.url, timeout=args.timeout) as response:
                status = response.status

            elapsed_ms = (perf_counter() - started) * 1000
            if 200 <= status < 300:
                # An f-string inserts values. :.1f displays one decimal place.
                print(
                    f"PASS HTTP {status} | headers received in {elapsed_ms:.1f} ms"
                    f" | attempt {attempt}/{attempts}"
                )
                return 0
            reason = f"Unexpected HTTP status {status}"

        except HTTPError as error:
            # HTTPError is a subclass of URLError, so handle it first.
            reason = f"HTTP {error.code}: {error.reason}"
            error.close()
        except (URLError, OSError, HTTPException) as error:
            # Handles connection/DNS/TLS errors, socket timeouts, and bad responses.
            # Catch expected operational failures rather than every programming bug.
            reason = str(error)

        elapsed_ms = (perf_counter() - started) * 1000
        # stderr carries diagnostics. Printing a failure does not set an exit code.
        print(
            f"FAIL {reason} | elapsed {elapsed_ms:.1f} ms | attempt {attempt}/{attempts}",
            file=sys.stderr,
        )
        if attempt < attempts:
            # Fixed one-second delay, only between attempts. No retries by default.
            # This simple GET probe retries HTTP errors too, including 404.
            sleep(1)

    return 1  # No attempt succeeded.


# Importing this module does not make a request. Running the file calls main.
# sys.exit translates main's return value into the process status Jenkins reads.
if __name__ == "__main__":
    sys.exit(main())
