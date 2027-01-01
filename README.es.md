# Auditor de seguridad de habilidades IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Audita una habilidad de agente de IA antes de instalarla.**

`skill-auditor` es una CLI de Python sin dependencias que analiza estáticamente un directorio de habilidad (`SKILL.md` y los scripts incluidos) y señala patrones riesgosos —lectura de cookies del navegador, `curl | sh`, subidas a servidores externos— con su gravedad, el motivo y cómo corregirlo. Nunca ejecuta el código que analiza.

## Instalación

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Requiere Python 3.10 o superior. Sin dependencias de terceros. También hay una [versión en línea](https://3141156041-create.github.io/agent-skill-auditor/) que no necesita instalación.

## Uso

```bash
skill-auditor --lang es path/to/skill   # informe en español
skill-auditor path/to/skill             # informe legible
skill-auditor --json path/to/skill      # JSON legible por máquinas
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (escaneo de código de GitHub)
skill-auditor --list-rules              # listar las reglas de detección
```

El informe está disponible en 10 idiomas (`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`). Sin `--lang`, el idioma se toma de `SKILL_AUDITOR_LANG` / `LANG` y, si no, es inglés. Los nombres, descripciones y correcciones de las reglas se muestran en inglés.

Consulta el [README completo en inglés](README.md) para la documentación completa.
