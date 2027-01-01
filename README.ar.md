# مدقق أمان مهارات الذكاء الاصطناعي

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-skill-auditor-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**افحص مهارة وكيل ذكاء اصطناعي قبل تثبيتها.**

`skill-auditor` أداة سطر أوامر بلغة Python بلا أي تبعيات، تفحص مجلد المهارة (`SKILL.md` والبرامج المرفقة) فحصًا ثابتًا وتُبرز الأنماط الخطرة — قراءة ملفات تعريف ارتباط المتصفح، و`curl | sh`، وإرسال البيانات إلى الخارج — مع درجة الخطورة والسبب وطريقة الإصلاح. وهي لا تُشغّل الكود المفحوص أبدًا.

## التثبيت

```bash
git clone https://github.com/3141156041-create/agent-skill-auditor
cd agent-skill-auditor
pip install .
```

يتطلب Python 3.10 أو أحدث. لا توجد تبعيات خارجية. توجد أيضًا [نسخة عبر الإنترنت](https://3141156041-create.github.io/agent-skill-auditor/) لا تحتاج إلى تثبيت.

## الاستخدام

```bash
skill-auditor --lang ar path/to/skill   # تقرير بالعربية
skill-auditor path/to/skill             # تقرير قابل للقراءة
skill-auditor --json path/to/skill      # JSON قابل للقراءة آليًا
skill-auditor --sarif path/to/skill     # SARIF 2.1.0 (فحص كود GitHub)
skill-auditor --list-rules              # عرض قواعد الكشف
```

التقرير متاح بعشر لغات (`zh-CN` و`en` و`ja` و`ko` و`es` و`fr` و`de` و`pt` و`ru` و`ar`). من دون `--lang` تُؤخذ اللغة من `SKILL_AUDITOR_LANG` / `LANG`، وإلا فالإنجليزية هي الافتراضية. تُعرض أسماء القواعد وأوصافها وإصلاحاتها بالإنجليزية.

للاطلاع على الوثائق الكاملة، راجع [README الإنجليزي](README.md).
