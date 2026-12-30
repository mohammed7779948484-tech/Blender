---
name: studio-toolkit
description: "اختيار مكتبات وإضافات Blender القابلة للاستدعاء بالكود، فحصها وتثبيتها وتشغيل وصفات المشاهد. Use before writing custom bpy code for geometry, materials, animation, lighting, vehicles, scattering, extensions and reusable automation."
---

# اختصر التنفيذ بدالة مثبتة

[فهرس عربي قابل للبحث](references/catalogue-ar.html) · [أدلة الفحص وحدودها](references/validation.md)

حدّد الأثر المرئي وقيد السياق أولًا. ابحث بالاسم أو بالعربية أو بمعرّف الصف. راجع شروط الاستدعاء ودليل القبول والبديل. استخدم أصغر أداة تؤدي المهمة. اختبرها في بيئة الهدف على نموذج صغير قبل إدخالها في مشروع فعلي. اقرأ [دليل العمليات](references/operations.md) و[سياسة الفحص والتثبيت](references/catalogue.md) حسب الحاجة.

عند الحاجة إلى أمر أو معامل من Python استخدم [البحث المحلي في API](references/api.md) عبر `py -3 -B scripts/api.py --search "مصباح"` ثم استعلم عن الرمز المطلوب. تحقّق من توافقه مع البيئة الفعلية قبل الاعتماد عليه.

~~~powershell
py -3 scripts/search.py أشجار
py -3 scripts/search.py 210 --details
py -3 scripts/discover.py --out inventory.json
py -3 scripts/verify.py --out native.json --strict
py -3 scripts/verify.py --tool 210 --out panel.json --strict
py -3 scripts/search.py --report panel.json --passed
~~~

- **جلسة حية** ابدأ بـ [studio-mcp](../studio-mcp/SKILL.md) واكتشف الأمر المتخصص. تحقق من الإضافة المفعّلة في نفس الملف. لا تنفذ سكربتات الاختبار داخل مشهد المستخدم.
- **خلفية** افحص اسم العملية ومدخلاتها عبر الكتالوج. نفّذ وصفة أو ملفًا مستقلًا عبر [blender-core](../blender-core/SKILL.md). ابحث في أدواته باستخدام --list قبل بناء وظيفة إضافية.
- **أدوات تحتاج نافذة** راجع [اختبارات Windows](references/ui-probes.md). **عملية مستقلة** راجع [الفحص الخارجي](references/external-probes.md). لا تستورد مكتبات التعلم الثقيلة إلى Blender لمجرد توفرها على الجهاز.
- **غير متاح** أظهر البديل وحدود الفرق. لا ترقّ تصنيف hold أو reference أو candidate بمجرد وجود ملف. عند اختيار مرشح جديد أثبت عملية بعينها في جلسة مستقلة وسجّل النتيجة محليًا. لا تعتمد على أدلة الأرشيف كفحص لجهاز المستخدم.

احتفظ بإعدادات المشروع والنتائج في مجلد المشروع الذي أنشأته [studio-setup](../studio-setup/SKILL.md). عند تجديد الكتالوج اربط الصف بالمصدر والتوافق والمنع والبديل وفحص ذي أثر مقاس. لا تثبت جميع الأدوات دفعة واحدة.
