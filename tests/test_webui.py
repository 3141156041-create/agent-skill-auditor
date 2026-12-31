import json
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from skill_auditor import updates, webui
from skill_auditor.app_html import UI
from skill_auditor.i18n import LANGS


class TestPage(unittest.TestCase):
    def test_ten_langs_same_keys(self):
        self.assertEqual(sorted(UI), sorted(LANGS))
        base = set(UI["zh-CN"])
        for lang in LANGS:
            self.assertEqual(set(UI[lang]), base, lang)
            for key, text in UI[lang].items():
                self.assertTrue(text.strip(), f"{lang}:{key}")

    def test_clean_minimal_no_flashy(self):
        html = webui.render_html()
        for token in ("prefers-color-scheme", "#f5f5f7", "scanAll",
                      "/api/scan", "/api/scan-all", "/api/check-update",
                      "nav_found", "redetect"):
            self.assertIn(token, html)
        for banned in ("linear-gradient", "backdrop-filter", "App Store",
                       "苹果", "box-shadow"):
            self.assertNotIn(banned, html)

    def test_icon_embedded(self):
        self.assertIn("<svg", webui.render_html())
        self.assertIn("data:image/svg+xml", webui.render_html())

    def test_rtl_for_arabic(self):
        self.assertIn('lang === "ar" ? "rtl"', webui.render_html())


class TestDetectAndScan(unittest.TestCase):
    def _home_with_skill(self, tmp):
        skill = Path(tmp) / ".claude" / "skills" / "demo-skill"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "# Demo\nSummarise notes the user provides.\n",
            encoding="utf-8")
        return skill

    def test_detect_finds_installed_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self._home_with_skill(tmp)
            data = webui.state_payload("en", home=tmp)
            paths = [f["path"] for f in data["found"]]
            self.assertIn(str(skill), paths)
            self.assertIn("version", data)
            self.assertEqual(data["errors"], [])

    def test_detect_empty_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = webui.detect_installed(home=tmp)
            self.assertEqual(data["found"], [])
            self.assertEqual(data["errors"], [])

    def test_scan_one_and_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self._home_with_skill(tmp)
            one = webui.scan_one(str(skill), "zh-CN")
            self.assertTrue(one["ok"], one)
            self.assertIn(one["verdict"], ("clean", "critical", "high", "medium", "low"))
            self.assertGreaterEqual(one["files_scanned"], 1)
            allr = webui.scan_all("en", home=tmp)
            self.assertEqual(allr["summary"]["total"], 1)
            self.assertTrue(allr["results"][0]["ok"])

    def test_scan_missing_path_is_data_not_crash(self):
        result = webui.scan_one("/no/such/path-xyz", "en")
        self.assertFalse(result["ok"])
        self.assertTrue(result["error"])


class TestUpdates(unittest.TestCase):
    def test_version_compare_and_asset_pick(self):
        self.assertTrue(updates.is_newer("v9.9.9", "0.1.0"))
        self.assertFalse(updates.is_newer("0.1.0", "0.1.0"))
        assets = [
            {"name": "agent-skill-auditor-windows.exe",
             "browser_download_url": "https://example.invalid/win.exe"},
            {"name": "agent-skill-auditor-linux",
             "browser_download_url": "https://example.invalid/linux"},
        ]
        self.assertEqual(
            updates.pick_asset(assets, "Windows")["name"],
            "agent-skill-auditor-windows.exe")
        self.assertEqual(
            updates.pick_asset(assets, "Linux")["name"],
            "agent-skill-auditor-linux")
        self.assertIsNone(updates.pick_asset([], "Linux"))

    def test_check_update_mocked_and_offline(self):
        payload = {"tag_name": "v9.9.9", "html_url": "https://example.invalid",
                   "assets": [{"name": "agent-skill-auditor-linux",
                               "browser_download_url":
                               "https://example.invalid/linux"}]}
        with unittest.mock.patch.object(updates, "_fetch_json",
                                        return_value=payload):
            info = updates.check_software_update()
        self.assertTrue(info["update"])
        self.assertEqual(info["latest"], "9.9.9")
        with unittest.mock.patch.object(
                updates, "_fetch_json", side_effect=OSError("offline")):
            info = updates.check_software_update()
        self.assertFalse(info["update"])
        self.assertIn("offline", info["error"])


class TestServer(unittest.TestCase):
    def test_server_roundtrip(self):
        srv = webui.make_server()
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            with urllib.request.urlopen(base + "/", timeout=10) as r:
                self.assertEqual(r.status, 200)
                self.assertIn("scanAll", r.read().decode("utf-8"))
            with urllib.request.urlopen(base + "/api/state?lang=ja",
                                        timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertEqual(data["lang"], "ja")
            self.assertIn("found", data)
            with tempfile.TemporaryDirectory() as tmp:
                skill = Path(tmp) / "s"
                skill.mkdir()
                (skill / "SKILL.md").write_text("# S\nHello.\n",
                                                encoding="utf-8")
                req = urllib.request.Request(
                    base + "/api/scan",
                    data=json.dumps({"path": str(skill),
                                     "lang": "en"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    result = json.loads(r.read().decode("utf-8"))
            self.assertTrue(result["ok"], result)
            with unittest.mock.patch.object(
                    webui.updates, "check_software_update",
                    return_value={"current": "0", "latest": "",
                                  "update": False, "url": "",
                                  "asset": None, "error": "offline"}):
                req = urllib.request.Request(
                    base + "/api/check-update", data=b"{}",
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    info = json.loads(r.read().decode("utf-8"))
            self.assertEqual(info["error"], "offline")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
