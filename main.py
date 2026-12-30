import flet as ft
import datetime
import re
from input_management import InputManagement
from fpdf import FPDF
import pandas as pd

# Custom input filter for decimal numbers (e.g., 8.5, 6.6, 12.25)
DECIMAL_FILTER = ft.InputFilter(allow=True, regex_string=r"^[0-9]*\.?[0-9]*$", replacement_string="")

class PDF(FPDF):
    def header(self):
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, "Summary Experience", 0, 1, "C")

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"page{self.page_no()}", 0, 0, "C")


class Form(ft.Container):
    """Main application form - inherits from ft.Container (Flet 1.x pattern).
    
    Key Flet 1.x changes:
    - No `self.page = page` in __init__ (page is read-only property, auto-set on mount)
    - Don't pass page to constructor - access via self.page when needed
    - Use ft.Icons (capitalized) instead of ft.icons
    - Use ft.Colors instead of ft.colors
    - Use ft.DropdownOption instead of ft.dropdown.Option
    - Use ft.InputFilter with regex for decimal numbers
    - Load initial data in did_mount() not __init__()
    """

    def __init__(self):
        super().__init__(expand=True)

        self.data = InputManagement()
        self.selected_row = None

        # Sidebar state
        self.rail_extended = True
        self.theme_dark = True

        # Search field
        self.search_field = ft.TextField(
            hint_text="Search",
            suffix_icon=ft.Icons.SEARCH,
            border_color=ft.Colors.OUTLINE_VARIANT,
            border=ft.InputBorder.OUTLINE,
            height=44,
            dense=True,
            text_size=13,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            on_change=self.search_data,
            width=300,
        )

        # Row 1: Basic info
        self.rig_name = ft.TextField(hint_text="Rig", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))
        self.well_name = ft.TextField(hint_text="Well", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))
        self.job_number = ft.TextField(hint_text="Job #", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))
        self.client = ft.TextField(hint_text="Client", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))

        # Date pickers (added to page.overlay in did_mount; opened via calendar suffix_icon)
        self.date_picker_in = ft.DatePicker(
            on_change=self._on_date_in_changed,
        )
        self.date_picker_out = ft.DatePicker(
            on_change=self._on_date_out_changed,
        )

        # Row 2: Dates
        self.date_in = ft.TextField(
            hint_text="Date In",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            read_only=True,
            suffix_icon=ft.Icons.CALENDAR_MONTH,
            on_click=self._open_date_in_picker,
            text_size=13,
            dense=True,
            expand=1,
        )
        self.date_out = ft.TextField(
            hint_text="Date Out",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            read_only=True,
            suffix_icon=ft.Icons.CALENDAR_MONTH,
            on_click=self._open_date_out_picker,
            text_size=13,
            dense=True,
            expand=1,
        )
        self.days_on_job = ft.TextField(
            hint_text="Days",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9.]*$"),  # Integer only
            text_size=13,
            dense=True,
            expand=1,
        )
        self.well_type = ft.Dropdown(
            hint_text="Well Type",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            text_size=13,
            dense=True,
            expand=1,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            options=[
                ft.DropdownOption("Vertical"),
                ft.DropdownOption("Deviated"),
                ft.DropdownOption("Horizontal"),
            ],
        )

        # Row 3: Section details
        self.section_size = ft.TextField(
            hint_text="Section (in)",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            input_filter=DECIMAL_FILTER,  # Allow decimals like 8.5, 12.25
            text_size=13,
            dense=True,
            expand=1,
        )
        self.section_type = ft.Dropdown(
            hint_text="Section Type",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            text_size=13,
            dense=True,
            expand=1,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            options=[
                ft.DropdownOption('36"'),
                ft.DropdownOption('26"'),
                ft.DropdownOption('17.5"'),
                ft.DropdownOption('16"'),
                ft.DropdownOption('12.25"'),
                ft.DropdownOption('8.5"'),
                ft.DropdownOption('6"'),
            ],
        )

        # Row 4: Tool details
        self.tool_category = ft.Dropdown(
            hint_text="Tool Cat.",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            text_size=13,
            dense=True,
            expand=1,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            options=[
                ft.DropdownOption("RSS Push the Bit"),
                ft.DropdownOption("RSS Point the Bit"),
                ft.DropdownOption("Motor"),
            ],
        )
        self.specific_tool = ft.TextField(hint_text="Specific Tool", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))

        # Row 5: Service & Reservoir
        self.service = ft.Dropdown(
            hint_text="Service",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            text_size=13,
            dense=True,
            expand=1,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            options=[
                ft.DropdownOption("Vertical"),
                ft.DropdownOption("Build section"),
                ft.DropdownOption("Lateral"),
                ft.DropdownOption("Conductor sharing"),
                ft.DropdownOption("Whipstock"),
                ft.DropdownOption("Multilateral"),
            ],
        )
        self.reservoir = ft.Dropdown(
            hint_text="Reservoir",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            text_size=13,
            dense=True,
            expand=1,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            options=[
                ft.DropdownOption("Conventional"),
                ft.DropdownOption("Unconventional"),
            ],
        )
        self.ddi = ft.TextField(
            hint_text="DDI",
            border_color=ft.Colors.OUTLINE_VARIANT,
            border_radius=8,
            focused_border_color=ft.Colors.OUTLINE_VARIANT,
            height=44,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            input_filter=DECIMAL_FILTER,  # Allow decimals
            text_size=13,
            dense=True,
            expand=1,
        )
        self.notes = ft.TextField(hint_text="Notes", border_color=ft.Colors.OUTLINE_VARIANT, border_radius=8, focused_border_color=ft.Colors.OUTLINE_VARIANT, height=44, text_size=13, dense=True, expand=1, content_padding=ft.Padding.symmetric(horizontal=10, vertical=8))

        # Data Table with all columns
        self.data_table = ft.DataTable(
            expand=True,
            border=ft.Border.all(2, "#007AFF"),
            border_radius=5,
            show_checkbox_column=True,
            columns=[
                ft.DataColumn(ft.Text("ID", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Rig Name", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Well Name", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Job Number", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Client", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Well Type", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Date In", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Date Out", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Days on Job", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Section Size", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Section Type", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Tool Category", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Specific Tool", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Service", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Reservoir", color="white", weight="bold")),
                ft.DataColumn(ft.Text("DDI", color="white", weight="bold")),
                ft.DataColumn(ft.Text("Notes", color="white", weight="bold")),
            ],
        )

        # Row 1: date_in, rig_name, well_name, job_number, client, reservoir, ddi, notes
        self.row1 = ft.Row(
            controls=[
                self._wrap(self.date_in),
                self._wrap(self.rig_name),
                self._wrap(self.well_name),
                self._wrap(self.job_number),
                self._wrap(self.client),
                self._wrap(self.reservoir),
                self._wrap(self.ddi),
                self._wrap(self.notes),
            ],
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            spacing=10,
        )

        # Row 2: date_out (under date_in), days_on_job, well_type, section_size,
        # service, section_type, tool_category, specific_tool
        self.row2 = ft.Row(
            controls=[
                self._wrap(self.date_out),
                self._wrap(self.days_on_job),
                self._wrap(self.well_type),
                self._wrap(self.section_size),
                self._wrap(self.service),
                self._wrap(self.section_type),
                self._wrap(self.tool_category),
                self._wrap(self.specific_tool),
            ],
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            spacing=10,
        )

        # Row 3: Save / Update / Clear buttons, paced out at the bottom of the card
        self.row3 = ft.Row(
            controls=[
                ft.TextButton(
                    width=100,
                    height=40,
                    content=ft.Row(
                        [ft.Icon(ft.Icons.SAVE, color="white", size=16), ft.Text("Save", size=13, color="white")],
                        tight=True,
                        spacing=4,
                    ),
                    style=ft.ButtonStyle(
                        bgcolor="#007AFF",
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=self.add_data,
                ),
                ft.TextButton(
                    width=100,
                    height=40,
                    content=ft.Row(
                        [ft.Icon(ft.Icons.UPDATE, color="white", size=16), ft.Text("Update", size=13, color="white")],
                        tight=True,
                        spacing=4,
                    ),
                    style=ft.ButtonStyle(
                        bgcolor="#007AFF",
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=self.update_data,
                ),
                ft.TextButton(
                    width=100,
                    height=40,
                    content=ft.Row(
                        [ft.Icon(ft.Icons.CLEAR, color="white", size=16), ft.Text("Clear", size=13, color="white")],
                        tight=True,
                        spacing=4,
                    ),
                    style=ft.ButtonStyle(
                        bgcolor="#007AFF",
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=self.clean_fields,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            spacing=20,
        )

        # Form layout: padded Card wrapping the 3 aligned rows
        self.form = ft.Card(
            content=ft.Container(
                height=320,
                padding=20,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    spacing=20,
                    controls=[self.row1, self.row2, self.row3],
                ),
            ),
        )

        self.table = ft.Container(
            border_radius=10,
            padding=10,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Container(
                        alignment=ft.Alignment(0, -1),
                        padding=ft.Padding.only(top=1),
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                self.search_field,
                                ft.IconButton(tooltip="Edit", icon_color="#007AFF", icon=ft.Icons.EDIT, on_click=self.edit_filled_text),
                            ],
                        ),
                    ),
                    ft.Column(
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                        controls=[
                            ft.Row(
                                [self.data_table],
                                scroll=ft.ScrollMode.ALWAYS,
                                expand=True,
                            ),
                        ],
                    ),
                ],
            ),
        )

        # --- Views (switched by the NavigationRail) ---

        self.logbook_view = ft.Column(
            controls=[self.form, self.table],
            expand=True,
            alignment=ft.MainAxisAlignment.START,
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

        self.analytics_view = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=20,
            alignment=ft.Alignment(0, 0),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.SHOW_CHART, size=60, color="#007AFF"),
                    ft.Text("Analytics Dashboard", size=24, weight="bold", color="white"),
                    ft.Text("Interactive Plotly charts coming soon", size=16, color="#AAAAAA"),
                ],
            ),
        )

        self.ai_view = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=20,
            alignment=ft.Alignment(0, 0),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.ASSISTANT, size=60, color="#007AFF"),
                    ft.Text("AI Career Assistant", size=24, weight="bold", color="white"),
                    ft.Text("NVIDIA NIM chat coming soon", size=16, color="#AAAAAA"),
                ],
            ),
        )

        # Export panel: PDF / Excel buttons moved here from the table toolbar
        self.export_panel = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=20,
            content=ft.Column(
                controls=[
                    ft.Text("Export", size=24, weight="bold", color="white"),
                    ft.Text("Quick-export to CSV/PDF for CV generation", size=16, color="#AAAAAA"),
                    ft.Divider(),
                    ft.Row(
                        spacing=20,
                        controls=[
                            ft.FilledButton(
                                content="Export PDF",
                                icon=ft.Icons.PICTURE_AS_PDF,
                                on_click=self.save_pdf,
                            ),
                            ft.FilledButton(
                                content="Export Excel",
                                icon=ft.Icons.SAVE_AS,
                                on_click=self.save_excel,
                            ),
                        ],
                    ),
                ],
            ),
        )

        # Page content area (swaps views when the rail tab changes)
        self.page_content = ft.Container(
            content=self.logbook_view,
            expand=True,
        )

        # Theme mode toggle (sidebar footer)
        self.theme_button = ft.IconButton(
            icon=ft.Icons.LIGHT_MODE,
            tooltip="Switch to light mode",
            on_click=self._toggle_theme,
        )

        # Left navigation rail sidebar (collapsible via leading MENU toggle)
        self.rail = ft.NavigationRail(
            selected_index=0,
            extended=self.rail_extended,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=100,
            min_extended_width=200,
            group_alignment=-0.9,
            on_change=self.nav_change,
            leading=ft.IconButton(
                icon=ft.Icons.MENU_OPEN,
                tooltip="Collapse sidebar",
                on_click=self._toggle_rail,
            ),
            pin_leading_to_top=True,
            trailing=self.theme_button,
            pin_trailing_to_bottom=True,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.TABLE_VIEW,
                    selected_icon=ft.Icons.TABLE_VIEW,
                    label="Logbook",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SHOW_CHART,
                    selected_icon=ft.Icons.SHOW_CHART,
                    label="Analytics",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.ASSISTANT,
                    selected_icon=ft.Icons.ASSISTANT,
                    label="AI Assistant",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SAVE,
                    selected_icon=ft.Icons.SAVE,
                    label="Export",
                ),
            ],
        )

        self.content = ft.Row(
            expand=True,
            controls=[
                self.rail,
                ft.VerticalDivider(width=1),
                self.page_content,
            ],
        )

    def did_mount(self):
        """Called when the control is added to the page. Safe to call self.update() here."""
        # Attach date pickers to the page overlay (Flet 1.x pattern)
        self.page.overlay.append(self.date_picker_in)
        self.page.overlay.append(self.date_picker_out)
        self.page.update()
        self._refresh_colors()
        self.show_data()

    def _refresh_colors(self):
        """Keep the DataTable wrapper background transparent so it blends
        cleanly with the dark/light page theme."""
        self.table.bgcolor = None
        self.table.update()

    def _snack(self, message: str, is_error: bool = False):
        """Show a temporary SnackBar feedback message."""
        self.page.open(
            ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED if is_error else ft.Colors.GREEN,
                duration=2000,
            )
        )

    def _wrap(self, control):
        """Wrap a form control in a fixed-height container so TextField and
        Dropdown render at identical visual height across both form rows.
        The wrapper keeps no border of its own: the wrapped control carries
        the single subtle OUTLINE_VARIANT border (radius 8, height 44)."""
        return ft.Container(
            content=control,
            height=44,
            expand=1,
            alignment=ft.Alignment(0, 0),
        )

    def _toggle_rail(self, e):
        """Collapse / expand the left NavigationRail sidebar."""
        self.rail.extended = not self.rail.extended
        if self.rail.extended:
            self.rail.leading.icon = ft.Icons.MENU_OPEN
            self.rail.leading.tooltip = "Collapse sidebar"
        else:
            self.rail.leading.icon = ft.Icons.MENU
            self.rail.leading.tooltip = "Expand sidebar"
        self.rail.update()

    def _toggle_theme(self, e):
        """Toggle page between dark and light theme."""
        is_dark = self.page.theme_mode == ft.ThemeMode.DARK
        self.page.theme_mode = ft.ThemeMode.LIGHT if is_dark else ft.ThemeMode.DARK
        self.theme_button.icon = ft.Icons.DARK_MODE if is_dark else ft.Icons.LIGHT_MODE
        self.theme_button.tooltip = (
            "Switch to dark mode" if is_dark else "Switch to light mode"
        )
        self._refresh_colors()
        self.page.update()

    # --- Data Operations ---

    def show_data(self):
        self.data_table.rows = []
        for row in self.data.get_info():
            self.data_table.rows.append(
                ft.DataRow(
                    on_select_change=self.get_index,
                    cells=[
                        ft.DataCell(ft.Text(str(row["ID"]))),
                        ft.DataCell(ft.Text(row["RIG_NAME"] or "")),
                        ft.DataCell(ft.Text(row["WELL_NAME"] or "")),
                        ft.DataCell(ft.Text(row["JOB_NUMBER"] or "")),
                        ft.DataCell(ft.Text(row["CLIENT"] or "")),
                        ft.DataCell(ft.Text(row["WELL_TYPE"] or "")),
                        ft.DataCell(ft.Text(row["DATE_IN"] or "")),
                        ft.DataCell(ft.Text(row["DATE_OUT"] or "")),
                        ft.DataCell(ft.Text(str(row["DAYS_ON_JOB"] or ""))),
                        ft.DataCell(ft.Text(str(row["SECTION"] or ""))),
                        ft.DataCell(ft.Text(row["SECTION_TYPE"] or "")),
                        ft.DataCell(ft.Text(row["TOOL"] or "")),
                        ft.DataCell(ft.Text(row["TOOL_NAME"] or "")),
                        ft.DataCell(ft.Text(row["SERVICE"] or "")),
                        ft.DataCell(ft.Text(row["RESERVOIR"] or "")),
                        ft.DataCell(ft.Text(str(row["DDI"] or ""))),
                        ft.DataCell(ft.Text(row["NOTES"] or "")),
                    ],
                )
            )
        self.update()

    def add_data(self, e):
        required = [self.rig_name, self.well_name, self.job_number, self.client]
        if not all(f.value for f in required):
            self._snack("Please fill required fields (Rig, Well, Job #, Client).", is_error=True)
            return

        # Check duplicate
        for row in self.data.get_info():
            if row["RIG_NAME"] == self.rig_name.value and row["WELL_NAME"] == self.well_name.value:
                self._snack("Record already exists for this Rig + Well.", is_error=True)
                return

        self.clean_fields()
        try:
            self.data.add_info(
                self.rig_name.value,
                self.well_name.value,
                self.job_number.value,
                self.client.value,
                self.well_type.value,
                float(self.section_size.value) if self.section_size.value else None,
                self.section_type.value,
                self.tool_category.value,
                self.specific_tool.value,
                self.service.value,
                self.reservoir.value,
                self.date_in.value,
                self.date_out.value,
                int(self.days_on_job.value) if self.days_on_job.value else None,
                float(self.ddi.value) if self.ddi.value else None,
                self.notes.value,
            )
            self.show_data()
            self._snack("Record saved!")
        except Exception as ex:
            self._snack(f"Save failed: {ex}", is_error=True)

    def get_index(self, e):
        if e.control.selected:
            e.control.selected = False
        else:
            e.control.selected = True
        row_id = int(e.control.cells[0].content.value)
        for row in self.data.get_info():
            if row["ID"] == row_id:
                self.selected_row = row
                break
        self.update()

    def edit_filled_text(self, e):
        if not self.selected_row:
            return
        r = self.selected_row
        self.rig_name.value = r["RIG_NAME"]
        self.well_name.value = r["WELL_NAME"]
        self.job_number.value = r["JOB_NUMBER"]
        self.client.value = r["CLIENT"]
        self.well_type.value = r["WELL_TYPE"]
        self.section_size.value = str(r["SECTION"]) if r["SECTION"] else ""
        self.section_type.value = r["SECTION_TYPE"]
        self.tool_category.value = r["TOOL"]
        self.specific_tool.value = r["TOOL_NAME"]
        self.service.value = r["SERVICE"]
        self.reservoir.value = r["RESERVOIR"]
        self.date_in.value = r["DATE_IN"]
        self.date_out.value = r["DATE_OUT"]
        self.days_on_job.value = str(r["DAYS_ON_JOB"]) if r["DAYS_ON_JOB"] else ""
        self.ddi.value = str(r["DDI"]) if r["DDI"] else ""
        self.notes.value = r["NOTES"]
        self.update()

    def update_data(self, e):
        if not self.selected_row:
            return
        required = [self.rig_name, self.well_name, self.job_number, self.client]
        if not all(f.value for f in required):
            return

        self.clean_fields()
        self.data.update_info(
            self.selected_row["ID"],
            self.rig_name.value,
            self.well_name.value,
            self.job_number.value,
            self.client.value,
            self.well_type.value,
            float(self.section_size.value) if self.section_size.value else None,
            self.section_type.value,
            self.tool_category.value,
            self.specific_tool.value,
            self.service.value,
            self.reservoir.value,
            self.date_in.value,
            self.date_out.value,
            int(self.days_on_job.value) if self.days_on_job.value else None,
            float(self.ddi.value) if self.ddi.value else None,
            self.notes.value,
        )
        self.show_data()

    def delete_data(self, e):
        if not self.selected_row:
            return
        self.data.delete_info(self.selected_row["ID"])
        self.selected_row = None
        self.show_data()

    def search_data(self, e):
        search = self.search_field.value.lower()
        self.data_table.rows = []
        if not search:
            self.show_data()
            return
        for row in self.data.get_info():
            if (
                search in (row["RIG_NAME"] or "").lower()
                or search in (row["WELL_NAME"] or "").lower()
                or search in (row["JOB_NUMBER"] or "").lower()
            ):
                self.data_table.rows.append(
                    ft.DataRow(
                        on_select_change=self.get_index,
                        cells=[
                            ft.DataCell(ft.Text(str(row["ID"]))),
                            ft.DataCell(ft.Text(row["RIG_NAME"] or "")),
                            ft.DataCell(ft.Text(row["WELL_NAME"] or "")),
                            ft.DataCell(ft.Text(row["JOB_NUMBER"] or "")),
                            ft.DataCell(ft.Text(row["CLIENT"] or "")),
                            ft.DataCell(ft.Text(row["WELL_TYPE"] or "")),
                            ft.DataCell(ft.Text(row["DATE_IN"] or "")),
                            ft.DataCell(ft.Text(row["DATE_OUT"] or "")),
                            ft.DataCell(ft.Text(str(row["DAYS_ON_JOB"] or ""))),
                            ft.DataCell(ft.Text(str(row["SECTION"] or ""))),
                            ft.DataCell(ft.Text(row["SECTION_TYPE"] or "")),
                            ft.DataCell(ft.Text(row["TOOL"] or "")),
                            ft.DataCell(ft.Text(row["TOOL_NAME"] or "")),
                            ft.DataCell(ft.Text(row["SERVICE"] or "")),
                            ft.DataCell(ft.Text(row["RESERVOIR"] or "")),
                            ft.DataCell(ft.Text(str(row["DDI"] or ""))),
                            ft.DataCell(ft.Text(row["NOTES"] or "")),
                        ],
                    )
                )
        self.update()

    # --- DatePicker handlers ---

    def _open_date_in_picker(self, e):
        self.date_picker_in.open = True
        self.page.update()

    def _open_date_out_picker(self, e):
        self.date_picker_out.open = True
        self.page.update()

    def _on_date_in_changed(self, e):
        self._apply_date(self.date_picker_in, self.date_in)
        self._calc_days()

    def _on_date_out_changed(self, e):
        self._apply_date(self.date_picker_out, self.date_out)
        self._calc_days()

    def _apply_date(self, picker, field):
        d = picker.value
        if d:
            field.value = d.strftime("%Y-%m-%d") if hasattr(d, "strftime") else str(d)

    def _calc_days(self):
        try:
            di = datetime.datetime.strptime(self.date_in.value, "%Y-%m-%d").date()
            do = datetime.datetime.strptime(self.date_out.value, "%Y-%m-%d").date()
            self.days_on_job.value = str((do - di).days + 1)
        except (ValueError, TypeError, AttributeError):
            pass

    def clean_fields(self):
        for f in [
            self.rig_name,
            self.well_name,
            self.job_number,
            self.client,
            self.date_in,
            self.date_out,
            self.days_on_job,
            self.well_type,
            self.section_size,
            self.section_type,
            self.tool_category,
            self.specific_tool,
            self.service,
            self.reservoir,
            self.ddi,
            self.notes,
        ]:
            f.value = ""

    def nav_change(self, e):
        """Switch the main content area when a NavigationRail tab is selected."""
        idx = e.control.selected_index
        if idx == 0:
            self.page_content.content = self.logbook_view
            self.show_data()
        elif idx == 1:
            self.page_content.content = self.analytics_view
        elif idx == 2:
            self.page_content.content = self.ai_view
        elif idx == 3:
            self.page_content.content = self.export_panel
        self.update()

    # --- Export ---

    def save_pdf(self, e):
        pdf = PDF(orientation="landscape")
        pdf.add_page()
        pdf.set_font("Arial", "B", 8)
        headers = ["ID", "Rig", "Well", "Job#", "Client", "Well Type", "Date In", "Date Out", "Days", "Sec Size", "Sec Type", "Tool Cat", "Specific Tool", "Service", "Reservoir", "DDI", "Notes"]
        col_widths = [8, 20, 22, 25, 22, 18, 18, 18, 12, 14, 16, 18, 22, 20, 18, 12, 30]
        pdf.set_fill_color(0, 122, 255)
        pdf.set_text_color(255, 255, 255)
        for h, w in zip(headers, col_widths):
            pdf.cell(w, 8, h, 1, 0, "C", True)
        pdf.ln()
        pdf.set_font("Arial", "", 7)
        pdf.set_text_color(0, 0, 0)
        for row in self.data.get_info():
            vals = [
                str(row["ID"]),
                row["RIG_NAME"] or "",
                row["WELL_NAME"] or "",
                row["JOB_NUMBER"] or "",
                row["CLIENT"] or "",
                row["WELL_TYPE"] or "",
                row["DATE_IN"] or "",
                row["DATE_OUT"] or "",
                str(row["DAYS_ON_JOB"] or ""),
                str(row["SECTION"] or ""),
                row["SECTION_TYPE"] or "",
                row["TOOL"] or "",
                row["TOOL_NAME"] or "",
                row["SERVICE"] or "",
                row["RESERVOIR"] or "",
                str(row["DDI"] or ""),
                row["NOTES"] or "",
            ]
            for v, w in zip(vals, col_widths):
                pdf.cell(w, 6, v[: int(w / 1.5)], 1, 0, "C")
            pdf.ln()
        fname = datetime.datetime.now().strftime("DATA %Y-%m-%d-%H-%M-%S") + ".pdf"
        pdf.output(fname)

    def save_excel(self, e):
        fname = datetime.datetime.now().strftime("DATA %Y-%m-%d-%H-%M-%S") + ".xlsx"
        data = self.data.get_info()
        df = pd.DataFrame([dict(r) for r in data])
        df.to_excel(fname, index=False)


def main(page: ft.Page):
    page.title = "Summary Experience V-1.0"
    page.window_width = 1400
    page.window_height = 900
    page.padding = 0
    page.add(Form())


if __name__ == "__main__":
    ft.run(main)

