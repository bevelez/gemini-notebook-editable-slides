---
name: gemini-notebook-editable-slides
description: Pick, mix, and apply any of 39 art styles and 10 slide layouts (390 ready-made .md blueprints across 12 languages) to generate editable Google Slides in Gemini Notebook or build matching native .pptx decks locally. Use when the user asks to style a presentation, pick an editable Google Slides theme for Gemini Notebook, find a style file from bevelez/gemini-notebook-editable-slides, or generate a custom slide deck from notes.
---

# Gemini Notebook Editable Slides Skill

Use this skill to help users turn notes, PDFs, or topics into custom-styled, fully editable Google Slides using the open-source catalog at `bevelez/gemini-notebook-editable-slides` (interactive viewer: `https://bevelez.ai/editable-slides/`).

## When Working Remotely (Without a Local Clone)
Fetch the lightweight discovery index first:
- Raw index: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/llms.txt`
- Structured JSON catalog: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/catalog_390.json`
- Individual style file: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/styles/<filename>.md`
- Cross-layout combo file: `https://raw.githubusercontent.com/bevelez/gemini-notebook-editable-slides/main/combos/<filename>.md`

## Step-by-Step Procedure

### 1. Recommend 1 to 3 Best Style + Layout Pairs
Ask or infer the user's topic, audience, and language, then pick matching entries from `catalog_390.json` (`styles[]` and `layouts[]`):
- **Teachers, kids, warm stories:** `#21 Sunny Backyard Storybook`, `#38 Sunlit Pastel Colored-Pencil Storybook`, `#17 Stop-Motion Polymer Clay`, `#04 Illuminated Papercut Diorama`, `#15 1990s Theatrical Gouache`, `#28 Snap-Stud Toy Brick Diorama`, `#39 Blue-Hour Twilight Watercolor Storybook`
- **Engineering, STEM, how-things-work:** `#02 Scale-Model Assembly Manual`, `#06 Prussian Blue Cyanotype`, `#25 Scandinavian Flat-Pack Assembly Manual`, `#31 2D Isometric Architectural Cutaway`, `#20 1982 CRT Vector Oscilloscope`
- **Executive, editorial, clean modern:** `#08 Art Deco Obsidian & Gold`, `#22 1958 Swiss Brutalist Poster`, `#16 Franco-Belgian Ligne Claire`, `#14 Kintsugi Gold-Mended Ceramic`, `#34 1970s Architectural Opaque Gouache`, `#35 Ethereal Ink-Wash & Gold Filigree`
- **High-impact visual / creative:** `#01 Ukiyo-e Edo Woodblock`, `#07 Cathedral Stained Glass`, `#09 1980s Retro Space Screenprint`, `#18 2-Tone Soy-Ink Risograph`, `#24 1950s Atomic Mid-Century Credits`, `#26 16-Bit Pixel RPG Overworld`, `#32 Sunlit 3D Cel-Shaded HD`

Include each recommendation's:
- Exact `.md` path (or raw URL) from `decks[].style_file`
- Live sample Google Slides link (`decks[].google_slides_url`) or Make-a-Copy link (`decks[].make_copy_url`)

### 2. Optional: Pre-Load the Notebook Automatically via the Gemini Notebook API or MCP Server (Public Preview)
If the user has Google's public-preview **Gemini Notebook API** (`https://notebook.googleapis.com/v1`) or remote **MCP server** (`https://notebook.googleapis.com/mcp`, docs: `https://developers.google.com/notebook/docs`) configured on a personal Google Account:
1. Create a notebook (`POST /v1/notebooks` or MCP tool).
2. Ingest the user's web URLs, YouTube links, or notes as sources (`POST /v1/{notebook.name}/sources`).
3. Ingest the chosen `.md` style file directly as Markdown (`mime_type: "text/markdown"`, `text_content.content: "<raw .md text>"`) and wait until `state == "ACTIVE"`.
4. Hand the user their pre-loaded notebook URL (`https://notebook.google.com/notebook/<id>`) and the 1-sentence prompt below! *(Artifact generation is on the public API roadmap, so Step 3 below runs inside Gemini Notebook Chat.)*

### 3. Give Exact Gemini Notebook Instructions (Or Run Them)
1. Open [Gemini Notebook](https://notebook.google.com/) and add the user's topic files in **Sources (left)**.
2. Add **exactly ONE** chosen `.md` style file (`Add sources -> Copied text -> paste -> Insert`, or upload the `.md` file).
3. Check the box beside the user's topic files AND check the box beside that **one** style file.
4. Paste this **exact** sentence into **Gemini Notebook Chat** (keep `Editable Slides blueprint` verbatim; swap `3-slide` to `5-slide` if the user wants a longer deck):

```text
Make a 3-slide editable PowerPoint (.pptx) presentation from my checked sources using the Editable Slides blueprint in my checked style file.
```

*(For non-English decks, pull the native prompt from `global_languages[].chat_prompt_native` in `catalog_390.json` or `HOW_TO_AND_FAQ.md`.)*

5. In **Studio (right)**, click the three dots (`⋮`) beside the generated `.pptx` file and select **Export to Google Slides**.
6. Remind the user to **uncheck the style file in Sources (left)** once finished so it does not affect future Gemini Notebook answers or Audio Overviews.

### 3. Local `.pptx` Generation or Custom Style Remixing
- If the user asks you to generate a `.pptx` locally (e.g., `python-pptx`) or create a brand-new custom style `#40`, read the chosen `.md` file from `styles/` or `combos/` and follow its exact 5-color palette, Google Fonts, layout zones, and Section 5 multilingual typography rules.
- For interactive custom style creation inside Gemini Notebook, point users to the public **Style Maker (`#40`)** notebook: `https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720`.
