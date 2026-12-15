---
description: Generate only a deck outline prompt from a single source or text
---

1. **Setup & Ingest**
   - **Input:** Get the source (URL or Text) from the user's request arguments.
   - **Action:**
     - Determine a short, descriptive `project_name` (snake_case).
       - If URL: Use domain or path content (e.g. `new_yorker_article`).
       - If Text: Use first few words (e.g. `meeting_notes_jan_15`).
     - Keep `project_name` and source identity in memory. Do not modify topic configuration files.
     - Create directory `Deck_Projects/[project_name]/`.
     - **Critically:** Content Acquisition.
       - **If URL:**
         - Keep the URL in memory and include it in the final outline's source line.
         - Discover and use the available page-retrieval tool to fetch the source text.
         - Keep the fetched text in memory for the outline generation step.
         - *Fallback:* If fetch fails, use an available authorized browser-reading capability; if no source can be read, ask for the source text and report the limitation.
       - **If Text:**
         - Keep the raw text in memory for the outline generation step.
     - Do not create `source_content.txt`.

2. **Analyze Strategy In Memory**
   - **Context:** Use the fetched or provided source text from Step 1.
   - **Action:** Determine the best **Persona**, **Narrative Arc**, target audience, goal, style guide, and slide outline requirements.
   - **Constraint:** Do not create `notebookprompt.md`.

3. **Generate Tactics (Outline)**
   - **Context:**
     - Use the in-memory strategy from Step 2 for the directive.
     - Use the in-memory source content from Step 1 for the facts.
   - **Action:** Create `Deck_Projects/[project_name]/deckoutlineprompts.md`.
   - **Content:**
     - **Top:** Write the NotebookLM prompt structure directly into this file:
       - Header: `# NotebookLM Prompt: [Deck Name]`
       - Role, Task, Target Audience, Goal
       - `---`
       - `## The Creative Directive` with style guide and narrative arc
       - `---`
       - `## Slide Outline Requirements`
     - **Body:** Generate the requested number of slides, or choose a concise count justified by the source and audience. Do not pad to a fixed count.
       - Format:
         ```markdown
         ## Slide X: [Title]
         **Focus:** [Core message from source]
         **Prompt:** [Visual instructions]
         ```
     - **Constraint:** The exact final file must be **< 5000 characters**, counting spaces and line breaks. Count deterministically after the last edit, condense when necessary, and verify again. This outline is the only file this downstream workflow writes; include its source URL or supplied-text label inside it, not in a separate source file.

4. **Completion**
   - **Message:** "Single-source deck plan ready! Prompt saved to `Deck_Projects/[project_name]/deckoutlineprompts.md`. You can now upload your source and this prompt to NotebookLM."
