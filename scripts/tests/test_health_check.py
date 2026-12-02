"""Behavior tests for the probe, using only Python's standard library.

Run from the project root:
    python3 -m unittest discover -s scripts/tests -v

Each test invokes the real command-line script against a temporary HTTP server.
The server uses a free loopback port. FlowTrack, MySQL, and Clerk are not needed.
"""

import os
from pathlib import Path
import subprocess
import sys
import threading
from time import sleep
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


SCRIPT = Path(__file__).resolve().parents[1] / "health-check.py"


class SampleAPI(BaseHTTPRequestHandler):
    """Supply predictable responses so failures are reproducible."""

    def do_GET(self):
        if self.path == "/ok":
            status = 200
        elif self.path == "/retry":
            self.server.retry_requests += 1
            status = 503 if self.server.retry_requests == 1 else 200
        elif self.path == "/slow":
            sleep(0.3)
            status = 200
        else:
            status = 404
        self.send_response(status)
        self.end_headers()

    def log_message(self, *args):
        # Keep the test runner output focused on test results.
        pass


class HealthCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Port 0 asks the OS to allocate an available port.
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), SampleAPI)
        cls.server.retry_requests = 0
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def run_probe(self, *arguments):
        environment = os.environ.copy()
        environment["no_proxy"] = "127.0.0.1,localhost"
        # capture_output lets us assert both the messages and process status.
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            capture_output=True,
            text=True,
            timeout=10,
            env=environment,
        )

    def test_success_returns_zero(self):
        result = self.run_probe(self.url + "/ok")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS HTTP 200", result.stdout)
        self.assertIn("ms", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_http_error_returns_failure(self):
        result = self.run_probe(self.url + "/missing")
        self.assertEqual(result.returncode, 1)
        self.assertIn("HTTP 404", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_timeout_returns_failure(self):
        result = self.run_probe(self.url + "/slow", "--timeout", "0.05")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_retry_recovers_after_temporary_error(self):
        self.server.retry_requests = 0
        result = self.run_probe(self.url + "/retry", "--retries", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HTTP 503", result.stderr)
        self.assertIn("PASS HTTP 200", result.stdout)
        self.assertIn("attempt 2/2", result.stdout)
        self.assertEqual(self.server.retry_requests, 2)

    def test_missing_url_returns_usage_error(self):
        result = self.run_probe()
        self.assertEqual(result.returncode, 2)
        self.assertIn("required", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
