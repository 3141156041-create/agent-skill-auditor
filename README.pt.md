# Auditor de segurança de habilidades IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Audite uma skill de agente de IA antes de instalá-la.**

`skill-auditor` é uma CLI em Python sem dependências que analisa estaticamente um diretório de skill (`SKILL.md` e scripts incluídos) e sinaliza padrões arriscados — leitura de cookies do navegador, `curl | sh`, envios para fora — com gravidade, motivo e correção. Nunca executa o código analisado.

## Instalação

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Requer Python 3.10 ou superior. Sem dependências de terceiros. Também há uma [versão online](https://3141156041-create.github.io/agent-skill-auditor/) que não precisa de instalação.

## Uso

```bash
skill-auditor --lang pt path/to/skill   # relatório em português
skill-auditor path/to/skill             # relatório legível
skill-auditor --json path/to/skill      # JSON legível por máquina
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (varredura de código do GitHub)
skill-auditor --list-rules              # listar as regras de detecção
```

O relatório está disponível em 10 idiomas (`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`). Sem `--lang`, o idioma vem de `SKILL_AUDITOR_LANG` / `LANG` e, caso contrário, é inglês. Nomes, descrições e correções das regras são exibidos em inglês.

Veja o [README completo em inglês](README.md) para a documentação completa.
