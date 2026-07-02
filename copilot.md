# Copilot Instructions for math-tutor-app

## Project Summary
- Stack: Flask, Flask-SQLAlchemy, Jinja2 templates, HTMX, Bootstrap, KaTeX.
- Purpose: Build and manage a math task bank by school grade/topic/subtopic, assemble a variant, and export PDF.
- Main backend entrypoint: app.py.
- Data model: Grade -> Topic -> Subtopic -> Task.

## Key Files
- app.py: Flask routes, HTMX endpoints, CRUD, variant session logic, seed/init.
- models.py: SQLAlchemy models and relationships.
- pdf_generator.py: TeX generation + pdflatex execution.
- templates/index.html: Main page with HTMX interactions.
- templates/partials/topics.html: Topics list fragment.
- templates/partials/subtopics.html: Subtopics list fragment.
- templates/partials/task_list.html: Tasks fragment with checkbox toggle and delete.
- templates/task_form.html: Add/edit task.
- templates/variant.html: Variant view and PDF export form.
- static/js/htmx.min.js: Local HTMX library.

## Run and Verify
- Activate virtual environment if used.
- Start app: python app.py
- Open root page and verify:
  - grade click loads topics
  - topic click loads subtopics
  - subtopic click loads tasks
  - checkbox toggles variant count badge
  - delete button removes task card
  - variant page renders selected tasks
  - PDF export attempts download

## Dependencies and Environment
- Python: current workspace uses 3.11.
- Python packages typically needed:
  - flask
  - flask_sqlalchemy
- External binary for PDF export:
  - pdflatex must be installed and available in PATH.

## HTMX Contract Rules
- HTMX endpoints should return HTML fragments or plain text for the exact target node.
- Keep target IDs and route responses aligned.
- Do not return missing templates from HTMX handlers.
- Current toggle contract:
  - request: POST /variant/toggle with task_id
  - target: #variant-count
  - response: plain text integer count

## Database Notes
- SQLite database file lives under instance/database.db.
- init_db() creates tables and seeds on empty DB.
- Seed data is Russian-language and expected by UI copy.

## Editing Guidelines
- Keep changes minimal and localized.
- Preserve existing route paths and HTMX attributes unless intentionally migrating UI behavior.
- Prefer reusing existing partials for dynamic updates.
- If adding a new HTMX response template, create it under templates/partials and wire exact hx-target usage.
- Avoid broad refactors unless requested.

## Common Failure Modes
- TemplateNotFound from HTMX route returns 500 and appears as silent frontend failure.
- Missing pdflatex causes RuntimeError("pdflatex failed") from pdf_generator.py.
- Empty task lists may be valid if selected topic/subtopic has no tasks.

## Quick Debug Checklist
1. Check browser DevTools Network for failing HTMX request status.
2. Verify route returns expected fragment/text via Flask test_client.
3. Verify hx-target exists in current DOM.
4. Confirm template path under templates/partials if fragment-based response.
5. Validate session-based selected_tasks mutations.

## Suggested Safe Improvements (only when asked)
- Add requirements.txt.
- Move SECRET_KEY to environment variable.
- Add tests for HTMX endpoints with Flask test_client.
- Improve PDF error messages by returning pdflatex stderr in logs.
