---
name: set-dressing
description: توزيع الدعائم في Blender. Set dressing and environmental storytelling placement for interiors and exteriors using prop density, narrative clusters, and readability rules.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: set dressing, dressing, storytelling props, interior dressing, clutter, narrative placement, set decals
  related-skills: blender-environment-kits, studio-toolkit, staged-production-director
---

# Set Dressing

## قرار اللقطة

ابنِ مجموعة انتظار حول كرسي ولوحة ووعاء نبات، واترك ممشى الركاب خاليًا. ضع العناصر الكبيرة أولًا وكرّر العناصر البعيدة ببيانات مشتركة وبذرة ثابتة.

**دليل القبول** — اعرض الكادر مصغّرًا. احذف أي عنصر يندمج مع حد البطل وافحص المسار عند أقرب مرور للعدسة، ثم اقرأ وظيفة كل عنقود.

للتنفيذ اقرأ [blender-environment-kits](../blender-environment-kits/SKILL.md). ابحث في [الكتالوج](../studio-toolkit/SKILL.md) قبل كتابة خوارزمية. في الجلسة الحية طابق أسماء الأدوات مع [MifBlender](../studio-mcp/SKILL.md). طبّق متطلبات الألعاب والتصدير أدناه عندما يستدعيها التسليم فقط. أعد للمدير نسخة الاختبار وما تغيّر وأي فرق باقٍ عن المرجع.

Story through placement. Controlled clutter. Readable clusters.

## When to Use

- Interior/exterior dressing passes
- Narrative prop clusters
- Avoiding empty or overstuffed spaces
- After modular layout is locked

## Workflow

```
Layout locked → Hero narrative props → Secondary clusters
  → Background filler → Decals/wear → Lighting check → QA
```

## Density Rules

| Zone | Density |
|------|---------|
| Hero interact zone | High intent, low noise |
| Midground | Supporting story clusters |
| Background | Sparse; silhouette only |
| Traversal path | Clearance for player/camera |

## Cluster Method

1. Pick a story beat (meal abandoned, workbench used, escape rushed)
2. Place 3–7 props that sell the beat
3. Add 1–2 wear/decal cues
4. Stop — do not fill every surface

## Prop Sources

- `prop-artist` for unique pieces
- Kitbash / modular libraries for filler
- Instance repeats; vary rotation/scale slightly

## Horror / Sparse Styles

- Fewer props, more meaning
- Negative space intentional
- Coordinate with `horror-style` / `psx-horror-style`

## Constraints

### MUST DO
- Dress after greybox navigation works
- Keep player/camera paths clear
- Instance repeated meshes

### MUST NOT DO
- Uniform clutter wallpaper
- Block doors/windows without story reason

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Story Clusters | `references/story-clusters.md` | When needed |
| Density Map | `references/density-map.md` | When needed |