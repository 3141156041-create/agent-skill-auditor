# Auditeur de sécurité des compétences IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Auditez une compétence d'agent IA avant de l'installer.**

`skill-auditor` est une CLI Python sans dépendances qui analyse statiquement un répertoire de compétence (`SKILL.md` et scripts inclus) et signale les motifs risqués — lecture des cookies du navigateur, `curl | sh`, envois vers l'extérieur — avec leur gravité, la raison et la correction. Elle n'exécute jamais le code analysé.

## Installation

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Python 3.10 ou supérieur requis. Aucune dépendance tierce. Une [version en ligne](https://3141156041-create.github.io/agent-skill-auditor/) sans installation est aussi disponible.

## Utilisation

```bash
skill-auditor --lang fr path/to/skill   # rapport en français
skill-auditor path/to/skill             # rapport lisible
skill-auditor --json path/to/skill      # JSON lisible par machine
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (analyse de code GitHub)
skill-auditor --list-rules              # lister les règles de détection
```

Le rapport existe en 10 langues (`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`). Sans `--lang`, la langue vient de `SKILL_AUDITOR_LANG` / `LANG`, sinon l'anglais. Les noms, descriptions et corrections des règles sont affichés en anglais.

Voir le [README complet en anglais](README.md) pour la documentation complète.
