# بناء مهارات لوكلاء البرمجة

[English](README.md) · [ملف المهارة](skills/skills-for-dev-skills/SKILL.md) · [الرخصة](LICENSE)

تُرشد الوكيل من وصف مهمة محددة إلى مهارة قابلة للتثبيت ومشروع قابل للنشر، مع كود التشغيل والاختبارات وحزم التوزيع. وتشمل مولّدًا محليًا لإنشاء مشروع جديد.

**جرّب هذا الطلب:** ابنِ مهارة لمراجعة القرارات المعمارية، واكتب الكود اللازم، واختبرها وجهّز حزمتي التثبيت والمستودع دون نشر.

## التثبيت والاستخدام

**جرّب إنشاء مشروع مهارة أولًا.** من جذر هذا المشروع نفّذ المثال التالي باستخدام Python 3.12. لا يحتاج المولّد إلى Docker أو حساب GitHub أو اتصال بالشبكة. يجب ألّا يكون مجلد الإخراج موجودًا. ينتج المثال مهارة لمراجعة القرارات المعمارية؛ قبل التوزيع الفعلي انسخ نموذج JSON واكتب مهمة المشروع ومالكه وكلماته المفتاحية، ومرّر ملف رخصته المعتمدة.

```sh
python skills/skills-for-dev-skills/scripts/create_project.py --brief skills/skills-for-dev-skills/assets/example-brief.json --license-file LICENSE --out ../review-decision-records
```

من المجلد الجديد شغّل `python tools/package_skill.py` لحزمة التثبيت و`python tools/package_skill.py --source` لحزمة المستودع. لاختبار المولّد نفسه من هذا المستودع، نفّذ `python tests/test_generator.py`؛ يشغّله الفحص من حزمة مهارة مفكوكة. ولتطلب من الوكيل تنفيذ التطوير، ثبّت هذه المهارة بالطريقة الآتية.

انسخ مجلد `skills/skills-for-dev-skills/` كاملًا إلى `.agents/skills/` في مشروع Codex أو `.claude/skills/` في مشروع Claude Code. اكتشف المهارة من مستودعها المحلي بالأمر `npx skills add . --list`. بعد النشر استخدم اسم المستودع الفعلي بدل `OWNER/REPO` في `npx skills add OWNER/REPO --skill skills-for-dev-skills`. لا يحتاج التثبيت بهذه الطريقة إلى خادم MCP.

## خيارات التشغيل

- **Python 3.12:** أنشئ بيئة باستخدام `python -m venv .venv`. فعّلها بواسطة `.venv\Scripts\Activate.ps1` في PowerShell أو `. .venv/bin/activate` في صدفة POSIX. ثبّت الاعتماديات بالأمر `python -m pip install -r requirements.txt` ثم اختبر `python tests/smoke_mcp.py`. يطلق عميل stdio مفسّر البيئة بالمسار المطلق مع المسار المطلق إلى `server.py`.
- **Docker:** نفّذ `docker build -t skills-for-dev-skills:local .` ثم أضف مدخل الخادم من [mcp.json](mcp.json) إلى عميلك من دون حذف المداخل الأخرى. لاختبار الحاوية من البيئة السابقة: `python tests/smoke_mcp.py --docker`.
- **خادم بعيد خاص:** شغّل `python server.py --transport streamable-http --port 8000` على الخادم، ثم افتح من جهازك نفقًا بـ`ssh -N -L 127.0.0.1:18000:127.0.0.1:8000 USER@HOST`. اتصل بعنوان `http://127.0.0.1:18000/mcp`. أوقف النفق والخادم عند الانتهاء. لا تنشر منفذ HTTP مباشرة.
- **Claude وCursor وGlama:** افحص الإضافة بواسطة `claude plugin validate . --strict` وجرّبها بـ`claude --plugin-dir .`. بعد نشر المستودع أضفه باستخدام `claude plugin marketplace add OWNER/REPO` ثم `claude plugin install skills-for-dev-skills@skills-for-dev-skills-catalog`. يمكن نسخ [قاعدة Cursor](rules/skills-for-dev-skills.mdc) إلى `.cursor/rules/`. يعرّف [glama.json](glama.json) المشرف ولا ينشر الخادم.

يتيح MCP قراءة التعليمات والمراجع عبر الموارد أو الأداة `get_guidelines`؛ لا يشغّل سكربتات المهارة على جهاز العميل.

## الحزم والنشر

```sh
python tools/package_skill.py
python tools/package_skill.py --check dist/skills-for-dev-skills.zip
python tools/package_skill.py --source
python tools/package_skill.py --source --check dist/skills-for-dev-skills-source.zip
```

الملف الأول المضغوط للعميل، والثاني للمستودع. فكّ الثاني في مستودع مستقل مع الملفات المخفية، وراجع قائمة الملفات في [release.json](release.json). تحقّق من الوجهة والفرع قبل الدفع ومن تطابق الالتزام بعده. اضبط **About** و**Topics** على GitHub واقرأهما بعد الحفظ؛ إضافتهما إلى هذا الملف لا تغيّر إعدادات GitHub.

**الوصف المقترح:** Build and test coding-agent skills from a brief, with an offline project generator, MCP, Docker, marketplace integration and reproducible ZIPs.  
**الموضوعات:** agent-skills, skill-development, coding-agents, mcp-server, claude-code, codex

يعتمد [skills.sh](https://skills.sh/docs/faq) على التثبيت من المستودع المنشور؛ ويستقبل [agentskills.in](https://www.agentskills.in/) رابط المستودع العام. إنشاء الحزمة لا يساوي إدراجها في الدليل.
