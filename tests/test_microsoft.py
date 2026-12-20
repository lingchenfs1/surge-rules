import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def entries(path):
    return [row for row in (ROOT / path).read_text().splitlines()
            if row and not row.startswith("#")]


class MicrosoftTest(unittest.TestCase):
    def test_snapshot(self):
        rules = entries("rules/Microsoft.list")
        self.assertEqual(len(rules), len(set(rules)))
        self.assertEqual([row + ",Microsoft" for row in rules], entries("snippets/Microsoft.txt"))
        digest = hashlib.sha256((ROOT / "rules/Microsoft.list").read_bytes()).hexdigest()
        report = json.loads((ROOT / "docs/microsoft-sync.json").read_text())
        self.assertEqual(digest, report["sha256"])
        self.assertEqual(len(rules), report["rule_count"])
        self.assertIn("docs/microsoft-sync.json", (ROOT / "README.md").read_text())

    def test_game_priority(self):
        def matches(group, host):
            for row in entries(f"rules/{group}.list"):
                kind, value = row.split(",")
                if kind == "DOMAIN" and value == host:
                    return True
                if kind == "DOMAIN-SUFFIX" and (host == value or host.endswith("." + value)):
                    return True
                if kind == "DOMAIN-KEYWORD" and value in host:
                    return True
            return False

        for host in ("login.live.com", "login.microsoftonline.com", "www.office.com",
                     "onedrive.live.com", "teams.microsoft.com", "portal.azure.com",
                     "download.windowsupdate.com", "user.auth.xboxlive.com", "www.minecraft.net"):
            self.assertTrue(matches("Microsoft", host), host)
            self.assertEqual(matches("Game", host), host.endswith(("xboxlive.com", "minecraft.net")), host)
