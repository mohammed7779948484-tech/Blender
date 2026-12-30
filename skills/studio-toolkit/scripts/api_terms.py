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
    "أشجار": ("tree",),
    "اشجار": ("tree",),
    "شجرة": ("tree",),
    "مبنى": ("building",),
    "مباني": ("building",),
    "عمارة": ("architect", "building"),
    "سيارة": ("car", "vehicle"),
    "عجلات": ("wheel",),
    "شخصيات": ("character",),
    "هندسة": ("geometry",),
    "نمذجة": ("modeling",),
    "حركة": ("motion", "animation"),
    "صور": ("image",),
    "فيديو": ("video",),
    "صوت": ("audio",),
    "فيزياء": ("physics",),
    "محاكاة": ("simulation",),
    "ماء": ("fluid", "water"),
    "سوائل": ("fluid",),
    "شبكة": ("mesh",),
    "مكتبة": ("library",),
    "قياس": ("measure", "length"),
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


# Only translate non-English input in literal catalogue searches.
CATALOGUE_ALIASES = {
    key: tuple(term for term in values if term.isascii())
    for key, values in ALIASES.items()
    if not key.isascii()
}


def catalogue_terms(query):
    return [
        (word, *CATALOGUE_ALIASES.get(word.removeprefix("ال"), ()))
        for word in query.casefold().split()
    ]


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
