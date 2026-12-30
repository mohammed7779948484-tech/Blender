# Blender AI Studio 5.1.1

تعمل المهارات الـ43 مع Codex وClaude Code على Windows. يبدأ الوكيل من [مدير الإنتاج](skills/staged-production-director/SKILL.md) و[خريطة التخصصات](skills/staged-production-director/references/routing.md). يختار طريقة العمل حسب طلبك ويعطي المنفذ مهمة واحدة بعد كل مراجعة. يبقى المشروع على بنية الاستوديو التي استُخدمت في الإصدار الرابع.

[البدء على Windows](skills/studio-setup/references/start-ar.md) · [دليل التثبيت المرئي](skills/studio-setup/references/start-ar.html) · [فهرس الأدوات](skills/studio-toolkit/references/catalogue-ar.html) · [المصادر](skills/studio-setup/references/sources.md)

![مثال المترو](skills/studio-toolkit/examples/Orbit.png)

## ما الذي أُضيف؟

- [توثيق المراجعات](skills/staged-production-director/references/continuity.md) داخل مهارة المدير. يسجل قرارًا بصريًا مع بصمات المشهد والمعاينات والمصادر التي تختارها، ويكشف ما يحتاج إلى إعادة فحص.
- [بحث واجهة Blender](skills/studio-toolkit/references/api.md) في مكتبة الأدوات. ابحث عن التوقيع أو المعامل قبل كتابة كود جديد، وتحقق من الإضافات بالكتالوج الموجود.

الأداتان اختياريتان. يمكنك متابعة مشروع V4 مباشرة دون ترحيل أو إنشاء مسودة أو قالب جديد.

## تنزيل الإصدار المعتمد

تجد حزمة **v5.1.1** في [صفحة الإصدار على GitHub](https://github.com/mohammed7779948484-tech/Blender/releases/tag/v5.1.1). تحتوي الحزمة على المهارات الـ43 وأدلتها وسكربتاتها. للاستخدام على Windows اتبع [دليل التثبيت والتحديث](skills/studio-setup/references/start-ar.md).

## التطوير على المستودع الأصلي

استنسخ المستودع مرة واحدة. إذا كانت لديك نسخة مرتبطة به، افتحها وتابع التطوير عليها.

~~~powershell
git clone https://github.com/mohammed7779948484-tech/Blender.git
cd Blender
git fetch origin --tags
~~~

يبقى [الإصدار الرابع](https://github.com/mohammed7779948484-tech/Blender/tree/v4.0.0) مرجعًا للمقارنة. لفتحه في مجلد منفصل مع إبقاء تعديلاتك الحالية، نفّذ الأمرين التاليين من داخل المستودع. اختر مجلدًا غير موجود للنسخة الإضافية.

~~~powershell
git worktree add --detach ../Studio-V4 v4.0.0
git diff --stat v4.0.0 v5.1.1 -- skills
~~~

احتفظ بمشاريع Blender ونسخها الاحتياطية خارج مستودع المهارات.

لتطوير ميزة جديدة أنشئ فرعًا من main واحفظ كل تغيير مستقل في commit. لا تغيّر وسوم الإصدارات المنشورة. حدّث قائمة التوزيع والاختبارات عند إضافة مهارة. شغّل الاختبارات من جذر المستودع باستخدام Python 3.11 أو أحدث، واضبط BLENDER_EXE لفحص مثال المترو.

~~~powershell
py -3 -B skills/studio-setup/tests/test_bundle.py
py -3 -B skills/studio-setup/tests/test_native.py
~~~
