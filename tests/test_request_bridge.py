#!/usr/bin/env python3
"""RequestBridge.qml in a real Quickshell engine, against stub helpers.

The bridge finds its helper next to itself (bin/umami-api), so a copy in a
scratch directory can be given one that hangs. Skipped without quickshell.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

HARNESS = """
import QtQuick
import Quickshell

Item {
  RequestBridge { id: bridge; watchdogInterval: 1500 }
  Component.onCompleted: bridge.request("GET", "https://example.com", "/x", null, null, function(result, code, message) {
    console.log("RESULT " + JSON.stringify([result, code, message]))
    Qt.exit(0)
  })
}
"""

# Ignores SIGTERM, so only a real kill ends it.
HANGING_HELPER = """
import signal, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
time.sleep(60)
"""


@unittest.skipUnless(shutil.which("quickshell"), "quickshell is not installed")
class RequestBridgeTests(unittest.TestCase):
    def run_bridge(self, helper):
        with tempfile.TemporaryDirectory() as tmp:
            scratch = Path(tmp)
            shutil.copy(REPO_ROOT / "RequestBridge.qml", scratch)
            (scratch / "bin").mkdir()
            (scratch / "bin" / "umami-api").write_text(helper)
            (scratch / "shell.qml").write_text(HARNESS)
            result = subprocess.run(
                ["quickshell", "-p", str(scratch / "shell.qml")], capture_output=True, text=True, timeout=15,
            )
            return result.stdout + result.stderr

    def test_hanging_helper_is_killed_and_reported(self):
        self.assertIn('RESULT [null,"other","Umami did not answer in time"]', self.run_bridge(HANGING_HELPER))

    def test_normal_answer_is_untouched(self):
        self.assertIn('RESULT [{"ok":true},null,null]', self.run_bridge("print('{\"ok\": true}')"))


if __name__ == "__main__":
    unittest.main()
