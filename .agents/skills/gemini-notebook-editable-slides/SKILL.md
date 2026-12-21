---
name: gemini-notebook-editable-slides
description: Pick, mix, and apply any of 39 art styles and 10 slide layouts (390 ready-made .md blueprints across 12 languages) to generate editable Google Slides in Gemini Notebook or build matching native .pptx decks locally. Use when the user asks to style a presentation, pick an editable Google Slides theme for Gemini Notebook, find a style file from bevelez/gemini-notebook-editable-slides, or generate a custom slide deck from notes.
---

# Gemini Notebook Editable Slides Skill

Use this skill to help users turn notes, PDFs, or topics into custom-styled, fully editable Google Slides using the open-source catalog at `bevelez/gemini-notebook-editable-slides` (interactive viewer: `https://bevelez.ai/editable-slides/`).

## When Working Remotely (Without a Local Clone)
Fetch the lightweight `llms.txt` index first (`~16 KB`, never hits `WebFetch` limits):
- Raw index (all 39 styles + 10 layouts + deterministic combo URL formula): `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/llms.txt`
- Complete agent guide: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/AGENTS.md`
- Default style file: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/styles/<style_stem>.md`
- Cross-layout combo file (single underscore, never `__`): `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/combos/<style_stem>_<layout_underscored>.md`
  *(Exact layout suffixes: `horizon_panorama`, `center_stage`, `banner_3_cols`, `blueprint_grid`, `split_angle`, `poster_grid`, `scroll_layout`, `retro_frame`, `dark_editorial`, `editorial_frame`.)*
- Full structured JSON catalog (`~847 KB` — query locally with `jq`/Python only when you need `make_copy_url` or `chat_prompt_native`): `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/catalog_390.json`

## Step-by-Step Procedure

### 1. Recommend 1 to 3 Best Style + Layout Pairs
Ask or infer the user's topic, audience, and language, then pick matching entries from `llms.txt` (or `catalog_390.json` if cloned):
- **Teachers, kids, warm stories:** `#21 Sunny Backyard Storybook`, `#38 Sunlit Pastel Colored-Pencil Storybook`, `#17 Stop-Motion Polymer Clay`, `#04 Illuminated Papercut Diorama`, `#15 1990s Theatrical Gouache`, `#28 Snap-Stud Toy Brick Diorama`, `#39 Blue-Hour Twilight Watercolor Storybook`
- **Engineering, STEM, how-things-work:** `#02 Scale-Model Assembly Manual`, `#06 Prussian Blue Cyanotype`, `#25 Scandinavian Flat-Pack Assembly Manual`, `#31 2D Isometric Architectural Cutaway`, `#20 1982 CRT Vector Oscilloscope`
- **Executive, editorial, clean modern:** `#08 Art Deco Obsidian & Gold`, `#22 1958 Swiss Brutalist Poster`, `#16 Franco-Belgian Ligne Claire`, `#14 Kintsugi Gold-Mended Ceramic`, `#34 1970s Architectural Opaque Gouache`, `#35 Ethereal Ink-Wash & Gold Filigree`
- **High-impact visual / creative:** `#01 Ukiyo-e Edo Woodblock`, `#07 Cathedral Stained Glass`, `#09 1980s Retro Space Screenprint`, `#18 2-Tone Soy-Ink Risograph`, `#24 1950s Atomic Mid-Century Credits`, `#26 16-Bit Pixel RPG Overworld`, `#32 Sunlit 3D Cel-Shaded HD`

Include each recommendation's:
- Exact `.md` path or raw URL (`styles/<style_stem>.md` or `combos/<style_stem>_<layout_underscored>.md`)
- Live sample Google Slides link (from `llms.txt` or `catalog_390.json`)

### 2. Optional: Pre-Load the Notebook Automatically via the Gemini Notebook API or MCP Server (Public Preview)
If the user has Google's public-preview **Gemini Notebook API** (`https://notebook.googleapis.com/v1`) or remote **MCP server** (`https://notebook.googleapis.com/mcp`, docs: `https://developers.google.com/notebook/docs`) configured on a personal Google Account (Workspace accounts return `403 WORKSPACE_ACCOUNT_NOT_SUPPORTED`):
1. **Remote MCP (`camelCase`):** Call `create_notebook`, add user URLs/notes via `create_source` (or local files `<= 4 MiB` via `upload_source`), and ingest the raw `.md` style text via `create_source` with `parent: "notebooks/<id>"` and `source: {"displayName": "<filename>.md", "mimeType": "text/markdown", "textContent": {"content": "<raw .md text>"}}`. Poll `get_source` until `ACTIVE`.
2. **REST API (`snake_case`):** Include both `Authorization: Bearer $ACCESS_TOKEN` (from `gcloud auth application-default print-access-token`, expires in 1 hr) AND `x-goog-user-project: $PROJECT_ID`. Call `POST /v1/notebooks`, then `POST /v1/{notebook.name}/sources` with `mime_type: "text/markdown"` and `text_content: {"content": "<raw .md text>"}` (never pass a GitHub `/blob/` HTML URL as `web_content.url`; Google Drive/Docs URLs currently return `400`).
3. Hand the user their pre-loaded notebook URL (`https://notebook.google.com/notebook/<id>`) and the 1-sentence prompt below! *(Artifact generation is on the public API roadmap, and the API cannot uncheck sources yet, so remind the user to uncheck the style file in Sources after exporting.)*

### 3. Give Exact Gemini Notebook Instructions (Or Run Them)
1. Open [Gemini Notebook](https://notebook.google.com/) and add the user's topic files in **Sources (left)**.
2. Add **exactly ONE** chosen `.md` style file (`Add sources -> Copied text -> paste -> Insert`, or upload the `.md` file).
3. Check the box beside the user's topic files AND check the box beside that **one** style file.
4. Paste this **exact** sentence into **Gemini Notebook Chat** (keep `Editable Slides blueprint` verbatim; swap `5-slide` to `3-slide`, `8-slide`, or `10-slide` to customize deck length):

```text
Make a 5-slide editable PowerPoint (.pptx) presentation from my checked sources using the Editable Slides blueprint in my checked style file.
```

*(For non-English decks, pull the native prompt from `global_languages[].chat_prompt_native` in `catalog_390.json` or `HOW_TO_AND_FAQ.md`.)*

5. In **Studio (right)** on web (computer or mobile browser), click the three dots (`⋮`) beside the generated `.pptx` file and select **Export to Google Slides**. *(In the Gemini Notebook mobile app, tap Open with the Google Slides app installed, or open the same notebook on a computer.)*
6. Remind the user to **uncheck the style file in Sources (left)** once finished so it does not affect future Gemini Notebook answers or Audio Overviews.

### 4. Local `.pptx` Generation or Custom Style Remixing
- If the user asks you to generate a `.pptx` locally (e.g., `python-pptx`) or create a brand-new custom style `#40`, read the chosen `.md` file from `styles/` or `combos/` and follow its exact 5-color palette, Google Fonts, layout zones, and Section 5 multilingual typography rules.
- For interactive custom style creation inside Gemini Notebook, point users to the public **Style Maker (`#40`)** notebook: `https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720`.
