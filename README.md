# Blender AI Studio 5.1

تعمل المهارات الـ43 مع Codex وClaude Code على Windows. يبدأ الوكيل من [مدير الإنتاج](skills/staged-production-director/SKILL.md) و[خريطة التخصصات](skills/staged-production-director/references/routing.md). يختار طريقة العمل حسب طلبك ويعطي المنفذ مهمة واحدة بعد كل مراجعة. يبقى المشروع على بنية الاستوديو التي استُخدمت في الإصدار الرابع.

[البدء على Windows](skills/studio-setup/references/start-ar.md) · [دليل التثبيت المرئي](skills/studio-setup/references/start-ar.html) · [فهرس الأدوات](skills/studio-toolkit/references/catalogue-ar.html) · [المصادر](skills/studio-setup/references/sources.md)

![مثال المترو](skills/studio-toolkit/examples/Orbit.png)

## ما الذي أُضيف؟

- [توثيق المراجعات](skills/staged-production-director/references/continuity.md) داخل مهارة المدير. يسجل قرارًا بصريًا مع بصمات المشهد والمعاينات والمصادر التي تختارها، ويكشف ما يحتاج إلى إعادة فحص.
- [بحث واجهة Blender](skills/studio-toolkit/references/api.md) في مكتبة الأدوات. ابحث عن التوقيع أو المعامل قبل كتابة كود جديد، وتحقق من الإضافات بالكتالوج الموجود.

الأداتان اختياريتان. يمكنك متابعة مشروع V4 مباشرة دون ترحيل أو إنشاء مسودة أو قالب جديد.

## الإصدارات في Git

| الوسم | المحتوى |
|---|---|
| v4.0.0 | حزمة الاستوديو الأصلية بمهاراتها الـ43 |
| v5.0.0 | تجربة مستقلة تضمنت مشغّل studio-workflow والقوالب. احتفظ بها عند الحاجة إلى متابعة مشروع سابق يستخدم .blskill. |
| v5.1.0 | الإصدار الخامس المبني على طريقة الاستوديو الأصلية، مع المزايا المدمجة في المهارات الحالية. |

إذا حمّلت ملف Git بصيغة bundle فأنشئ المستودع أولًا. لا يحتوي ملف ZIP على تاريخ Git.

~~~powershell
git clone .\Blender-AI-Studio-v5.1.bundle Blender-AI-Studio
~~~

لفتح V4 بجانب أحدث إصدار مع الاحتفاظ بالتعديلات الحالية، نفّذ من داخل مستودع Git الأمر التالي. اختر مسارًا غير موجود للنسخة الإضافية.

~~~powershell
git worktree add --detach ../Studio-V4 v4.0.0
git diff --stat v4.0.0 v5.1.0 -- skills
~~~

لفتح التجربة السابقة في مجلد مستقل استخدم `git worktree add --detach ../Studio-V5-legacy v5.0.0`. المسار الذي تشغله أو تربطه بالعميل هو الذي يحدد الإصدار المستخدم. لا يلزم تغيير أي ملف في المشروع عند المقارنة. وتظل ملفات عملك ومشاهدك خارج مستودع المهارات. افصل نسخها الاحتياطية عن إصدارات المنظومة.

لتطوير ميزة جديدة أنشئ فرعًا من main واحفظ كل تغيير مستقل في commit. لا تغيّر وسوم الإصدارات المنشورة. حدّث قائمة التوزيع والاختبارات عند إضافة مهارة. شغّل الاختبارات من جذر المستودع باستخدام Python 3.11 أو أحدث، واضبط BLENDER_EXE لفحص مثال المترو.

~~~powershell
py -3 -B skills/studio-setup/tests/test_bundle.py
py -3 -B skills/studio-setup/tests/test_native.py
~~~
