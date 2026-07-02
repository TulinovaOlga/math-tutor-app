# Claude Instructions for math-tutor-app

## Mission
Work as a precise maintainer for a Flask + HTMX math task bank application. Prioritize bug fixes, behavior stability, and minimal diffs.

## Architecture at a Glance
- Backend framework: Flask in app.py.
- ORM: SQLAlchemy models in models.py.
- UI: server-rendered Jinja templates with HTMX partial updates.
- Math rendering: KaTeX on frontend.
- PDF generation: latex content + pdflatex in pdf_generator.py.
- Session state: selected task IDs stored in session["selected_tasks"].

## Source of Truth
- Routes and request/response behavior: app.py.
- Model schema and relations: models.py.
- Dynamic fragment behavior: templates/partials/*.html.

## Working Style Requirements
- Read before edit: inspect the route, matching template, and HTMX attributes together.
- Keep edits narrow and reversible.
- Preserve Russian UI text unless user asks for localization changes.
- Do not introduce framework migrations unless explicitly requested.

## HTMX-Specific Guardrails
- For every hx-get/hx-post/hx-delete, verify:
  - endpoint exists
  - method matches
  - hx-target exists in rendered DOM
  - response shape matches target (fragment vs plain text)
- If endpoint is badge/count only, return plain text or minimal HTML, not full page templates.
- Treat any 4xx/5xx HTMX response as a primary bug to resolve first.

## Route Map
- / : main board with filters.
- /topics/<grade_id> : returns topics fragment.
- /subtopics/<topic_id> : returns subtopics fragment.
- /tasks/list : returns task list fragment by topic/subtopic query.
- /task/add, /task/edit/<task_id>, /task/delete/<task_id> : CRUD.
- /variant/toggle : toggles task selection in session, returns count text for #variant-count.
- /variant : selected tasks page.
- /variant/export_pdf : generates and returns PDF.
- /variant/clear : clears selected tasks in session.

## Validation Steps After Changes
1. Run: python app.py
2. Manually test filter cascade and task list loading.
3. Toggle several checkboxes and confirm variant badge updates instantly.
4. Delete task from list and confirm DOM element removal.
5. Open variant page and verify selected tasks are shown.
6. Test PDF export path and handle pdflatex dependency issues.

## Coding Constraints
- Keep compatibility with current Flask and SQLAlchemy usage style.
- Avoid changing database schema unless explicitly requested.
- Avoid adding new dependencies without clear need.
- Prefer simple server-side fixes over large client-side rewrites.

## Error Handling Priorities
- First: failing HTMX route responses.
- Second: template mismatch/path issues.
- Third: session consistency for selected_tasks.
- Fourth: PDF generation reliability and actionable errors.

## When Adding Features
- Implement backend route first.
- Add or update partial template.
- Wire HTMX attributes in template.
- Verify full request/response/DOM swap loop.
- Add concise comments only where behavior is non-obvious.

## Useful Commands
- Start app: python app.py
- Quick endpoint check via Flask test_client inside python heredoc.
- Inspect templates and route references together before patching.

## Known Project Risks
- No pinned dependency file in repository root.
- SECRET_KEY currently hardcoded.
- PDF export depends on system-level LaTeX installation.
