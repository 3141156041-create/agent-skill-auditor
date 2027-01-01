# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""Clean minimal desktop window: auto-detect, one-click audit.

Zero dependencies. Serves the single-file page on 127.0.0.1 and opens it
like a native app (pywebview if installed, else Edge/Chrome ``--app``
window, else default browser). Detection and scanning are read-only and
local; the only network use is the optional update check. The page
pings the local server; when the window closes the pings stop and this
process exits, so a windowed exe never lingers invisibly.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__, updates
from .app_html import HTML, UI
from .i18n import LANGS, normalize_lang
from .scanner import scan

try:
    from .i18n import detect_lang as _detect_lang
except ImportError:  # pragma: no cover - depends on package
    _detect_lang = None

TITLE = "Skill Auditor"
APP_KIND = "auditor"
DEFAULT_LANG = "zh-CN"

# Common install locations, checked read-only on open. "{APPDATA}" and
# "{CONFIG}" expand to the per-user config roots of this system.
_CANDIDATES = [
    ('.claude/skills', 'skill', 'Claude'),
    ('.codex/skills', 'skill', 'Codex'),
    ('.cursor/skills', 'skill', 'Cursor'),
    ('.agents/skills', 'skill', 'Agents'),
    ('.continue/skills', 'skill', 'Continue'),
    ('.gemini/skills', 'skill', 'Gemini'),
    ('.windsurf/skills', 'skill', 'Windsurf'),
    ('.copilot/skills', 'skill', 'Copilot'),
    ('{CONFIG}/agent-skills', 'skill', 'Config'),
]

_FALLBACK_ICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
    '<rect width="1024" height="1024" rx="228" fill="#4f46e5"/>'
    '<path d="M512 210 L760 300 V520 C760 690 650 800 512 860 '
    'C374 800 264 690 264 520 V300 Z" fill="none" stroke="#fff" '
    'stroke-width="58" stroke-linejoin="round"/>'
    '<path d="M400 520 L485 605 L640 440" fill="none" stroke="#fff" '
    'stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


def _icon_svg():
    """The shipped assets/icon.svg when reachable, else a plain mark."""
    roots = [Path(__file__).resolve().parents[2], Path.cwd()]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.insert(0, Path(meipass))
    for root in roots:
        try:
            text = (root / "assets" / "icon.svg").read_text(
                encoding="utf-8").strip()
        except OSError:
            continue
        if text.startswith("<svg") and "</svg>" in text:
            return text
    return _FALLBACK_ICON


_ICON_SVG = _icon_svg()


def _norm(lang):
    try:
        value = normalize_lang(lang)
    except Exception:
        value = None
    return value if value in LANGS else DEFAULT_LANG


def detect_lang():
    if _detect_lang is not None:
        try:
            return _norm(_detect_lang())
        except Exception:
            pass
    for var in ("LANG", "LC_ALL", "LANGUAGE"):
        if os.environ.get(var):
            return _norm(os.environ[var])
    return DEFAULT_LANG


def render_html(lang=DEFAULT_LANG):
    ui = json.dumps(UI, ensure_ascii=False).replace("</", "<\\/")
    return (HTML.replace("__UI_JSON__", ui)
                .replace("__ICON_SVG__", _ICON_SVG)
                .replace("__ICON_URI__",
                         urllib.parse.quote(_ICON_SVG, safe=""))
                .replace("__DEFAULT_LANG__", _norm(lang)))


def _config_root(home):
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
    if sys.platform == "darwin":
        return home / "Library" / "Application Support"
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")


def _expand(rel, home):
    if rel.startswith("{APPDATA}/"):
        base = Path(os.environ.get("APPDATA") or home)
        return base / rel[len("{APPDATA}/"):]
    if rel.startswith("{CONFIG}/"):
        return _config_root(home) / rel[len("{CONFIG}/"):]
    return home / rel


def detect_installed(home=None):
    """Find existing skill/config locations. Read-only; every failure
    is reported in ``errors`` instead of being silently skipped."""
    home = Path(home) if home else Path.home()
    found, errors, seen = [], [], set()
    for rel, kind, source in _CANDIDATES:
        path = _expand(rel, home)
        try:
            exists = path.exists()
        except OSError as exc:
            errors.append({"path": str(path), "error": str(exc)})
            continue
        if not exists:
            continue
        items = []
        if kind == "skill" and path.is_dir():
            try:
                children = sorted(p for p in path.iterdir() if p.is_dir())
            except OSError as exc:
                errors.append({"path": str(path), "error": str(exc)})
                children = []
            items = [p for p in children if (p / "SKILL.md").is_file()]
        for item in items or [path]:
            key = str(item)
            if key in seen or len(found) >= 200:
                continue
            seen.add(key)
            found.append({"name": item.name, "path": key,
                          "kind": kind if item == path else "skill",
                          "source": source})
    return {"found": found, "errors": errors}


def state_payload(lang=DEFAULT_LANG, refresh=False, home=None):
    detected = detect_installed(home=home)
    return {"lang": _norm(lang), "version": __version__,
            "found": detected["found"], "errors": detected["errors"]}


def scan_one(path, lang=DEFAULT_LANG):
    """Scan one path; failures come back as data, never an exception."""
    lang = _norm(lang)
    target = str(path or "").strip()
    name = Path(target).name or target
    if not target:
        return {"ok": False, "name": name, "path": target,
                "error": "empty path"}
    expanded = os.path.expandvars(os.path.expanduser(target))
    try:
        if APP_KIND == "guard":
            data = scan(expanded).to_dict(lang)
            findings = [{"severity": f["severity"], "title": f["title"],
                         "path": f["path"], "line": f["line"],
                         "snippet": f["snippet"], "why": f["why"],
                         "fix": f["fix"]} for f in data["findings"]]
            permissions = [{"text": p["plain_language"],
                            "detail": " · ".join(
                                x for x in (p["detail"], p["origin"]) if x)}
                           for p in data["permissions"]]
            checklist = [c["instruction"]
                         for c in data["disable_checklist"]]
            return {"ok": True, "name": name, "path": target,
                    "verdict": data["verdict"], "score": data["score"],
                    "grade": data["grade"],
                    "files_scanned": data["files_scanned"],
                    "counts": data["counts"], "findings": findings,
                    "permissions": permissions, "checklist": checklist}
        data = scan(expanded).to_dict()
        findings = [{"severity": f["severity"], "title": f["rule_name"],
                     "path": f["path"], "line": f["line"],
                     "snippet": f["snippet"], "why": f["description"],
                     "fix": f["remediation"]} for f in data["findings"]]
        return {"ok": True, "name": name, "path": target,
                "verdict": data["max_severity"] or "clean", "score": None,
                "files_scanned": data["files_scanned"],
                "counts": data["counts"], "findings": findings,
                "permissions": [], "checklist": []}
    except Exception as exc:
        return {"ok": False, "name": name, "path": target,
                "error": str(exc)}


def scan_all(lang=DEFAULT_LANG, home=None):
    detected = detect_installed(home=home)
    results = [scan_one(item["path"], lang) for item in detected["found"]]
    summary = {"total": len(results)}
    for result in results:
        key = result["verdict"] if result["ok"] else "error"
        summary[key] = summary.get(key, 0) + 1
    return {"results": results, "summary": summary,
            "errors": detected["errors"]}


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    last_ping = 0.0


def make_server(port=0, lang=DEFAULT_LANG):
    html = render_html(lang).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, body, ctype="application/json", status=200):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            self.server.last_ping = time.time()
            if parsed.path == "/__ping":
                return self._send(b"ok", "text/plain")
            if parsed.path in ("/", "/index.html"):
                return self._send(html, "text/html; charset=utf-8")
            if parsed.path == "/api/state":
                lang_q = (qs.get("lang") or [DEFAULT_LANG])[0]
                refresh = (qs.get("refresh") or ["0"])[0] == "1"
                return self._send(state_payload(lang_q, refresh=refresh))
            return self._send({"error": "not found"}, status=404)

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            self.server.last_ping = time.time()
            try:
                length = int(self.headers.get("Content-Length") or 0)
                data = json.loads(self.rfile.read(length) or b"{}")
            except Exception:
                return self._send({"error": "bad json"}, status=400)
            try:
                if parsed.path == "/api/scan":
                    return self._send(scan_one(
                        data.get("path"), data.get("lang", DEFAULT_LANG)))
                if parsed.path == "/api/scan-all":
                    return self._send(scan_all(
                        data.get("lang", DEFAULT_LANG)))
                if parsed.path == "/api/check-update":
                    return self._send(updates.check_software_update())
                if parsed.path == "/api/download-update":
                    info = updates.check_software_update()
                    if not info["asset"]:
                        return self._send(
                            {"error": info["error"] or "no asset"},
                            status=400)
                    path = updates.download_update(info["asset"])
                    updates.open_path(os.path.dirname(path))
                    return self._send({"ok": True, "path": path,
                                       "latest": info["latest"]})
            except Exception as exc:
                return self._send({"error": str(exc)}, status=500)
            return self._send({"error": "not found"}, status=404)

        def log_message(self, *args):
            pass

    srv = _Server(("127.0.0.1", port), Handler)
    srv.last_ping = time.time()
    return srv


def _browser_candidates():
    names = []
    if sys.platform.startswith("win"):
        roots = [os.environ.get("ProgramFiles(x86)", ""),
                 os.environ.get("ProgramFiles", ""),
                 os.environ.get("LOCALAPPDATA", "")]
        for root in roots:
            if root:
                names += [os.path.join(
                    root, r"Microsoft\Edge\Application\msedge.exe"),
                    os.path.join(
                        root, r"Google\Chrome\Application\chrome.exe")]
        names += ["msedge", "chrome"]
    elif sys.platform == "darwin":
        names += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "microsoft-edge", "google-chrome"]
    else:
        names += ["microsoft-edge", "google-chrome", "google-chrome-stable",
                  "chromium", "chromium-browser", "brave-browser"]
    found = []
    for n in names:
        path = n if os.path.isfile(n) else shutil.which(n)
        if path and path not in found:
            found.append(path)
    return found


def _open_app_window(url):
    for exe in _browser_candidates():
        profile = Path.home() / ".cache" / "agent-skill-auditor" / "browser-profile"
        try:
            profile.mkdir(parents=True, exist_ok=True)
            kwargs = {"stdout": subprocess.DEVNULL,
                      "stderr": subprocess.DEVNULL,
                      "stdin": subprocess.DEVNULL}
            if os.name == "nt":
                kwargs["creationflags"] = getattr(
                    subprocess, "CREATE_NO_WINDOW", 0)
            return subprocess.Popen(
                [exe, f"--app={url}", "--window-size=1180,800",
                 f"--user-data-dir={profile}", "--no-first-run",
                 "--disable-extensions"], **kwargs)
        except Exception:
            continue
    return None


def main(argv=None):
    lang = detect_lang()
    srv = make_server(lang=lang)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        try:
            import webview  # optional: true native window when available
            webview.create_window(TITLE, url, width=1180, height=800,
                                  min_size=(860, 560))
            webview.start()
            return 0
        except ImportError:
            pass
        proc = _open_app_window(url)
        if proc is None:
            # 没有 Edge/Chrome 时不要跳默认浏览器页签: 抛错让入口
            # 打开 Tk 原生窗口兜底 (pack_entry 已处理)。
            raise RuntimeError("no Edge/Chrome app-window browser found")
        # 等窗口心跳: 冷启动/杀毒扫描时浏览器可能 >20s 才打开页面,
        # 首个心跳前给 120s; Edge/Chrome 把 --app 转发给已运行的
        # 同 profile 进程时启动器会立刻退出, 不能据此关服务器,
        # 否则刚打开的窗口就断连。心跳停 20s 才判定窗口已关。
        started = time.time()
        first_ping = srv.last_ping
        proc_exited_at = None
        while True:
            time.sleep(1)
            now = time.time()
            seen_ping = srv.last_ping > first_ping
            if proc.poll() is not None and proc_exited_at is None:
                proc_exited_at = now
            if seen_ping and now - srv.last_ping > 20:
                break
            if not seen_ping and proc_exited_at is not None \
                    and now - proc_exited_at > 15:
                break
            if not seen_ping and now - started > 120:
                break
        return 0
    finally:
        srv.shutdown()
        srv.server_close()


def self_test():
    """Headless smoke test: page renders, APIs answer; no GUI."""
    html = render_html()
    for token in ("nav_found", "scanAll", "/api/scan", "/api/scan-all",
                  "/api/check-update", "redetect", "prefers-color-scheme",
                  "#f5f5f7"):
        assert token in html, token
    with tempfile.TemporaryDirectory() as tmp:
        skill = Path(tmp) / "demo-skill"
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            "# Demo\nSummarise notes the user provides.\n",
            encoding="utf-8")
        result = scan_one(str(skill), "en")
        assert result["ok"] and result["files_scanned"] >= 1, result
    srv = make_server()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        with urllib.request.urlopen(base + "/", timeout=10) as resp:
            assert resp.status == 200
            assert TITLE.split()[0] in resp.read().decode("utf-8")
        with urllib.request.urlopen(base + "/api/state?lang=en",
                                    timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        assert "found" in data and "version" in data
    finally:
        srv.shutdown()
        srv.server_close()
    print("self-test ok: window page + state + scan served")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    raise SystemExit(main())
