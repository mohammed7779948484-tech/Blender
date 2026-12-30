"""Rank catalogue entries for a short task description. Shared by both inventories."""

import json
import re

from api_terms import CATALOGUE_ALIASES, STOP

# Translations count as the user's own word. Keys use the spelling returned by fold().
ARABIC = {
    "سوائل": "fluid",
    "سائل": "fluid",
    "ماء": "water",
    "مياه": "water",
    "محاكاه": "simulation",
    "عمائر": "building",
    "مباني": "building",
    "مبني": "building",
    "مبانٍ": "building",
    "واجهه": "facade",
    "عقار": "architecture",
    "مدن": "city",
    "مدينه": "city",
    "شارع": "street",
    "طريق": "road",
    "خرائط": "map",
    "تضاريس": "terrain",
    "جبال": "mountain",
    "اشجار": "tree",
    "شجر": "tree",
    "شجره": "tree",
    "عشب": "grass",
    "نباتات": "plant",
    "صخور": "rock",
    "ثلج": "snow",
    "مطر": "rain",
    "نار": "fire",
    "دخان": "smoke",
    "تدمير": "fracture",
    "تكسير": "fracture",
    "انفجار": "explosion",
    "خامات": "material",
    "خامه": "material",
    "زجاج": "glass",
    "زجاجه": "bottle",
    "خشب": "wood",
    "تظليل": "shader",
    "اضاءه": "light",
    "كاميرا": "camera",
    "حركه": "animation",
    "تحريك": "animation",
    "مشي": "walk",
    "شخصيه": "character",
    "شعر": "hair",
    "ملابس": "clothing",
    "قماش": "cloth",
    "سياره": "car",
    "سيارات": "car",
    "مركبه": "vehicle",
    "عظام": "rig",
    "عقد": "nodes",
    "صوت": "audio",
    "منتج": "product",
    "مهارات": "skills",
}

# Production words that the catalogues record under another name. These rank
# below a literal match, and each entry reads one way. Add the reverse when needed.
SYNONYMS = {
    "animating": ("animation", "animate"),
    "architectural": ("architecture",),
    "automobile": ("car", "vehicle", "rigacar"),
    "bones": ("armature", "rig"),
    "car": ("vehicle", "rigacar"),
    "character": ("human", "armature"),
    "cloth": ("garment",),
    "clothing": ("cloth", "garment"),
    "demolition": ("destruction", "fracture"),
    "destruction": ("fracture",),
    "distribute": ("scatter",),
    "explosion": ("fracture", "smoke", "fire"),
    "fabric": ("cloth", "garment"),
    "facade": ("building", "architecture"),
    "fluid": ("liquid", "water"),
    "foliage": ("tree", "plant", "vegetation"),
    "forest": ("tree", "vegetation"),
    "fur": ("hair",),
    "garment": ("cloth",),
    "glass": ("transparent", "translucent", "shader", "material"),
    "house": ("building", "architecture"),
    "landscape": ("terrain",),
    "lighting": ("light",),
    "liquid": ("fluid", "water"),
    "locomotion": ("animate", "animation", "armature", "retarget"),
    "marble": ("material",),
    "metal": ("material",),
    "metallic": ("material",),
    "mocap": ("motion", "retarget", "pose"),
    "plant": ("vegetation", "tree"),
    "rendering": ("render",),
    "rig": ("rigify", "rigging", "rigged", "rigs", "armature", "rigacar"),
    "rigging": ("rig", "rigify", "armature"),
    "scattering": ("scatter",),
    "shatter": ("fracture",),
    "sim": ("simulation", "simulate"),
    "simulation": ("simulate",),
    "stone": ("rock",),
    "street": ("road", "city"),
    "texturing": ("texture",),
    "vegetation": ("tree", "plant"),
    "vehicle": ("car", "wheel", "rigacar"),
    "walk": ("locomotion", "animate", "animation", "armature"),
    "water": ("fluid", "liquid"),
    "wood": ("material",),
}
# Expressions whose separate words point elsewhere, such as the Cycles renderer.
PHRASES = {
    "walk cycle": "locomotion",
    "run cycle": "locomotion",
    "دوره مشي": "locomotion",
}


def fold(text):
    """Casefold and merge the common Arabic spelling variants."""
    text = text.casefold()
    return text.translate(str.maketrans("أإآةى", "اااهي"))


ALIASES = {fold(k): v for k, v in CATALOGUE_ALIASES.items()}
for word, translation in ARABIC.items():
    ALIASES[word] = tuple(dict.fromkeys((translation, *ALIASES.get(word, ()))))


def singular(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def parse(query):
    """Return (typed word, literal terms, related terms) for each meaningful word."""
    text = " ".join(fold(query).split())
    for phrase, word in PHRASES.items():
        text = re.sub(rf"(?<!\S){phrase}(?!\S)", word, text)
    stop = {fold(word) for word in STOP}
    words = text.split()
    words = [w for w in words if w not in stop] or words
    groups = []
    for word in dict.fromkeys(words):
        literal = [word, *ALIASES.get(word, ALIASES.get(word.removeprefix("ال"), ()))]
        literal = list(dict.fromkeys(x for w in literal for x in (w, singular(w))))
        related = [s for w in literal for s in SYNONYMS.get(w, ())]
        groups.append((word, literal, [s for s in related if s not in literal]))
    return groups


def found(term, text, inside=False):
    """Match at a word start. Short terms must be whole words, so car is not card."""
    if inside and len(term) > 4 and term in text:
        return True
    end = r"s?(?![^\W_])" if len(term) < 4 else ""
    return bool(re.search(r"(?<![^\W_])" + re.escape(term) + end, text))


def names(text):
    """Split camel case so nodes matches MolecularNodes. Keep the original too."""
    return fold(re.sub(r"([a-z])([A-Z])", r"\1 \2", text) + " " + text)


def weight(group, identity, detail):
    _, literal, related = group
    if any(found(t, identity, inside=True) for t in literal):
        return 6
    if any(found(t, detail) for t in literal):
        return 4
    if any(found(t, identity) for t in related):
        return 2
    return int(any(found(t, detail) for t in related))


def rank(entries, query, fields, limit=8):
    """Return [(entry, unmatched words)], best first.

    `fields` maps an entry to its identity text and its descriptive text. Entries that
    satisfy every word win. Without one, return the closest partial matches so that
    an extra word does not read as a missing capability.
    """
    groups = parse(query)
    scored = []
    for entry in entries:
        identity, detail = fields(entry)
        # API names in prose stay whole, so tree is not GeometryNodeTree.
        identity, detail = names(identity), fold(detail)
        weights = [weight(g, identity, detail) for g in groups]
        missing = [g[0] for g, w in zip(groups, weights) if not w]
        scored.append((len(missing), -sum(weights), entry, missing))
    scored.sort(key=lambda s: s[:2])
    full = [(entry, missing) for count, _, entry, missing in scored if not count]
    if full:
        return full
    partial = [(e, missing) for count, _, e, missing in scored if count < len(groups)]
    return partial[:limit]


def note(results, other):
    """Explain a partial or empty answer. Callers print this on stderr."""
    if not results:
        return f"No match. Try one broader word or search {other}."
    if results[0][1]:
        return (
            "No entry matches every word. Showing the closest partial matches. "
            f"Also search {other}."
        )
    return ""


def browser_matcher():
    """Return JavaScript that applies the same vocabulary in the offline pages."""
    words = sorted({*ALIASES, *SYNONYMS, *PHRASES.values()})
    expanded = {}
    for word in words:
        # Keep single words only. parse() would drop a stop word or split a phrase.
        for _, literal, related in parse(word)[:1]:
            expanded[word] = [*literal, *related]
    vocabulary = json.dumps(
        dict(
            words=expanded,
            phrases=PHRASES,
            stop=sorted({fold(word) for word in STOP}),
        ),
        ensure_ascii=True,
        separators=(",", ":"),
    )
    return "const vocabulary=" + vocabulary + ";" + BROWSER


BROWSER = r"""
const known=new Map(Object.entries(vocabulary.words));
const escaped=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const fold=s=>s.toLowerCase().replace(/[\u0623\u0625\u0622]/g,'\u0627').replace(/\u0629/g,'\u0647').replace(/\u0649/g,'\u064a');
const singular=w=>w.length>4&&w.endsWith('ies')?w.slice(0,-3)+'y':w.length>3&&w.endsWith('s')&&!w.endsWith('ss')?w.slice(0,-1):w;
function parseQuery(query){
 let text=fold(query).trim().split(/\s+/).join(' ');
 for(const [phrase,word] of Object.entries(vocabulary.phrases))text=(' '+text+' ').replace(' '+phrase+' ',' '+word+' ').trim();
 const words=text.split(' ').filter(Boolean),kept=words.filter(w=>!vocabulary.stop.includes(w));
 return (kept.length?kept:words).map(w=>{
  const terms=[w,w.replace(/^\u0627\u0644/,''),singular(w)].flatMap(v=>[v,...(known.get(v)||[])]);
  return [...new Set(terms)].map(term=>({term,at:new RegExp('(?<![\\p{L}\\p{N}])'+escaped(term)+(term.length<4?'s?(?![\\p{L}\\p{N}])':''),'u')}));
 });
}
// Count the matched words. A long term may also start inside a compound name.
function matchedWords(groups,name,text){
 name=fold(name);text=fold(text);
 return groups.filter(g=>g.some(({term,at})=>at.test(name)||at.test(text)||term.length>4&&name.includes(term))).length;
}
"""
