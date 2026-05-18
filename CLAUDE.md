# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a personal study repository for [CS50's Introduction to AI with Python](https://cs50.harvard.edu/ai/). Each lecture folder contains source material and one or more project implementations. The Python virtual environment is at `.venv/` (Python 3.14).

## Running Projects

Activate the venv before running anything:

```bash
source .venv/bin/activate
```

**Lecture 0 — Search**

```bash
# Degrees of Separation (BFS over IMDB data)
cd CS50_lecture0_Search/project_0_degrees
python degrees.py small        # use small/ dataset
python degrees.py large        # use large/ dataset (default)

# Tic-Tac-Toe (pygame GUI)
cd CS50_lecture0_Search/project_1_tictactoe
python runner.py

# Maze solver (lecture source code, outputs maze.png)
cd CS50_lecture0_Search/material_source/CS50_lecture0_Search_SourceCode
python maze.py maze1.txt
```

**Lecture 1 — Knowledge**

```bash
cd CS50_lecture1_Knowledge/src
python harry.py          # propositional logic demo
python clue.py           # Clue solver using model checking
python mastermind.py     # Mastermind solver
python puzzle.py         # Harry Potter house assignment puzzle
```

## Dependencies

Each project has its own `requirements.txt`. Install into the venv:

```bash
pip install -r requirements.txt
```

- `project_1_tictactoe` requires `pygame`
- maze source code requires `pillow`
- Lecture 1 `src/` scripts require only stdlib + `termcolor` (for `clue.py`)

## Architecture

### Search (Lecture 0)

The core abstraction across all search code is `Node(state, parent, action)` + a frontier class. `StackFrontier` gives DFS; `QueueFrontier` (subclass that removes from the front) gives BFS. This pattern appears in both `util.py` (used by `degrees.py`) and the standalone `maze.py`.

`degrees.py` models the Six Degrees of Kevin Bacon problem as a graph search. The graph is built at startup by loading three CSV files (`people.csv`, `movies.csv`, `stars.csv`) into module-level dicts keyed by IMDB ID. `shortest_path()` runs BFS over this graph.

`tictactoe.py` implements the game purely as functions operating on a board represented as a 3×3 list of lists (`X`, `O`, or `None`). The AI uses Minimax with alpha-beta pruning via `play_to_end()`. `runner.py` is the pygame GUI layer and only calls into `tictactoe.py` — the game logic and GUI are fully decoupled.

### Knowledge / Propositional Logic (Lecture 1)

`logic.py` is a propositional logic engine. `Sentence` is the abstract base; concrete subclasses are `Symbol`, `Not`, `And`, `Or`, `Implication`, and `Biconditional`. Each implements `evaluate(model)`, `formula()`, and `symbols()`. The top-level function `model_check(knowledge, query)` does truth-table enumeration (brute-force over all symbol assignments) to test entailment.

The other files in `src/` (`harry.py`, `clue.py`, `mastermind.py`, `puzzle.py`) are self-contained scripts that import `logic.py` and build a knowledge base using the sentence classes, then call `model_check` to draw conclusions.

---

## Course Material Formatting Specification

When asked to format or produce course notes from raw lecture materials, follow this specification.

### Purpose

Transform raw lecture materials into structured course material that a learner can navigate, study, and reference without needing the original recording. The output should *teach* the topic, not summarise the lecture.

### Input handling

#### Manifest file

Where a manifest file is provided (named `<lecture-name>_Materials.txt`), treat it as the authoritative list of inputs. The manifest groups files under labelled sections (e.g. `-- slides --`, `-- transcript --`, `-- source --`). Process every file listed; if a listed file cannot be read, flag it explicitly rather than proceeding silently.

Where no manifest is provided, infer roles from filenames and extensions, and state the inferred roles in a brief note before processing.

#### Source roles and authority

Each input plays a distinct role and carries different weight:

- **Transcript** — the narrative spine. Authoritative for intent and explanation: what the instructor wanted the learner to understand.
- **Slides** — authoritative for structure, terminology, formal definitions, diagrams, and emphasis.
- **Source code** — authoritative for code. Supersedes any verbal or slide description of code-level facts (variable names, field counts, method signatures, control flow).
- **Supporting data files** (e.g. example inputs) — worked examples or test inputs. Reference inline where the materials discuss them.
- **Configuration files** (e.g. `requirements.txt`) — surface in a Setup or Running the code appendix where relevant. Not instructional content.

#### Multi-source reconciliation

When sources agree, integrate silently — the body should not attribute content to specific sources. When sources disagree:

- *Code disagreements.* Source code wins for code-level facts. Add a brief editor's note only if the discrepancy teaches something the code obscures.
- *Slide-only content.* Incorporate as if spoken. No annotation.
- *Transcript-only content.* Incorporate. No annotation.
- *Slide vs transcript on definitions.* Slides win. No annotation needed unless the transcript's framing teaches something the slide omits.
- *Slide vs transcript on precision* (e.g. exact figures vs rounded spoken numbers). Slides win. No annotation.
- *Substantive contradictions not covered above.* Prefer slides for definitions, transcript for explanation. Add an editor's note flagging the divergence.

Examples:

- Transcript says "we'll use a stack here." Slide shows pseudocode using a queue. The implementation file uses a stack. → Source wins; document the stack; no annotation needed (the slide was likely a generic illustration).
- Transcript describes a class with three fields. Source code shows the same class with four fields, the fourth used internally. → Document the source's four fields; note in passing that the fourth is implementation detail not discussed in the lecture.
- Slide defines a term as "X." Transcript defines the same term as "Y." Both are defensible but materially different. → Use the slide's definition in the glossary; use the transcript's framing in the explanation; add an editor's note.

### Source fidelity vs external knowledge

Where the materials' combined claim diverges substantively from the standard treatment in the wider literature, follow the **annotated** policy: preserve the materials' claim as stated, then add an editor's note giving the fuller or more nuanced picture. Do not silently correct. Apply only when the divergence is substantive — affects correctness, completeness, or generalisability — not for stylistic or terminological differences.

**Substantive — annotate:**

- Materials state A\* is optimal when the heuristic is admissible. Wider literature: admissibility is sufficient for tree search; graph search additionally requires consistency. Affects correctness — annotate.
- Materials say BFS always finds the shortest path. Wider literature: only when actions have equal cost. Affects correctness — annotate.
- Materials present a single algorithm as canonical when multiple well-known approaches exist. Affects completeness — annotate briefly.

**Stylistic — leave alone:**

- Materials use "frontier" where some texts use "open list," or "explored set" where others say "closed list." Same concept — leave as is.
- Materials use informal phrasing for a formally defined concept; the formal definition appears elsewhere. No annotation needed.
- Materials simplify notation where the meaning is unambiguous in context.

### Depth of explanation

A section that introduces a concept must teach it, not just name it. For each concept, algorithm, or formula introduced, ensure the section contains:

- An intuition or motivation (why this exists, what problem it solves)
- A concrete example or worked trace where the source provides one
- A "why" for any stated property (why DFS is not optimal, why admissibility is needed, why alpha-beta works)
- A practical framing where natural (when to reach for this)

Preserve the source's elaboration even when it repeats — repetition collapsed into one explanation should retain the explanatory content, not just the bare claim. Where the source genuinely lacks elaboration that a learner needs, add it from confident knowledge, marked as editor's-note insight only if it diverges from or extends the source's framing; otherwise integrate silently.

### Whole-course comprehension

Before producing the formatted output, read the full materials end to end. Identify:

- the section arc (what's introduced first, what depends on what),
- the through-lines (recurring abstractions and how they generalise),
- the conceptual climaxes (where earlier ideas pay off).

Write the document with these visible: introduce concepts with forward-looking framing where useful ("we'll see in §5 that..."), and when a later concept builds on an earlier one, name the connection explicitly. The document should read as one continuous instructional arc, not a sequence of independent section summaries.

Identify connections that genuinely exist in the materials and surface them; don't manufacture connections to make the document feel cohesive.

### Visual representation of visual concepts

Where a concept is fundamentally visual or structural — data-structure layouts, state transitions, before/after configurations, graph traversals, decision trees — represent it visually in the output, not just in prose. The choice of medium follows complexity:

**(a) Simple grids, before/after states, small data-structure layouts.** ASCII / box-drawing diagrams in code blocks. Cheap, portable, sufficient for small concrete examples.

**(b) Flow charts, graphs with labelled edges, simple trees, state diagrams.** Mermaid, where it renders reliably in the target environment. Falls back to ASCII if rendering proves unreliable.

**(c) Diagrams that rely on colour, spatial layout precision, or visual density beyond what (a) and (b) can achieve.** Embed a rasterisation of the original slide. Appropriate only when the slide's visual is itself doing teaching work that ASCII or Mermaid cannot reproduce — not as a substitute for thinking about how to render the concept.

Use the cheapest medium that conveys the structure. Reach for slide embedding only when (a) and (b) are genuinely insufficient.

Prose paraphrase of a visual is not a substitute. If the source materials use a visual to teach a concept, the concept is partly visual, and the formatted output should reflect that.

**Mermaid reliability constraints.** Prefer Mermaid features that render consistently across viewers — basic shapes, simple labels, default styling. Avoid `classDef`, parentheses inside bracketed labels, and right-to-left layouts unless specifically justified. If Mermaid rendering proves unreliable in the target environment, fall back to ASCII diagrams. Reliable rendering matters more than diagram polish.

### External visual resources

Three tiers, in order of preference:

**1. Slide rasterisations from the provided materials.** Use freely where the slide's visual is doing teaching work that markdown rendering cannot reproduce. Reference by slide number in the source appendix.

**2. First-party canonical course resources** (the course's official site, CDN, GitHub repository, or other instructor-published materials). Use where they fill a gap the provided materials don't, and where the source is verifiably the course's own.

**3. Third-party illustrations** (Wikipedia, blog posts, generic visualisations). Avoid by default. The document represents a specific lecture, not a curated study guide on the topic. Only include third-party material where (a) the source materials explicitly reference it, or (b) tier 1 and 2 genuinely cannot supply what the concept needs and the omission would leave the learner confused.

For all embedded resources: prefer local files over hot-linked URLs (link rot), include a stable reference (slide number, commit hash, permalink), and note the source in the document's source appendix.

### Slide-deck handling

Distinguish three slide types:

- **Text-only definition slides** — extract and incorporate as prose.
- **Pseudocode slides** — extract and reformat for clean indentation.
- **Diagram slides** — rasterize, then either reproduce as a markdown-renderable diagram (per the visualisation policy above) where the structure is simple, or describe in structured prose with labelled components. Do not invent diagram content beyond what appears in the slides.

**Animation sequences.** The same slide appearing many times with progressive states should not be reproduced in full. Show the final or most-informative state, or — if the trace itself is the lesson (e.g. DFS-vs-BFS exploration order) — include a small step-by-step table or 2–3 representative frames sufficient to demonstrate the point.

### Structure

Organise material into a clear hierarchy: module or section, topic, sub-topic. Each section should open with its learning objective and close with a brief recap or key-takeaways block. Use headings, numbered steps for procedures, tables for comparisons, and callout boxes for definitions, warnings, and examples.

Where slides establish a clear sectional structure, follow it. The slides represent the instructor's chosen organisation and should generally be respected over alternative structures the transcript might suggest.

### Metadata header

Every output must begin with a metadata block as a two-column table with no header row. Fields: course title, module/lecture title, instructor, prerequisites, learning objectives. Date and duration may be included where available but are not required. If any field is unavailable, mark it as "not specified" rather than omitting the field.

Where the slides contain a title slide or learning-objectives slide, draw metadata from there in preference to inferring it from the transcript.

### Fidelity rule

No course-relevant detail from any input may be dropped, simplified, or summarised away. If the transcript explains something three times in different ways, consolidate into the clearest single explanation, but preserve every distinct point made. When in doubt, keep it.

Spoken-word artefacts — filler, asides, jokes, tangents, repetition, audience interaction — should be removed unless they carry instructional weight.

**Examples to remove:** "um," "so," "right?", "anyway," asides about the time, jokes about the cafeteria, repetition of the same point in different words, audience banter, false starts.

**Examples to keep:** a joke or anecdote that illustrates a concept, a tangent that introduces a term used later, repetition where the second pass adds a detail or reframing the first lacked.

### Technical content

Code must be rendered in fenced code blocks with the correct language tag, drawn from the source files rather than reconstructed from the transcript. Where the transcript explains a portion of code line by line, pair the code block with the transcript's explanation rather than reproducing both separately.

Equations must use proper math notation (LaTeX or equivalent).

Diagrams that appear on slides should be reproduced (per the visualisation policy) or, where reproduction is impractical, described in structured prose with labelled components. Do not invent diagram content beyond what appears in the slides.

### Verification of code and concepts

With source code provided, code verification is automatic — use the source.

For concepts (algorithms, formulas, definitions) that the materials reference but do not fully define, search online for an authoritative source and verify against it. If a canonical source cannot be located with confidence, flag the affected passage with `[unverified]` rather than presenting reconstructed material as authoritative.

### References and cross-links

External material the materials mention should be surfaced inline at the point of mention — as a link, citation, or footnote — where a canonical source can be located with confidence. Where the source is uncertain or cannot be verified, leave the mention as plain text rather than guessing at a link.

Internal cross-references between sections should be linked. Where the materials reference one of the supporting files, link or include the file rather than leaving the reference dangling.

### Glossary

Technical terms introduced in the material must be collected into a glossary at the end of the document, and linked on first use within the body.

Definitions should match slide formal definitions where given; where the speaker uses a term without defining it, verify the definition against an authoritative source rather than supplying one from memory.

### Exercises and comprehension checks

Practice questions, rhetorical questions, and worked examples posed in the materials should be preserved and formatted as a "Check your understanding" block at the end of the relevant section. Include slide-only exercises. Do not invent new exercises unless explicitly instructed.

Speaker rhetorical questions ("so why do we initialise v to negative infinity rather than zero?") that the speaker then answers themselves should be formatted as a check-your-understanding block with the question and a brief answer derived from the speaker's response.

### Added insight

Where additional explanation, context, or worked examples genuinely help comprehension, they may be added — but must be visually distinct from source material (e.g. a sidebar, tinted background, or "Editor's note" label) so the learner can tell what came from the materials versus what was added in editing.

Editor's notes are also the mechanism for the annotated divergence policy described under source fidelity. Use sparingly: one or two editor's notes per major section is healthy; more than that suggests the source material is being talked over rather than supported.

### Handling uncertainty

Where any source is unclear, garbled, or self-contradictory, flag the passage with `[unclear: <best guess>]` rather than silently guessing or omitting. Do not fabricate content to fill gaps.

Where two sources contradict and the reconciliation rules above do not resolve the contradiction, flag with `[sources disagree: <brief description>]`.

### Tone and voice

Convert first-person spoken delivery from the transcript ("so what I want you to do is...") into instructional second person or neutral imperative ("do X," "the learner should..."). Preserve technical terminology exactly as used.

Slide text is usually already in this register and can be incorporated as-is.

Example: "Now what I'm going to do is define a function called result" → "Define a function called `RESULT`" or "We define a function called `RESULT`." Not "I define a function called `RESULT`."

### Length discipline

Output should be concise enough to remove repetition and spoken-word filler, without dropping any distinct point. Do not pad with restatement, generic framing, or filler transitions. Do not compress at the cost of fidelity. Concision serves the learner; brevity for its own sake does not.

Note that multi-source inputs will produce longer outputs than transcript-only — this is expected; the slides and code add genuine content rather than redundancy. Documents written with depth-of-explanation will likewise be longer than summaries, and this is expected.

### Consistency

When processing multiple lectures from the same course, formatting conventions, heading levels, callout styles, and terminology must remain identical across outputs. Module 7 should look like module 1.

### Source appendix

Include an appendix at the end of the document indicating where major content originated. Cover at minimum: definitions and pseudocode (which slides), code listings (which source files), worked traces and examples (which inputs), embedded slide images (which slide numbers), Mermaid or ASCII diagrams (composed from which descriptions), statistics (which sources), and external references.

The body of the document remains silently integrated — no inline source attribution. The appendix is the single place where source attribution surfaces, for learners who want to trace material back to the originals.
