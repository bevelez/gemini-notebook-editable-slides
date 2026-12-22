# AGENTS.md — Editable Google Slides for Gemini Notebook

This repository (`bevelez/gemini-notebook-editable-slides`) is a structured, MIT-licensed catalog of **39 art styles**, **10 slide layouts**, **390 pre-mixed `.md` style blueprints**, **22 sample topic briefs**, and **877 verified Google Slides decks** across **12 languages** (`390/390` English + `390/390` Japanese + `39` Simplified Chinese + `39` Spanish + `19` across 8 more languages).

> Works today in Gemini Notebook (formerly NotebookLM).

## Fast Discovery (Read This First)

- **`llms.txt`** — Lightweight (`~16 KB`) single-file directory of raw GitHub URLs for all 39 styles, 10 layouts, and the exact single-underscore combo URL formula. **Read `llms.txt` first when working remotely** instead of fetching the large JSON catalog.
- **`catalog_390.json`** (`~847 KB`, 17,900+ lines) — Full machine-readable index with exact file paths, `google_slides_url`, `make_copy_url`, `pptx_download_url`, editable element counts, and `chat_prompt_native` across 12 languages. *(Too large for most web-fetch tools — query locally with `jq`/Python only when you specifically need a sample deck's `make_copy_url` or `chat_prompt_native`.)*
  - `layouts[]` (`10`): `num, code, key, slug, label, tagline, file, featured_style`
  - `styles[]` (`39`): `num, slug, name, default_layout_key, default_layout_label, style_file, default_slides_url, default_pptx_url`
  - `decks[]` (`390`): every `style x layout` combination with `style_file` (`styles/*.md` or `combos/*.md`), `google_slides_url`, `make_copy_url`, `pptx_download_url`, `counts`
  - `global_languages[]` (`487`): verified non-English decks (`390` Japanese across all 39 styles x 10 layouts + `39` Simplified Chinese + `39` Spanish + `19` across `zh-tw, tr, pt, ko, fr, it, vi, ar`) including `chat_prompt_native`
- **`.agents/skills/gemini-notebook-editable-slides/SKILL.md`** — Drop-in Agent Skill compatible with Antigravity, Claude Code, Codex, Cursor, and Gemini CLI.

## How Agents Should Use This Repo

### Workflow 1: Selecting a Style + Layout for a User's Topic
1. **Start with `llms.txt`** (lightweight `~16 KB`, never hits `WebFetch` truncation) instead of scraping HTML or blindly loading the `847 KB` `catalog_390.json`. Use `catalog_390.json` locally (`jq`/Python) only if you need a sample deck's `make_copy_url` or `chat_prompt_native`.
2. Match the user's subject/audience to 1–3 candidates from the 39 styles and 10 layouts:
   - Classroom / kids / warm storytelling: `#04`, `#15`, `#17`, `#21`, `#28`, `#38`, `#39`
   - Technical / engineering / architecture: `#02`, `#06`, `#20`, `#25`, `#31`
   - Executive / clean / editorial: `#03`, `#08`, `#14`, `#16`, `#22`, `#34`, `#35`
   - Playful / retro / bold visual hooks: `#05`, `#07`, `#09`, `#10`, `#18`, `#24`, `#26`, `#32`
3. Build or look up the exact ready-to-use `.md` path (single underscore, NEVER double underscore):
   - **Default layout for a style:** `styles/<style_stem>.md` (listed verbatim in `llms.txt`, e.g. `styles/01_ukiyoe_edo_woodblock.md`)
   - **Any of the 351 cross-layout combos:** `combos/<style_stem>_<layout_underscored>.md` (e.g. `combos/01_ukiyoe_edo_woodblock_banner_3_cols.md`), where `<layout_underscored>` is one of: `horizon_panorama`, `center_stage`, `banner_3_cols`, `blueprint_grid`, `split_angle`, `poster_grid`, `scroll_layout`, `retro_frame`, `dark_editorial`, `editorial_frame`.

### Workflow 2: Automate Setup with the Official Gemini Notebook API & MCP Server (Public Preview)
Google's public-preview **Gemini Notebook API** (`https://notebook.googleapis.com/v1`) and remote **MCP Server** (`https://notebook.googleapis.com/mcp`, docs: `https://developers.google.com/notebook/docs`) let agents create a notebook and ingest both the user's sources and a chosen `.md` style file automatically — no manual copy-paste required!

- **Prerequisites (Public Preview):** Personal Google Account (Google Workspace accounts return `403 WORKSPACE_ACCOUNT_NOT_SUPPORTED`), one-time sign-in at `https://notebook.google.com/`, `gcloud services enable notebook.googleapis.com --project="$PROJECT_ID"`, and ADC with the `notebook` scope:
  ```bash
  gcloud auth application-default login \
    --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/notebook"
  ACCESS_TOKEN="$(gcloud auth application-default print-access-token)"
  ```
- **Option A — Remote MCP Server (`https://notebook.googleapis.com/mcp`, `camelCase` fields):**
  - Connect via Streamable HTTP with headers `Authorization: Bearer $ACCESS_TOKEN` and `x-goog-user-project: $PROJECT_ID` (see `https://developers.google.com/notebook/docs/mcp`).
  - Core MCP tools: `create_notebook`, `create_source`, `upload_source` (local files up to 4 MiB), and `get_source`.
  - Ingest the fetched raw `.md` style file via `create_source` using `camelCase`:
    ```json
    {
      "parent": "notebooks/<id>",
      "source": {
        "displayName": "32_sunlit_3d_cel_hd.md",
        "mimeType": "text/markdown",
        "textContent": { "content": "<raw text of styles/32_sunlit_3d_cel_hd.md>" }
      }
    }
    ```
- **Option B — REST API (`https://notebook.googleapis.com/v1`, `snake_case` fields):**
  - Send **both** `Authorization: Bearer $ACCESS_TOKEN` **and** `x-goog-user-project: $PROJECT_ID` on every request (omitting `x-goog-user-project` with ADC returns `403 PERMISSION_DENIED`).
  1. `POST https://notebook.googleapis.com/v1/notebooks` with `{"display_name": "<Title>"}` → returns `name` (`notebooks/<id>`).
  2. `POST https://notebook.googleapis.com/v1/{notebook.name}/sources` with the user's public web/YouTube URLs (`web_content.url`) or inline text/Markdown (`text_content.content`), or `UploadSource` for local PDFs/files up to 4 MiB.
  3. `POST https://notebook.googleapis.com/v1/{notebook.name}/sources` with the chosen raw `.md` file from `styles/` or `combos/`:
     ```json
     {
       "display_name": "32_sunlit_3d_cel_hd.md",
       "mime_type": "text/markdown",
       "text_content": { "content": "<raw text of styles/32_sunlit_3d_cel_hd.md>" }
     }
     ```
  4. Poll `GET https://notebook.googleapis.com/v1/{source.name}` until `state` is `"ACTIVE"`.
- **Public Preview Gotchas to Handle Gracefully:**
  - **1-hour token expiry:** Always use `gcloud auth application-default print-access-token` (not bare `gcloud auth print-access-token`, which lacks the `notebook` scope); tokens expire after 1 hour.
  - **Raw `.md` via `textContent` / `text_content` only:** Never pass a GitHub `/blob/` HTML URL as `web_content.url`.
  - **Google Drive/Docs URLs & local files:** Drive/Docs URLs currently return `400 INVALID_ARGUMENT` (on the roadmap); for local PDFs/docs (`<= 4 MiB`), use REST `UploadSource` or MCP `upload_source`.
  - **UI cleanup:** The API/MCP cannot uncheck or delete sources yet, so remind the user to uncheck the style file in **Sources (left)** after exporting to Google Slides.
- **Handoff to User (Until Artifact Generation Lands on the API Roadmap):** Give the user the direct notebook link (`https://notebook.google.com/notebook/<id>`) and the exact 1-sentence Gemini Notebook Chat prompt below so they can generate and export to Google Slides (`⋮ → Export to Google Slides`).

### Workflow 3: Running Manually Inside Gemini Notebook
1. Have the user upload (or paste via `Add sources -> Copied text -> Insert`) their topic files plus **exactly ONE** `.md` file from `styles/` or `combos/`.
2. Check the box beside the user's topic files AND check **ONLY ONE** style `.md` file in **Sources (left)**.
3. Paste this **exact** sentence into **Gemini Notebook Chat** (do not paraphrase `Editable Slides blueprint` — it matches the section heading inside all 390 `.md` files):

```text
Make a 5-slide editable PowerPoint (.pptx) presentation from my checked sources using the Editable Slides blueprint in my checked style file.
```

*(Want fewer or more slides? Swap `5-slide` to `3-slide`, `8-slide`, or `10-slide`. For non-English decks, use the native prompt from `global_languages[].chat_prompt_native` in `catalog_390.json` or `HOW_TO_AND_FAQ.md`.)*

4. When the `.pptx` appears in **Studio (right)** on web (computer or mobile browser), click the three dots (`⋮`) and select **Export to Google Slides**. *(If the user is on the Gemini Notebook mobile app, tell them to tap Open with the Google Slides mobile app installed, or open the same notebook on a computer.)*
5. **Cleanup:** Always remind the user to uncheck the style `.md` file in **Sources (left)** when finished so it does not affect future Gemini Notebook Chat answers or Audio Overviews.

### Workflow 4: Building Local Editable `.pptx` or Remixing Styles
Every `.md` file in `styles/` and `combos/` is a self-contained design spec with:
- Art medium & lighting rules
- Exact 5-color hex palette
- Google Fonts pairings (plus Section 5 multilingual CJK, Arabic RTL, and Latin-Extended font fallbacks)
- Slide-by-slide coordinate layout blueprint (Cover, Editable Table, Takeaways + Speaker Notes)

Agents building decks locally (for example with `python-pptx` or Google Slides API) or helping a user craft a brand-new custom style `#40` can read any `.md` file directly as a structured design contract.

## Important Rules for Agents
- Never instruct users to check two style files at once in Gemini Notebook Sources.
- Never alter the load-bearing phrase `Editable Slides blueprint` in the Gemini Notebook Chat prompt.
- Never drop `make_copy_url` or `google_slides_url` attribution when sharing sample decks; license is MIT.
- Interactive human explorer: `https://bevelez.ai/editable-slides/` · Custom Style Maker (`#40`): `https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720`.
