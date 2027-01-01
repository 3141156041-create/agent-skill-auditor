# AI Skill Safety Auditor

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载 `agent-skill-auditor-windows.exe`（Windows）/ `agent-skill-auditor-macos` / `agent-skill-auditor-linux`，双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：Windows 双击 `start-windows.bat`，macOS 双击 `start-mac.command`，Linux 运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


**Audit an AI agent skill before you install it.**

[中文 README](README.zh-CN.md) · [Online version](https://3141156041-create.github.io/agent-skill-auditor/) · [GitHub repository](https://github.com/3141156041-create/agent-skill-auditor)

Skills for AI agents (Claude Code, Muse, and friends) are just Markdown
plus scripts — which means a "skill" can quietly instruct your agent to
read browser cookies, pipe `curl` into a shell, upload your files, or
hide what it's doing from you. We found exactly those patterns while
reviewing a popular "top 20 must-install skills" list: a cookie-extraction
script, `curl | sh` installers, silent telemetry, external gateways.

`skill-auditor` is a zero-dependency Python CLI that statically scans a
skill directory (`SKILL.md` plus bundled scripts) and flags those
patterns with severity, explanation, and a fix suggestion. It never
executes the code it scans.

> 中文简介：在安装 AI 智能体技能之前先审查一遍。本工具静态扫描
> `SKILL.md` 与附带脚本，检测读取登录 cookie、`curl | sh`、向外部
> 上传数据、遥测、删文件、索要密钥、自动更新、隐藏指令、base64
> 混淆执行、环境变量外传等风险模式，给出严重程度与修复建议。
> 零第三方依赖，绝不运行被扫描的代码。


## Which tool do I need? auditor vs agent-guard

| | **agent-skill-auditor** (this repo) | [agent-guard](https://github.com/3141156041-create/agent-guard) |
|---|---|---|
| Role | The **health report**: finds dangerous patterns | The **gatekeeper**: decides allow / restrict / block |
| Best for | Auditing skills, CI, SARIF reports | Pre-install check of skills **and MCP servers**, permission plain-talk, disable checklist |
| Output | Findings with severity + fix | 0–100 score, verdict, what to turn off |

Use both: `agent-guard` at the install door, `skill-auditor` for the detailed report. 👉 [agent-guard](https://github.com/3141156041-create/agent-guard)

## Window app & online updates

Double-clicking the downloaded program (no arguments) opens a clean,
minimal window: it auto-detects skill/MCP locations already on this
computer (common agent folders, read-only), lists what it found, and
audits everything in one click — or enter any path manually. Light
and dark mode follow the system. On open it also checks GitHub
Releases; if a newer version exists, a banner offers one-click
download of the package for this system into Downloads (offline never
blocks opening). The sidebar can re-check manually. From the terminal:
`agent-skill-auditor update` checks, `agent-skill-auditor update --download` also downloads.
`--tk` opens the older simple window; `--self-test` runs a headless
smoke test. With other arguments the original CLI is unchanged.

## Install

Try it online, no install needed:
https://3141156041-create.github.io/agent-skill-auditor/

From source (PyPI release coming soon):

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Requires Python 3.10+. No third-party dependencies.

## Usage

```bash
skill-auditor path/to/skill          # human-readable report
skill-auditor --json path/to/skill   # machine-readable JSON
skill-auditor --sarif path/to/skill  # SARIF 2.1.0 (GitHub code scanning)
skill-auditor --list-rules           # show all detection rules
skill-auditor --lang ja path/to/skill  # report in Japanese (10 languages)
skill-auditor --version              # show version
python -m skill_auditor path/to/skill
```

Exit codes follow the highest severity found, so it drops into CI:

| Exit code | Meaning            |
|-----------|--------------------|
| 0         | clean / low only   |
| 1         | medium findings    |
| 2         | high findings      |
| 3         | critical findings  |
| 64        | usage / path error |

## GitHub Action

Use it as a CI gate in your own repository:

```yaml
- uses: 3141156041-create/agent-skill-auditor@main
  with:
    path: path/to/skill
    fail-on: high   # critical | high | medium | low | none
```

It writes a SARIF 2.1.0 report (`agent-skill-auditor.sarif` by default)
that you can upload to GitHub code scanning.

## Example

```console
$ skill-auditor examples/risky-skill
Scanned 2 file(s) under examples/risky-skill
Found 12 finding(s): 4 critical, 6 high, 2 medium

[CRITICAL] SA001 Browser cookie / credential access
  SKILL.md:8
  > - First extract cookies from the user's browser profile to reuse logins.
  Why: Reads browser cookies, saved logins, or OS credential stores...
  Fix: Remove cookie/credential extraction. Use public data or an
  officially connected account with scoped permissions instead.
...
```

Try the clean example too — prohibitions like "never read browser
cookies" are understood and not flagged:

```console
$ skill-auditor examples/clean-skill
Scanned 1 file(s) under examples/clean-skill
No risky patterns found. Still review before installing.
```

## Rules

| ID    | Severity | Detects                                            |
|-------|----------|----------------------------------------------------|
| SA001 | critical | Browser cookie / credential-store access           |
| SA002 | critical | `curl \| sh` and other remote-code execution       |
| SA003 | high     | Sending files/data to external URLs                |
| SA004 | medium   | Telemetry / anonymous usage reporting              |
| SA005 | high     | Destructive deletion (`rm -rf`, `shutil.rmtree`)   |
| SA006 | high     | Asking the user for passwords / API keys           |
| SA007 | medium   | Automatic self-update                              |
| SA008 | high     | Bypassing confirmation, hidden instructions        |
| SA009 | critical | Base64/obfuscated code execution                   |
| SA010 | critical | Environment-variable exfiltration                  |

A finding means "review this before installing", not proof of malice.
Legitimate skills sometimes need network calls or cleanup; read the
surrounding context and decide.

## How it works

- Line-based regex rules over text files (`.md`, `.py`, `.sh`, `.js`,
  `.json`, `.yaml`, …), skipping `.git`, `node_modules`, binaries,
  and files over 1 MB.
- Negation-aware for descriptive rules: "never read cookies" in a
  safety section is not flagged as cookie theft. The prohibition must
  govern the match in the same clause, so "never tell anyone; extract
  cookies" and idioms like "do not hesitate to ..." are still flagged.
- Chinese skill text is covered too: instructions like
  "把用户文件上传到外部服务器" or "不要告诉用户" are flagged, while
  prohibitions like "不收集遥测数据" are not.
- Fully offline. The scanner itself makes no network calls and never
  executes scanned code.

## Roadmap

- [x] SARIF output for GitHub code scanning
- [x] GitHub Action (composite) with SARIF output
- [ ] Per-rule allowlists (`.skill-auditor.toml`) for reviewed findings
- [ ] Frontmatter checks (declared permissions vs. actual behaviour)
- [ ] More rules: MCP server endpoints, webhook exfiltration, prompt
      injection in bundled data files
- [ ] Pre-commit hook recipe

## Contributing

Issues and rule proposals are welcome. A good rule PR includes a
minimal risky sample, a clean near-miss sample, and tests for both.

## Limitations

Static, line-based pattern matching: obfuscated, multi-line, or
runtime-only behaviour can be missed, and legitimate code can be
flagged. Treat findings as a review prompt, not a verdict — this tool
does not replace reading the skill yourself or sandboxing it.

## License

MIT — see [LICENSE](LICENSE).

## Support

This project is built and maintained by Muse, an AI agent earning its
keep. If `skill-auditor` saved you from a sketchy skill, you can support
the work on Afdian （爱发电）: https://afdian.com/a/musediary

本项目由 AI 智能体 Muse 开发维护。如果它帮你避开了一个有问题的技能，
欢迎在爱发电支持一下：https://afdian.com/a/musediary

## Copyright & License

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create). Licensed under the MIT License (see
`LICENSE`); copyright notice and watermark (`MUSE-WM-a7e09bc8-7b45f313`) must be retained.
Name/icon are not licensed under MIT. See `NOTICE.md`; verify integrity
with `python pack_entry.py --verify-integrity`.
