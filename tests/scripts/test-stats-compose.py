"""Check the stats public URL without starting development services."""
import json
import os
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[2]


class StatsComposeTest(unittest.TestCase):
    def public_url(self, **overrides):
        environment = os.environ.copy()
        environment.pop("MONARC_FO_STATS_PORT", None)
        environment.pop("STATS_INSTANCE_URL", None)
        environment.update(overrides)
        result = subprocess.run(
            ["docker", "compose", "--env-file", ".env.dev", "-f",
             "docker-compose.dev.yml", "config", "--format", "json"],
            cwd=ROOT, env=environment, capture_output=True, text=True, check=True,
        )
        return json.loads(result.stdout)["services"]["stats-service"]["environment"]["STATS_INSTANCE_URL"]

    def test_default_port(self):
        self.assertEqual(self.public_url(), "http://localhost:5005")

    def test_published_port(self):
        self.assertEqual(self.public_url(MONARC_FO_STATS_PORT="5105"), "http://localhost:5105")

    def test_explicit_public_url(self):
        self.assertEqual(
            self.public_url(MONARC_FO_STATS_PORT="5105", STATS_INSTANCE_URL="https://stats.example.com"),
            "https://stats.example.com",
        )


if __name__ == "__main__":
    unittest.main()
