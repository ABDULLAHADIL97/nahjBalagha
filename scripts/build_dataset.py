#!/usr/bin/env python3
"""
Build the complete, verified Arabic Nahj al-Balagha dataset for 'درر نهج البلاغة'
from the canonical Dr. Subhi al-Salih edition (compiled by Al-Sharif al-Radi).
"""
import json
import os
import re
from pathlib import Path

SOURCE_JSON = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "12c3a00d-8efe-4fb0-8c95-1e612fcbd82f/scratch/openshialib_ar.json"
)
OUT_DIR = Path("/home/antigravity/durar-nahj-al-balagha/data")
OUT_DIR.mkdir(parents=True, exist_ok=True)

DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
ARABIC_LETTER_RE = re.compile(r"[\u0621-\u064A\u0671]")

# Undiacritized words ending in Alef Maqsura (ى) rather than Ya (ي)
ALEF_MAQSURA_WORDS = {
    "على", "إلى", "الى", "حتى", "متى", "لدى", "أتى", "اتى", "رأى", "راى",
    "هدى", "تقوى", "أولى", "اولى", "أخرى", "اخرى", "موسى", "عيسى", "يحيى",
    "مصطفى", "مرتضى", "أعلى", "اعلى", "أدنى", "ادنى", "كفى", "سعى", "قضى",
    "مضى", "أعطى", "اعطى", "أوصى", "اوصى", "تعالى", "بلى", "سوى", "معنى",
    "مدى", "ذكرى", "بشرى", "مرضى", "موتى", "قتلى", "غنى", "فتى", "أذى", "اذى",
    "أسى", "اسى", "نهى", "صلى", "قوى", "عظمى", "كبرى", "صغرى", "حسنى", "مأوى",
    "مثوى", "شتى", "أقوى", "أبقى", "أغنى", "أهدى", "أرضى", "يخشى", "يرضى",
    "يبقى", "ينسى", "يرى", "جرى", "بنى", "دعوى", "شكوى", "نجوى", "بلوى",
    "فتوى", "سلوى", "رؤى", "قرى", "ضحى", "ورى", "ثرى", "أبى", "عصى", "مشى",
    "رمى", "بكى", "فدى", "وقى", "وفى", "طغى", "لظى", "مستوى", "منتهى",
    "مجرى", "مرعى", "مغزى", "أعمى", "أشقى", "أدعى", "أوفى", "أصفى", "أجلى",
    "أخفى", "أقسى", "أمضى", "أسرى", "يتقى", "يهدى", "يدعى", "يسعى", "تولى",
    "تزكى", "استوى", "اهتدى", "اقتدى", "اشترى", "افترى", "ابتلى", "انتهى",
    "انقضى", "ارتضى", "استغنى", "استعلى", "استعصى", "تمنى", "تجلى", "تردى",
    "تعدى", "تلقى", "تغشى", "تأبى", "تأتى", "تأنى", "تبارى", "تمادى", "تعادى",
    "تنادى", "تراضى", "تغاضى", "تقاضى", "تساوى", "توارى", "توالى", "يتمنى",
    "يتولى", "يبتلى", "ينتهى", "يرتضى", "يستغنى", "يستوى", "يهتدى", "يقتدى",
    "يشترى", "تحتوى", "مجرى", "فأتى", "وأتى", "فرأى", "ورأى", "وكفى", "فكفى",
    "وعلى", "فعلى", "وإلى", "فإلى", "وحتى", "فحتى", "ومتى", "ولدَى", "ولدى",
    "والهدى", "بالهدى", "الهدى", "التقوى", "والتقوى", "بالتقوى", "الأولى",
    "الأخرى", "والأخرى", "الأعلى", "الأدنى", "الغنى", "والغنى", "الفتى", "الأذى",
    "المرضى", "الموتى", "القتلى", "الكبرى", "الصغرى", "العظمى", "الحسنى",
    "المأوى", "المثوى", "الذكرى", "البشرى", "الدعوى", "الشكوى", "النجوى",
    "البلوى", "الثرى", "الورى", "القرى", "الضحى", "الهوى", "والهوى", "بالهوى",
    "هوى", "نوى", "طوى", "روى", "زوى", "سقى", "شقى", "تلا", "جنى", "حوى",
    "خلا", "ألقى", "أغوى", "أحيى", "أجرى", "أسرى", "أردى", "أفنى", "أبقى",
    "أعلى", "أدلى", "أبدى", "أغضى", "أولى", "أزكى", "أزرى", "أنسى", "أورى",
    "يؤتى", "يلقى", "يحيى", "يفنى", "يقضى", "يمضى", "ينأى", "يدلى", "يبدى",
    "يتصدى", "تصدى", "تسمى", "سمى", "عزى", "ربى", "زكى", "أولى", "المعنى",
    "بالمعنى", "المدى", "الرضا", "يرتجى", "ارتجى", "استقصى",
    "اقتضى", "احتوى", "انطوى", "استشفى", "المستشفى", "الأسى", "العمى", "الضنى",
    "أنى", "فأنى", "وأنى", "أيسرى", "يمنى", "يسرى", "سفلى", "وسطى", "قربى",
    "القربى", "للقربى", "تترى", "شتى", "فحوى", "جدوى", "عدوى", "رعوى", "مسعى",
    "مأتى", "مرمى", "منحى", "ملجأ", "منأى", "منتدى", "مقتدى", "مهتدى", "مرتضى",
    "المرتضى", "المصطفى", "المجتبى", "المنتهى", "للمنتهى", "المستوى", "الأقوى",
    "الأتقى", "الأزكى", "الأبهى", "الأسمى", "الأغلى", "الأحرى", "الأجدر",
}

# Build lookup normalized with ی -> ى
ALEF_MAQSURA_BASE = {w.replace("ى", "ي") for w in ALEF_MAQSURA_WORDS}


def convert_word_persian_ya(word: str) -> str:
    """Convert Persian ی (U+06CC) in a single Arabic token to ي or ى accurately."""
    if "ی" not in word:
        return word

    # Replace non-final ی (followed later in the token by an Arabic letter) with ي
    chars = list(word)
    # Find index of last Arabic letter (including ی)
    last_letter_idx = -1
    for i, ch in enumerate(chars):
        if ARABIC_LETTER_RE.match(ch) or ch == "ی":
            last_letter_idx = i

    for i, ch in enumerate(chars):
        if ch == "ی":
            if i != last_letter_idx:
                chars[i] = "ي"
            else:
                # Final ی: check surrounding diacritics and base word
                after = "".join(chars[i + 1 :])
                # Look at diacritics immediately preceding i (after the previous consonant)
                prev_diac = ""
                j = i - 1
                while j >= 0 and DIACRITICS_RE.match(chars[j]):
                    prev_diac = chars[j] + prev_diac
                    j -= 1

                # If final ی has shadda or any haraka/tanwin attached to it, it MUST be ي
                if any(d in after for d in ("\u0651", "\u064E", "\u064F", "\u0650", "\u064B", "\u064C", "\u064D")):
                    chars[i] = "ي"
                elif "\u0650" in prev_diac:  # Kasra before final ی -> ي (في، الذي، قاضي)
                    chars[i] = "ي"
                elif "\u064E" in prev_diac:  # Fatha before final ی -> ى (على، إلى، تعالى، أزرى)
                    # Exception: أَيْ (explanatory "meaning") has sukun on ي
                    if "\u0652" in after:
                        chars[i] = "ي"
                    else:
                        chars[i] = "ى"
                else:
                    # Undiacritized final ی: check dictionary
                    stripped = DIACRITICS_RE.sub("", "".join(chars)).replace("ی", "ي")
                    stripped_clean = re.sub(r"[^\u0621-\u064A]", "", stripped)
                    if stripped_clean in ALEF_MAQSURA_BASE:
                        chars[i] = "ى"
                    else:
                        chars[i] = "ي"
    return "".join(chars)


def clean_arabic_text(text: str, is_heading: bool = False) -> str:
    if not text:
        return ""
    # Normalize Persian Kaf
    t = text.replace("ک", "ك")
    # Clean ZWNJ artifacts:
    # e.g. 'رضَیِ\u200cَ' -> remove stray vowel before ZWNJ when followed by another haraka/shadda
    t = re.sub(r"[\u064E\u064F\u0650]\u200c([\u064E\u064F\u0650\u0651])", r"\1", t)
    t = t.replace("\u200c", "")

    # Convert Persian ی token-by-token
    tokens = re.split(r"(\s+)", t)
    t = "".join(convert_word_persian_ya(tok) if not tok.isspace() else tok for tok in tokens)

    # Fix attached or standalone 'ص' for (صلى الله عليه وآله) — verified exact token set (never touches verbs like أَخلِص / يَنقُص / اخصُص / تُشخِص)
    t = re.sub(
        r"(اللّهِ|اللَّهِ|الله|النّبِيّ|النَّبِيّ|النّبِيّينَ|النبي|نَبِيّهُ|نَبِيّهِ|الرّسُولُ|الرّسُولِ|بِالرّسُولِ|رَسُولُهُ|رَسُولَهُ|رَسُولِهِ|الرسول|للرسول|مُحَمّدٍ|مُحَمَّدٍ|مُحَمّداً|مُحَمّدٌ|الأمُيّّ|الأُمّيّ|الصّادِقُ|الأَطهَرِ|الرضّيّ|كَرِيماً|بِدَاوُدَ|آدَمَ|فَبَالَغَ|كَانَ|بِهِ|عَلَيهِ|مَعَهُ|فَقَالَ|قَالَ|يَمِينِهِ|فَأَمَرَهُ|غُسلَهُ|بَعدِهِ|رَسُولُ اللّهِ|رَسُولَ اللّهِ|رَسُولِ اللّهِ)\s*ص(?=[\s،.؛:؟!\)\(]|$)",
        r"\1 (صلى الله عليه وآله)",
        t,
    )

    # Restore proper name 'علي' and 'الرضي' where undiacritized context clearly indicates the name
    t = re.sub(r"(بن|ابن|الإمام|أبي الحسن|أمير المؤمنين)\s+على(?=\s|$|[،.؛:؟!\(\)])", r"\1 علي", t)
    t = t.replace("قال الرضى", "قال الرضي").replace("الشريف الرضى", "الشريف الرضي")

    # Replace standalone manuscript abbreviation 'ع' with (عليه السلام)
    t = re.sub(r"(^|[\s\(])ع(?=[\s،.؛:؟!\)]|$)", r"\1(عليه السلام)", t)
    # Fix double parentheses if '(ع)' existed
    t = t.replace("((عليه السلام))", "(عليه السلام)")

    # Fix occasional merged 'سُبحَانَهُوَ' -> 'سُبحَانَهُ وَ' and editorial word-joins
    t = re.sub(r"(سُبحَانَهُ|تَعَالَى|عَزّ وَ جَلّ)(وَ|لَا|إِنّ)", r"\1 \2", t)
    t = t.replace("عندانصرافه", "عند انصرافه").replace("عندمسيره", "عند مسيره")
    # Fix stray single linebreaks inside a saying before 'عند'
    t = re.sub(r"(?<!\n)\n(عند|عِندَ)", r" \1", t)

    if is_heading:
        # Fix known epub heading word-join typos (only in editorial chapter titles, never matn)
        for prefix in ("فيها", "لما", "بعد", "عند", "ما", "هو", "هذا", "لا"):
            t = re.sub(rf"(^|\s)({prefix})([أإآاابتثجحخدذرزسشصضطظعغفقكلمنهوي])", lambda m: fix_heading_join(m), t)
        # Clean leading numbers like "1- " or "383-3"
        t = re.sub(r"^\d+-\d*\s*", "", t).strip()
        # Normalize spaces around punctuation
        t = re.sub(r"\s+", " ", t).strip()
    else:
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n{3,}", "\n\n", t).strip()

    return t


VALID_PREFIX_WORDS = {
    "فيها": {"فيها"},
    "لما": {"لما"},
    "بعد": {"بعد"},
    "عند": {"عند"},
    "ما": {"ما"},
    "هو": {"هو"},
    "هذا": {"هذا"},
    "لا": {"لا"},
}

def fix_heading_join(m):
    lead, pref, nxt = m.group(1), m.group(2), m.group(3)
    # Only split known unambiguous heading joins: فيها+X, لما+X, بعد+X, هذا+ال..., وهو+أ/ي/ت/ا
    if pref == "فيها":
        return f"{lead}فيها {nxt}"
    if pref == "لما" and nxt in "قأإبأغواعت":
        return f"{lead}لما {nxt}"
    if pref == "بعد" and nxt in "اأإفم":
        return f"{lead}بعد {nxt}"
    if pref == "عند" and nxt in "مق":
        return f"{lead}عند {nxt}"
    if pref == "هذا" and nxt == "ا":
        return f"{lead}هذا {nxt}"
    return m.group(0)


def extract_chapter_paragraphs(ch):
    paras = []
    for b in ch.get("blocks", []):
        if b.get("type") == "p":
            txt = clean_arabic_text(b.get("text", ""), is_heading=False)
            if txt:
                paras.append(txt)
    return paras


def strip_diacritics(s: str) -> str:
    return DIACRITICS_RE.sub("", s)


def make_short_title_for_hikma(num: int, text: str) -> str:
    """Create a concise, authentic title from the opening clause of a saying."""
    plain = strip_diacritics(text)
    # Strip opening formula 'قال (عليه السلام)' or 'و قال (عليه السلام)'
    plain = re.sub(r"^(?:و\s*)?(?:قال|قيل له|روي عنه|سئل|أوصى)\s*\(عليه السلام\)\s*[:؛،\-]?\s*", "", plain).strip()
    words = plain.split()
    snippet = " ".join(words[:7])
    if len(words) > 7:
        snippet += "..."
    return snippet


def main():
    with open(SOURCE_JSON, "r", encoding="utf-8") as f:
        raw = json.load(f)

    chapters = raw["chapters"]
    items = []

    # 1. Al-Sharif al-Radi Introduction (ch 1)
    intro_ch = chapters[1]
    intro_paras = extract_chapter_paragraphs(intro_ch)
    items.append({
        "id": "intro-1",
        "type": "intro",
        "num": 0,
        "title": "مقدمة السيد الشريف الرضي (رحمه الله)",
        "ref": "نهج البلاغة — مقدمة الجامع السيد الشريف الرضي (تحقيق صبحي الصالح)",
        "text": "\n\n".join(intro_paras),
        "sections": [],
    })

    # 2. Sermons: ch 3 .. 480
    i = 3
    while i < 481:
        ch = chapters[i]
        if ch.get("depth") == 1:
            m = re.match(r"^(\d+)-", ch["title"].strip())
            num = int(m.group(1))
            title = clean_arabic_text(ch["title"], is_heading=True)
            main_paras = extract_chapter_paragraphs(ch)
            sections = []
            if main_paras:
                sections.append({"heading": "", "text": "\n\n".join(main_paras)})
            j = i + 1
            while j < 481 and chapters[j].get("depth") == 2:
                sub_title = clean_arabic_text(chapters[j]["title"], is_heading=True)
                sub_paras = extract_chapter_paragraphs(chapters[j])
                if sub_paras:
                    sections.append({"heading": sub_title, "text": "\n\n".join(sub_paras)})
                j += 1
            full_text = "\n\n".join(
                (f"【{s['heading']}】\n{s['text']}" if s["heading"] else s["text"])
                for s in sections
            )
            items.append({
                "id": f"khutba-{num}",
                "type": "khutba",
                "num": num,
                "title": title or f"الخطبة رقم {num}",
                "ref": f"نهج البلاغة — الخطب، الخطبة رقم {num} (تحقيق صبحي الصالح)",
                "text": full_text,
                "sections": sections if len(sections) > 1 else [],
            })
            i = j
        else:
            i += 1

    # 3. Letters: ch 482 .. 565
    i = 482
    while i < 566:
        ch = chapters[i]
        if ch.get("depth") == 1:
            m = re.match(r"^(\d+)-", ch["title"].strip())
            num = int(m.group(1))
            title = clean_arabic_text(ch["title"], is_heading=True)
            main_paras = extract_chapter_paragraphs(ch)
            sections = []
            if main_paras:
                sections.append({"heading": "", "text": "\n\n".join(main_paras)})
            j = i + 1
            while j < 566 and chapters[j].get("depth") == 2:
                sub_title = clean_arabic_text(chapters[j]["title"], is_heading=True)
                sub_paras = extract_chapter_paragraphs(chapters[j])
                if sub_paras:
                    sections.append({"heading": sub_title, "text": "\n\n".join(sub_paras)})
                j += 1
            full_text = "\n\n".join(
                (f"【{s['heading']}】\n{s['text']}" if s["heading"] else s["text"])
                for s in sections
            )
            items.append({
                "id": f"kitab-{num}",
                "type": "kitab",
                "num": num,
                "title": title or f"الكتاب رقم {num}",
                "ref": f"نهج البلاغة — الكتب والرسائل، الكتاب رقم {num} (تحقيق صبحي الصالح)",
                "text": full_text,
                "sections": sections if len(sections) > 1 else [],
            })
            i = j
        else:
            i += 1

    # 4. Sayings (Hikam) + Ghareeb chapter: ch 567 .. 1056
    hikam = []
    ghareeb = []
    i = 567
    while i < 1057:
        ch = chapters[i]
        if ch.get("depth") == 1:
            m = re.match(r"^(\d+)-", ch["title"].strip())
            if m:
                num = int(m.group(1))
                paras = extract_chapter_paragraphs(ch)
                full_text = "\n\n".join(paras)
                hikam.append({
                    "id": f"hikma-{num}",
                    "type": "hikma",
                    "num": num,
                    "title": make_short_title_for_hikma(num, full_text),
                    "ref": f"نهج البلاغة — قصار الحكم، الحكمة رقم {num} (تحقيق صبحي الصالح)",
                    "text": full_text,
                    "sections": [],
                })
                i += 1
            else:
                # Ghareeb chapter header (ch 827)
                j = i + 1
                g_num = 0
                while j < 1057 and chapters[j].get("depth") == 2:
                    g_num += 1
                    sub_title = clean_arabic_text(chapters[j]["title"], is_heading=True)
                    sub_paras = extract_chapter_paragraphs(chapters[j])
                    full_text = "\n\n".join(sub_paras)
                    ghareeb.append({
                        "id": f"ghareeb-{g_num}",
                        "type": "ghareeb",
                        "num": g_num,
                        "title": f"من غريب كلامه ({g_num}): {make_short_title_for_hikma(g_num, full_text)}",
                        "ref": f"نهج البلاغة — باب المختار من غريب كلامه، الفقرة رقم {g_num} (شرح الشريف الرضي، تحقيق صبحي الصالح)",
                        "text": full_text,
                        "sections": [],
                    })
                    j += 1
                i = j
        else:
            i += 1

    # Sort hikam cleanly by canonical number (fixes 357/356 swap)
    hikam.sort(key=lambda x: x["num"])
    items.extend(hikam)
    items.extend(ghareeb)

    # Verification assertions
    counts = {}
    empty_items = []
    for it in items:
        counts[it["type"]] = counts.get(it["type"], 0) + 1
        if not it["text"].strip():
            empty_items.append(it["id"])

    print("Counts:", counts, "Total:", len(items))
    print("Empty items:", empty_items)
    assert counts["intro"] == 1
    assert counts["khutba"] == 241
    assert counts["kitab"] == 79
    assert counts["hikma"] == 480
    assert counts["ghareeb"] == 9
    assert len(empty_items) == 0, f"Found empty items: {empty_items}"

    # Verify zero remaining Persian ک or ی or ZWNJ
    all_str = json.dumps(items, ensure_ascii=False)
    for bad in ("ک", "ی", "\u200c"):
        cnt = all_str.count(bad)
        print(f"Remaining {bad!r}: {cnt}")
        assert cnt == 0

    out_path = OUT_DIR / "nahj-al-balagha.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "meta": {
                    "title": "نهج البلاغة",
                    "author": "أمير المؤمنين الإمام علي بن أبي طالب (عليه السلام)",
                    "compiler": "الشريف أبو الحسن محمد الرضي الموسوي (ت 406 هـ)",
                    "editor": "تحقيق وضبط الدكتور صبحي الصالح",
                    "counts": counts,
                    "total": len(items),
                },
                "items": items,
            },
            f,
            ensure_ascii=False,
            separators=(",", ":"),
        )
    print(f"Saved {out_path} ({os.path.getsize(out_path):,} bytes)")

    # Print sample cleaned entries for manual inspection
    for sample_id in ("khutba-1", "kitab-31", "hikma-4", "hikma-21", "hikma-70", "hikma-356", "hikma-477", "ghareeb-1"):
        it = next(x for x in items if x["id"] == sample_id)
        print(f"\n[{it['id']}] {it['title'][:80]}")
        print(f"  REF: {it['ref']}")
        print(f"  TXT: {it['text'][:220]}")


if __name__ == "__main__":
    main()
