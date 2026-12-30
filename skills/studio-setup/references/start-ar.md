# دليل البدء على Windows | Blender AI Studio 5

تحتوي الحزمة على 44 مهارة، ومثال مترو قابل للتعديل، وفهرس أدوات. يمكنك استخدام Codex أو Claude Code أو كليهما على الجهاز نفسه. الحزمة محلية. يلزم الإنترنت لإعداد MifBlender أو جلب إضافة اختيارية عند الطلب. لا تتضمن ملف تثبيت Blender أو ملفات إضافات الطرف الثالث.

**صلاحية مهمة** — الإعداد الافتراضي لـMifBlender يتيح للوكيل تشغيل Python داخل Blender. يمكن حصره بالأوامر المتخصصة بإلغاء Allow run_python من تفضيلات الإضافة. لتثبيت المهارات دون خادم استعمل -SkipMcp عند التثبيت والتحقق.

## الترقية من V4

إذا كانت V4 مثبّتة، فك الحزمة الجديدة في مجلد مستقل ودائم واحتفظ بالقديمة. افتح PowerShell في المجلد الذي يحتوي على skills. اختر نفس العملاء المثبّتين مسبقًا. هذه الأوامر تحدّث المهارات فقط وتترك إعداد الخادم كما هو.

~~~powershell
$setup = ".\skills\studio-setup\scripts"
& "$setup\Update.ps1" -Agent Both -SkipMcp -DryRun
& "$setup\Update.ps1" -Agent Both -SkipMcp
& "$setup\Verify.ps1" -Agent Both -SkipMcp
~~~

يفترض أن يظهر 44 مسارًا لكل عميل. أعد تشغيل العميل. يظل اسم سجل إدارة الروابط studio-v4.json لضمان الترقية. لا تحتاج إلى إعادة إنشاء المشاريع. اقرأ [ربط مشروع موجود أو استيراد وصفة](../../studio-workflow/references/operations-ar.md). إن كانت هذه أول نسخة لديك فاتبع الإعداد الأول مباشرة.

## الإعداد الأول

1. فك ضغط الملف بالكامل في مكان ثابت مثل C:\Studio. افتح **PowerShell** في مجلد Blender-AI-Studio الذي يحتوي على skills. لا تشغّل الملفات من داخل ZIP. اتركه في مكانه بعد الربط.
2. ثبّت [Python 3.12](https://www.python.org/downloads/windows/) مع المشغّل py و[Blender 5.2 LTS](https://www.blender.org/download/lts/) والتطبيق الذي تستعمله. عند اختيار Claude Code تأكد من عمل أمر claude. استخدم نسخة محلية من العميل لها وصول لنفس الجهاز. أغلق Blender قبل إعداد الإضافة. استعمل حسابك العادي.
3. راجع السكربتات. الأوامر أدناه تعرض خطة الربط ثم تنفذها وتفحصها. غيّر Codex إلى Claude أو Both حسب البرامج المثبتة. عند تعذر تشغيل ملفات PowerShell استخدم أوامر Python المكافئة أدناه دون تغيير سياسة التنفيذ.

~~~powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$setup = ".\skills\studio-setup\scripts"
& "$setup\Install.ps1" -Agent Codex -DryRun
& "$setup\Install.ps1" -Agent Codex
& "$setup\Verify.ps1" -Agent Codex
py -3 "$setup\project.py" Orbit --agent-notes
~~~

خيار --agent-notes ينشئ ملفَي AGENTS.md وCLAUDE.md داخل المشروع لتعريف العميلين بطريقة العمل إذا لم يكونا موجودين. احذف هذا الخيار إن كانت لديك تعليماتك الخاصة.

اترك السطر الأول إذا كان المسار صحيحًا أو عدله ليتوافق مع جهازك. يمكن أيضًا تمرير -Blender بمسار الملف التنفيذي إلى المثبت. يطبّق BLENDER_EXE على جلسة PowerShell الحالية، وقد تحتاج تعيينه عند فتح نافذة جديدة. لا يغير المثبّت PATH.

~~~powershell
py -3 skills/studio-setup/scripts/manage.py Install --agent Both --dry-run
py -3 skills/studio-setup/scripts/manage.py Install --agent Both
py -3 skills/studio-setup/scripts/manage.py Verify --agent Both
~~~

يستخدم التثبيت روابط Junction في ‎%USERPROFILE%\.agents\skills و‎%USERPROFILE%\.claude\skills وفق العميل المختار، ويحترم CLAUDE_CONFIG_DIR للمهارات. يُحفظ سجل الربط والبيئة والمشاريع في ‎%LOCALAPPDATA%\BlenderAIStudio. يمكن تخصيص جذر محلي ثابت عبر STUDIO_HOME قبل أول تشغيل وفي جميع العمليات اللاحقة. الأوامر أدناه تفترض الجذر الافتراضي. قد تتطلب الروابط مجلدًا محليًا يدعم NTFS. إذا وجدت نسخة أقدم من المدير تحمل الاسم نفسه، احتفظ بها خارج مجلدات اكتشاف المهارات ثم أعد تشغيل التثبيت.

يتصل المثبّت بأداة setup الأصلية في MifBlender لتسجيل العميل وتفعيل الإضافة. يثبّت mifblender-mcp 1.5.8 وmcp 2.4.1 في بيئة خاصة. إذا وجد uvx قد يسجّل المُعدّ الأصلي الأمر uvx بإصدار خادم محدد بدل مسار مفسّر البيئة. في هذه الحالة قد يحتاج أول اتصال إلى الشبكة. مسار المشاريع المحلي هو مجلد العمل الإضافي الممنوح للخادم. لا تضع فيه أسرارًا. افحص رسائل التهيئة وأي طلب ثقة يعرضه العميل. استخدم -SkipMcp أو --skip-mcp لربط المهارات فقط، خصوصًا عند وجود إعداد MCP مستقل تريد الاحتفاظ به.

## تجربة سير العمل الجديد

اطلب من الوكيل «استخدم staged-production-director وstudio-workflow لإنشاء مشروع من مثال halo. نفّذ كل مهمة وراجع صورتها قبل التالية، ثم أعطني الملف النهائي وتقرير الفحص». يحتاج الوكيل إلى وصول محلي للملفات وBlender. قدّم وصف منتجك أو مشهدك بدل المثال في العمل الحقيقي.

[تقرير V5 المصوّر](../../studio-workflow/references/review-ar.html) · [دليل الأوامر](../../studio-workflow/references/operations-ar.md) · [الاختبارات وحدودها](../../studio-workflow/references/validation.md)

![معاينة مصباح Halo](../../studio-workflow/references/images/halo.png)

## تجربة المترو

أعد فتح العميل بعد التثبيت. افتح Blender على مشهد اختبار، وتأكد من تفعيل MifBlender. من جذر الحزمة افحص الاتصال ومجموعة أساسية من قدرات Blender. عند استخدام الوضع المحلي فقط تجاوز السطرين الأولين.

~~~powershell
$bridge = "$env:LOCALAPPDATA\BlenderAIStudio\mif-1.5.8\Scripts\python.exe"
& $bridge skills/studio-mcp/scripts/bridge.py --check
$work = "$env:LOCALAPPDATA\BlenderAIStudio\projects\Orbit"
py -3 skills/studio-toolkit/scripts/verify.py --strict --out "$work\reports\native.json"
py -3 skills/studio-toolkit/scripts/execute.py skills/studio-toolkit/examples/metro.json --out "$work\scene\Orbit.blend" --preview "$work\previews\arrival.png" --frame 72
~~~

عند تكرار التجربة اختر مسارات ناتج جديدة. ويمكن فتح skills/studio-toolkit/examples/Orbit.blend مباشرة. ملف المثال 72 إطارًا بكاميرا متحركة وقطار يتباطأ. صورة المعاينة من الإطار 72. عند فتح المشروع في العميل استخدم هذه الصياغة.

> استخدم staged-production-director. افحص نسخة Orbit الحالية من الإطار 72. ثبّت هيئة القطار والعدسة، ثم حسّن إضاءة الزجاج وحدها. راجع studio-toolkit قبل كتابة كود جديد، واختبر أمر الإضاءة على نسخة. أرني كادرين بنفس التعريض وسجل قرارك وما بقي من فرق.

في Codex يمكن مناداة المهارة بكتابة $staged-production-director وفي Claude Code يمكن استخدام /staged-production-director. إذا لم تظهر راجع مجلد العميل والروابط وأعد تشغيل الجلسة. تحقق من أن المهارة تقرأ من مجلد الحزمة الحقيقي.

## التحديث والإزالة

- لتحديث الحزمة فك النسخة الجديدة إلى مسار ثابت آخر أولًا. لا تحذف المجلد السابق. شغّل سكربت Update من الجديدة مع نفس اختيار العملاء. جرّب -DryRun ثم افحص النتيجة. استخدم -SkipMcp لتحديث الروابط فقط. للرجوع كرّر Update من النسخة المحفوظة.
- لا تغيّر إعدادات MCP المسجّلة مسبقًا عند رغبتك بإزالة المهارات فقط. اختر -SkipMcp. الإزالة الكاملة تطلب من Mif إلغاء تسجيل العملاء المدارين وإزالة الإضافة عند آخر عميل. تبقى ملفات الحزمة والمشاريع والتقارير والمكتبات وبيئة Python والمكونات الاختيارية محفوظة.
- إذا تعطّل إعداد الخادم بعد نجاح الربط، تظل المهارات متاحة. راجع خرج Mif وأعد Install بعد إصلاح المشكلة. تحقق من تسجيل العميل فعليًا عند حدوث فشل جزئي. قد يلزم استخدام أداة Mif الأصلية للتراجع عن إعداد جزئي غير مسجل.
- لا يكتشف Verify نجاح تنفيذ كل أداة أو اتصال الجلسة الحية. يفحص مسارات المهارات ويطلب فحص إعداد Mif إذا سجّله المثبت. استعمل bridge.py ثم فحوص الكتالوج للتأكد من التنفيذ.

~~~powershell
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -DryRun
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -SkipMcp
.\skills\studio-setup\scripts\Uninstall.ps1 -Agent Both -DryRun
~~~

تشغّل إزالة فعلية بحذف -DryRun من أمر الإزالة. حدّد دائمًا نفس اسم العميل المطلوب. راجع [تقرير الاختبار](../../studio-toolkit/references/validation.md) و[دليل العمليات](../../studio-toolkit/references/operations.md).
