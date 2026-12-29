# Blender AI Studio

منظومة مهارات لإخراج مشاهد Blender وتنفيذها ومراجعتها مع Codex وClaude Code. يجمع الإصدار الرابع 43 مهارة، منها مدير الإنتاج و28 تخصصًا تنفيذيًا و11 تخصصًا فنيًا، إضافة إلى الإعداد والاتصال ومكتبة الأدوات.

[دليل التثبيت على Windows](skills/studio-setup/references/start-ar.md) · [منهجية المدير](skills/staged-production-director/SKILL.md) · [خريطة التخصصات](skills/staged-production-director/references/routing.md) · [تقرير الاختبارات](skills/studio-toolkit/references/validation.md) · [المصادر والتراخيص](skills/studio-setup/references/sources.md)

![مشهد المترو من مثال Orbit](skills/studio-toolkit/examples/Orbit.png)

## التطوير

يحفظ الوسم `v4.0.0` ملفات الحزمة الأصلية كما وُزّعت. نطوّر على `main` ونستخدم فرعًا لكل تحسين مستقل. يمكن مقارنة التغييرات بالنسخة الأولى في أي وقت.

```powershell
git switch -c feature/camera-review
git diff --stat v4.0.0
```

ضع كل تعديل داخل المهارة المسؤولة عنه. عند إضافة مهارة أو أداة جديدة راجع أعداد المكونات في المثبّت والاختبارات، وحدّث خريطة التخصصات أو الفهرس حسب الحاجة. افصل تقارير التجارب المحلية وملفات المشاريع عن أمثلة الإصدار المعتمدة.

## اختبار التغييرات

شغّل اختبارات الحزمة من جذر المستودع باستخدام Python 3.11 أو أحدث. لفحص مثال المترو أيضًا، عيّن متغير البيئة `BLENDER_EXE` إلى مسار ملف Blender التنفيذي قبل تشغيل الاختبارات.

```powershell
py -3 -B skills/studio-setup/tests/test_bundle.py
git status --short
```

لإنشاء حزمة توزيع من الملفات المسجلة في النسخة الحالية، يُستخدم الأمر التالي مع اسم ملف جديد لكل إصدار.

```powershell
git archive --format=zip --prefix=Blender-AI-Studio/ --output=../Blender-AI-Studio-dev.zip HEAD
```
