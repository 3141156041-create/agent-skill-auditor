# Аудитор безопасности навыков ИИ

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Проверьте навык ИИ-агента перед установкой.**

`skill-auditor` — CLI на Python без зависимостей, которая статически сканирует каталог навыка (`SKILL.md` и прилагаемые скрипты) и отмечает рискованные шаблоны — чтение cookie браузера, `curl | sh`, отправку данных наружу — с указанием серьёзности, причины и исправления. Она никогда не выполняет сканируемый код.

## Установка

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Требуется Python 3.10 или новее. Сторонних зависимостей нет. Есть также [онлайн-версия](https://3141156041-create.github.io/agent-skill-auditor/) без установки.

## Использование

```bash
skill-auditor --lang ru path/to/skill   # отчёт на русском
skill-auditor path/to/skill             # читаемый отчёт
skill-auditor --json path/to/skill      # машиночитаемый JSON
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (сканирование кода GitHub)
skill-auditor --list-rules              # показать правила обнаружения
```

Отчёт доступен на 10 языках (`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`). Без `--lang` язык берётся из `SKILL_AUDITOR_LANG` / `LANG`, иначе английский. Названия правил, описания и исправления показаны на английском.

Полная документация — в [английском README](README.md).
