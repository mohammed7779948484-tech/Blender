# تشغيل V5 في Windows

افتح PowerShell من مجلد `skills/studio-workflow` بعد [إعداد الاستوديو](../../studio-setup/references/start-ar.md). احتفظ بكل مشروع خارج مجلد المهارات. يمكنك استبدال `py -3` بمفسّر Python 3.11 أو أحدث. استخدم مسارًا قصيرًا للمشاريع المتداخلة على Windows.

## البداية والاستئناف

~~~powershell
$cli = (Resolve-Path .\scripts\blskill_cli.py).Path
$jobs = Join-Path $HOME "StudioJobs"
$p = Join-Path $jobs "Halo"
py -3 -B $cli doctor
py -3 -B $cli project init --workspace $jobs --name Halo --example halo
py -3 -B $cli status --project $p
~~~

المثال يأتي بمصدر جاهز للتجربة. للمشروع الحقيقي استعمل أمر إنشاء واحدًا فقط. عيّن `$p` لمسار الناتج. اختر المدخل حسب ما عندك.

| المدخل | أمر بعد `py -3 -B $cli` |
|---|---|
| منتج أو مشهد جديد | `project init --workspace $jobs --name Watch --workflow scene` |
| مشروع داخلي فارغ بحدود وأبعاد | `project init --workspace $jobs --name Lobby --workflow architecture_interior` |
| مثال مكتبي أو متجر | `project init --workspace $jobs --name Office --example corporate_office` أو `--example supermarket_v2` |
| نسخة محفوظة من Blender | `project init --workspace $jobs --name Shot --workflow scene --base "C:\Shots\base.blend"` |
| وصفة مكتبة V4 | `project init --workspace $jobs --name Orbit --recipe ..\studio-toolkit\examples\metro.json` |
| مشروع V4 فيه studio.json | `project attach --project "C:\Shots\MyProject" --workflow scene` ويمكن إضافة `--base` أو `--recipe` |
| مجلد من مشروع Foundation | `project init --workspace $jobs --name Import --from-project "C:\Legacy\acceptance\corporate_office"` |

ينشئ `project init` مجلدًا جديدًا وتعليمات العميلين. يُستنتج القالب من المثال أو المشروع، ويُختار القالب الداخلي عند غياب كل الخيارات للمحافظة على سلوك المشروع القديم. حدّد `--workflow scene` صراحة للمشاهد العامة. أمر `attach` يضيف ملفات سير العمل للمشروع القائم، ويحافظ على تعليماته الحالية. عند تعارض ملف استخدم مجلدًا جديدًا. إضافة سير العمل وحدها لا تستورد التعديلات من نافذة Blender المفتوحة.

الاستيراد ينسخ المواصفات والمسودة وملفات Python المباشرة داخل components وملف project_rules إن وُجد. راجعها قبل البناء وانقل أي مكتبات مساعدة أو خامات خاصة بالمشروع بنفسك إلى مساراته. لا يستورد بيئة Python أو نتائج واعتمادات قديمة. يظل المسار المطلق لملف `--base` مرجعًا خارجيًا. عند نقله حدّث المسار في `.blskill/project.json` وراجع الخطة واستبدلها. لا تغيّر ملفات المصدر أثناء عملية بناء. خيار `--disable-autoexec` يقيّد السكربتات المضمّنة في ملف Blender، ويظل كود المشروع الذي تشغله صراحة قادرًا على الوصول إلى الجهاز.

## من الوصف إلى مكوّنات

1. اكتب النتيجة والقيود في `model_spec.json`. عرّف كل عنصر بمعرّف يبدأ بحرف إنجليزي صغير، وطول حتى 48، ثم حروف صغيرة أو أرقام أو شرطة سفلية. استخدم أسماء وظيفية للمكوّنات. راجع [صيغة المشهد](../workflows/scene/model_spec.schema.json) أو [صيغة العمارة](../workflows/architecture_interior/model_spec.schema.json).
2. اكتب أسلوب التنفيذ في `execution_draft.json` وفق [الصيغة المشتركة](../workflows/architecture_interior/execution_draft.schema.json). لكل عنصر مكوّن بالمعرّف والقدرة نفسيهما. اربط كل مكوّن بمرحلة واحدة، وضع تبعياته في مراحل سابقة. تضاف المرحلة السابقة للتبعيات تلقائيًا لحفظ تسلسل نسخ Blender. `expected_objects` أسماء دقيقة. نص `validation` معيار يراجعه الوكيل، وأي شرط حتمي ضعه أيضًا كفحص برمجي.
3. خطّط ثم أنشئ هياكل الملفات. المسودة الفارغة تحتاج إلى تعبئة أولًا. المكوّن الفارغ يرفع `NotImplementedError` حتى ينجز الوكيل التنفيذ. يحفظ `component sync` الملفات الموجودة.

~~~powershell
py -3 -B $cli plan create --project $p
py -3 -B $cli component sync --project $p
py -3 -B $cli brief --project $p
py -3 -B $cli resolve --project $p --component lamp
py -3 -B $cli guide "إضاءة منتج"
py -3 -B $cli api --search "فتحة جدار" --limit 3
py -3 -B $cli api --symbol bpy.ops.mesh.primitive_cube_add --parameter size
py -3 -B $cli api --source geometry_nodes --search "instance objects on points"
~~~

يقرأ `brief` المرحلة اللازمة. أعطِ المنفّذ فقط مهمة التنفيذ، واحتفظ بالخطة والمراجعة عند المدير. اختصار السياق لا يقيّد صلاحيات الملفات. راجع [بناء المصباح](../examples/halo/src/scene_model/components/lamp.py) و[تصويره](../examples/halo/src/scene_model/components/portrait.py) و[فحص التمركز](../examples/halo/src/scene_model/validation/project_rules.py). ينفّذ العامل المكوّنات في Blender ويمرّر `spec` و`component`، ويضيف مجلد src ومكتبة studio_tools لمسار Python. أعد من `run(plan, stage=None)` قائمة تشخيصات لها severity وcode وmessage وsubject. القائمة الفارغة تعني اجتياز الفحص. عيّن كاميرا قبل النهاية.

## تطبيق قرار ومراجعته

ابدأ دائمًا من `status` و`next_actions`. في مثال المصباح اسم المهمة الأولى form. نفّذ الأوامر بالتتابع وتحقق من نجاح كل منها قبل متابعة التالي.

~~~powershell
py -3 -B $cli stage build form --project $p
py -3 -B $cli stage validate form --project $p
py -3 -B $cli stage preview form --project $p
~~~

افتح PNG المشار إليه في `result.inspect`. عند القبول نفّذ الأمر التالي بعد استبدال النص بما رأيته. عند وجود مشكلة استخدم `stage reject` مكان `stage accept` مع سبب محدد. عالج ملف المكوّن ثم أعد البناء والفحص والمعاينة.

~~~powershell
py -3 -B $cli stage accept form --project $p --note "وصْف ما عاينته وسبب القبول"
py -3 -B $cli status --project $p
py -3 -B $cli brief --project $p
~~~

كرّر على studio في هذا المثال. لا تعتبر `next_actions` تصريحًا آليًا بالقبول. بعد اعتماد جميع المراحل نفّذ كل أمر وتحقق من النتيجة.

~~~powershell
py -3 -B $cli build --project $p
py -3 -B $cli validate --project $p
py -3 -B $cli qa --project $p
~~~

افتح صور hero وfront وtop وclay في مجلد QA الجديد. أول صورتين لتقييم الكادر والواجهة، والثالثة للتوزيع، والرابعة لشكل المجسم بعيدًا عن الخامات. راجع اللقطة النهائية بإعدادات التسليم أيضًا. بعد نجاح المراجعة فقط سجّل النتيجة.

~~~powershell
py -3 -B $cli review --project $p --note "ما تحققت منه في الزوايا الأربع والحدود المتبقية"
py -3 -B $cli status --project $p
~~~

الملف الناتج `output/blend/model.blend`، والمراحل في `output/blend/stages`، والصور في `output/renders`، والسجلات في `output/logs`، ونتائج الفحص في `output/reports`. يعكس `reviewed` تسجيل المراجعة وسلامة الأدلة. جودة القرار من مسؤولية من فحص الصور. لا تنقل ملفًا يعتمد على مكتبات خارجية قبل حزم الأصول أو اختبار المسارات على جهاز التسليم.

## متى ترجع خطوة؟

| النتيجة | الإجراء |
|---|---|
| `pending` أو `rejected` | راجع `brief` وسبب الرفض ونفّذ أول مكوّن متاح. |
| `stale` أو `needs_rebuild` | راجع المصدر والصور والبصمات، ثم ابنِ من أول مرحلة تأثرت. لا تحرّر ملف المرحلة المعتمد يدويًا. |
| `PLAN_STALE` أو `PLAN_EXISTS` | قارن المواصفات والمسودة بالنسخ في `.blskill/inputs.json`. إذا كان التغيير مقصودًا نفّذ `plan create --project $p --replace`. تنتقل الخطة والحالة والإيصالات إلى `.blskill/archive` وتعود المراحل إلى الانتظار. تبقى ملفات Python. |
| `DEPENDENCY` | أعد اعتماد السابقة بعد فحصها. |
| `BUSY` | تأكد من انتهاء العملية صاحبة رقم PID في `.blskill/write.lock`. لا تزل قفلًا نشطًا. |
| `BLENDER_EXIT` أو `BLENDER_WORKER` | افحص رسالة Blender وملف السجل. راجع الإضافات والنسخة ومسارات الأصول. المهلة 600 ثانية لكل عملية خلفية. |

تغيير ملف مكوّن في مرحلته يوقفها وما بعدها. تغيير كود مشترك أو أصل ضمن assets أو ملف البداية قد يعيد الفحص من البداية. احتفظ بالأصول الكبيرة خارج مجلد المخرجات. ملفات مؤقتة في assets تؤثر في البصمات. تُحفظ النسخ المستبدلة من المخرجات الرئيسية في `output/history`. سجل القرارات في `.blskill/history.jsonl`. احفظ المشروع كاملًا وخصوصًا المجلد المخفي عند نقله.

## خيار فحص هندسي مستقل

فحص Blender الأساسي لا يحتاج إلى حزم إضافية في Python المضيف. عند طلب قياسات Trimesh أنشئ بيئة خاصة خارج المهارة. استعمل مفسّرها للفحص فقط. هذا المثال جُرّب مع Python 3.12.

~~~powershell
$qa = Join-Path $jobs ".qa-env"
py -3.12 -m venv $qa
$python = Join-Path $qa "Scripts\python.exe"
& $python -m pip install -r scripts/requirements-qa.txt
& $python -B $cli validate --project $p --require-trimesh
~~~

نفّذ هذا بدل التحقق النهائي العادي وقبل QA. إذا أعدت التحقق بعد المراجعة، أعد توليد صور QA ومراجعتها. راجع `mesh_summary` بنفسك، فقد تكون الشبكة المفتوحة مقصودة في القماش والأرضيات. راجع [حدود القياس](validation.md).
