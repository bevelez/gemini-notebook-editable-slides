#!/usr/bin/env python3
"""Sync gemini-notebook-editable-slides from the live factory manifests (EN 390 + Global 136 + JA 351 = up to 877 decks).

Reads:
  - <factory_dir>/manifest.json        (39 styles x 10 layouts = 390 English decks)
  - <factory_dir>/i18n_manifest.json   (optional Global Languages default decks: 39 JA + 39 ZH + 39 ES + 19 across zh-tw, tr, pt, ko, fr, it, vi, ar = 136 decks)
  - <factory_dir>/ja_351_manifest.json (optional Japanese non-default layout combos: 351 JA decks -> 390/390 JA total)

Regenerates cleanly & idempotently:
  - README.md
  - DIRECTORY_390.md
  - catalog_390.json
  - docs/index.html

Usage:
  python3 scripts/sync_from_factory.py
  python3 scripts/sync_from_factory.py --dry-run
  python3 scripts/sync_from_factory.py --factory-dir /path/to/factory_390
"""
from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import re
from datetime import datetime, timezone
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_FACTORY_DIR = pathlib.Path(
    os.environ.get(
        "FACTORY_390_DIR",
        str(REPO_ROOT / "data" / "factory_390"),
    )
)

REPO_URL = "https://github.com/bevelez/gemini-notebook-editable-slides"
REPO_BLOB_BASE = f"{REPO_URL}/blob/main"
SECRET_MENU_URL = "https://github.com/bevelez/gemini-notebook-secret-menu"
EXPLORER_URL = "https://bevelez.ai/editable-slides/"
STYLE_MAKER_URL = "https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720"
START_GUIDE_URL = "https://bevelez.ai/start/#c-3-2b"
DRIVE_FOLDER_URL = "https://drive.google.com/drive/folders/1ZE-hFE9W-GXAR4hR4UBpiTSlFBaJNSsU"
NOTEBOOK_URL = "https://notebook.google.com/"

CHAT_PROMPT_EN = (
    "Make a 5-slide editable PowerPoint (.pptx) presentation from my checked sources "
    "using the Editable Slides blueprint in my checked style file."
)

LAYOUT_META = [
    {
        "num": "01",
        "code": "L01",
        "key": "L01_PANORAMIC_HORIZON",
        "slug": "horizon-panorama",
        "label": "Horizon Panorama",
        "tagline": "Full-bleed art + open-sky title",
        "file": "layouts/01_horizon_panorama.md",
        "featured_style": "15",
    },
    {
        "num": "02",
        "code": "L02",
        "key": "L02_CENTER_PROSCENIUM",
        "slug": "center-stage",
        "label": "Center Stage",
        "tagline": "Centered plaque + symmetrical art",
        "file": "layouts/02_center_stage.md",
        "featured_style": "04",
    },
    {
        "num": "03",
        "code": "L03",
        "key": "L03_TOP_FRIEZE_3COL",
        "slug": "banner-3-cols",
        "label": "Banner + 3 Cols",
        "tagline": "Wide top banner + 3 stat columns",
        "file": "layouts/03_banner_3_cols.md",
        "featured_style": "07",
    },
    {
        "num": "04",
        "code": "L04",
        "key": "L04_TECHNICAL_DRAFTING",
        "slug": "blueprint-grid",
        "label": "Blueprint Grid",
        "tagline": "Drafting sidebar + framed cutaway",
        "file": "layouts/04_blueprint_grid.md",
        "featured_style": "02",
    },
    {
        "num": "05",
        "code": "L05",
        "key": "L05_DIAGONAL_ZINE_SLASH",
        "slug": "split-angle",
        "label": "Split Angle",
        "tagline": "Bold diagonal slash + full art right",
        "file": "layouts/05_split_angle.md",
        "featured_style": "24",
    },
    {
        "num": "06",
        "code": "L06",
        "key": "L06_SWISS_MODULAR_GRID",
        "slug": "poster-grid",
        "label": "Poster Grid",
        "tagline": "Bold modular boxes + giant number",
        "file": "layouts/06_poster_grid.md",
        "featured_style": "09",
    },
    {
        "num": "07",
        "code": "L07",
        "key": "L07_WASHI_SCROLL_BLEED",
        "slug": "scroll-layout",
        "label": "Scroll Layout",
        "tagline": "Framed title plaque + feathered art",
        "file": "layouts/07_scroll_layout.md",
        "featured_style": "01",
    },
    {
        "num": "08",
        "code": "L08",
        "key": "L08_RETRO_HUD_BEZEL",
        "slug": "retro-frame",
        "label": "Retro Frame",
        "tagline": "Wide art screen + lower console box",
        "file": "layouts/08_retro_frame.md",
        "featured_style": "20",
    },
    {
        "num": "09",
        "code": "L09",
        "key": "L09_OBSIDIAN_MONOLITH",
        "slug": "dark-editorial",
        "label": "Dark Editorial",
        "tagline": "Hairline rules + right centerpiece",
        "file": "layouts/09_dark_editorial.md",
        "featured_style": "08",
    },
    {
        "num": "10",
        "code": "L10",
        "key": "L10_MAGAZINE_COVER_SPREAD",
        "slug": "editorial-frame",
        "label": "Editorial Frame",
        "tagline": "Magazine masthead + framed centerpiece",
        "file": "layouts/10_editorial_frame.md",
        "featured_style": "16",
    },
]

LAYOUT_ORDER = {item["key"]: idx for idx, item in enumerate(LAYOUT_META)}
LAYOUT_BY_KEY = {item["key"]: item for item in LAYOUT_META}
LAYOUT_BY_SLUG = {item["slug"]: item for item in LAYOUT_META}

LANG_META = [
    ("ja", "日本語", "Japanese", "lang-ja"),
    ("zh", "简体中文", "Simplified Chinese", "lang-zh"),
    ("es", "Español", "Spanish", "lang-es"),
    ("zh-tw", "繁體中文", "Traditional Chinese", "lang-global-other"),
    ("tr", "Türkçe", "Turkish", "lang-global-other"),
    ("pt", "Português", "Portuguese", "lang-global-other"),
    ("ko", "한국어", "Korean", "lang-global-other"),
    ("fr", "Français", "French", "lang-global-other"),
    ("it", "Italiano", "Italian", "lang-global-other"),
    ("vi", "Tiếng Việt", "Vietnamese", "lang-global-other"),
    ("ar", "العربية", "Arabic (RTL)", "lang-global-other"),
]
LANG_ORDER = {code: idx for idx, (code, *_rest) in enumerate(LANG_META)}
LANG_INFO = {
    code: {"native": native, "en": en_name, "anchor": anchor}
    for code, native, en_name, anchor in LANG_META
}
FULL_39_LANGS = ("ja", "zh", "es")

SHOWCASE_CARDS = [
    {
        "style_num": "32",
        "title": "#32 Sunlit 3D Cel-Shaded HD",
        "layout": "Horizon Panorama",
        "img": "assets/showcase/32_sunlit_3d_cel_hd.jpg",
        "docs_img": "assets/32_sunlit_3d_cel_hd.jpg",
        "style_file": "styles/32_sunlit_3d_cel_hd.md",
    },
    {
        "style_num": "07",
        "title": "#07 Cathedral Stained Glass",
        "layout": "Banner + 3 Cols",
        "img": "assets/showcase/07_stained_glass_mosaic.jpg",
        "docs_img": "assets/07_stained_glass_mosaic.jpg",
        "style_file": "styles/07_stained_glass_mosaic.md",
    },
    {
        "style_num": "01",
        "title": "#01 Ukiyo-e Edo Woodblock",
        "layout": "Scroll Layout",
        "img": "assets/showcase/01_ukiyoe_edo_woodblock.jpg",
        "docs_img": "assets/01_ukiyoe_edo_woodblock.jpg",
        "style_file": "styles/01_ukiyoe_edo_woodblock.md",
    },
    {
        "style_num": "06",
        "title": "#06 Prussian Blue Cyanotype",
        "layout": "Blueprint Grid",
        "img": "assets/showcase/06_cyanotype_blueprint.jpg",
        "docs_img": "assets/06_cyanotype_blueprint.jpg",
        "style_file": "styles/06_cyanotype_blueprint.md",
    },
    {
        "style_num": "09",
        "title": "#09 1980s Retro Space Screenprint",
        "layout": "Poster Grid",
        "img": "assets/showcase/09_1980s_aerospace_screenprint.jpg",
        "docs_img": "assets/09_1980s_aerospace_screenprint.jpg",
        "style_file": "styles/09_1980s_aerospace_screenprint.md",
    },
    {
        "style_num": "18",
        "title": "#18 2-Tone Soy-Ink Risograph",
        "layout": "Split Angle",
        "img": "assets/showcase/18_risograph_zine_2tone.jpg",
        "docs_img": "assets/18_risograph_zine_2tone.jpg",
        "style_file": "styles/18_risograph_zine_2tone.md",
    },
]

CRAFT_FAMILIES = [
    ("01", "Print & Woodblock", ["01", "11", "18", "19"]),
    ("02", "Paper & Grid", ["03", "13", "16", "22"]),
    ("03", "Technical & Cutaway", ["02", "06", "25", "31"]),
    ("04", "Obsidian & Gold", ["07", "08", "12", "14"]),
    ("05", "Neon & Vector", ["05", "09", "20", "36"]),
    ("06", "Painted Worlds", ["10", "15", "21", "38"]),
    ("07", "Miniature & Craft", ["04", "17", "27", "29"]),
    ("08", "Retro & Arcade", ["23", "24", "26", "28"]),
    ("09", "3D & Futurism", ["30", "32", "33", "34"]),
    ("10", "Ink & Watercolor", ["35", "37", "39"]),
]


def extract_pres_id(val: str) -> str:
    if not val:
        return ""
    m = re.search(r"/d/([a-zA-Z0-9_-]+)", val)
    if m:
        return m.group(1)
    cleaned = val.strip()
    if re.fullmatch(r"[a-zA-Z0-9_-]{15,}", cleaned):
        return cleaned
    return ""


def build_slides_urls(pid: str, raw_url: str = "") -> tuple[str, str, str]:
    pid = pid or extract_pres_id(raw_url)
    if not pid:
        return "", "", ""
    edit_url = f"https://docs.google.com/presentation/d/{pid}/edit?usp=sharing"
    copy_url = f"https://docs.google.com/presentation/d/{pid}/copy"
    pptx_url = f"https://docs.google.com/presentation/d/{pid}/export/pptx"
    return edit_url, copy_url, pptx_url


def resolve_repo_md_path(md_filename: str, is_default: bool, raw_md_path: str = "") -> str:
    fname = md_filename or (pathlib.Path(raw_md_path).name if raw_md_path else "")
    if not fname:
        return ""
    if is_default and (REPO_ROOT / "styles" / fname).exists():
        return f"styles/{fname}"
    if (REPO_ROOT / "combos" / fname).exists():
        return f"combos/{fname}"
    if (REPO_ROOT / "styles" / fname).exists():
        return f"styles/{fname}"
    return f"styles/{fname}" if is_default else f"combos/{fname}"


def resolve_repo_topic_path(raw_topic_path: str) -> str:
    if not raw_topic_path:
        return ""
    fname = pathlib.Path(raw_topic_path).name
    if (REPO_ROOT / "topics" / fname).exists():
        return f"topics/{fname}"
    return ""


def load_factory_data(
    factory_dir: pathlib.Path,
) -> tuple[dict[str, Any], list[dict[str, Any]], str, dict[str, str]]:
    manifest_path = factory_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Factory manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    i18n_path = factory_dir / "i18n_manifest.json"
    i18n_entries: list[dict[str, Any]] = []
    i18n_timestamps: list[str] = []
    extra_folders: dict[str, str] = {}
    if i18n_path.exists():
        raw_i18n = json.loads(i18n_path.read_text(encoding="utf-8"))
        if isinstance(raw_i18n, list):
            i18n_entries.extend(raw_i18n)
        elif isinstance(raw_i18n, dict):
            ts = raw_i18n.get("updated_at") or raw_i18n.get("created_at") or ""
            if ts:
                i18n_timestamps.append(ts)
            for key in ("entries", "proofs", "decks", "items"):
                if isinstance(raw_i18n.get(key), list):
                    i18n_entries.extend(raw_i18n[key])
                    break

    ja_351_path = factory_dir / "ja_351_manifest.json"
    if ja_351_path.exists():
        raw_ja = json.loads(ja_351_path.read_text(encoding="utf-8"))
        if isinstance(raw_ja, dict):
            ts = raw_ja.get("updated_at") or raw_ja.get("created_at") or ""
            if ts:
                i18n_timestamps.append(ts)
            if raw_ja.get("public_folder_url"):
                extra_folders["ja"] = raw_ja["public_folder_url"]
            ja_entries = raw_ja.get("entries", [])
        elif isinstance(raw_ja, list):
            ja_entries = raw_ja
        else:
            ja_entries = []
        seen_keys = {
            (
                str(e.get("lang", "")).lower().strip(),
                str(e.get("style_num", "")).zfill(2),
                e.get("layout_key", ""),
            )
            for e in i18n_entries
        }
        for je in ja_entries:
            sig = (
                str(je.get("lang", "ja")).lower().strip(),
                str(je.get("style_num", "")).zfill(2),
                je.get("layout_key", ""),
            )
            if sig not in seen_keys:
                i18n_entries.append(je)
                seen_keys.add(sig)

    i18n_updated = max(i18n_timestamps) if i18n_timestamps else ""
    return manifest, i18n_entries, i18n_updated, extra_folders


def normalize_catalog(
    manifest: dict[str, Any],
    i18n_raw: list[dict[str, Any]],
    i18n_updated: str = "",
    extra_folders: dict[str, str] | None = None,
) -> dict[str, Any]:
    raw_entries = manifest.get("entries", [])
    decks: list[dict[str, Any]] = []
    styles_map: dict[str, dict[str, Any]] = {}

    for e in raw_entries:
        num = str(e.get("style_num", "")).zfill(2)
        slug = e.get("style_slug", "")
        sname = e.get("style_name", "")
        lkey = e.get("layout_key", "")
        lmeta = LAYOUT_BY_KEY.get(lkey, {})
        lslug = e.get("layout_slug") or lmeta.get("slug", "")
        llabel = e.get("layout_label") or lmeta.get("label", lkey)
        is_default = bool(e.get("is_default"))
        topic = e.get("clean_topic") or e.get("topic") or ""
        topic_rel = resolve_repo_topic_path(e.get("topic_path", ""))
        style_rel = resolve_repo_md_path(
            e.get("md_filename", ""), is_default, e.get("md_path", "")
        )
        pid = extract_pres_id(e.get("presentation_id") or e.get("slides_url") or "")
        edit_url, copy_url, pptx_url = build_slides_urls(pid, e.get("slides_url", ""))
        is_live = bool(pid) and (
            e.get("status") in {"done", "exported", "live"} or is_default
        )
        status = "done" if is_live else "pending"

        deck = {
            "key": e.get("key") or f"{num}__{lkey}",
            "style_num": num,
            "style_slug": slug,
            "style_name": sname,
            "layout_key": lkey,
            "layout_slug": lslug,
            "layout_label": llabel,
            "is_default": is_default,
            "topic": topic,
            "topic_file": topic_rel,
            "style_file": style_rel,
            "status": status,
            "presentation_id": pid if is_live else "",
            "google_slides_url": edit_url if is_live else "",
            "make_copy_url": copy_url if is_live else "",
            "pptx_download_url": pptx_url if is_live else "",
            "counts": e.get("counts") or {},
        }
        decks.append(deck)

        st = styles_map.setdefault(
            num,
            {
                "num": num,
                "slug": slug,
                "name": sname,
                "default_layout_key": "",
                "default_layout_slug": "",
                "default_layout_label": "",
                "default_topic": "",
                "style_file": "",
                "default_slides_url": "",
                "default_pptx_url": "",
                "live_count": 0,
                "total_count": 0,
            },
        )
        st["total_count"] += 1
        if is_live:
            st["live_count"] += 1
        if is_default:
            st["default_layout_key"] = lkey
            st["default_layout_slug"] = lslug
            st["default_layout_label"] = llabel
            st["default_topic"] = topic
            st["style_file"] = style_rel
            st["default_slides_url"] = edit_url if is_live else ""
            st["default_pptx_url"] = pptx_url if is_live else ""

    decks.sort(key=lambda d: (int(d["style_num"]), LAYOUT_ORDER.get(d["layout_key"], 99)))
    styles_list = [styles_map[k] for k in sorted(styles_map.keys(), key=int)]

    # Normalize global language entries (supports 136-deck global wave + 351 JA combos = 487 global decks!)
    global_decks: list[dict[str, Any]] = []
    by_lang_style: dict[str, dict[str, dict[str, Any]]] = {}
    by_lang_combo: dict[str, dict[str, dict[str, Any]]] = {}

    for g in i18n_raw:
        lang = str(g.get("lang", "")).lower().strip()
        num = str(g.get("style_num", "")).zfill(2)
        lkey = g.get("layout_key", "")
        lslug = g.get("layout_slug") or LAYOUT_BY_KEY.get(lkey, {}).get("slug", "")
        llabel = (
            g.get("layout_label")
            or LAYOUT_BY_KEY.get(lkey, {}).get("label")
            or LAYOUT_BY_SLUG.get(lslug, {}).get("label", lslug)
        )
        raw_md = g.get("combo_md_path") or g.get("md_path") or g.get("md_filename") or ""
        md_name = g.get("md_filename") or (pathlib.Path(raw_md).name if raw_md else "")
        is_def_i18n = bool(
            g.get("is_default")
            or (num in styles_map and styles_map[num]["default_layout_key"] == lkey)
        )
        style_rel = resolve_repo_md_path(md_name, is_def_i18n, raw_md)
        pid = extract_pres_id(g.get("presentation_id") or g.get("slides_url") or "")
        edit_url, copy_url, pptx_url = build_slides_urls(pid, g.get("slides_url", ""))
        is_live = bool(pid) and g.get("status", "pending") in {"done", "exported", "live"}
        info = LANG_INFO.get(lang, {"native": g.get("lang_label") or lang, "en": lang, "anchor": "lang-global-other"})
        combo_key = g.get("key") or f"{num}__{lkey}"
        item = {
            "id": g.get("id") or f"i18n_{lang}_{num}",
            "key": combo_key,
            "lang": lang,
            "lang_label": g.get("lang_label") or info["native"],
            "lang_en": info["en"],
            "style_num": num,
            "style_name": g.get("style_name") or styles_map.get(num, {}).get("name", ""),
            "layout_key": lkey,
            "layout_slug": lslug,
            "layout_label": llabel,
            "is_default": is_def_i18n,
            "topic_native": g.get("topic_native") or g.get("topic") or "",
            "topic_en": g.get("topic_en", ""),
            "style_file": style_rel,
            "chat_prompt_native": g.get("chat_prompt_native", ""),
            "status": "done" if is_live else "pending",
            "presentation_id": pid if is_live else "",
            "google_slides_url": edit_url if is_live else "",
            "make_copy_url": copy_url if is_live else "",
            "pptx_download_url": pptx_url if is_live else "",
            "counts": g.get("counts") or {},
        }
        global_decks.append(item)
        # Preserve default layout deck in by_lang_style[lang][num] for schema compatibility
        lang_style_bucket = by_lang_style.setdefault(lang, {})
        if is_def_i18n or num not in lang_style_bucket:
            lang_style_bucket[num] = item
        by_lang_combo.setdefault(lang, {})[combo_key] = item

    global_decks.sort(
        key=lambda g: (
            LANG_ORDER.get(g["lang"], 99),
            int(g["style_num"]) if g["style_num"].isdigit() else 99,
            0 if g["is_default"] else 1,
            LAYOUT_ORDER.get(g["layout_key"], 99),
            g["id"],
        )
    )

    live_en = sum(1 for d in decks if d["status"] == "done")
    live_defaults = sum(1 for d in decks if d["status"] == "done" and d["is_default"])
    live_mixes = live_en - live_defaults
    pending_en = len(decks) - live_en
    live_i18n = sum(1 for g in global_decks if g["status"] == "done")
    topics_count = len(list((REPO_ROOT / "topics").glob("*.md")))

    # Per-language summary breakdown
    by_language: dict[str, dict[str, Any]] = {
        "en": {
            "lang": "en",
            "lang_label": "English",
            "lang_en": "English",
            "live": live_en,
            "total": len(decks),
            "anchor": "full-390-deck-directory-39-styles-x-10-layouts",
        }
    }
    seen_langs = sorted(
        set(g["lang"] for g in global_decks),
        key=lambda c: (LANG_ORDER.get(c, 99), c),
    )
    for code in seen_langs:
        arr = [g for g in global_decks if g["lang"] == code]
        info = LANG_INFO.get(code, {"native": arr[0]["lang_label"], "en": code, "anchor": "lang-global-other"})
        by_language[code] = {
            "lang": code,
            "lang_label": info["native"],
            "lang_en": info["en"],
            "live": sum(1 for g in arr if g["status"] == "done"),
            "total": len(arr),
            "anchor": info["anchor"],
        }

    # Deterministic timestamp sourced strictly from manifest metadata
    timestamps = [
        manifest.get("updated_at") or "",
        manifest.get("created_at") or "",
        i18n_updated or "",
    ]
    timestamps.extend(e.get("updated_at", "") for e in raw_entries if e.get("updated_at"))
    timestamps.extend(g.get("updated_at", "") for g in i18n_raw if g.get("updated_at"))
    valid_ts = [t for t in timestamps if t]
    generated_at = max(valid_ts) if valid_ts else datetime.now(timezone.utc).isoformat()

    total_planned = len(decks) + len(global_decks)

    extra_folders = extra_folders or {}

    return {
        "schema_version": "1.1",
        "generated_at": generated_at,
        "repository": REPO_URL,
        "companion_repository": SECRET_MENU_URL,
        "interactive_explorer_url": EXPLORER_URL,
        "style_maker_notebook_url": STYLE_MAKER_URL,
        "start_guide_url": START_GUIDE_URL,
        "public_drive_folder_url": manifest.get("public_folder_url") or DRIVE_FOLDER_URL,
        "public_drive_folders_by_lang": extra_folders,
        "chat_prompt_en": CHAT_PROMPT_EN,
        "summary": {
            "total_styles": len(styles_list),
            "total_layouts": len(LAYOUT_META),
            "total_combos": len(decks),
            "total_decks_planned": total_planned,
            "live_english_decks": live_en,
            "live_default_decks": live_defaults,
            "live_mix_decks": live_mixes,
            "pending_english_decks": pending_en,
            "live_i18n_decks": live_i18n,
            "total_i18n_entries": len(global_decks),
            "total_live_decks": live_en + live_i18n,
            "total_topics": topics_count,
            "by_language": by_language,
        },
        "layouts": LAYOUT_META,
        "styles": styles_list,
        "decks": decks,
        "global_languages": global_decks,
        "by_lang_style": by_lang_style,
        "by_lang_combo": by_lang_combo,
    }


def render_readme(cat: dict[str, Any]) -> str:
    s = cat["summary"]
    live_en = s["live_english_decks"]
    total_combos = s["total_combos"]
    live_i18n = s["live_i18n_decks"]
    total_i18n = s["total_i18n_entries"]
    total_live = s["total_live_decks"]
    total_planned = s["total_decks_planned"]
    by_lang = s["by_language"]
    styles_by_num = {st["num"]: st for st in cat["styles"]}

    if live_i18n > 0:
        live_badge = f"{total_live} Live Google Slides"
        live_sentence = (
            f"**{total_live} real Google Slides decks** are live right now "
            f"(`{live_en}` English combinations + `{live_i18n}` native decks across 11 more languages), "
            "and all 390 ready-made `.md` style and combo files work in Gemini Notebook today."
        )
    else:
        live_badge = f"{live_en}/{total_combos} Live Google Slides Decks"
        live_sentence = (
            f"**{live_en} / {total_combos} real Google Slides decks** are live in the public Drive folder right now "
            f"(expanding across `{total_planned}` English + global native decks), and all **390 ready-made `.md` files** "
            "(`39` in [`styles/`](styles/) + `351` in [`combos/`](combos/)) work in Gemini Notebook today."
        )

    lines: list[str] = []
    lines.append('<div align="center">')
    lines.append("")
    lines.append(
        '<a href="https://bevelez.ai/editable-slides/"><img src="assets/hero_preview.png" '
        'alt="Understand anything. In any style. Now as editable Google Slides in Gemini Notebook." width="100%" /></a>'
    )
    lines.append("")
    lines.append("# Editable Google Slides for Gemini Notebook")
    lines.append("")
    lines.append("**Understand anything in Gemini Notebook. In any style. Now as editable Google Slides.**")
    lines.append("")
    lines.append(
        f"`39 visual styles` · `10 slide layouts` · `390 ready-made .md mixes` · `{live_badge}` · `12 Languages Ready` · `MIT Open Source`"
    )
    lines.append("")
    lines.append(
        f"[**Interactive 390 Explorer (`bevelez.ai`)**]({EXPLORER_URL}) &nbsp;·&nbsp; "
        f"[**Agent Instructions (`AGENTS.md`)**](AGENTS.md) &nbsp;·&nbsp; "
        f"[**`llms.txt`**](llms.txt) &nbsp;·&nbsp; "
        f"[**Full Deck Directory (`DIRECTORY_390.md`)**](DIRECTORY_390.md) &nbsp;·&nbsp; "
        f"[**Style Maker (`#40`)**]({STYLE_MAKER_URL}) &nbsp;·&nbsp; "
        f"[**Start Guide**]({START_GUIDE_URL})"
    )
    lines.append("")
    lines.append("</div>")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 3x2 Visual Showcase Grid
    lines.append("<table>")
    for row_start in (0, 3):
        lines.append("  <tr>")
        for card in SHOWCASE_CARDS[row_start : row_start + 3]:
            st = styles_by_num.get(card["style_num"], {})
            slides_link = st.get("default_slides_url") or EXPLORER_URL
            lines.append('    <td width="33.3%" align="center">')
            lines.append(
                f'      <a href="{slides_link}"><img src="{card["img"]}" alt="{card["title"]} ({card["layout"]})" width="100%" /></a><br/>'
            )
            lines.append(
                f'      <sub><strong>{card["title"]}</strong><br/>{card["layout"]} · '
                f'<a href="{card["style_file"]}"><code>.md</code></a> · '
                f'<a href="{slides_link}">Google Slides</a></sub>'
            )
            lines.append("    </td>")
        lines.append("  </tr>")
    lines.append("</table>")
    lines.append("")
    lines.append(
        "Turn your PDFs, class notes, docs, articles, or links inside [**Gemini Notebook**](https://notebook.google.com/) "
        "into custom-illustrated **Google Slides** with editable titles, numbers, native tables, and speaker notes, "
        "right alongside **Studio Slide Deck**. " + live_sentence
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    # Quick-Start 3-Step Workflow
    lines.append("## Quick Start: Make Editable Google Slides in 3 Simple Steps")
    lines.append("")
    lines.append(
        "1. **Upload your notes + one style file:** In [**Gemini Notebook**](https://notebook.google.com/), "
        "click **`+ Sources -> Upload files`** and upload your topic files alongside **one** `.md` file from "
        "[`styles/`](styles/) or [`combos/`](combos/) (or copy any mix on [bevelez.ai/editable-slides](https://bevelez.ai/editable-slides/))."
    )
    lines.append(
        "2. **Check the box beside each file you want to use:** In **Sources (left)**, check the box beside your topic files "
        "and check **ONLY ONE** style file. Gemini Notebook takes its facts from your files and its look and layout from that one style file."
    )
    lines.append(
        "3. **Ask Gemini Notebook Chat, then export to Google Slides:** Paste this one sentence into **Gemini Notebook Chat**:"
    )
    lines.append("")
    lines.append("```text")
    lines.append(CHAT_PROMPT_EN)
    lines.append("```")
    lines.append("")
    lines.append(
        "When the `.pptx` file appears in **Studio (right)**, click the three dots (**`⋮`**) and pick **Export to Google Slides** "
        "(Google Slides opens PowerPoint files cleanly with editable text boxes, numbers, tables, and speaker notes). "
        "**When you finish, uncheck the style file** in **Sources (left)** so it does not change your other Gemini Notebook answers or Audio Overviews."
    )
    lines.append("")
    lines.append(
        "> Need help making a copy on a computer or phone? Read [`HOW_TO_AND_FAQ.md`](HOW_TO_AND_FAQ.md) or follow the 10-language walkthrough at [bevelez.ai/start/#c-3-2b](https://bevelez.ai/start/#c-3-2b)."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Point Your AI Agent at This Repo")
    lines.append("")
    lines.append(
        f"Want **Antigravity, Claude Code, Codex, Cursor, Gemini CLI, or your own agent** to pick styles, combine layouts, "
        f"query all {total_live} live decks, or build editable slides from these blueprints? This repo ships with native agent discovery files:"
    )
    lines.append("")
    lines.append("- **[`llms.txt`](llms.txt)** — Single raw URL listing all 39 styles, 10 layouts, and the exact combo URL formula (`https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/llms.txt`)")
    lines.append("- **[`AGENTS.md`](AGENTS.md)** — Token-lean instructions for style matching, exact Gemini Notebook Chat prompting, API/MCP automation, and local `.pptx` generation")
    lines.append("- **[`.agents/skills/gemini-notebook-editable-slides/SKILL.md`](.agents/skills/gemini-notebook-editable-slides/SKILL.md)** — Drop-in Agent Skill you can copy straight into any agent's skills folder")
    lines.append(f"- **[`catalog_390.json`](catalog_390.json)** — Machine-readable index of all {total_combos} English combos + {live_i18n} live native non-English decks ({total_i18n} total global entries; `google_slides_url`, `make_copy_url`, `pptx_download_url`, `style_file`, `chat_prompt_native`, and editable box counts)")
    lines.append("")
    lines.append("**Paste this straight into your agent:**")
    lines.append("")
    lines.append("```text")
    lines.append("Read https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/llms.txt and https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/AGENTS.md, then pick the best editable slide style and layout for my topic and give me the ready-to-use .md style file and steps (or load it via the official Gemini Notebook API/MCP server if configured).")
    lines.append("```")
    lines.append("")
    lines.append("### Automate Notebook + Style Ingestion with the Official Gemini Notebook API & MCP Server (Public Preview)")
    lines.append("")
    lines.append(
        "Want your agent to **create the notebook and push your sources + chosen `.md` style file directly into Gemini Notebook**? "
        "Pair this repo with the public-preview [**Gemini Notebook API & Remote MCP Server**](https://developers.google.com/notebook/docs):"
    )
    lines.append("")
    lines.append("- **Remote MCP Server:** `https://notebook.googleapis.com/mcp` ([setup guide for Claude Code, Cursor, and MCP clients](https://developers.google.com/notebook/docs/mcp))")
    lines.append("- **REST API (`https://notebook.googleapis.com/v1`):** Send `Authorization: Bearer $ACCESS_TOKEN` and `x-goog-user-project: $PROJECT_ID`, create a notebook (`POST /v1/notebooks`), add your topic URLs/notes, and ingest any raw `.md` file from `styles/` or `combos/` via `POST /v1/{notebook.name}/sources` with `\"mime_type\": \"text/markdown\"` and `text_content.content` (MCP tools `create_notebook`, `create_source`, `upload_source`, `get_source` use `camelCase`).")
    lines.append("- Then open your pre-loaded notebook in Gemini Notebook and paste the one sentence above into **Gemini Notebook Chat**! *(Available for personal Google Accounts during Public Preview; artifact generation is on the [official API roadmap](https://developers.google.com/notebook/docs/roadmap).)*")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 10 Slide Layouts Table
    lines.append("## 10 Mix-and-Match Slide Layouts (`layouts/`)")
    lines.append("")
    lines.append(
        "Every style file in [`styles/`](styles/) controls the **art medium, 5-color palette, and Google Fonts**. "
        "Every recipe in [`layouts/`](layouts/) controls **how titles, custom artwork, native tables, and takeaways sit on the slide**. "
        "All `39 x 10 = 390` pre-mixed `.md` files are already waiting for you in [`styles/`](styles/) (39 defaults) and [`combos/`](combos/) (351 mixes)."
    )
    lines.append("")
    lines.append("| # | Layout | Visual Structure | Featured Style | Standalone Recipe |")
    lines.append("| :---: | :--- | :--- | :--- | :--- |")
    for lay in LAYOUT_META:
        feat = styles_by_num.get(lay["featured_style"], {})
        feat_label = f"#{lay['featured_style']} {feat.get('name', '')}".strip()
        lines.append(
            f"| `{lay['num']}` | **{lay['label']}** | {lay['tagline']} | {feat_label} | [`{pathlib.Path(lay['file']).name}`]({lay['file']}) |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")

    # Multilingual Support & Global Live Progress
    lines.append("## Multilingual Ready (Japanese, Chinese, Turkish, Spanish, Portuguese, Korean, Arabic & More)")
    lines.append("")
    lines.append(
        "All **39 files in [`styles/`](styles/)** and all **351 files in [`combos/`](combos/)** include built-in multilingual typography "
        "and text-fit rules in Section 5. Upload your sources in your own language and ask **Gemini Notebook Chat** in that same language:"
    )
    lines.append("")
    lines.append(
        "- **Japanese (`日本語`), Simplified Chinese (`简体中文`), Traditional Chinese (`繁體中文`), & Korean (`한국어`):** "
        "Automatically pairs matching `Noto Serif` / `Noto Sans` CJK Google Fonts with concise character limits so titles and tables never clip in Google Slides."
    )
    lines.append(
        "- **Arabic (`العربية`):** Uses `Noto Naskh Arabic` + `Noto Sans Arabic` with right-aligned text and mirrored right-to-left reading flow."
    )
    lines.append(
        "- **Turkish (`Türkçe`), Spanish (`Español`), Portuguese (`Português`), French, Italian, & Vietnamese:** "
        "Keeps each style's Latin-Extended Google Fonts (full glyph support for `ş, ğ, ı, İ, ö, ü, ç, ñ, ã, õ`) with automatic heading scaling for longer words."
    )
    lines.append("")
    if total_i18n > 0:
        lines.append(
            f"### Live Global Deck Counts ({total_live} Decks Across 12 Languages)"
        )
        lines.append("")
        lines.append("| Language | Live Google Slides | Catalog Size | Browse |")
        lines.append("| :--- | :---: | :---: | :--- |")
        lines.append(
            f"| **English (`en`)** | `{live_en}` | `{total_combos}` (39 styles x 10 layouts) | [390-Deck Directory](DIRECTORY_390.md) |"
        )
        for code in ("ja", "zh", "es"):
            if code in by_lang:
                item = by_lang[code]
                size_note = f"`{item['total']}` (39 styles x 10 layouts)" if item["total"] == 390 else f"`{item['total']}`"
                lines.append(
                    f"| **{item['lang_label']} ({item['lang_en']} · `{code}`)** | `{item['live']}` | {size_note} | [Jump to {item['lang_en']}](DIRECTORY_390.md#{item['anchor']}) |"
                )
        other_codes = [c for c in by_lang if c not in {"en", "ja", "zh", "es"}]
        if other_codes:
            other_live = sum(by_lang[c]["live"] for c in other_codes)
            other_total = sum(by_lang[c]["total"] for c in other_codes)
            other_names = ", ".join(by_lang[c]["lang_label"] for c in other_codes)
            lines.append(
                f"| **Other Global Languages** ({other_names}) | `{other_live}` | `{other_total}` | [Jump to Global Proofs](DIRECTORY_390.md#lang-global-other) |"
            )
        lines.append("")
    lines.append(
        "Grab ready-to-paste native one-sentence prompts for **11 non-English languages** in [`HOW_TO_AND_FAQ.md`](HOW_TO_AND_FAQ.md)."
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    # All 39 Styles Organized by 10 Craft Families
    lines.append("## All 39 Visual Styles + Full Deck Directory")
    lines.append("")
    lines.append(
        f"Every style links directly to its unified `.md` file, its default live Google Slides sample, "
        f"and all 10 layout combinations in [`DIRECTORY_390.md`](DIRECTORY_390.md). "
        f"Want a custom look #40? Open the [**Style Maker Notebook**]({STYLE_MAKER_URL})."
    )
    lines.append("")
    lines.append("| Craft Family | Styles (Click for `.md` · Live Default Deck · All 10 Layouts) |")
    lines.append("| :--- | :--- |")
    for fam_num, fam_name, nums in CRAFT_FAMILIES:
        items = []
        for n in nums:
            st = styles_by_num.get(n)
            if not st:
                continue
            slides_part = (
                f" · [Google Slides]({st['default_slides_url']})"
                if st.get("default_slides_url")
                else ""
            )
            items.append(
                f"**#{st['num']}** [{st['name']}]({st['style_file']}) "
                f"({st['default_layout_label']}{slides_part} · [10 mixes](DIRECTORY_390.md#style-{st['num']}))"
            )
        lines.append(f"| **{fam_num} · {fam_name}** | " + "<br/>".join(items) + " |")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Bidirectional Companion Ecosystem + Repo Structure
    lines.append("## Companion Repositories & Links")
    lines.append("")
    lines.append(
        "This repository focuses on **Editable Google Slides** (39 styles x 10 layouts = 390 ready-made `.md` files, "
        "22 sample topic briefs, machine-readable JSON catalog, and direct Google Slides + `.pptx` links). "
        "Every style file here also works across Gemini Notebook's Studio visual tools:"
    )
    lines.append("")
    lines.append(f"- **Interactive 390-Combo Explorer:** [**bevelez.ai/editable-slides/**]({EXPLORER_URL}) (preview all 39 styles x 10 layouts, toggle editable outlines, copy any combined style file)")
    lines.append(f"- **Studio Visual Styles Companion Repo:** [**bevelez/gemini-notebook-secret-menu**]({SECRET_MENU_URL}) (Infographics, Studio Slide Decks, vertical Shorts, widescreen Cinematics, Nano Banana 3 benchmarks, and the `#40` Style Maker starter kit)")
    lines.append(f"- **Style Maker Notebook (`#40`):** [**Open in Gemini Notebook**]({STYLE_MAKER_URL}) (describe any brand-new style + layout in plain English)")
    lines.append(f"- **Step-by-Step Start Guide (10 Languages):** [**bevelez.ai/start/#c-3-2b**]({START_GUIDE_URL})")
    lines.append(f"- **Public Google Drive Folder (All Sample Decks):** [**Open Drive Folder**]({cat['public_drive_folder_url']})")
    lines.append("")
    lines.append("### What Is Inside This Repository")
    lines.append("")
    lines.append("| Path | Contents |")
    lines.append("| :--- | :--- |")
    lines.append("| [`AGENTS.md`](AGENTS.md) | Concise instructions for AI coding agents pointed at this repo |")
    lines.append("| [`llms.txt`](llms.txt) | Single-URL raw-link directory of all 39 styles, 10 layouts, and agent entry points |")
    lines.append("| [`.agents/skills/gemini-notebook-editable-slides/SKILL.md`](.agents/skills/gemini-notebook-editable-slides/SKILL.md) | Drop-in Agent Skill for Antigravity, Claude Code, Codex, Cursor, and Gemini CLI |")
    lines.append("| [`styles/`](styles/) | All **39** multilingual-upgraded unified `.md` style files (default layout for each style) |")
    lines.append("| [`layouts/`](layouts/) | All **10** standalone slide layout blueprints + [`layouts/README.md`](layouts/README.md) |")
    lines.append("| [`combos/`](combos/) | All **351** pre-mixed multilingual-upgraded `style + layout` `.md` files |")
    lines.append("| [`topics/`](topics/) | All **22** original English sample topic briefs ready to test in any notebook |")
    lines.append("| [`DIRECTORY_390.md`](DIRECTORY_390.md) | Complete browsable catalog of all 390 English combinations + Global Languages Showcase |")
    lines.append("| [`catalog_390.json`](catalog_390.json) | Clean machine-readable JSON catalog for developers and automation (`decks` + `global_languages` + `by_lang_style`) |")
    lines.append("| [`HOW_TO_AND_FAQ.md`](HOW_TO_AND_FAQ.md) | Plain-English guide: desktop & phone Make a Copy, unchecking style files, and 11-language prompts |")
    lines.append("| [`docs/index.html`](docs/index.html) | Static GitHub Pages showcase page linking to all combinations, global decks, and `bevelez.ai/editable-slides/` |")
    lines.append("| [`scripts/sync_from_factory.py`](scripts/sync_from_factory.py) | Idempotent generator script that rebuilds the catalog, README, directory, and GitHub Pages showcase |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Credits")
    lines.append("")
    lines.append(
        "Created by **Brandon Velez** ([@bevelez](https://x.com/bevelez) · [bevelez.ai](https://bevelez.ai)), "
        "GTM & Growth TPM on Gemini Notebook. Released under the [MIT License](LICENSE). "
        "Educators and tutorial creators are welcome to feature, teach, and remix these styles in guides and videos with credit to `@bevelez` and `bevelez.ai/editable-slides`. "
        "*Project by @bevelez; views and creations are my own.*"
    )
    lines.append("")
    return "\n".join(lines)


def _format_i18n_table(
    entries: list[dict[str, Any]], drive_folder_url: str, include_lang_col: bool
) -> list[str]:
    rows: list[str] = []
    if include_lang_col:
        rows.append(
            "| Language | Style | Layout | Native Topic | Google Slides | PowerPoint (`.pptx`) | Style File (`.md`) |"
        )
        rows.append("| :--- | :--- | :--- | :--- | :---: | :---: | :--- |")
    else:
        rows.append(
            "| Style | Layout | Native Topic | Google Slides | PowerPoint (`.pptx`) | Style File (`.md`) |"
        )
        rows.append("| :--- | :--- | :--- | :---: | :---: | :--- |")

    for g in entries:
        style_cell = f"#{g['style_num']} {g['style_name']}"
        topic_cell = g["topic_native"]
        if g.get("topic_en") and g["topic_en"].lower() not in topic_cell.lower():
            topic_cell = f"{topic_cell} ({g['topic_en']})"
        if g["status"] == "done" and g["google_slides_url"]:
            slides_cell = f"[Open in Google Slides]({g['google_slides_url']})"
            pptx_cell = f"[Download `.pptx`]({g['pptx_download_url']})"
        else:
            slides_cell = f"[Drive Folder]({drive_folder_url}) *(queued)*"
            pptx_cell = "Queued"
        md_cell = (
            f"[`{pathlib.Path(g['style_file']).name}`]({g['style_file']})"
            if g.get("style_file")
            else "See `styles/`"
        )
        if include_lang_col:
            lang_cell = f"**{g['lang_label']}** (`{g['lang']}`)"
            rows.append(
                f"| {lang_cell} | {style_cell} | {g['layout_label']} | {topic_cell} | {slides_cell} | {pptx_cell} | {md_cell} |"
            )
        else:
            rows.append(
                f"| {style_cell} | {g['layout_label']} | {topic_cell} | {slides_cell} | {pptx_cell} | {md_cell} |"
            )
    return rows


def render_directory(cat: dict[str, Any]) -> str:
    s = cat["summary"]
    live_en = s["live_english_decks"]
    total_combos = s["total_combos"]
    live_i18n = s["live_i18n_decks"]
    total_i18n = s["total_i18n_entries"]
    total_live = s["total_live_decks"]
    total_planned = s["total_decks_planned"]
    by_lang = s["by_language"]
    by_lang_style = cat.get("by_lang_style", {})

    lines: list[str] = []
    lines.append("# Full 390-Deck Directory + Global Languages Showcase")
    lines.append("")
    lines.append(
        f"> **Live Google Slides Decks:** `{live_en}` English combinations"
        + (f" + `{live_i18n}` native decks in 11 more languages (`{total_live}` total)" if total_i18n else "")
        + " · **All 390 `.md` files are ready to use right now.**"
    )
    lines.append("")
    lines.append(
        f"[**Back to README**](README.md) · [**Interactive Explorer (`bevelez.ai`)**]({EXPLORER_URL}) · "
        f"[**Public Google Drive Folder**]({cat['public_drive_folder_url']}) · "
        f"[**How-To & FAQ**](HOW_TO_AND_FAQ.md) · "
        f"[**Global Languages Showcase**](#global-languages-showcase) · "
        f"[**Machine-Readable JSON (`catalog_390.json`)**](catalog_390.json)"
    )
    lines.append("")

    # Quick Jump Grid (#01 - #39)
    lines.append("## Jump to Any English Style (`#01` to `#39`)")
    lines.append("")
    jumps = [f"[#{st['num']} {st['name']}](#style-{st['num']})" for st in cat["styles"]]
    lines.append(" · ".join(jumps))
    lines.append("")
    lines.append("---")
    lines.append("")

    # Global Languages Showcase (cleanly segmented for JA, ZH, ES, and Other Global Languages)
    lines.append('<a id="global-languages-showcase"></a>')
    lines.append("## Global Languages Showcase")
    lines.append("")
    global_decks = cat.get("global_languages", [])

    if global_decks:
        lines.append(
            f"**{live_i18n} / {total_i18n} non-English live Google Slides decks** created straight inside "
            "Gemini Notebook using the exact same multilingual-upgraded `.md` style files."
        )
        lines.append("")

        # Quick Language Jump Strip
        lang_jumps = []
        for code in FULL_39_LANGS:
            if code in by_lang:
                info = by_lang[code]
                lang_jumps.append(
                    f"[**{info['lang_label']} ({info['lang_en']})** `{info['live']}/{info['total']}`](#{info['anchor']})"
                )
        other_entries = [g for g in global_decks if g["lang"] not in FULL_39_LANGS]
        if other_entries:
            other_live = sum(1 for g in other_entries if g["status"] == "done")
            lang_jumps.append(
                f"[**Other Global Languages** `{other_live}/{len(other_entries)}`](#lang-global-other)"
            )
        if lang_jumps:
            lines.append(" · ".join(lang_jumps))
            lines.append("")

        # Render dedicated sections for JA, ZH, ES
        lang_folders = cat.get("public_drive_folders_by_lang") or {}
        for code in FULL_39_LANGS:
            lang_entries = [g for g in global_decks if g["lang"] == code]
            if not lang_entries:
                continue
            info = LANG_INFO[code]
            live_cnt = sum(1 for g in lang_entries if g["status"] == "done")
            folder_url = lang_folders.get(code) or cat["public_drive_folder_url"]
            lines.append(f'<a id="{info["anchor"]}"></a>')
            lines.append(f"### {info['native']} ({info['en']} · `{live_cnt} / {len(lang_entries)}` Live)")
            lines.append("")
            if code in lang_folders:
                lines.append(f"> **Public {info['en']} Drive Folder:** [{lang_folders[code]}]({lang_folders[code]})")
                lines.append("")
            lines.extend(_format_i18n_table(lang_entries, folder_url, include_lang_col=False))
            lines.append("")

        # Render remaining global proof languages
        if other_entries:
            other_live = sum(1 for g in other_entries if g["status"] == "done")
            lines.append('<a id="lang-global-other"></a>')
            lines.append(
                f"### Global Proofs (`zh-tw`, `tr`, `pt`, `ko`, `fr`, `it`, `vi`, `ar` · `{other_live} / {len(other_entries)}` Live)"
            )
            lines.append("")
            lines.extend(_format_i18n_table(other_entries, cat["public_drive_folder_url"], include_lang_col=True))
            lines.append("")
    else:
        lines.append(
            "Every `.md` file in [`styles/`](styles/) (39) and [`combos/`](combos/) (351) includes built-in multilingual "
            "Google Font pairing and text-fit safeguards for **Japanese, Simplified Chinese, Traditional Chinese, Turkish, "
            "Spanish, Portuguese, Korean, Arabic (RTL), French, Italian, and Vietnamese**."
        )
        lines.append("")
        lines.append(
            f"Live non-English Google Slides showcase decks sync into this table automatically when `scripts/sync_from_factory.py` "
            f"reads `i18n_manifest.json`. In the meantime, grab ready-to-paste native prompts in [`HOW_TO_AND_FAQ.md`](HOW_TO_AND_FAQ.md) "
            f"and try any style with your own non-English notes inside [Gemini Notebook]({NOTEBOOK_URL})!"
        )
        lines.append("")

    lines.append("---")
    lines.append("")

    # Group English decks by style_num
    by_style: dict[str, list[dict[str, Any]]] = {}
    for d in cat["decks"]:
        by_style.setdefault(d["style_num"], []).append(d)

    for st in cat["styles"]:
        num = st["num"]
        arr = by_style.get(num, [])
        # Check if this style already has live JA / ZH / ES native decks
        native_links = []
        for code in FULL_39_LANGS:
            gd = (by_lang_style.get(code) or {}).get(num)
            if gd and gd.get("status") == "done" and gd.get("google_slides_url"):
                native_links.append(f"[{LANG_INFO[code]['native']}]({gd['google_slides_url']})")
        native_suffix = (" · Native Live: " + " · ".join(native_links)) if native_links else ""

        lines.append(f'<a id="style-{num}"></a>')
        lines.append(f"### #{num} {st['name']}")
        lines.append("")
        lines.append(
            f"Default layout: **{st['default_layout_label']}** · "
            f"Live English Decks: **{st['live_count']} / {st['total_count']}**{native_suffix} · "
            f"Base Style File: [`{pathlib.Path(st['style_file']).name}`]({st['style_file']}) · "
            f"[Back to top](#full-390-deck-directory--global-languages-showcase)"
        )
        lines.append("")
        lines.append("| Layout | Sample Topic | Google Slides | PowerPoint (`.pptx`) | Style File (`.md`) |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")
        for d in arr:
            lay_cell = (
                f"**{d['layout_label']}** *(Default)*"
                if d["is_default"]
                else d["layout_label"]
            )
            topic_cell = (
                f"[{d['topic']}]({d['topic_file']})"
                if d.get("topic_file")
                else d["topic"]
            )
            if d["status"] == "done" and d["google_slides_url"]:
                slides_cell = f"[Open in Google Slides]({d['google_slides_url']})"
                pptx_cell = f"[Download `.pptx`]({d['pptx_download_url']})"
            else:
                slides_cell = f"[Preview Mix]({EXPLORER_URL}) *(queued)*"
                pptx_cell = "Queued"
            md_name = pathlib.Path(d["style_file"]).name if d["style_file"] else ""
            md_cell = f"[`{md_name}`]({d['style_file']})" if d["style_file"] else ""
            lines.append(
                f"| {lay_cell} | {topic_cell} | {slides_cell} | {pptx_cell} | {md_cell} |"
            )
        lines.append("")

    return "\n".join(lines)


def render_docs_html(cat: dict[str, Any]) -> str:
    s = cat["summary"]
    live_en = s["live_english_decks"]
    total_combos = s["total_combos"]
    live_i18n = s["live_i18n_decks"]
    total_i18n = s["total_i18n_entries"]
    total_live = s["total_live_decks"]
    total_planned = s["total_decks_planned"]

    client_payload = {
        "repoBlobBase": REPO_BLOB_BASE,
        "explorerUrl": EXPLORER_URL,
        "driveFolderUrl": cat["public_drive_folder_url"],
        "chatPrompt": CHAT_PROMPT_EN,
        "summary": s,
        "layouts": [
            {"key": l["key"], "slug": l["slug"], "label": l["label"], "tagline": l["tagline"]}
            for l in LAYOUT_META
        ],
        "styles": [
            {"num": st["num"], "name": st["name"], "defaultLayout": st["default_layout_label"]}
            for st in cat["styles"]
        ],
        "decks": [
            {
                "k": d["key"],
                "n": d["style_num"],
                "sn": d["style_name"],
                "lk": d["layout_key"],
                "ll": d["layout_label"],
                "df": d["is_default"],
                "tp": d["topic"],
                "tf": d["topic_file"],
                "mf": d["style_file"],
                "st": d["status"],
                "gs": d["google_slides_url"],
                "cp": d["make_copy_url"],
                "px": d["pptx_download_url"],
            }
            for d in cat["decks"]
        ],
        "globalLanguages": [
            {
                "id": g["id"],
                "lang": g["lang"],
                "langLabel": g["lang_label"],
                "langEn": g["lang_en"],
                "styleNum": g["style_num"],
                "styleName": g["style_name"],
                "layoutLabel": g["layout_label"],
                "topicNative": g["topic_native"],
                "topicEn": g["topic_en"],
                "styleFile": g["style_file"],
                "status": g["status"],
                "slidesUrl": g["google_slides_url"],
                "pptxUrl": g["pptx_download_url"],
            }
            for g in cat.get("global_languages", [])
        ],
    }

    payload_json = json.dumps(client_payload, ensure_ascii=False).replace("</", "<\\/")
    live_stat_label = (
        f"{total_live} Live Google Slides"
        if live_i18n > 0
        else f"{live_en} Live English Decks"
    )
    showcase_html_items = []
    styles_by_num = {st["num"]: st for st in cat["styles"]}
    for card in SHOWCASE_CARDS:
        st = styles_by_num.get(card["style_num"], {})
        href = html.escape(st.get("default_slides_url") or EXPLORER_URL)
        md_href = html.escape(f"{REPO_BLOB_BASE}/{card['style_file']}")
        showcase_html_items.append(
            f"""        <article class="showcase-card">
          <a class="showcase-thumb" href="{href}" target="_blank" rel="noopener">
            <img src="{html.escape(card['docs_img'])}" alt="{html.escape(card['title'])} ({html.escape(card['layout'])})" loading="lazy" />
          </a>
          <div class="showcase-meta">
            <h3>{html.escape(card['title'])}</h3>
            <p>{html.escape(card['layout'])}</p>
            <div class="card-links">
              <a href="{href}" target="_blank" rel="noopener">Open in Google Slides</a>
              <a href="{md_href}" target="_blank" rel="noopener">View .md</a>
            </div>
          </div>
        </article>"""
        )
    showcase_grid_html = "\n".join(showcase_html_items)

    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Editable Google Slides for Gemini Notebook | 39 Styles x 10 Layouts</title>
  <meta name="description" content="Open-source library of 39 visual styles x 10 slide layouts (390 ready-made .md files + multilingual global showcase) for making editable Google Slides inside Gemini Notebook (formerly NotebookLM)." />
  <meta name="theme-color" content="#0b0d14" />
  <link rel="canonical" href="https://bevelez.ai/editable-slides/" />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%230a0a0c'/%3E%3Crect x='4' y='4' width='56' height='56' fill='none' stroke='%23d99622' stroke-opacity='0.7' stroke-width='2'/%3E%3Cpath d='M21 44V20h12.5c5.2 0 8.5 2.5 8.5 6.4 0 2.7-1.7 4.7-4.4 5.5 3.4.8 5.4 3 5.4 6.2 0 4.3-3.6 5.9-9.2 5.9H21zm5.4-14.3h6.4c2.4 0 3.8-1 3.8-2.8s-1.4-2.7-3.8-2.7h-6.4v5.5zm0 10.1h7c2.7 0 4.2-1 4.2-3.1 0-2-1.5-3.1-4.2-3.1h-7v6.2z' fill='%23f4f1ea'/%3E%3Crect x='44' y='40' width='5' height='4' fill='%23d99622'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #0b0d14;
      --surface: #131724;
      --surface-2: #191f30;
      --border: rgba(255, 255, 255, 0.11);
      --text: #f3f5fa;
      --muted: #a7b1c9;
      --accent: #4fa0ff;
      --accent-strong: #2d7ff9;
      --warm: #f7c659;
      --ok: #3ad29f;
      --shadow: 0 18px 46px rgba(0, 0, 0, 0.38);
    }}
    html[data-theme="light"] {{
      --bg: #f6f4ef;
      --surface: #ffffff;
      --surface-2: #f0ece3;
      --border: rgba(20, 26, 40, 0.12);
      --text: #151926;
      --muted: #4b556b;
      --accent: #1a66db;
      --accent-strong: #1555ba;
      --warm: #b56510;
      --ok: #13805c;
      --shadow: 0 14px 36px rgba(17, 24, 39, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; overflow-x: hidden; }}
    body {{
      font-family: "DM Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ width: 100%; max-width: 1180px; margin: 0 auto; padding: 0 20px; }}

    .topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      backdrop-filter: blur(14px);
      background: color-mix(in srgb, var(--bg) 86%, transparent);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      padding: 12px 0;
      flex-wrap: wrap;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      color: var(--text);
      font-weight: 700;
      font-size: 15px;
      letter-spacing: -0.01em;
    }}
    .brand:hover {{ text-decoration: none; }}
    .brand svg {{ width: 28px; height: 20px; flex-shrink: 0; }}
    .nav-links {{
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .nav-links a, .theme-btn {{
      font-size: 13.5px;
      font-weight: 600;
      color: var(--muted);
      padding: 7px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      cursor: pointer;
      font-family: inherit;
    }}
    .nav-links a:hover, .theme-btn:hover {{
      color: var(--text);
      border-color: var(--accent);
      text-decoration: none;
    }}

    .hero {{ padding: 40px 0 28px; }}
    .hero-grid {{
      display: grid;
      grid-template-columns: 1.05fr 1fr;
      gap: 28px;
      align-items: center;
    }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 12.5px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--warm);
      background: color-mix(in srgb, var(--warm) 12%, transparent);
      border: 1px solid color-mix(in srgb, var(--warm) 30%, transparent);
      padding: 5px 12px;
      border-radius: 999px;
      margin-bottom: 14px;
    }}
    h1 {{
      font-family: "Fraunces", Georgia, serif;
      font-size: clamp(30px, 4.4vw, 48px);
      line-height: 1.08;
      letter-spacing: -0.02em;
      margin: 0 0 14px;
    }}
    .lead {{
      font-size: 16.5px;
      color: var(--muted);
      margin: 0 0 20px;
      max-width: 58ch;
    }}
    .cta-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 18px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 11px 18px;
      border-radius: 12px;
      font-size: 14.5px;
      font-weight: 700;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      font-family: inherit;
      transition: transform 0.14s ease, border-color 0.14s ease;
    }}
    .btn:hover {{ transform: translateY(-1px); border-color: var(--accent); text-decoration: none; }}
    .btn-primary {{
      background: var(--accent-strong);
      border-color: var(--accent-strong);
      color: #ffffff;
    }}
    .btn-primary:hover {{ background: var(--accent); border-color: var(--accent); color: #ffffff; }}
    .stats-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 13px;
      color: var(--muted);
    }}
    .stat-pill {{
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 10px;
    }}
    .stat-pill strong {{ color: var(--text); }}

    .hero-visual {{
      border-radius: 18px;
      overflow: hidden;
      border: 1px solid var(--border);
      box-shadow: var(--shadow);
      background: var(--surface);
    }}
    .hero-visual img {{ display: block; width: 100%; height: auto; }}

    section {{ padding: 26px 0; }}
    .section-head {{
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }}
    h2 {{
      font-family: "Fraunces", Georgia, serif;
      font-size: clamp(22px, 3vw, 30px);
      line-height: 1.18;
      margin: 0 0 6px;
    }}
    .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}

    .steps-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
    }}
    .step-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
    }}
    .step-num {{
      display: inline-block;
      font-family: "JetBrains Mono", monospace;
      font-size: 12px;
      font-weight: 600;
      color: var(--accent);
      margin-bottom: 6px;
    }}
    .step-card h3 {{ margin: 0 0 6px; font-size: 16.5px; }}
    .step-card p {{ margin: 0; color: var(--muted); font-size: 14px; }}

    .prompt-bar {{
      margin-top: 14px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
    }}
    .prompt-bar code {{
      font-family: "JetBrains Mono", monospace;
      font-size: 13px;
      color: var(--text);
      line-height: 1.5;
      flex: 1;
      min-width: 240px;
    }}

    .showcase-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }}
    .showcase-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}
    .showcase-thumb img {{ display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }}
    .showcase-meta {{ padding: 14px; }}
    .showcase-meta h3 {{ margin: 0 0 3px; font-size: 15.5px; }}
    .showcase-meta p {{ margin: 0 0 10px; font-size: 13px; color: var(--muted); }}
    .card-links {{ display: flex; gap: 12px; font-size: 13px; font-weight: 600; }}

    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 12px;
    }}
    .search-input, .select-input {{
      font-family: inherit;
      font-size: 16px;
      padding: 10px 14px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
    }}
    .search-input {{ flex: 1; min-width: 220px; }}
    .select-input {{ min-width: 210px; }}
    .pill-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
      margin-bottom: 14px;
    }}
    .pill {{
      font-family: inherit;
      font-size: 13px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--muted);
      cursor: pointer;
    }}
    .pill.active {{
      background: var(--accent-strong);
      border-color: var(--accent-strong);
      color: #ffffff;
    }}

    .table-wrap {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow-x: auto;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      text-align: left;
      padding: 11px 14px;
      border-bottom: 1px solid var(--border);
      vertical-align: middle;
    }}
    th {{
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      background: var(--surface-2);
    }}
    tr:last-child td {{ border-bottom: none; }}
    .badge {{
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: color-mix(in srgb, var(--accent) 16%, transparent);
      color: var(--accent);
      margin-left: 6px;
    }}
    .badge-live {{
      background: color-mix(in srgb, var(--ok) 18%, transparent);
      color: var(--ok);
    }}
    .action-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      font-weight: 600;
      font-size: 13px;
    }}
    .muted-tag {{ color: var(--muted); font-size: 13px; }}

    .i18n-box {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
    }}

    footer {{
      margin-top: 32px;
      border-top: 1px solid var(--border);
      padding: 26px 0 42px;
      color: var(--muted);
      font-size: 14px;
    }}
    .footer-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 10px;
      font-weight: 600;
    }}

    @media (max-width: 900px) {{
      .hero-grid {{ grid-template-columns: 1fr; }}
      .steps-grid {{ grid-template-columns: 1fr; }}
      .showcase-grid {{ grid-template-columns: 1fr 1fr; }}
    }}
    @media (max-width: 680px) {{
      .topbar {{ position: static; }}
      .showcase-grid {{ grid-template-columns: 1fr; }}
      th, td {{ padding: 10px; font-size: 13px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="{EXPLORER_URL}">
        <span>bevelez.ai <span style="opacity:0.45;font-weight:400">/</span> Editable Slides</span>
      </a>
      <nav class="nav-links" aria-label="Primary links">
        <a href="{EXPLORER_URL}">Interactive 390 Explorer</a>
        <a href="{REPO_URL}">GitHub Repo</a>
        <a href="{SECRET_MENU_URL}">Studio Companion Repo</a>
        <a href="{START_GUIDE_URL}">Start Guide</a>
        <button class="theme-btn" id="themeToggle" type="button">Light Mode</button>
      </nav>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <div class="hero-grid">
        <div>
          <div class="eyebrow">39 Art Styles · 10 Slide Layouts · 12 Languages</div>
          <h1>Understand anything. In any style. Now as editable Google Slides.</h1>
          <p class="lead">
            Open-source style files for <strong>Gemini Notebook</strong> that turn your notes into custom-illustrated Google Slides
            with editable titles, numbers, native tables, and speaker notes, right alongside Studio Slide Deck.
          </p>
          <div class="cta-row">
            <a class="btn btn-primary" href="{EXPLORER_URL}">Open Full Visual Explorer</a>
            <a class="btn" href="{cat['public_drive_folder_url']}" target="_blank" rel="noopener">Public Drive Folder</a>
            <a class="btn" href="{STYLE_MAKER_URL}" target="_blank" rel="noopener">Style Maker (#40)</a>
          </div>
          <div class="stats-strip">
            <span class="stat-pill"><strong>390</strong> Ready Style Files</span>
            <span class="stat-pill"><strong>{html.escape(live_stat_label)}</strong></span>
            <span class="stat-pill"><strong>12</strong> Languages</span>
          </div>
        </div>
        <div class="hero-visual">
          <a href="{EXPLORER_URL}">
            <img src="assets/hero_preview.jpg" alt="Editable Google Slides created with Gemini Notebook style files" />
          </a>
        </div>
      </div>
    </section>

    <section aria-labelledby="how-heading">
      <div class="section-head">
        <div>
          <h2 id="how-heading">3 Simple Steps Inside Gemini Notebook</h2>
          <p class="sub">Upload your notes plus one style file, ask Gemini Notebook Chat once, and export straight to Google Slides.</p>
        </div>
        <a href="{REPO_BLOB_BASE}/HOW_TO_AND_FAQ.md">Read Full How-To &amp; FAQ</a>
      </div>
      <div class="steps-grid">
        <div class="step-card">
          <span class="step-num">STEP 01</span>
          <h3>Upload your files + 1 style file</h3>
          <p>In Gemini Notebook, click <strong>+ Sources -&gt; Upload files</strong> and upload your topic notes plus one style file from <code>styles/</code> or <code>combos/</code>.</p>
        </div>
        <div class="step-card">
          <span class="step-num">STEP 02</span>
          <h3>Check the box beside each file</h3>
          <p>In <strong>Sources (left)</strong>, check the box beside your topic files and <strong>only one</strong> style file so facts come from your notes and visuals come from the style.</p>
        </div>
        <div class="step-card">
          <span class="step-num">STEP 03</span>
          <h3>Paste in Gemini Notebook Chat</h3>
          <p>Paste the one-sentence request below, click <strong>&#8942; -&gt; Export to Google Slides</strong> in Studio (right), then uncheck the style file when finished.</p>
        </div>
      </div>
      <div class="prompt-bar">
        <code id="promptText">{html.escape(CHAT_PROMPT_EN)}</code>
        <button class="btn btn-primary" id="copyPromptBtn" type="button">Copy Request</button>
      </div>
    </section>

    <section aria-labelledby="featured-heading">
      <div class="section-head">
        <div>
          <h2 id="featured-heading">Featured Live Google Slides Samples</h2>
          <p class="sub">Click any card to open the real deck in Google Slides, or click File -&gt; Make a copy to edit it yourself.</p>
        </div>
        <a href="{EXPLORER_URL}">Inspect Editable Outlines on bevelez.ai</a>
      </div>
      <div class="showcase-grid">
{showcase_grid_html}
      </div>
    </section>

    <section id="directory" aria-labelledby="dir-heading">
      <div class="section-head">
        <div>
          <h2 id="dir-heading">Browse All 390 Style x Layout Combinations</h2>
          <p class="sub" id="resultCount">Showing all 390 combinations across 39 styles and 10 slide layouts.</p>
        </div>
        <a href="{REPO_BLOB_BASE}/DIRECTORY_390.md">View Markdown Directory</a>
      </div>
      <div class="controls">
        <input class="search-input" id="searchInput" type="search" placeholder="Search style, layout, or sample topic..." aria-label="Search 390 slide combinations" />
        <select class="select-input" id="styleSelect" aria-label="Filter by art style">
          <option value="all">All 39 Art Styles</option>
        </select>
        <button class="pill" id="liveOnlyBtn" type="button">Live Google Slides Only</button>
      </div>
      <div class="pill-row" id="layoutPills" role="group" aria-label="Filter by layout"></div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Style</th>
              <th>Layout</th>
              <th>Sample Topic</th>
              <th>Links</th>
            </tr>
          </thead>
          <tbody id="deckRows"></tbody>
        </table>
      </div>
    </section>

    <section id="global-languages" aria-labelledby="i18n-heading">
      <div class="section-head">
        <div>
          <h2 id="i18n-heading">Global Languages Showcase</h2>
          <p class="sub" id="i18nSub">Every style and combo file supports Japanese, Chinese, Spanish, Turkish, Portuguese, Korean, French, Italian, Vietnamese, and Arabic (RTL).</p>
        </div>
        <a href="{REPO_BLOB_BASE}/HOW_TO_AND_FAQ.md#part-3-use-non-english-sources-japanese-chinese-turkish-spanish-portuguese-korean-arabic--more">Native Language Prompts</a>
      </div>
      <div class="pill-row" id="langPills" role="group" aria-label="Filter global showcase by language"></div>
      <div id="i18nContainer" class="i18n-box"></div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <div class="footer-links">
        <a href="{EXPLORER_URL}">bevelez.ai/editable-slides/</a>
        <a href="{REPO_URL}">gemini-notebook-editable-slides</a>
        <a href="{SECRET_MENU_URL}">gemini-notebook-secret-menu</a>
        <a href="{STYLE_MAKER_URL}">Style Maker Notebook (#40)</a>
        <a href="{START_GUIDE_URL}">Start Guide (10 Languages)</a>
        <a href="{cat['public_drive_folder_url']}">Public Drive Folder</a>
      </div>
      <p>Created by Brandon Velez (<a href="https://x.com/bevelez">@bevelez</a> · <a href="https://bevelez.ai">bevelez.ai</a>). MIT Open Source. Project by @bevelez; views and creations are my own.</p>
    </div>
  </footer>

  <script id="catalog-data" type="application/json">{payload_json}</script>
  <script>
    (function () {{
      var data = JSON.parse(document.getElementById("catalog-data").textContent);
      var state = {{ q: "", style: "all", layout: "all", liveOnly: false, i18nLang: "all" }};

      // Theme toggle
      var themeBtn = document.getElementById("themeToggle");
      var savedTheme = localStorage.getItem("es_gh_theme") || "dark";
      document.documentElement.setAttribute("data-theme", savedTheme);
      themeBtn.textContent = savedTheme === "dark" ? "Light Mode" : "Dark Mode";
      themeBtn.addEventListener("click", function () {{
        var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem("es_gh_theme", next);
        themeBtn.textContent = next === "dark" ? "Light Mode" : "Dark Mode";
      }});

      // Copy prompt button
      var copyBtn = document.getElementById("copyPromptBtn");
      copyBtn.addEventListener("click", function () {{
        var text = data.chatPrompt;
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(text).then(function () {{
            copyBtn.textContent = "Copied!";
            setTimeout(function () {{ copyBtn.textContent = "Copy Request"; }}, 1800);
          }});
        }}
      }});

      // Populate style selector
      var styleSelect = document.getElementById("styleSelect");
      data.styles.forEach(function (st) {{
        var opt = document.createElement("option");
        opt.value = st.num;
        opt.textContent = "#" + st.num + " " + st.name;
        styleSelect.appendChild(opt);
      }});

      // Populate layout pills
      var pillsEl = document.getElementById("layoutPills");
      var allPill = document.createElement("button");
      allPill.type = "button";
      allPill.className = "pill active";
      allPill.textContent = "All 10 Layouts";
      allPill.dataset.layout = "all";
      pillsEl.appendChild(allPill);
      data.layouts.forEach(function (lay) {{
        var b = document.createElement("button");
        b.type = "button";
        b.className = "pill";
        b.textContent = lay.label;
        b.dataset.layout = lay.key;
        pillsEl.appendChild(b);
      }});

      pillsEl.addEventListener("click", function (ev) {{
        var btn = ev.target.closest("button.pill");
        if (!btn) return;
        state.layout = btn.dataset.layout;
        pillsEl.querySelectorAll(".pill").forEach(function (el) {{
          el.classList.toggle("active", el === btn);
        }});
        renderRows();
      }});

      document.getElementById("searchInput").addEventListener("input", function (ev) {{
        state.q = ev.target.value.trim().toLowerCase();
        renderRows();
      }});
      styleSelect.addEventListener("change", function (ev) {{
        state.style = ev.target.value;
        renderRows();
      }});
      var liveBtn = document.getElementById("liveOnlyBtn");
      liveBtn.addEventListener("click", function () {{
        state.liveOnly = !state.liveOnly;
        liveBtn.classList.toggle("active", state.liveOnly);
        renderRows();
      }});

      function esc(str) {{
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }}

      function renderRows() {{
        var rows = data.decks.filter(function (d) {{
          if (state.style !== "all" && d.n !== state.style) return false;
          if (state.layout !== "all" && d.lk !== state.layout) return false;
          if (state.liveOnly && d.st !== "done") return false;
          if (state.q) {{
            var hay = (d.n + " " + d.sn + " " + d.ll + " " + d.tp).toLowerCase();
            if (hay.indexOf(state.q) === -1) return false;
          }}
          return true;
        }});
        var liveCount = rows.filter(function (d) {{ return d.st === "done"; }}).length;
        document.getElementById("resultCount").textContent =
          "Showing " + rows.length + " of " + data.decks.length + " English combinations (" + liveCount + " live in Google Slides).";

        var tbody = document.getElementById("deckRows");
        if (!rows.length) {{
          tbody.innerHTML = '<tr><td colspan="4" class="muted-tag">No combinations match that filter. Try clearing your search.</td></tr>';
          return;
        }}
        tbody.innerHTML = rows.map(function (d) {{
          var defBadge = d.df ? '<span class="badge">Default</span>' : "";
          var liveBadge = d.st === "done" ? '<span class="badge badge-live">Live</span>' : "";
          var mdHref = data.repoBlobBase + "/" + d.mf;
          var topicHtml = d.tf
            ? '<a href="' + esc(data.repoBlobBase + "/" + d.tf) + '" target="_blank" rel="noopener">' + esc(d.tp) + "</a>"
            : esc(d.tp);
          var linksHtml = "";
          if (d.st === "done" && d.gs) {{
            linksHtml += '<a href="' + esc(d.gs) + '" target="_blank" rel="noopener">Open in Google Slides</a>';
            linksHtml += '<a href="' + esc(d.px) + '" target="_blank" rel="noopener">Download .pptx</a>';
          }} else {{
            linksHtml += '<a href="' + esc(data.explorerUrl) + '" target="_blank" rel="noopener">Preview on bevelez.ai</a>';
          }}
          linksHtml += '<a href="' + esc(mdHref) + '" target="_blank" rel="noopener">.md File</a>';
          return (
            "<tr>" +
              "<td><strong>#" + esc(d.n) + "</strong> " + esc(d.sn) + "</td>" +
              "<td>" + esc(d.ll) + defBadge + liveBadge + "</td>" +
              "<td>" + topicHtml + "</td>" +
              '<td><div class="action-links">' + linksHtml + "</div></td>" +
            "</tr>"
          );
        }}).join("");
      }}

      function setupGlobalPills() {{
        var arr = data.globalLanguages || [];
        var pills = document.getElementById("langPills");
        if (!arr.length) {{
          pills.style.display = "none";
          return;
        }}
        var counts = {{}};
        var labels = {{}};
        var order = [];
        arr.forEach(function (g) {{
          if (!counts[g.lang]) {{
            counts[g.lang] = 0;
            labels[g.lang] = g.langLabel;
            order.push(g.lang);
          }}
          counts[g.lang] += 1;
        }});
        var allBtn = document.createElement("button");
        allBtn.type = "button";
        allBtn.className = "pill active";
        allBtn.dataset.lang = "all";
        allBtn.textContent = "All Languages (" + arr.length + ")";
        pills.appendChild(allBtn);
        order.forEach(function (code) {{
          var b = document.createElement("button");
          b.type = "button";
          b.className = "pill";
          b.dataset.lang = code;
          b.textContent = labels[code] + " (" + counts[code] + ")";
          pills.appendChild(b);
        }});
        pills.addEventListener("click", function (ev) {{
          var btn = ev.target.closest("button.pill");
          if (!btn) return;
          state.i18nLang = btn.dataset.lang;
          pills.querySelectorAll(".pill").forEach(function (el) {{
            el.classList.toggle("active", el === btn);
          }});
          renderGlobal();
        }});
      }}

      function renderGlobal() {{
        var box = document.getElementById("i18nContainer");
        var arr = data.globalLanguages || [];
        if (!arr.length) {{
          box.innerHTML =
            '<p style="margin:0;">All 39 styles and 351 pre-mixed combo files include built-in Noto CJK, Arabic RTL, and Latin-Extended font pairing plus wrap rules. Upload notes in your language, check the box beside each file + one style file, and ask <strong>Gemini Notebook Chat</strong> in your language. Live non-English showcase decks sync here automatically as they publish.</p>';
          return;
        }}
        var filtered = state.i18nLang === "all"
          ? arr
          : arr.filter(function (g) {{ return g.lang === state.i18nLang; }});
        var liveCnt = filtered.filter(function (g) {{ return g.status === "done"; }}).length;
        document.getElementById("i18nSub").textContent =
          "Showing " + filtered.length + " non-English showcase decks (" + liveCnt + " live in Google Slides).";

        var htmlRows = filtered.map(function (g) {{
          var slidesPart = g.status === "done" && g.slidesUrl
            ? '<a href="' + esc(g.slidesUrl) + '" target="_blank" rel="noopener">Open in Google Slides</a> · <a href="' + esc(g.pptxUrl) + '" target="_blank" rel="noopener">Download .pptx</a>'
            : '<span class="muted-tag">Queued</span>';
          var mdPart = g.styleFile
            ? ' · <a href="' + esc(data.repoBlobBase + "/" + g.styleFile) + '" target="_blank" rel="noopener">.md</a>'
            : "";
          return (
            "<tr>" +
              "<td><strong>" + esc(g.langLabel) + "</strong> (" + esc(g.lang) + ")</td>" +
              "<td>#" + esc(g.styleNum) + " " + esc(g.styleName) + "</td>" +
              "<td>" + esc(g.layoutLabel) + "</td>" +
              "<td>" + esc(g.topicNative) + (g.topicEn ? " (" + esc(g.topicEn) + ")" : "") + "</td>" +
              "<td>" + slidesPart + mdPart + "</td>" +
            "</tr>"
          );
        }}).join("");
        box.innerHTML =
          '<div class="table-wrap" style="border:none;"><table><thead><tr><th>Language</th><th>Style</th><th>Layout</th><th>Topic</th><th>Links</th></tr></thead><tbody>' +
          htmlRows +
          "</tbody></table></div>";
      }}

      setupGlobalPills();
      renderRows();
      renderGlobal();
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Regenerate README.md, DIRECTORY_390.md, catalog_390.json, and docs/index.html from factory manifests."
    )
    parser.add_argument(
        "--factory-dir",
        type=pathlib.Path,
        default=DEFAULT_FACTORY_DIR,
        help="Path to scratch/factory_390 containing manifest.json, i18n_manifest.json, and optional ja_351_manifest.json",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse manifests and verify rendering without writing README.md, DIRECTORY_390.md, catalog_390.json, or docs/index.html",
    )
    args = parser.parse_args()

    manifest, i18n_raw, i18n_updated, extra_folders = load_factory_data(args.factory_dir)
    catalog = normalize_catalog(manifest, i18n_raw, i18n_updated, extra_folders)

    readme_out = render_readme(catalog)
    directory_out = render_directory(catalog)
    catalog_out = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    docs_out = render_docs_html(catalog)

    if not args.dry_run:
        readme_path = REPO_ROOT / "README.md"
        directory_path = REPO_ROOT / "DIRECTORY_390.md"
        catalog_path = REPO_ROOT / "catalog_390.json"
        docs_path = REPO_ROOT / "docs" / "index.html"
        docs_path.parent.mkdir(parents=True, exist_ok=True)

        readme_path.write_text(readme_out, encoding="utf-8")
        directory_path.write_text(directory_out, encoding="utf-8")
        catalog_path.write_text(catalog_out, encoding="utf-8")
        docs_path.write_text(docs_out, encoding="utf-8")

    s = catalog["summary"]
    lang_summary = ", ".join(
        f"{k}:{v['live']}/{v['total']}" for k, v in s["by_language"].items() if k != "en"
    )
    mode_tag = "[DRY RUN — no files written] " if args.dry_run else ""
    print(
        f"{mode_tag}Synced gemini-notebook-editable-slides from {args.factory_dir}:\n"
        f"  - Styles: {s['total_styles']} | Layouts: {s['total_layouts']} | Combos: {s['total_combos']} | Topics: {s['total_topics']}\n"
        f"  - Live English Google Slides decks: {s['live_english_decks']} / {s['total_combos']} "
        f"({s['live_default_decks']} defaults + {s['live_mix_decks']} mixes)\n"
        f"  - Global Languages decks: {s['live_i18n_decks']} live / {s['total_i18n_entries']} total"
        + (f" ({lang_summary})" if lang_summary else "")
        + f"\n  - Total Planned Decks: {s['total_decks_planned']} | Total Live Now: {s['total_live_decks']}\n"
        f"  - Targets: README.md ({len(readme_out)} B), DIRECTORY_390.md ({len(directory_out)} B), "
        f"catalog_390.json ({len(catalog_out)} B), docs/index.html ({len(docs_out)} B)"
    )


if __name__ == "__main__":
    main()
