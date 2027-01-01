# KI-Skill-Sicherheitsprüfer

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Prüfen Sie eine KI-Agenten-Skill, bevor Sie sie installieren.**

`skill-auditor` ist eine abhängigkeitsfreie Python-CLI, die ein Skill-Verzeichnis (`SKILL.md` plus mitgelieferte Skripte) statisch scannt und riskante Muster — Browser-Cookies lesen, `curl | sh`, Uploads nach außen — mit Schweregrad, Begründung und Behebung meldet. Sie führt den gescannten Code niemals aus.

## Installation

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Python 3.10 oder neuer erforderlich. Keine Drittanbieter-Abhängigkeiten. Es gibt auch eine [Online-Version](https://3141156041-create.github.io/agent-skill-auditor/) ohne Installation.

## Verwendung

```bash
skill-auditor --lang de path/to/skill   # Bericht auf Deutsch
skill-auditor path/to/skill             # lesbarer Bericht
skill-auditor --json path/to/skill      # maschinenlesbares JSON
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (GitHub Code Scanning)
skill-auditor --list-rules              # Erkennungsregeln auflisten
```

Der Bericht ist in 10 Sprachen verfügbar (`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`). Ohne `--lang` kommt die Sprache aus `SKILL_AUDITOR_LANG` / `LANG`, sonst Englisch. Regelnamen, Beschreibungen und Behebungen werden auf Englisch angezeigt.

Die vollständige Dokumentation steht in der [englischen README](README.md).
