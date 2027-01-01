# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""Internationalisation for the human-readable report and CLI help.

Ten languages are supported.  Rule names, descriptions and remediations
live in :mod:`skill_auditor.rules` as English data and stay English;
everything around them (labels, summaries, help text) is localised here.

Language selection, highest priority first:

1. an explicit ``--lang`` flag on the command line,
2. the ``SKILL_AUDITOR_LANG`` environment variable,
3. ``LC_ALL``, then ``LANG`` (POSIX locale variables),
4. English.
"""
from __future__ import annotations

import os
from collections.abc import Mapping

#: Supported language codes, in display order.
LANGS: tuple[str, ...] = (
    "zh-CN",  # 简体中文
    "en",     # English
    "ja",     # 日本語
    "ko",     # 한국어
    "es",     # Español
    "fr",     # Français
    "de",     # Deutsch
    "pt",     # Português
    "ru",     # Русский
    "ar",     # العربية
)

DEFAULT_LANG = "en"

# Primary-subtag / alias -> canonical code in LANGS.
_ALIASES: dict[str, str] = {
    "zh": "zh-CN",
    "cn": "zh-CN",
    "chinese": "zh-CN",
    "en": "en",
    "english": "en",
    "ja": "ja",
    "jp": "ja",
    "japanese": "ja",
    "ko": "ko",
    "kr": "ko",
    "korean": "ko",
    "es": "es",
    "spanish": "es",
    "fr": "fr",
    "french": "fr",
    "de": "de",
    "german": "de",
    "pt": "pt",
    "portuguese": "pt",
    "ru": "ru",
    "russian": "ru",
    "ar": "ar",
    "arabic": "ar",
    # POSIX default locales mean "no localisation".
    "c": "en",
    "posix": "en",
}

#: Extra spellings accepted by ``--lang`` on top of the canonical codes.
LANG_ALIASES: tuple[str, ...] = tuple(
    alias
    for alias in _ALIASES
    if alias not in LANGS and alias not in ("c", "posix")
)


def normalize_lang(value: str | None) -> str | None:
    """Return the canonical code in :data:`LANGS` for *value*, or ``None``.

    Accepts aliases (``zh``, ``jp``, ``kr`` ...), region variants
    (``en-US``, ``pt_BR``, ``zh-TW``) and POSIX locale strings
    (``en_US.UTF-8``, ``ja_JP.UTF-8@modifier``).  Unknown or empty
    values return ``None`` so callers can fall back.
    """
    if not value:
        return None
    text = value.strip().lower()
    if not text:
        return None
    # Drop encoding (".UTF-8") and modifier ("@euro") parts.
    text = text.split(".", 1)[0].split("@", 1)[0]
    text = text.replace("_", "-")
    if text in _ALIASES:
        return _ALIASES[text]
    primary = text.split("-", 1)[0]
    return _ALIASES.get(primary)


#: App display name per language, in LANGS order (brand name shown in
#: the window title / sidebar; switches with the UI language).
APP_NAMES = (
    'AI技能安全审计',
    'AI Skill Safety Auditor',
    'AIスキル安全監査',
    'AI 스킬 안전 감사',
    'Auditor de seguridad de habilidades IA',
    'Auditeur de sécurité des compétences IA',
    'KI-Skill-Sicherheitsprüfer',
    'Auditor de segurança de habilidades IA',
    'Аудитор безопасности навыков ИИ',
    'مدقق أمان مهارات الذكاء الاصطناعي',
)


def app_name(lang: str | None = None) -> str:
    """Display name of the app in *lang* (unknown -> fallback language)."""
    code = normalize_lang(lang) or DEFAULT_LANG
    return APP_NAMES[LANGS.index(code)]


def detect_lang(env: Mapping[str, str] | None = None) -> str:
    """Detect the report language from the environment.

    Checks ``SKILL_AUDITOR_LANG``, then ``LC_ALL``, then ``LANG``;
    unrecognised values are skipped.  Defaults to English, so with no
    locale variables set the historical English output is preserved.
    """
    environ = os.environ if env is None else env
    for name in ("SKILL_AUDITOR_LANG", "LC_ALL", "LANG"):
        lang = normalize_lang(environ.get(name))
        if lang is not None:
            return lang
    return DEFAULT_LANG


# Translation table.  Every language must define exactly the same keys
# as English; ``t()`` falls back to English for anything missing.
TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "scanned": "Scanned {count} file(s) under {root}",
        "no_risks": "No risky patterns found. Still review before installing.",
        "found": "Found {count} finding(s): {summary}",
        "why": "Why",
        "fix": "Fix",
        "footer": (
            "A finding means 'review this before installing', not proof of "
            "malice. False positives happen; read the surrounding context."
        ),
        "rules_title": "Detection rules:",
        "rule_text_note": (
            "Note: rule names, descriptions, and fixes are shown in English."
        ),
        "severity_critical": "critical",
        "severity_high": "high",
        "severity_medium": "medium",
        "severity_low": "low",
        "label_critical": "CRITICAL",
        "label_high": "HIGH",
        "label_medium": "MEDIUM",
        "label_low": "LOW",
        "description": (
            "Audit an AI agent skill (SKILL.md plus bundled scripts) for "
            "risky patterns before installing it."
        ),
        "help_path": "Skill directory or file to scan",
        "help_json": "Output machine-readable JSON",
        "help_sarif": "Output SARIF 2.1.0 (e.g. for GitHub code scanning)",
        "help_list_rules": "List detection rules and exit",
        "help_lang": (
            "Report language: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(default: SKILL_AUDITOR_LANG/LANG, else en)"
        ),
        "help_help": "show this help message and exit",
        "help_version": "show program's version number and exit",
        "error_prefix": "error",
        "path_required": "path is required (or use --list-rules)",
        "usage": "usage",
        "options": "options",
        "positional_arguments": "positional arguments",
    },
    "zh-CN": {
        "scanned": "已扫描 {root} 下的 {count} 个文件",
        "no_risks": "未发现风险模式。安装前仍请人工审查。",
        "found": "发现 {count} 项问题：{summary}",
        "why": "原因",
        "fix": "修复",
        "footer": (
            "发现问题表示“安装前请先审查”，并不证明存在恶意。"
            "误报时有发生，请阅读上下文。"
        ),
        "rules_title": "检测规则：",
        "rule_text_note": "注：规则名称、说明与修复建议以英文显示。",
        "severity_critical": "严重",
        "severity_high": "高",
        "severity_medium": "中",
        "severity_low": "低",
        "label_critical": "严重",
        "label_high": "高",
        "label_medium": "中",
        "label_low": "低",
        "description": (
            "在安装 AI 智能体技能（SKILL.md 及附带脚本）之前，"
            "审查其中的风险模式。"
        ),
        "help_path": "要扫描的技能目录或文件",
        "help_json": "输出机器可读的 JSON",
        "help_sarif": "输出 SARIF 2.1.0（例如用于 GitHub 代码扫描）",
        "help_list_rules": "列出检测规则并退出",
        "help_lang": (
            "报告语言：zh-CN、en、ja、ko、es、fr、de、pt、ru、ar"
            "（默认读取 SKILL_AUDITOR_LANG/LANG，否则为 en）"
        ),
        "help_help": "显示此帮助信息并退出",
        "help_version": "显示程序版本号并退出",
        "error_prefix": "错误",
        "path_required": "需要提供路径（或使用 --list-rules）",
        "usage": "用法",
        "options": "选项",
        "positional_arguments": "位置参数",
    },
    "ja": {
        "scanned": "{root} 配下の {count} ファイルをスキャンしました",
        "no_risks": (
            "危険なパターンは見つかりませんでした。"
            "インストール前に必ず確認してください。"
        ),
        "found": "{count} 件の検出: {summary}",
        "why": "理由",
        "fix": "修正方法",
        "footer": (
            "検出は「インストール前に確認してください」という意味であり、"
            "悪意の証明ではありません。誤検出もあるため、文脈を確認してください。"
        ),
        "rules_title": "検出ルール:",
        "rule_text_note": "注: ルール名、説明、修正方法は英語で表示されます。",
        "severity_critical": "重大",
        "severity_high": "高",
        "severity_medium": "中",
        "severity_low": "低",
        "label_critical": "重大",
        "label_high": "高",
        "label_medium": "中",
        "label_low": "低",
        "description": (
            "AIエージェントスキル（SKILL.mdと付属スクリプト）を"
            "インストール前にスキャンし、危険なパターンを検出します。"
        ),
        "help_path": "スキャンするスキルのディレクトリまたはファイル",
        "help_json": "機械可読なJSONを出力",
        "help_sarif": "SARIF 2.1.0を出力（GitHubコードスキャニングなど）",
        "help_list_rules": "検出ルールを一覧表示して終了",
        "help_lang": (
            "レポートの言語: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar"
            "（デフォルト: SKILL_AUDITOR_LANG/LANG、なければ en）"
        ),
        "help_help": "このヘルプを表示して終了",
        "help_version": "プログラムのバージョンを表示して終了",
        "error_prefix": "エラー",
        "path_required": "パスが必要です（または --list-rules を使用）",
        "usage": "使用法",
        "options": "オプション",
        "positional_arguments": "位置引数",
    },
    "ko": {
        "scanned": "{root} 아래 파일 {count}개를 검사했습니다",
        "no_risks": "위험한 패턴이 발견되지 않았습니다. 설치 전에 그래도 검토하세요.",
        "found": "{count}건의 발견: {summary}",
        "why": "이유",
        "fix": "수정 방법",
        "footer": (
            "발견은 '설치 전에 검토하세요'라는 뜻이지 악의의 증거가 아닙니다. "
            "오탐이 있을 수 있으니 맥락을 읽어 보세요."
        ),
        "rules_title": "탐지 규칙:",
        "rule_text_note": "참고: 규칙 이름, 설명, 수정 방법은 영어로 표시됩니다.",
        "severity_critical": "심각",
        "severity_high": "높음",
        "severity_medium": "중간",
        "severity_low": "낮음",
        "label_critical": "심각",
        "label_high": "높음",
        "label_medium": "중간",
        "label_low": "낮음",
        "description": (
            "AI 에이전트 스킬(SKILL.md 및 포함 스크립트)을 설치 전에 "
            "검사해 위험한 패턴을 찾습니다."
        ),
        "help_path": "검사할 스킬 디렉터리 또는 파일",
        "help_json": "기계가 읽을 수 있는 JSON 출력",
        "help_sarif": "SARIF 2.1.0 출력(예: GitHub 코드 스캐닝용)",
        "help_list_rules": "탐지 규칙을 나열하고 종료",
        "help_lang": (
            "보고서 언어: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar"
            "(기본값: SKILL_AUDITOR_LANG/LANG, 없으면 en)"
        ),
        "help_help": "이 도움말을 표시하고 종료",
        "help_version": "프로그램 버전을 표시하고 종료",
        "error_prefix": "오류",
        "path_required": "경로가 필요합니다(또는 --list-rules 사용)",
        "usage": "사용법",
        "options": "옵션",
        "positional_arguments": "위치 인자",
    },
    "es": {
        "scanned": "Se analizaron {count} archivo(s) en {root}",
        "no_risks": (
            "No se encontraron patrones riesgosos. "
            "Revísalo igualmente antes de instalarlo."
        ),
        "found": "Se encontraron {count} hallazgo(s): {summary}",
        "why": "Por qué",
        "fix": "Corrección",
        "footer": (
            "Un hallazgo significa «revísalo antes de instalarlo», no es "
            "prueba de mala intención. Puede haber falsos positivos; "
            "lee el contexto."
        ),
        "rules_title": "Reglas de detección:",
        "rule_text_note": (
            "Nota: los nombres, descripciones y correcciones de las "
            "reglas se muestran en inglés."
        ),
        "severity_critical": "crítico",
        "severity_high": "alto",
        "severity_medium": "medio",
        "severity_low": "bajo",
        "label_critical": "CRÍTICO",
        "label_high": "ALTO",
        "label_medium": "MEDIO",
        "label_low": "BAJO",
        "description": (
            "Audita una habilidad de agente de IA (SKILL.md y scripts "
            "incluidos) en busca de patrones riesgosos antes de instalarla."
        ),
        "help_path": "Directorio o archivo de la habilidad que se va a analizar",
        "help_json": "Mostrar JSON legible por máquinas",
        "help_sarif": "Mostrar SARIF 2.1.0 (p. ej., para el escaneo de código de GitHub)",
        "help_list_rules": "Listar las reglas de detección y salir",
        "help_lang": (
            "Idioma del informe: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(predeterminado: SKILL_AUDITOR_LANG/LANG, si no, en)"
        ),
        "help_help": "mostrar este mensaje de ayuda y salir",
        "help_version": "mostrar el número de versión del programa y salir",
        "error_prefix": "error",
        "path_required": "se requiere una ruta (o usa --list-rules)",
        "usage": "uso",
        "options": "opciones",
        "positional_arguments": "argumentos posicionales",
    },
    "fr": {
        "scanned": "{count} fichier(s) analysé(s) dans {root}",
        "no_risks": (
            "Aucun motif risqué trouvé. "
            "Vérifiez tout de même avant l'installation."
        ),
        "found": "{count} résultat(s) trouvé(s) : {summary}",
        "why": "Pourquoi",
        "fix": "Correction",
        "footer": (
            "Un résultat signifie « vérifiez avant d'installer », pas une "
            "preuve de malveillance. Les faux positifs existent ; "
            "lisez le contexte."
        ),
        "rules_title": "Règles de détection :",
        "rule_text_note": (
            "Remarque : les noms, descriptions et corrections des règles "
            "sont affichés en anglais."
        ),
        "severity_critical": "critique",
        "severity_high": "élevé",
        "severity_medium": "moyen",
        "severity_low": "faible",
        "label_critical": "CRITIQUE",
        "label_high": "ÉLEVÉ",
        "label_medium": "MOYEN",
        "label_low": "FAIBLE",
        "description": (
            "Auditez une compétence d'agent IA (SKILL.md et scripts "
            "inclus) pour détecter les motifs risqués avant son installation."
        ),
        "help_path": "Répertoire ou fichier de la compétence à analyser",
        "help_json": "Afficher du JSON lisible par machine",
        "help_sarif": "Afficher du SARIF 2.1.0 (par ex. pour l'analyse de code GitHub)",
        "help_list_rules": "Lister les règles de détection et quitter",
        "help_lang": (
            "Langue du rapport : zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(par défaut : SKILL_AUDITOR_LANG/LANG, sinon en)"
        ),
        "help_help": "afficher ce message d'aide et quitter",
        "help_version": "afficher le numéro de version du programme et quitter",
        "error_prefix": "erreur",
        "path_required": "un chemin est requis (ou utilisez --list-rules)",
        "usage": "utilisation",
        "options": "options",
        "positional_arguments": "arguments positionnels",
    },
    "de": {
        "scanned": "{count} Datei(en) unter {root} gescannt",
        "no_risks": (
            "Keine riskanten Muster gefunden. "
            "Bitte trotzdem vor der Installation prüfen."
        ),
        "found": "{count} Ergebnis(se) gefunden: {summary}",
        "why": "Warum",
        "fix": "Behebung",
        "footer": (
            "Ein Fund bedeutet „vor der Installation prüfen“, kein Beweis "
            "für böse Absicht. Fehlalarme kommen vor; lesen Sie den Kontext."
        ),
        "rules_title": "Erkennungsregeln:",
        "rule_text_note": (
            "Hinweis: Regelnamen, Beschreibungen und Behebungen werden "
            "auf Englisch angezeigt."
        ),
        "severity_critical": "kritisch",
        "severity_high": "hoch",
        "severity_medium": "mittel",
        "severity_low": "niedrig",
        "label_critical": "KRITISCH",
        "label_high": "HOCH",
        "label_medium": "MITTEL",
        "label_low": "NIEDRIG",
        "description": (
            "Prüfen Sie eine KI-Agenten-Skill (SKILL.md plus mitgelieferte "
            "Skripte) vor der Installation auf riskante Muster."
        ),
        "help_path": "Zu scannendes Skill-Verzeichnis oder Datei",
        "help_json": "Maschinenlesbares JSON ausgeben",
        "help_sarif": "SARIF 2.1.0 ausgeben (z. B. für GitHub Code Scanning)",
        "help_list_rules": "Erkennungsregeln auflisten und beenden",
        "help_lang": (
            "Berichtssprache: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(Standard: SKILL_AUDITOR_LANG/LANG, sonst en)"
        ),
        "help_help": "diese Hilfe anzeigen und beenden",
        "help_version": "Versionsnummer des Programms anzeigen und beenden",
        "error_prefix": "Fehler",
        "path_required": "Pfad erforderlich (oder --list-rules verwenden)",
        "usage": "Verwendung",
        "options": "Optionen",
        "positional_arguments": "Positionsargumente",
    },
    "pt": {
        "scanned": "{count} arquivo(s) analisado(s) em {root}",
        "no_risks": (
            "Nenhum padrão arriscado encontrado. "
            "Mesmo assim, revise antes de instalar."
        ),
        "found": "{count} ocorrência(s) encontrada(s): {summary}",
        "why": "Por quê",
        "fix": "Correção",
        "footer": (
            "Uma ocorrência significa “revise antes de instalar”, não é "
            "prova de má intenção. Falsos positivos acontecem; "
            "leia o contexto."
        ),
        "rules_title": "Regras de detecção:",
        "rule_text_note": (
            "Nota: nomes, descrições e correções das regras são "
            "exibidos em inglês."
        ),
        "severity_critical": "crítico",
        "severity_high": "alto",
        "severity_medium": "médio",
        "severity_low": "baixo",
        "label_critical": "CRÍTICO",
        "label_high": "ALTO",
        "label_medium": "MÉDIO",
        "label_low": "BAIXO",
        "description": (
            "Audite uma skill de agente de IA (SKILL.md e scripts "
            "incluídos) em busca de padrões arriscados antes de instalá-la."
        ),
        "help_path": "Diretório ou arquivo da skill a analisar",
        "help_json": "Exibir JSON legível por máquina",
        "help_sarif": "Exibir SARIF 2.1.0 (por exemplo, para a varredura de código do GitHub)",
        "help_list_rules": "Listar as regras de detecção e sair",
        "help_lang": (
            "Idioma do relatório: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(padrão: SKILL_AUDITOR_LANG/LANG, caso contrário en)"
        ),
        "help_help": "mostrar esta mensagem de ajuda e sair",
        "help_version": "mostrar o número da versão do programa e sair",
        "error_prefix": "erro",
        "path_required": "é necessário um caminho (ou use --list-rules)",
        "usage": "uso",
        "options": "opções",
        "positional_arguments": "argumentos posicionais",
    },
    "ru": {
        "scanned": "Просканировано файлов: {count} в {root}",
        "no_risks": (
            "Рискованных шаблонов не найдено. "
            "Всё равно проверьте перед установкой."
        ),
        "found": "Найдено результатов: {count}: {summary}",
        "why": "Причина",
        "fix": "Исправление",
        "footer": (
            "Находка означает «проверьте перед установкой», а не "
            "доказательство злого умысла. Бывают ложные срабатывания; "
            "прочитайте контекст."
        ),
        "rules_title": "Правила обнаружения:",
        "rule_text_note": (
            "Примечание: названия правил, описания и исправления "
            "показаны на английском."
        ),
        "severity_critical": "критический",
        "severity_high": "высокий",
        "severity_medium": "средний",
        "severity_low": "низкий",
        "label_critical": "КРИТИЧЕСКИЙ",
        "label_high": "ВЫСОКИЙ",
        "label_medium": "СРЕДНИЙ",
        "label_low": "НИЗКИЙ",
        "description": (
            "Проверьте навык ИИ-агента (SKILL.md и прилагаемые скрипты) "
            "на рискованные шаблоны перед установкой."
        ),
        "help_path": "Каталог или файл навыка для сканирования",
        "help_json": "Вывести машиночитаемый JSON",
        "help_sarif": "Вывести SARIF 2.1.0 (например, для сканирования кода GitHub)",
        "help_list_rules": "Показать правила обнаружения и выйти",
        "help_lang": (
            "Язык отчёта: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(по умолчанию: SKILL_AUDITOR_LANG/LANG, иначе en)"
        ),
        "help_help": "показать это справочное сообщение и выйти",
        "help_version": "показать номер версии программы и выйти",
        "error_prefix": "ошибка",
        "path_required": "требуется путь (или используйте --list-rules)",
        "usage": "использование",
        "options": "параметры",
        "positional_arguments": "позиционные аргументы",
    },
    "ar": {
        "scanned": "تم فحص {count} ملف في {root}",
        "no_risks": "لم يتم العثور على أنماط خطرة. راجع مع ذلك قبل التثبيت.",
        "found": "تم العثور على {count} نتيجة: {summary}",
        "why": "السبب",
        "fix": "الإصلاح",
        "footer": (
            "تعني النتيجة «راجع قبل التثبيت»، وليست دليلاً على سوء النية. "
            "قد تحدث نتائج إيجابية خاطئة؛ اقرأ السياق."
        ),
        "rules_title": "قواعد الكشف:",
        "rule_text_note": "ملاحظة: تُعرض أسماء القواعد وأوصافها وإصلاحاتها بالإنجليزية.",
        "severity_critical": "حرج",
        "severity_high": "عالٍ",
        "severity_medium": "متوسط",
        "severity_low": "منخفض",
        "label_critical": "حرج",
        "label_high": "عالٍ",
        "label_medium": "متوسط",
        "label_low": "منخفض",
        "description": (
            "افحص مهارة وكيل ذكاء اصطناعي (SKILL.md والبرامج المرفقة) "
            "بحثًا عن الأنماط الخطرة قبل تثبيتها."
        ),
        "help_path": "مجلد المهارة أو ملفها المراد فحصه",
        "help_json": "إخراج JSON قابل للقراءة آليًا",
        "help_sarif": "إخراج SARIF 2.1.0 (مثلاً لفحص كود GitHub)",
        "help_list_rules": "عرض قواعد الكشف والخروج",
        "help_lang": (
            "لغة التقرير: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar "
            "(الافتراضي: SKILL_AUDITOR_LANG/LANG، وإلا en)"
        ),
        "help_help": "عرض رسالة المساعدة هذه والخروج",
        "help_version": "عرض رقم إصدار البرنامج والخروج",
        "error_prefix": "خطأ",
        "path_required": "المسار مطلوب (أو استخدم --list-rules)",
        "usage": "الاستخدام",
        "options": "الخيارات",
        "positional_arguments": "الوسائط الموضعية",
    },
}


def t(lang: str | None, key: str, **kwargs: object) -> str:
    """Translate *key* into *lang*, falling back to English, then the key.

    ``kwargs`` are interpolated with :meth:`str.format` when given.
    """
    code = normalize_lang(lang) or DEFAULT_LANG
    text = TRANSLATIONS.get(code, {}).get(key)
    if text is None:
        text = TRANSLATIONS[DEFAULT_LANG].get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text


def severity_name(lang: str | None, severity: str) -> str:
    """Localised severity word for summaries, e.g. ``critical`` / ``严重``."""
    return t(lang, f"severity_{severity}")


def severity_label(lang: str | None, severity: str) -> str:
    """Localised severity label for finding headers, e.g. ``CRITICAL``."""
    return t(lang, f"label_{severity}")
