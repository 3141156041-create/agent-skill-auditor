# agent-skill-auditor

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AI 에이전트 스킬을 설치하기 전에 먼저 감사하세요.**

`skill-auditor`는 의존성이 없는 Python CLI로, 스킬 디렉터리(`SKILL.md`와 포함 스크립트)를 정적으로 검사해 브라우저 쿠키 읽기, `curl | sh`, 외부 업로드 같은 위험한 패턴을 심각도·이유·수정 방법과 함께 보고합니다. 검사 대상 코드를 절대 실행하지 않습니다.

## 설치

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

Python 3.10 이상이 필요합니다. 서드파티 의존성은 없습니다. 설치 없이 쓰는 [온라인 버전](https://3141156041-create.github.io/agent-skill-auditor/)도 있습니다.

## 사용법

```bash
skill-auditor --lang ko path/to/skill   # 한국어 보고서
skill-auditor path/to/skill             # 사람이 읽는 보고서
skill-auditor --json path/to/skill      # 기계가 읽는 JSON
skill-auditor --sarif path/to/skill     # SARIF 2.1.0(GitHub 코드 스캐닝)
skill-auditor --list-rules              # 탐지 규칙 목록
```

보고서 언어는 10개(`zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`)를 지원합니다. `--lang`을 생략하면 환경 변수 `SKILL_AUDITOR_LANG` / `LANG`에서 판단하고, 없으면 영어가 기본입니다. 규칙 이름·설명·수정 방법은 영어로 표시됩니다.

전체 문서는 [영어 README](README.md)를 참고하세요.
