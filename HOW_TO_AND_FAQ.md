# How to Make Editable Google Slides in Gemini Notebook (Guide & FAQ)

> **Understand anything. In any style. Now as editable Google Slides.**
> Turn your PDFs, class notes, docs, articles, or links inside **Gemini Notebook** into presentations in your chosen art style with editable text boxes, numbers, native tables, and speaker notes, right alongside Studio Slide Deck.

*Prefer a visual browser? Explore all 39 art styles and 10 slide layouts live at [bevelez.ai/editable-slides](https://bevelez.ai/editable-slides/), or follow the 10-language walkthrough at [bevelez.ai/start/#c-3-2b](https://bevelez.ai/start/#c-3-2b).*

---

## Part 1: Make Your First Editable Deck (3 Simple Steps)

Every `.md` file in [`styles/`](styles/) (39 default mixes) and [`combos/`](combos/) (351 extra style + layout mixes) is one standalone style file. You do not need to edit code or build templates by hand.

### Step 1: Upload your files + ONE style file
1. Open any notebook in **Gemini Notebook** ([notebook.google.com](https://notebook.google.com/)).
2. Click **`+ Sources -> Upload files`** and upload your topic material (a PDF, Google Doc, class notes, webpage, or one of the 22 sample briefs in [`topics/`](topics/)).
3. Download **one** `.md` file from [`styles/`](styles/) or [`combos/`](combos/) (or copy one directly on [bevelez.ai/editable-slides](https://bevelez.ai/editable-slides/)) and upload it the exact same way under **Sources (left)**.
   - *Quick tip:* Upload the style file under **Sources**, not as a Note.

### Step 2: Check the box beside each file you want to use
In **Sources (left)**:
- **Check the box beside each file** that holds your topic facts (you can check as many of your own files as you like).
- **Check the box beside ONLY ONE** style file. That way Gemini Notebook gets 100% of its facts from your notes and gets its visual look and slide layout from that one style file.

### Step 3: Paste one sentence in Gemini Notebook Chat and export
1. Paste this exact sentence into **Gemini Notebook Chat**:
   ```text
   Make a 5-slide editable PowerPoint (.pptx) presentation from my checked sources using the Editable Slides blueprint in my checked style file.
   ```
   *(Want more or fewer slides? Just change `5-slide` to `3-slide`, `8-slide`, or `10-slide` before sending.)*
2. Wait about 1 minute while Gemini Notebook creates custom artwork for your topic and builds the `.pptx` file.
3. Look in **Studio (right)** for your new `.pptx` file. On a computer (or mobile web browser), click the three dots (**`⋮`**) beside it and pick **Export to Google Slides** (Google Slides opens PowerPoint files cleanly with editable text boxes, numbers, tables, and speaker notes). Using the **Gemini Notebook mobile app**? Tap **Open** with the **Google Slides** app installed, or open the same notebook on your computer.
4. **Important cleanup step:** When you finish, **uncheck the style file** in **Sources (left)** so it does not change your other Gemini Notebook answers or Audio Overviews.

---

## Part 2: Make a Copy of Any Sample Deck (Desktop & Phone)

Every live deck in [`DIRECTORY_390.md`](DIRECTORY_390.md) and the [Public Google Drive Folder](https://drive.google.com/drive/folders/1ZE-hFE9W-GXAR4hR4UBpiTSlFBaJNSsU) is shared as view-only so nobody accidentally overwrites the sample. Make your own editable copy in seconds:

### On a Computer (Desktop or Laptop)
1. Click any **Open in Google Slides** link in [`DIRECTORY_390.md`](DIRECTORY_390.md) or on [bevelez.ai/editable-slides](https://bevelez.ai/editable-slides/).
2. In the top menu bar, click **File** -> **Make a copy** -> **Entire presentation**.
3. Pick a folder in your Google Drive and click **Make a copy**.
4. Now you can click any title, number, table cell, shape, or speaker note at the bottom to edit it directly.

### On a Phone (iPhone or Android)
1. Tap any **Open in Google Slides** link to open the deck in the **Google Slides** app.
2. Tap the three dots (**`⋮`**) in the top-right corner.
3. Tap **Share & export**, then tap **Make a copy**.
4. Choose where to save it in your Google Drive and start editing right on your phone.
- *PowerPoint & Keynote option:* You can also click any **Download `.pptx`** link in [`DIRECTORY_390.md`](DIRECTORY_390.md) to save the PowerPoint file straight to your computer or phone and open it in Google Slides, PowerPoint, or Keynote.

---

## Part 3: Use Non-English Sources (Japanese, Chinese, Turkish, Spanish, Portuguese, Korean, Arabic & More)

All **39 files in [`styles/`](styles/)** and all **351 files in [`combos/`](combos/)** include built-in multilingual font pairing and text-fit rules inside Section 5.

You do not need a translated style file. Upload your topic files in your language, **check the box beside each file** plus one style file in **Sources (left)**, and send your one-sentence request in **Gemini Notebook Chat** in that same language:

| Language | Ready-to-Paste Request for Gemini Notebook Chat | Automatic Google Fonts & Layout Support |
| :--- | :--- | :--- |
| **日本語 (Japanese)** | `チェックしたソースの内容から、チェックしたスタイルファイルのEditable Slides設計図を使って、編集可能な5枚のPowerPoint（.pptx）スライドを作成してください。` | `Noto Serif JP` / `Noto Sans JP` + concise CJK title and table sizing |
| **简体中文 (Simplified Chinese)** | `请根据我勾选的资料，按照勾选样式文件中的 Editable Slides 蓝图，制作一份 5 页可编辑的 PowerPoint (.pptx) 演示文稿。` | `Noto Serif SC` / `Noto Sans SC` + clean CJK wrap limits |
| **繁體中文 (Traditional Chinese)** | `請根據我勾選的資料，依照勾選樣式檔中的 Editable Slides 藍圖，製作一份 5 頁可編輯的 PowerPoint (.pptx) 簡報。` | `Noto Serif TC` / `Noto Sans TC` + clean CJK wrap limits |
| **Türkçe (Turkish)** | `Seçili kaynaklarımdan ve seçili stil dosyasındaki Editable Slides planından yararlanarak 5 slaytlık düzenlenebilir bir PowerPoint (.pptx) sunumu oluştur.` | Full Latin-Extended glyphs (`ş, ğ, ı, İ, ö, ü, ç`) + smart title scaling |
| **Español (Spanish)** | `Crea una presentación editable de PowerPoint (.pptx) de 5 diapositivas con mis fuentes marcadas usando el plano de Editable Slides de mi archivo de estilo marcado.` | Full Spanish accents (`á, é, í, ó, ú, ñ, ¿, ¡`) + balanced heading fit |
| **Português (Portuguese)** | `Crie uma apresentação editável de PowerPoint (.pptx) de 5 slides com as minhas fontes marcadas usando o modelo Editable Slides do meu arquivo de estilo marcado.` | Full Portuguese diacritics (`ã, õ, ç, á, é, ê, ô`) + balanced heading fit |
| **한국어 (Korean)** | `선택한 소스와 선택한 스타일 파일의 Editable Slides 설계도를 바탕으로 편집 가능한 5장짜리 PowerPoint(.pptx) 프레젠테이션을 만들어 주세요.` | `Noto Serif KR` / `Noto Sans KR` + crisp Hangul sizing |
| **Français (French)** | `Crée une présentation PowerPoint (.pptx) modifiable de 5 diapositives à partir de mes sources cochées en suivant le plan Editable Slides de mon fichier de style coché.` | Full French accents (`é, è, ê, ç, à, œ`) + balanced heading fit |
| **Italiano (Italian)** | `Crea una presentazione PowerPoint (.pptx) modificabile di 5 diapositive dalle mie fonti selezionate usando lo schema Editable Slides del file di stile selezionato.` | Full Italian accents (`à, è, é, ì, ò, ù`) + balanced heading fit |
| **Tiếng Việt (Vietnamese)** | `Hãy tạo một bài thuyết trình PowerPoint (.pptx) có thể chỉnh sửa gồm 5 trang từ các nguồn đã chọn theo bố cục Editable Slides trong tệp phong cách đã chọn.` | Full Vietnamese diacritics + smart title scaling |
| **العربية (Arabic RTL)** | `أنشئ عرضاً تقديمياً قابلاً للتعديل بصيغة PowerPoint (.pptx) من 5 شرائح من المصادر المحددة باستخدام مخطط Editable Slides في ملف النمط المحدد.` | `Noto Naskh Arabic` / `Noto Sans Arabic` + right-aligned RTL reading flow |

Check [`DIRECTORY_390.md#global-languages-showcase`](DIRECTORY_390.md#global-languages-showcase) for live non-English Google Slides examples across all 11 languages!

---

## Part 4: Want Infographics, Studio Slide Decks, Shorts, Videos, or Your Own Style `#40`?

Every `.md` file in [`styles/`](styles/) and [`combos/`](combos/) powers **both** Editable Google Slides in **Gemini Notebook Chat** **and** all **6 Studio visual modes** in Gemini Notebook:

- **Studio Slide Deck** (`Presenter Slides` & `Detailed Deck`, great for fast visual decks with Revise)
- **Infographic** (`Standard` & `Detailed BETA`)
- **Video Overview** (`9:16 Short` & `16:9 Cinematic`)

For full copy-paste prompts, Producer Notes video tips, Nano Banana 3 side-by-side comparisons, and the **Style Maker (`#40`)** starter kit to build a brand-new art style from one message, visit our companion repository:

- **Companion GitHub Repo:** [**bevelez/gemini-notebook-secret-menu**](https://github.com/bevelez/gemini-notebook-secret-menu)
- **Public Style Maker Notebook (`#40`):** [**Open Style Maker in Gemini Notebook**](https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720)
- **Interactive 390-Combo Explorer:** [**bevelez.ai/editable-slides**](https://bevelez.ai/editable-slides/)

---

## Part 5: Frequently Asked Questions

### Why does Google Slides open a PowerPoint (`.pptx`) file?
Google Slides has built-in PowerPoint support. When Gemini Notebook Chat creates a clean `.pptx` file and you click **`⋮ -> Export to Google Slides`** in **Studio (right)**, Google Slides converts every title, subtitle, stat, table cell, shape, and speaker note into native Google Slides objects you can edit right away.

### What parts of the slide can I edit in Google Slides?
You can change any title, subtitle, number, bullet, table cell, shape color, or Speaker Note at the bottom of the slide. The custom topic artwork sits on its own image layer, so you can move it, resize it, crop it, or swap it with your own photo without disturbing your text.

### Does this replace Studio Slide Deck?
Not at all! **Studio Slide Deck** is awesome when you want fast, richly illustrated visual decks with quick Revise edits. **Editable Google Slides via Gemini Notebook Chat** works right alongside Studio Slide Deck whenever you need live text boxes, numbers, native tables, and speaker notes you can edit directly inside Google Slides or PowerPoint.

### Which Gemini Notebook plans does this work on?
It works across standard Gemini Notebook plans with your account's normal daily usage limits. Everything in this repository is open source under the MIT License.

### Why should I only check ONE style file at a time?
Checking two style files at once makes Gemini Notebook mix two different color palettes and layouts together. Check as many of your own topic files as you want, and keep **only one** `.md` style file checked at a time. When you switch styles or layouts in the same notebook, uncheck the older style file first.

### Why should I uncheck the style file when I am done?
Leaving a style file checked in **Sources (left)** can affect later Gemini Notebook Chat answers, Audio Overviews, or Reports in that same notebook. Unchecking it as soon as your deck finishes keeps every other feature focused strictly on your own notes.

### How do I open my `.pptx` file on a phone?
On a computer (or mobile web browser at [notebook.google.com](https://notebook.google.com/)), clicking **`⋮ -> Export to Google Slides`** in Studio converts the `.pptx` straight into Google Slides with no extra app. If you are using the **Gemini Notebook mobile app**, Studio shows an **Open** button instead (and the Google Drive mobile app needs the **Google Slides** app installed to open `.pptx` files). Install the **Google Slides** mobile app to view and edit on your phone, or open the same notebook on your computer.

### Can I customize how many slides it makes?
Yes! The default sentence creates a **5-slide** deck, and every style file automatically scales to whatever slide count you ask for. Want a shorter or longer deck? Just change `5-slide` to `3-slide`, `8-slide`, or `10-slide` in your **Gemini Notebook Chat** request (and optionally tell it what you want each slide to focus on).

### Can I make a brand-new art style that is not in these 39?
Yes! Open the [**Public Style Maker Notebook (`#40`)**](https://notebook.google.com/notebook/74eec442-ec94-4b84-b2cd-2f6b2eeaa720) (or build your own copy from [`gemini-notebook-secret-menu/style_forge_notebook/`](https://github.com/bevelez/gemini-notebook-secret-menu/tree/main/style_forge_notebook)), describe any look and any of the 10 slide layouts in plain English, and get a reusable `.md` style file in one reply.
