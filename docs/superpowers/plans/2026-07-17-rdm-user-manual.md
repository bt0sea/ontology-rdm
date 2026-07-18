# RDM User Manual Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a verified Chinese DOCX and PDF user manual with real screenshots of the deployed ontology-driven R&D management system.

**Architecture:** Capture the deployed frontend at a stable desktop viewport without submitting mutation forms. Build the manual deterministically with bundled Python and `python-docx`, embed inline screenshots, then render the DOCX to page PNGs and PDF for visual QA.

**Tech Stack:** Codex in-app browser, bundled Python 3, `python-docx`, Pillow, LibreOffice via the Documents skill renderer.

---

### Task 1: Prepare Capture And Output Directories

**Files:**
- Create: `/tmp/rdm-user-manual-20260717/screenshots/`
- Create: `/tmp/rdm-user-manual-20260717/rendered/`
- Create: `/Users/bt0sea/Documents/ontology/.worktrees/ontology-rdm/outputs/rdm-user-manual/`

- [ ] **Step 1: Create clean working directories**

Run:

```bash
mkdir -p /tmp/rdm-user-manual-20260717/screenshots \
  /tmp/rdm-user-manual-20260717/rendered \
  outputs/rdm-user-manual
```

Expected: all three directories exist and contain no stale manual artifacts.

- [ ] **Step 2: Verify the deployed application**

Run:

```bash
curl -fsS http://127.0.0.1:8000/health
```

Expected: JSON with `"status":"ok"`.

### Task 2: Capture Real Application Screenshots

**Files:**
- Create: `/tmp/rdm-user-manual-20260717/screenshots/01-manager-dashboard.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/02-role-switcher.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/03-developer-dashboard.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/04-personnel-list.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/05-personnel-create.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/06-projects.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/07-tasks.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/08-task-relationships.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/09-work-logs.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/10-artifact-upload.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/11-inference.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/12-trace.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/13-ontology.png`
- Create: `/tmp/rdm-user-manual-20260717/screenshots/14-integrations.png`

- [ ] **Step 1: Set a stable 1440 x 900 browser viewport**

Use the in-app browser viewport capability and verify the page remains readable without responsive overlap.

- [ ] **Step 2: Capture manager and developer views**

Capture the manager dashboard, role switcher, and developer dashboard. Select an existing `ResearchPersonnel` instance when switching to developer mode; do not create an identity entity.

- [ ] **Step 3: Capture list and modal workflows**

Capture personnel, project, task, work log, and artifact pages. Open create/upload dialogs only to show their fields; close them without submitting.

- [ ] **Step 4: Capture semantic and reasoning workflows**

Capture task relationships, inference, personnel trace, ontology metadata, and Git/Jira integration pages. The trace screenshot must show a person with both project and task results.

- [ ] **Step 5: Validate screenshot set**

Run:

```bash
file /tmp/rdm-user-manual-20260717/screenshots/*.png
```

Expected: 14 non-empty PNG images at the expected viewport dimensions.

### Task 3: Build The DOCX Manual

**Files:**
- Create: `/tmp/rdm-user-manual-20260717/build_manual.py`
- Create: `/Users/bt0sea/Documents/ontology/.worktrees/ontology-rdm/outputs/rdm-user-manual/本体驱动研发管理系统操作手册.docx`

- [ ] **Step 1: Implement deterministic document styles**

Use the `compact_reference_guide` design preset, A4 portrait geometry, Chinese-capable fonts, explicit heading hierarchy, restrained dark-green accent colors, real numbered lists, inline figures, captions, headers, footers, and page numbers.

- [ ] **Step 2: Write the dual-role operating content**

Cover system principles, navigation, manager workflow, developer workflow, personnel, projects, tasks, relationships, work logs, artifacts, inference, trace, ontology metadata, integrations, error handling, and an ontology term glossary.

- [ ] **Step 3: Bind each workflow to ontology semantics**

Explain the relevant Classes, ObjectProperties, DataProperties, axioms, and RDM inference rules. State that Neo4j is the semantic fact source and that MySQL does not supply business aggregates.

- [ ] **Step 4: Embed all screenshots as inline figures**

Add concise captions and alternate descriptions. Keep each image with its caption and avoid floating anchors.

- [ ] **Step 5: Generate the DOCX**

Run with the bundled Python executable:

```bash
/Users/bt0sea/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  /tmp/rdm-user-manual-20260717/build_manual.py
```

Expected: a non-empty DOCX in `outputs/rdm-user-manual/`.

### Task 4: Render, Inspect, And Repair

**Files:**
- Create: `/tmp/rdm-user-manual-20260717/rendered/page-*.png`
- Create: `/Users/bt0sea/Documents/ontology/.worktrees/ontology-rdm/outputs/rdm-user-manual/本体驱动研发管理系统操作手册.pdf`

- [ ] **Step 1: Render DOCX to PNG and PDF**

Run:

```bash
env TMPDIR=/private/tmp \
  /Users/bt0sea/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  /Users/bt0sea/.codex/plugins/cache/openai-primary-runtime/documents/26.715.12143/skills/documents/render_docx.py \
  outputs/rdm-user-manual/本体驱动研发管理系统操作手册.docx \
  --output_dir /tmp/rdm-user-manual-20260717/rendered \
  --emit_pdf
```

Expected: one PNG per page plus a non-empty PDF.

- [ ] **Step 2: Inspect every rendered page**

Review every `page-*.png` at 100% for clipping, overlap, broken Chinese glyphs, detached captions, malformed tables, inconsistent headers/footers, and excessive blank space.

- [ ] **Step 3: Repair and re-render**

Patch `/tmp/rdm-user-manual-20260717/build_manual.py`, rebuild, and re-render until all pages pass visual review.

- [ ] **Step 4: Copy the verified PDF**

Copy the PDF emitted by the final render into `outputs/rdm-user-manual/本体驱动研发管理系统操作手册.pdf`.

### Task 5: Final Structural Verification

**Files:**
- Verify: `/Users/bt0sea/Documents/ontology/.worktrees/ontology-rdm/outputs/rdm-user-manual/本体驱动研发管理系统操作手册.docx`
- Verify: `/Users/bt0sea/Documents/ontology/.worktrees/ontology-rdm/outputs/rdm-user-manual/本体驱动研发管理系统操作手册.pdf`

- [ ] **Step 1: Audit images and accessibility**

Run:

```bash
/Users/bt0sea/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  /Users/bt0sea/.codex/plugins/cache/openai-primary-runtime/documents/26.715.12143/skills/documents/scripts/images_audit.py \
  outputs/rdm-user-manual/本体驱动研发管理系统操作手册.docx
```

Expected: 14 inline images and no floating anchors.

- [ ] **Step 2: Scan extracted text**

Verify the DOCX contains all 15 planned sections and contains no unfinished-work markers, placeholder tokens, passwords, or internal citation syntax.

- [ ] **Step 3: Verify final files**

Run:

```bash
file outputs/rdm-user-manual/本体驱动研发管理系统操作手册.docx \
  outputs/rdm-user-manual/本体驱动研发管理系统操作手册.pdf
```

Expected: valid Microsoft Word and PDF files with non-zero sizes.
