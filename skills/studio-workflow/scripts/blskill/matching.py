"""Shared deterministic phrase/token scoring for human intent and extracted API records."""

import re
import unicodedata

STOP = {
    "a",
    "an",
    "the",
    "to",
    "on",
    "in",
    "with",
    "for",
    "of",
    "using",
    "and",
    "create",
    "make",
    "build",
    "add",
    "how",
    "do",
    "في",
    "من",
    "على",
    "مع",
    "كيف",
    "عمل",
    "اصنع",
    "اضف",
    "إنشاء",
}
ALIASES = {
    "شطف": ("bevel",),
    "حواف": ("edge", "edges"),
    "إضاءة": ("light",),
    "كاميرا": ("camera",),
    "حفظ": ("save",),
    "مصباح": ("lamp", "light"),
    "مكعب": ("cube",),
    "قص": ("cut", "boolean"),
    "فتح": ("opening",),
    "فتحة": ("opening", "boolean"),
    "فتحات": ("opening",),
    "نافذة": ("window",),
    "جدار": ("wall",),
    "باب": ("door", "opening"),
    "مسار": ("path",),
    "منحنى": ("curve",),
    "توزيع": ("instance", "scatter"),
    "تكرار": ("instance",),
    "نقاط": ("points",),
    "عناصر": ("objects",),
    "عجلة": ("wheel",),
    "خامة": ("material",),
    "خامات": ("materials", "material"),
    "شفافية": ("opacity", "alpha", "transparent"),
    "إضائه": ("إضاءة", "light"),
    "اضاءة": ("إضاءة", "light"),
    "عدسة": ("lens", "camera"),
    "بعد": ("distance",),
    "بؤري": ("focal", "lens"),
    "دوران": ("rotate", "rotation"),
    "تحريك": ("animation", "keyframe"),
    "لون": ("color",),
    "حجم": ("size", "scale"),
    "كرة": ("sphere",),
    "حلقة": ("torus",),
    "اسطوانة": ("cylinder",),
    "أسطوانة": ("cylinder",),
    "معدن": ("metallic",),
    "خشونة": ("roughness",),
    "تنعيم": ("smooth",),
    "تصيير": ("render",),
    "رندر": ("render",),
    "تصدير": ("export",),
    "استيراد": ("import",),
    "تجميع": ("collection",),
    "منظور": ("perspective",),
    "موضع": ("location",),
    "doorway": ("door", "opening"),
    "entrance": ("door", "opening", "storefront"),
    "cut": ("difference", "boolean"),
    "hole": ("opening", "boolean"),
    "instance": ("instances", "instancing", "points"),
    "objects": ("object", "instance"),
    "shelves": ("shelf", "shelving"),
    "aisles": ("aisle", "circulation"),
    "نافذه": ("نافذة", "window"),
    "فتحه": ("فتحة", "opening"),
    "جدران": ("جدار", "wall"),
    "رفوف": ("رف", "shelf", "shelving"),
    "ثلاجات": ("تبريد", "refrigeration"),
    "ممرات": ("ممر", "aisle", "circulation"),
}


def tokens(value):
    value = unicodedata.normalize("NFKC", str(value))
    value = (
        re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
        .lower()
        .replace("_", " ")
        .replace("-", " ")
    )
    value = re.sub(r"(?<![ء-ي])ال(?=[ء-ي])", "", value)
    return [
        x for x in re.findall(r"[a-z0-9]+|[\u0600-\u06ff]+", value) if x not in STOP
    ]


def expanded(value):
    base = set(tokens(value))
    return base | {item for token in base for item in ALIASES.get(token, ())}


def coverage(query, fields, phrases=(), priority=0):
    """Prefer contiguous, specific phrases; penalize broad one-word coincidences."""
    query_tokens = expanded(query)
    if not query_tokens:
        return 0, []
    score = float(priority)
    matched = set()
    for value, weight in fields:
        field_tokens = expanded(value)
        hits = query_tokens & field_tokens
        if hits:
            matched |= hits
            score += weight * len(hits) / max(1, len(query_tokens))
    normalized = " ".join(tokens(query))
    for phrase in phrases:
        parts = tokens(phrase)
        if parts and " ".join(parts) in normalized:
            score += 5 + 1.5 * len(parts)
            matched |= set(parts)
    score += 4 * len(matched) / max(1, len(query_tokens))
    return round(score, 3), sorted(matched)
