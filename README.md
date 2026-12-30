# Blender AI Studio

**منظومة من 43 مهارة تساعد Codex وClaude Code على تخطيط مشاهد Blender وبنائها ومراجعتها.** تصف النتيجة المطلوبة، فيختار مدير الإنتاج التخصص والأداة المناسبين، ويفحص معاينة قبل تحديد التعديل التالي. يمكنك البدء بمشروع جديد أو متابعة ملف محفوظ، من صورة منتج إلى مشهد معماري أو لقطة متحركة.

[تنزيل الإصدار v5.1.2](https://github.com/mohammed7779948484-tech/Blender/releases/tag/v5.1.2) · [دليل Windows](skills/studio-setup/references/start-ar.md) · [قواعد Codex](AGENTS.md) · [قواعد Claude Code](CLAUDE.md) · [المصادر والتراخيص](skills/studio-setup/references/sources.md)

![مثال Orbit، قطار يتباطأ داخل المحطة مع حركة للكاميرا](skills/studio-toolkit/examples/Orbit.png)

*لقطة من مثال Orbit المرفق. يمكنك فتح [مشهد Blender](skills/studio-toolkit/examples/Orbit.blend) أو مراجعة [وصفة بنائه](skills/studio-toolkit/examples/metro.json). يمتد المثال على 72 إطارًا.*

## أي مجلد أفتح مع الوكيل؟

| هدفك | المجلد الذي تفتحه | أول ما يفعله الوكيل |
|---|---|---|
| تطوير المنظومة أو إضافة أداة | جذر هذا المستودع، حيث `skills/` و`README.md` | يقرأ قواعد المستودع ويحدد المهارة المسؤولة والاختبار المناسب |
| إنشاء مشروع Blender | مجلد المشروع الذي يطبعه `project.py` | يقرأ قواعد الإنتاج ويبدأ من [مدير الإنتاج](skills/staged-production-director/SKILL.md) |
| متابعة مشروع سابق | مجلد المشروع الحالي | يراجع آخر نسخة معتمدة والقيود وسجل الاستمرارية قبل أي تعديل |

في جذر المستودع يقرأ Codex ملف [AGENTS.md](AGENTS.md). يستورد [CLAUDE.md](CLAUDE.md) القواعد نفسها لصالح Claude Code. في مجلد الإنتاج ينشئ الاستوديو ملفين بتعليمات خاصة بالمشهد من [قالب واحد](skills/studio-setup/assets/project-instructions.md). بهذا يعرف الوكيل متى يطوّر أداة مشتركة ومتى يكتب كودًا خاصًا باللقطة.

## البداية على Windows

ثبّت Blender 5.2 LTS وPython 3.11 أو أحدث مع المشغّل `py` والعميل الذي تستخدمه. فك الحزمة في مكان دائم، وافتح PowerShell في المجلد الذي يحتوي على `skills`. إذا سبق أن ثبّتّ المنظومة فاتبع [تعليمات التحديث](skills/studio-setup/references/start-ar.md) أولًا.

تربط الأوامر التالية مهارات Codex للعمل محليًا على ملفات محفوظة. غيّر `Codex` إلى `Claude` أو `Both` بحسب العميل، وعدّل مسار Blender عند الحاجة. راجع ناتج المعاينة قبل تشغيل التثبيت.

~~~powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$setup = ".\skills\studio-setup\scripts"
$client = "Codex"
& "$setup\Install.ps1" -Agent $client -SkipMcp -DryRun
& "$setup\Install.ps1" -Agent $client -SkipMcp
& "$setup\Verify.ps1" -Agent $client -SkipMcp
~~~

لإنشاء مشروع إنتاج مستقل نفّذ الأمرين التاليين، ثم افتح المسار المطبوع في جلسة جديدة للعميل.

~~~powershell
$work = Join-Path $HOME "BlenderProjects\GlassBottle"
py -3 -B "$setup\project.py" "$work"
~~~

تحصل على `AGENTS.md` و`CLAUDE.md` تلقائيًا. إعادة تشغيل أمر المشروع تُكمل الملفات الناقصة وتحافظ على القواعد التي كتبتها. استخدم `--no-agent-notes` إذا أردت إدارة التعليمات بنفسك. تظل مشاريع V4 قابلة للمتابعة.

للتحكم في جلسة Blender مفتوحة، اتبع [دليل الربط](skills/studio-mcp/SKILL.md) و[دليل التثبيت الكامل](skills/studio-setup/references/start-ar.md). يتيح MifBlender تشغيل Python داخل Blender عند تفعيل الصلاحية. اختبر الاتصال على مشهد تجريبي. يتحقق `Verify.ps1` من ربط المهارات، ويحتاج الاتصال الحي إلى فحص منفصل.

## كيف يشتغل الوكيل؟

جرّب هذا الطلب من مجلد المشروع.

> صمّم لقطة إعلانية مدتها ست ثوانٍ لزجاجة عطر خضراء على حجر داكن. أريد شريط ضوء يتحرك على الزجاج ويظل اسم المنتج مقروءًا. سلّمني ملف Blender والفيديو، واحتفظ بنسخ المراجعة.

1. **تحديد الهدف.** يسجّل المدير زمن اللقطة والمرجع وشروط القبول. في هذا المثال يجب أن يبقى النص مقروءًا أثناء مرور الانعكاس.
2. **اختيار التخصص والأداة.** يراجع [خريطة التخصصات](skills/staged-production-director/references/routing.md)، ثم يبحث عن دالة جاهزة أو إضافة مناسبة. يختبر أثرها في البيئة الفعلية قبل اعتمادها.
3. **تنفيذ تغيير واحد ومراجعته.** يفحص شكل الزجاجة، ثم الخامة والإضاءة والحركة بحسب ما تكشفه المعاينة. إذا حجب الانعكاس النص، يراجع مصدر الضوء ويحافظ على الشكل المعتمد. عند التفويض يتلقى المنفذ تكليفًا واحدًا في كل مرة.
4. **الاستئناف والتسليم.** يسجّل المدير القرارات والأدلة في `briefs/`، ويفحص الحركة بتوقيتها ويعيد فتح الناتج قبل تسليمه. تتكيّف [المراحل الاثنتا عشرة](skills/staged-production-director/references/pipeline.md) مع نوع الطلب وحجم المشروع.

## خريطة المنظومة

| المسؤولية | نقطة الدخول | ما تجده فيها |
|---|---|---|
| المنهجية وتوجيه العمل | [staged-production-director](skills/staged-production-director/SKILL.md) | [لغة الإنتاج](skills/staged-production-director/references/production-language.md)، [مصطلحات الواقعية](skills/staged-production-director/references/terms.md)، [توثيق المراجعات](skills/staged-production-director/references/continuity.md) |
| التثبيت وإنشاء المشاريع | [studio-setup](skills/studio-setup/SKILL.md) | سكربتات Windows وقوالب العمل و[قائمة المهارات](skills/studio-setup/references/distribution.json) |
| الاتصال المباشر | [studio-mcp](skills/studio-mcp/SKILL.md) | إعداد الاتصال وفحص الجلسة وحدود الصلاحيات |
| المكتبات والإضافات | [studio-toolkit](skills/studio-toolkit/SKILL.md) | 171 سجلًا في الكتالوج و[بحث محلي في 5,804 سجلات API](skills/studio-toolkit/references/api.md) |
| 28 مهارة تنفيذية | [blender-core](skills/blender-core/SKILL.md) والتخصصات التي تبدأ بـ `blender-` | تنفيذ Python والنمذجة والخامات والتحريك والمحاكاة والتصيير والتصدير |
| 11 مهارة فنية | من بينها [التصوير](skills/camera-cinematography/SKILL.md) و[الإضاءة](skills/lighting/SKILL.md) و[تجميع المشهد](skills/scene-assembly/SKILL.md) | اختيار العدسة والتكوين والإضاءة وتفاصيل البيئة حسب اللقطة |

وجود أداة في الفهرس لا يضمن أنها مثبتة على جهازك. راجع [نتائج الاختبارات وحدودها](skills/studio-toolkit/references/validation.md). للاستعلام محليًا من جذر المستودع جرّب ما يلي.

~~~powershell
py -3 -B skills/studio-toolkit/scripts/search.py أشجار
py -3 -B skills/studio-toolkit/scripts/api.py --search "مصباح"
py -3 -B skills/studio-toolkit/scripts/api.py --symbol bpy.ops.mesh.primitive_cube_add --parameter size
~~~

## أين تُحفظ ملفات الإنتاج؟

| المجلد داخل مشروعك | الاستخدام |
|---|---|
| `briefs/` و`references/` | بطاقة اللقطة والمراجع وسجل القرارات و`continuity.json` |
| `src/` | وحدات مستقلة حسب المسؤولية مثل `props/` و`shading/` و`lighting/` و`camera/` |
| `assets/` و`cache/` | المواد والنماذج والإضاءات وبيانات المحاكاة |
| `scene/` و`shots/` | ملفات Blender المحفوظة ونسخ اللقطات |
| `previews/` و`reports/` | صور المقارنة واختبارات الحركة وتقارير الفحص |
| `renders/` و`delivery/` | نواتج التصيير والملفات الجاهزة للتسليم |

## تطوير المنظومة على GitHub

استنسخ المستودع الأصلي مرة واحدة للتطوير. إذا كانت لديك نسخة مرتبطة بالفعل، تابع العمل فيها. اختر اسم الفرع وفق التغيير.

~~~powershell
git clone https://github.com/mohammed7779948484-tech/Blender.git
cd Blender
git status -sb
git fetch origin --tags
git switch -c feature/camera-review origin/main
~~~

- **تطوير مهارة قائمة.** اقرأ `skills/<name>/SKILL.md`. ضع الشرح المطوّل في `references/`، والقوالب في `assets/`، والكود المشترك في `scripts/`. لتغيير سلوك الوكيل في مشروع جديد عدّل [قالب الإنتاج](skills/studio-setup/assets/project-instructions.md).
- **إضافة أداة.** راجع [سياسة الكتالوج](skills/studio-toolkit/references/catalogue.md)، ثم أضف تعريفها تحت `skills/studio-toolkit/catalog/` والدالة المشتركة عند الحاجة تحت `scripts/studio_tools/` في المهارة نفسها. وثّق المصدر والإصدار والسياق المطلوب وافحص الأثر على نسخة تجريبية.
- **إضافة مهارة.** أنشئ مجلدًا مستقلًا يحتوي على `SKILL.md` و`agents/openai.yaml`. حدّث قائمة التوزيع وخريطة التخصصات والاختبارات والتوثيق، واحفظ تراخيص المصادر.
- **المراجعة والنشر.** شغّل الاختبارات التالية، وراجع الملفات المقصودة قبل تسجيل التغيير ودمجه. اضبط `BLENDER_EXE` لتضمين فحص المترو. اختبر حزمة الإصدار بعد فك الضغط ولا تغيّر الوسوم السابقة.

~~~powershell
py -3 -B skills/studio-setup/tests/test_bundle.py
py -3 -B skills/studio-setup/tests/test_native.py
git diff --check
~~~

لمقارنة النسخة الحالية مع [V4](https://github.com/mohammed7779948484-tech/Blender/tree/v4.0.0) يمكنك تشغيل `git diff --stat v4.0.0 HEAD -- skills`. لفتح V4 بجانب نسخة العمل استخدم `git worktree add --detach ../Studio-V4 v4.0.0` واختر مسارًا غير موجود.
