# Project Context: Directional Drilling Experience Tracker
- **Domain:** Directional Drilling Experience Logbook (2019–2024) tracking Date in, Date out, Rig Name, Well Name, Job Number, Client, Hole Section, Tool Type, Tool Name, Well Type , Reservoir, DDI and Notes
- **Tech Stack:** Python, Flet (desktop GUI), SQLite (`input.db`, table `input_data`), Plotly (interactive charts), OpenAI Python SDK (connected to NVIDIA NIM API for in-app AI chat).

## Architecture & Refactoring Goals
1. **Modularize the Codebase:** Split `main.py` and `input_management.py` into clean layers:
   - `db/` (SQLite connection, schema migrations, CRUD + analytical queries)
   - `charts/` (Plotly chart generators rendered cleanly inside Flet)
   - `ai/` (LLM chat service using `OPENAI_BASE_URL` and `OPENAI_API_KEY` from `.env` to query/summarize `input_data`)
   - `ui/` (Flet views: Data Logbook Table, Analytics Dashboard, and AI Career Assistant Drawer)
2. **Schema Evolution:** Keep all existing rows in `input.db` intact. Add optional columns (`year`, `start_date`, `end_date`, `specific_tools`, `notes`) via safe `ALTER TABLE` migrations without dropping data.
3. **Interactive UX:** Support clicking a chart filter or dropdown to filter the DataTable, plus quick-export to CSV/PDF for CV generation.

## Guardrails
- Always inspect `main.py` and `input_management.py` first and present a phased plan before editing files.
- Never delete or overwrite `input.db` records.
- Do not hardcode API keys; load them from environment variables or a gitignored `.env` file.

## Flet 1.x Strict API Rules (Installed Version)
- Entrypoint: `ft.run(main)` (never `ft.app`).
- Lifecycle: Use `did_mount(self)` for initial DB loading/updates; never call `self.update()` or assign `self.page` inside `__init__()`.
- Capitalized classes: `ft.Border.all(...)`, `ft.Padding.only(...)`, `ft.Margin.only(...)`, `ft.Colors.*`, `ft.Icons.*`.
- Events & Filters: `DataRow` uses `on_select_change` (not `on_select_changed`). Decimal fields (`section_size`, `ddi`) must use `ft.InputFilter(allow=True, regex_string=r"^[0-9.]*$")`.
- DatePickers: Attach `ft.DatePicker` to `page.overlay` (or `page.open(date_picker)` in Flet 1.x) and update the linked read-only `TextField` (`YYYY-MM-DD`) + auto-calculate `days_on_job`.
EOF