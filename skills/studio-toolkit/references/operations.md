# تشغيل وظيفة واحدة أو وصفة

كل مسار هنا نسبي إلى مجلد studio-toolkit. حدّد BLENDER_EXE بمسار الملف التنفيذي إن لم يكن في PATH. شغّل الوصفة من Python المضيف. يفتح البرنامج Blender مع تعطيل التنفيذ التلقائي، ويعمل على الملفات المحفوظة فقط. يستخدم مشهدًا فارغًا للمشروع الجديد. عند تحديد --input يضيف العمليات إلى نسخة من الملف. يُرفض استبدال ملف موجود. المعاينة الاختيارية Cycles بنسبة 16 إلى 9، وإعداداتها مؤقتة بعد الحفظ. اكتب دائمًا إلى مسارات جديدة.

~~~powershell
py -3 scripts/execute.py examples/metro.json --out D:\Shots\Orbit-v01.blend --preview D:\Shots\Orbit-v01.png --frame 72
py -3 scripts/execute.py examples/street.json --out D:\Shots\Street-v01.blend
py -3 scripts/execute.py examples/panel.json --input D:\Shots\Street-v01.blend --out D:\Shots\Street-v02.blend
~~~

المثال الثالث يتطلب تثبيت 210 وفحصه أولًا. يمكن كتابة ملف JSON قصير مستقل. الترتيب يحسم التبعيات. تُحتسب المسافات بالمتر في مشروع جديد، والإضاءة في فضاء Blender الخطي، والسرعة الافتراضية للمشروع الجديد 24 إطارًا في الثانية.

~~~json
[
  {"op":"window","args":{"name":"Lobby","panes":4,"width":2.4}},
  {"op":"paint","args":{"object_name":"Glass","name":"Smoked","color":[0.04,0.12,0.18],"roughness":0.18}},
  {"op":"area","args":{"power":440,"size":4}},
  {"op":"camera","args":{"location":[3,-6,2],"target":[0,0,1.5],"lens":45}}
]
~~~

## اختيار الدالة

| العملية | العقد المختصر | اختبار واستخدام |
|---|---|---|
| window، street، skyline، platform | موقع نافذة وعرضها وعدد ألواحها، عدد كتل الشارع blocks، بذرة الأفق seed، طول المحطة length | كتل إجرائية بمقياس حقيقي. استعمل بدائل التفصيل عند الاقتراب |
| coach، travel | name موحّد للقطار، length، location، ثم distance وframes | حركة على Y مع تباطؤ وعجلات مستقلة. لا تحسب مسار انحناء أو توجيه سيارة |
| plant، scatter | location وheight لنبات بديل، أو object_name لنموذج بسيط مع count وseed وlow وhigh وexclusions | نسخ مرتبطة. الاستثناء مستطيل [xmin,ymin,xmax,ymax] يخص مركز النسخة، لا يضمن تباعدها |
| paint | object_name واسم خامة name وcolor وroughness وmetallic وemission | الاسم الموجود يُعاد استخدامه. سمّ الخامة الجديدة عند الرغبة بتغييرها |
| area، daylight | موقع وهدف وpower وsize، أو إعداد عالمي تجريبي | daylight يستبدل العالم ويغيّر عرض الألوان في نسخة العمل. لا تضفه لمشروع بإضاءة معتمدة |
| camera | location، target، lens، وعند الحركة end وend_target وframes | ينشئ كاميرا نشطة. يكتب مفاتيح موقع ودوران مستقلة. راجع الحجب على طول المسار |
| simulate | object_name، نوع kind بين ACTIVE وPASSIVE وCLOTH، وmass | يربط إعداد المحاكاة. افحص الشبكة وخبز المحاكاة على حدة |
| asset | kind=plan يحتاج 202، وtree يحتاج 72، وbolt يحتاج 137، وwindow أو door أو room أو stairs أو shelves أو column يحتاج 63 | فحص وجود هندسة جديدة. تحقّق من عناصر الإضافة المسجلة، ومن المقياس والموضع بعد الإنشاء |
| svg_path، editorial | data مسار SVG وscale أو cuts بأسماء اللقطات ومددها بالإطارات | 208 لإنشاء منحنى، 209 لإنشاء علامات زمنية ونص OTIO داخلي. لا يستورد ملف SVG كاملًا ولا ينشئ وسائط |
| panel | 210، intensity، new_rig | إنشاء rig ولوحة مع تعديل عقدة الشدة. استخدم false لإضافة لوحة لاستوديو قائم |
| shake | 204، كاميرا نشطة | يضيف طبقة اهتزاز. راجع العينات قبل اعتمادها |
| car_rig | 201 | ينشئ هيكل تحكم مستقلًا. اربط الأجزاء واضبط المحاور ثم اختبر الحركة والخبز |

## استدعاء مباشر في Blender

أضف مجلد scripts الموثوق إلى مسار البحث، ثم استورد الوظيفة المقصودة فقط. استعمل أسماء فريدة ولا تنفّذ وصفة الإعداد الأول من جديد على المشهد المعتمد. عند استخدام Blender في وضع edit أو pose عد لوضع الكائن عمدًا قبل الإنشاء. لا تحمّل recipe_worker في جلسة حية.

~~~python
import sys

sys.path.insert(0, r"C:\Studio\Blender-AI-Studio\skills\studio-toolkit\scripts")
import catalogue

catalogue.libs()
import studio_tools as st

bay = st.window(name="BayWest", width=2.2, height=1.6, panes=3)
assert len(bay.children) == 7
~~~

ملف scripts/studio_tools يحوي وحدات مستقلة. افتح وحدة المجال للاطلاع على التوقيع الكامل. اختبارات probes تستخدم مشاهد مؤقتة خاصة بها، وقد تعتمد على مكعب المصنع. لا تستورد دالة اختبار كأنها محوّل إنتاج.

## إعادة فحص المترو

~~~powershell
& $env:BLENDER_EXE --factory-startup --disable-autoexec -b D:\Shots\Orbit-v01.blend --python-exit-code 1 -P tests/metro_check.py
py -3 ../blender-core/scripts/run_in_blender.py --blend D:\Shots\Orbit-v01.blend --tool qa_check --require-pass -- --objects "Cab shell" "Wraparound glass" "Apron"
~~~

راجع [نتيجة الاختبار وتفسير التحذير](../../staged-production-director/references/metro.md).
