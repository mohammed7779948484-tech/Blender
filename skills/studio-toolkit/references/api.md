# البحث في واجهة Blender البرمجية

ابدأ من فهرس الأدوات والدوال المتاحة. حين تحتاج اسم أمر أو وحدة معامل أو منافذ عقدة، استعلم من مجلد studio-toolkit. لا يتطلب البحث اتصالًا أو مشروعًا أو تشغيل Blender.

~~~powershell
py -3 -B scripts/api.py --search "مصباح"
py -3 -B scripts/api.py --search "توزيع عناصر على نقاط" --source geometry_nodes
py -3 -B scripts/api.py --symbol bpy.ops.mesh.primitive_cube_add --parameter size
py -3 -B scripts/api.py --symbol bmesh.ops.bevel
py -3 -B scripts/api.py --search "فتحة جدار"
py -3 -B scripts/api.py --symbol object.boolean_auto_difference
py -3 -B scripts/search.py 58 --details
py -3 -B scripts/api.py --check
~~~

يستخدم البحث كلمات عربية وإنجليزية محددة. جرّب اسمًا إنجليزيًا أو رمزًا دقيقًا عند غياب النتائج. يعرض --symbol التوقيع أو خصائص الأمر والعقدة. استخدم --parameter عندما تكون معاملات الأمر مفهرسة كلٌّ على حدة. قد تتغير مقابس العقدة بتغيير وضعها. عند ظهور toolkit_row راجع صف الإضافة في الكتالوج وتحقق من توفرها وأثرها الفعلي في نسخة اختبار على جهازك.

## مصادر البيانات

يتحقق --check من بصمات 11 فهرسًا وعدد السجلات في كل فهرس. يحوي [سجل المصادر](api/provenance.json) الإصدارات والبصمات. السجلات الـ5,804 تشمل خصائص وطرقًا وعقدًا وتواقيع، ويختلف عددها عن عدد الأدوات القابلة للتشغيل.

- استُخرج 4,960 رمزًا من نواة Blender و264 عقدة بإعداداتها الافتراضية من Blender 5.2.6 LTS على Linux. تأكد من تطابق الإصدار عند التنفيذ.
- 410 تعريفات مختارة لـ BMesh وmathutils وbpy.data من [fake-bpy-module-5.2](https://pypi.org/project/fake-bpy-module-5.2/) بإصدار 20260730. راجع [رخصة MIT](api/fake-bpy-module-LICENSE.txt).
- 170 تعريف أمر لست إضافات من فحص أقدم على 5.2.2 وارد في بيانات المستخدم. يعرض الفهرس الحالة المحلية unknown حتى يتأكد الوكيل من البيئة الحالية عبر أدوات الكتالوج. توجد في السجل حالات سابقة فشلت أو ألغيت. لا تُعامل ظهور الرمز كدليل على نجاحه.
