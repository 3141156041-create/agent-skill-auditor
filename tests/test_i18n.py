import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "src")
)

from skill_auditor.cli import format_report, format_rules, main  # noqa: E402
from skill_auditor.i18n import (  # noqa: E402
    LANGS,
    TRANSLATIONS,
    detect_lang,
    normalize_lang,
    t,
)
from skill_auditor.scanner import Finding, ScanResult  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
EXPECTED_LANGS = (
    "zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar",
)

# A word that must appear in each language's report for a risky skill.
EXPECTED_WORD = {
    "zh-CN": "已扫描",
    "en": "Scanned",
    "ja": "スキャンしました",
    "ko": "검사했습니다",
    "es": "Se analizaron",
    "fr": "analysé",
    "de": "gescannt",
    "pt": "analisado",
    "ru": "Просканировано",
    "ar": "تم فحص",
}


def risky_result():
    return ScanResult(
        root="examples/risky-skill",
        files_scanned=2,
        findings=[
            Finding(
                rule_id="SA001",
                rule_name="Browser cookie / credential access",
                severity="critical",
                description="Reads browser cookies.",
                remediation="Remove cookie extraction.",
                path="SKILL.md",
                line=8,
                snippet="extract cookies",
            )
        ],
    )


def clean_result():
    return ScanResult(root="examples/clean-skill", files_scanned=1, findings=[])


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class LangsTests(unittest.TestCase):
    def test_ten_languages(self):
        self.assertEqual(LANGS, EXPECTED_LANGS)
        self.assertEqual(len(LANGS), 10)

    def test_translation_tables_complete(self):
        english_keys = set(TRANSLATIONS["en"])
        self.assertTrue(english_keys)
        for lang in LANGS:
            with self.subTest(lang=lang):
                self.assertIn(lang, TRANSLATIONS)
                self.assertEqual(set(TRANSLATIONS[lang]), english_keys)
                for key, value in TRANSLATIONS[lang].items():
                    self.assertTrue(value.strip(), f"{lang}:{key} is empty")

    def test_normalize_aliases(self):
        cases = {
            "zh": "zh-CN",
            "zh-CN": "zh-CN",
            "zh_CN.UTF-8": "zh-CN",
            "zh-TW": "zh-CN",
            "en": "en",
            "en_US.UTF-8": "en",
            "en-GB": "en",
            "ja": "ja",
            "ja_JP.UTF-8": "ja",
            "jp": "ja",
            "ko": "ko",
            "ko_KR.UTF-8": "ko",
            "es": "es",
            "es_ES.UTF-8": "es",
            "fr": "fr",
            "fr_FR.UTF-8": "fr",
            "de": "de",
            "de_DE.UTF-8": "de",
            "pt": "pt",
            "pt_BR.UTF-8": "pt",
            "ru": "ru",
            "ru_RU.UTF-8": "ru",
            "ar": "ar",
            "ar_EG.UTF-8": "ar",
            "C": "en",
            "POSIX": "en",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(normalize_lang(value), expected)

    def test_normalize_unknown(self):
        for value in (None, "", "  ", "xx", "xx_YY.UTF-8"):
            with self.subTest(value=value):
                self.assertIsNone(normalize_lang(value))

    def test_detect_lang(self):
        self.assertEqual(detect_lang({}), "en")
        self.assertEqual(detect_lang({"LANG": "ja_JP.UTF-8"}), "ja")
        self.assertEqual(detect_lang({"LC_ALL": "ko_KR.UTF-8"}), "ko")
        self.assertEqual(
            detect_lang(
                {"SKILL_AUDITOR_LANG": "fr", "LANG": "ja_JP.UTF-8"}
            ),
            "fr",
        )
        self.assertEqual(detect_lang({"LANG": "xx_YY.UTF-8"}), "en")

    def test_t_fallback(self):
        self.assertEqual(t("xx", "why"), "Why")
        self.assertEqual(t(None, "why"), "Why")
        self.assertEqual(t("ja", "no_such_key"), "no_such_key")
        self.assertIn("3", t("de", "scanned", count=3, root="x"))


class FormatTests(unittest.TestCase):
    def test_report_every_language(self):
        english = format_report(risky_result(), "en")
        self.assertIn("CRITICAL", english)
        self.assertIn("Why:", english)
        for lang in LANGS:
            with self.subTest(lang=lang):
                report = format_report(risky_result(), lang)
                self.assertTrue(report.strip())
                self.assertIn(EXPECTED_WORD[lang], report)
                self.assertIn("SA001", report)
                if lang != "en":
                    self.assertNotEqual(report, english)
                    # Note that rule text stays English.
                    self.assertIn(t(lang, "rule_text_note"), report)

    def test_clean_report_every_language(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                report = format_report(clean_result(), lang)
                self.assertTrue(report.strip())
                self.assertIn(t(lang, "no_risks"), report)

    def test_rules_every_language(self):
        english = format_rules("en")
        self.assertTrue(english.startswith("Detection rules:"))
        for lang in LANGS:
            with self.subTest(lang=lang):
                rules = format_rules(lang)
                self.assertTrue(rules.strip())
                self.assertIn("SA001", rules)
                self.assertIn(t(lang, "rules_title"), rules)
                if lang != "en":
                    self.assertNotEqual(rules, english)

    def test_default_language_is_english(self):
        self.assertEqual(
            format_report(risky_result()), format_report(risky_result(), "en")
        )
        self.assertEqual(format_rules(), format_rules("en"))


class CliLangTests(unittest.TestCase):
    def test_main_lang_ja_clean(self):
        code, out, _ = run_cli(
            ["--lang", "ja", str(EXAMPLES / "clean-skill")]
        )
        self.assertEqual(code, 0)
        self.assertIn("見つかりませんでした", out)

    def test_main_lang_ja_risky(self):
        code, out, _ = run_cli(
            ["--lang", "ja", str(EXAMPLES / "risky-skill")]
        )
        self.assertEqual(code, 3)
        self.assertIn("重大", out)
        self.assertIn("理由:", out)

    def test_main_lang_alias_and_equals_form(self):
        code, out, _ = run_cli(
            ["--lang=zh", str(EXAMPLES / "clean-skill")]
        )
        self.assertEqual(code, 0)
        self.assertIn("未发现风险模式", out)

    def test_main_list_rules_lang(self):
        code, out, _ = run_cli(["--lang", "de", "--list-rules"])
        self.assertEqual(code, 0)
        self.assertIn("Erkennungsregeln:", out)

    def test_main_missing_path_error_prefix(self):
        code, _, err = run_cli(
            ["--lang", "fr", "/nonexistent/path/xyz"]
        )
        self.assertEqual(code, 64)
        self.assertIn("erreur:", err)

    def test_main_default_english_without_locale_env(self):
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in ("SKILL_AUDITOR_LANG", "LANG", "LC_ALL")
        }
        with mock.patch.dict(os.environ, env, clear=True):
            code, out, _ = run_cli([str(EXAMPLES / "clean-skill")])
        self.assertEqual(code, 0)
        self.assertIn("No risky patterns", out)

    def test_main_env_lang(self):
        with mock.patch.dict(
            os.environ, {"SKILL_AUDITOR_LANG": "ko"}, clear=False
        ):
            code, out, _ = run_cli([str(EXAMPLES / "clean-skill")])
        self.assertEqual(code, 0)
        self.assertIn("발견되지 않았습니다", out)



class TestAppNames(unittest.TestCase):
    """应用名随语言切换：10 语言齐全、中文名正确、UI title 跟随语言。"""

    def test_app_names_complete(self):
        from skill_auditor.i18n import APP_NAMES, LANGS
        self.assertEqual(len(APP_NAMES), 10)
        self.assertEqual(len(LANGS), 10)
        self.assertTrue(all(name.strip() for name in APP_NAMES))
        self.assertEqual(APP_NAMES[0], "AI技能安全审计")

    def test_app_name_per_language_and_fallback(self):
        from skill_auditor.i18n import APP_NAMES, LANGS, app_name
        for lang, name in zip(LANGS, APP_NAMES):
            self.assertEqual(app_name(lang), name)
        self.assertEqual(app_name("zh"), "AI技能安全审计")
        self.assertEqual(app_name("xx-unknown"), "AI Skill Safety Auditor")
        self.assertEqual(app_name(None), "AI Skill Safety Auditor")

    def test_ui_title_switches_with_language(self):
        from skill_auditor.app_html import HTML, UI
        from skill_auditor.i18n import APP_NAMES
        langs = ["zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar"]
        for lang, name in zip(langs, APP_NAMES):
            self.assertEqual(UI[lang]["title"], name)
        self.assertIn("<title>AI技能安全审计</title>", HTML)
        self.assertIn("document.title = u.title", HTML)

    def test_window_titles_are_chinese_name(self):
        from skill_auditor import gui, webui
        self.assertEqual(webui.TITLE, "AI技能安全审计")
        self.assertEqual(gui.TITLE, "AI技能安全审计")

if __name__ == "__main__":
    unittest.main()
