---
name: studio-setup
description: "إعداد أو تحديث أو إزالة منظومة Blender AI Studio على Windows وربط المهارات المشتركة وإنشاء مشروع قابل للاستئناف. Use for Windows installation, project scaffolding, Codex or Claude Code skill discovery and repair."
---

# إعداد الاستوديو

ابدأ بـ[دليل التشغيل بالعربية](references/start-ar.md) أو [النسخة المرئية](references/start-ar.html). الأوامر التالية من مجلد هذه المهارة بعد فك الحزمة إلى مكان دائم. يلزم Python 3.11+ ويفضّل 3.12 مع Blender 5.2 LTS. يدعم المشغّل اختيار 5.3، ويتطلب ذلك إعادة فحص الأدوات. أبقِ النسخة الأصلية من كل مشروع خارج حزمة المهارات.

1. اكتشف التطبيقات المثبتة. اختر Codex أو Claude أو Both حسب المطلوب. عند غياب أحدهما ابدأ بالمتوفر. أغلق Blender قبل إعداد الإضافة. لا تغلق عملية المستخدم تلقائيًا. لا تُعدّل إعدادات تطبيق غير مختار.
2. شغّل المعاينة ثم الربط. عند وجود مجلد سابق مستقل يتوقف الربط قبل الكتابة. احتفظ بنسخة منه خارج مسار اكتشاف المهارات ثم أعد المحاولة بعد معالجة التعارض. عند تعذر إعداد MCP تبقى روابط المهارات صالحة. راجع رسالة أداة Mif ثم كرر التثبيت أو استخدم الوضع المحلي.
3. نفّذ التحقق، أعد تشغيل العميل، واختبر اتصال [studio-mcp](../studio-mcp/SKILL.md) على مشهد فارغ. تحقق من الوظائف المحلية عبر [studio-toolkit](../studio-toolkit/SKILL.md). لا تعتبر وجود الملفات دليل اتصال.
4. أنشئ مشروعًا خارج المهارات. استدعِ [المدير](../staged-production-director/SKILL.md) على مجلد المشروع. عند العودة ابدأ من سجل الاستمرارية وآخر نسخة معتمدة.

~~~powershell
.\scripts\Install.ps1 -Agent Both -DryRun
.\scripts\Install.ps1 -Agent Both
.\scripts\Verify.ps1 -Agent Both
py -3 scripts/project.py Orbit --agent-notes
~~~

يستخدم التثبيت روابط مجلدات لكل مستخدم إلى هذه النسخة. تراجع عن الروابط فقط باستعمال Uninstall.ps1 مع SkipMcp. راجع [الضمانات والحدود](references/start-ar.md) قبل إزالة خادم مسجّل أو تحديثه. راجع [مصادر الإصدار](references/sources.md) عند تحديث التخصصات.

لإنشاء مشروع متعدد المراحل نفّذ `py -3 scripts/project.py Halo --workflow scene` أو اختر `architecture_interior`. ينشئ المسار تعليمات العميلين. للمشاريع القائمة راجع [التحديث وربط المشروع](../studio-workflow/references/operations-ar.md).
