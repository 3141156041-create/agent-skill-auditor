# agent-skill-auditor

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AIエージェントスキルを、インストール前に監査しましょう。**

`skill-auditor` は依存関係ゼロの Python CLI で、スキルディレクトリ（`SKILL.md` と付属スクリプト）を静的にスキャンし、ブラウザ cookie の読み取り、`curl | sh`、外部へのアップロードなどの危険なパターンを、深刻度・理由・修正方法とともに報告します。スキャン対象のコードを実行することは決してありません。

## インストール

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Python 3.10 以上が必要です。サードパーティ依存はありません。インストール不要の[オンライン版](https://3141156041-create.github.io/agent-skill-auditor/)もあります。

## 使い方

```bash
skill-auditor --lang ja path/to/skill   # 日本語レポート
skill-auditor path/to/skill             # 人間可読なレポート
skill-auditor --json path/to/skill      # 機械可読な JSON
skill-auditor --sarif path/to/skill     # SARIF 2.1.0（GitHub コードスキャニング）
skill-auditor --list-rules              # 検出ルール一覧
```

レポート言語は 10 言語（`zh-CN`、`en`、`ja`、`ko`、`es`、`fr`、`de`、`pt`、`ru`、`ar`）に対応しています。`--lang` を省略すると環境変数 `SKILL_AUDITOR_LANG` / `LANG` から判定し、なければ英語になります。ルール名・説明・修正方法は英語で表示されます。

完全なドキュメントは[英語版 README](README.md)をご覧ください。
