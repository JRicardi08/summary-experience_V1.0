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

        # Search field
        self.search_field = ft.TextField(
            hint_text="Search",
            suffix_icon=ft.Icons.SEARCH,
            border_color="#007AFF",
            border=ft.InputBorder.OUTLINE,
            label_style=ft.TextStyle(color="white"),
            on_change=self.search_data,
            width=300,
        )

        # Row 1: Basic info
        self.rig_name = ft.TextField(hint_text="Rig Name", width=200, height=50, border_color="#007AFF")
        self.well_name = ft.TextField(hint_text="Well Name", width=200, height=50, border_color="#007AFF")
        self.job_number = ft.TextField(hint_text="Job Number", width=200, height=50, border_color="#007AFF")
        self.client = ft.TextField(hint_text="Client", width=200, height=50, border_color="#007AFF")

        # Row 2: Dates
        self.date_in = ft.TextField(hint_text="Date In (YYYY-MM-DD)", width=200, height=50, border_color="#007AFF")
        self.date_out = ft.TextField(hint_text="Date Out (YYYY-MM-DD)", width=200, height=50, border_color="#007AFF")
        self.days_on_job = ft.TextField(
            hint_text="Days on Job",
            width=150,
            height=50,
            border_color="#007AFF",
            input_filter=ft.InputFilter(allow=True, regex_string=r"^[0-9.]*$"),  # Integer only
        )
        self.well_type = ft.Dropdown(
            width=200,
            border_color="#007AFF",
            options=[
                ft.DropdownOption("Vertical"),
                ft.DropdownOption("Deviated"),
                ft.DropdownOption("Horizontal"),
            ],
        )

        # Row 3: Section details
        self.section_size = ft.TextField(
            hint_text="Section Size (inches)",
            width=200,
            height=50,
            border_color="#007AFF",
            input_filter=DECIMAL_FILTER,  # Allow decimals like 8.5, 12.25
        )
        self.section_type = ft.Dropdown(
            width=200,
            border_color="#007AFF",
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
            width=200,
            border_color="#007AFF",
            options=[
                ft.DropdownOption("RSS Push the Bit"),
                ft.DropdownOption("RSS Point the Bit"),
                ft.DropdownOption("Motor"),
            ],
        )
        self.specific_tool = ft.TextField(hint_text="Specific Tool", width=200, height=50, border_color="#007AFF")

        # Row 5: Service & Reservoir
        self.service = ft.Dropdown(
            width=200,
            border_color="#007AFF",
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
            width=200,
            border_color="#007AFF",
            options=[
                ft.DropdownOption("Conventional"),
                ft.DropdownOption("Unconventional"),
            ],
        )
        self.ddi = ft.TextField(
            hint_text="DDI",
            width=150,
            height=50,
            border_color="#007AFF",
            input_filter=DECIMAL_FILTER,  # Allow decimals
        )
        self.notes = ft.TextField(hint_text="Notes", width=300, height=50, border_color="#007AFF", multiline=True, min_lines=2)

        # Data Table with all columns
        self.data_table = ft.DataTable(
            expand=True,
            border=ft.Border.all(2, "#007AFF"),
            data_row_color={"primary_color": "#007AFF", "secondary_color": "black"},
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

        # Form layout with scrolling
        self.form = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=20,
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text("Job Information", size=18, weight="bold", color="white"),
                    ft.Row([self.rig_name, self.well_name, self.job_number, self.client], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Text("Dates & Well Type", size=18, weight="bold", color="white"),
                    ft.Row([self.date_in, self.date_out, self.days_on_job, self.well_type], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Text("Section Details", size=18, weight="bold", color="white"),
                    ft.Row([self.section_size, self.section_type], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Text("Tool Details", size=18, weight="bold", color="white"),
                    ft.Row([self.tool_category, self.specific_tool], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Text("Service & Reservoir", size=18, weight="bold", color="white"),
                    ft.Row([self.service, self.reservoir, self.ddi], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Text("Notes", size=18, weight="bold", color="white"),
                    ft.Row([self.notes], alignment=ft.MainAxisAlignment.CENTER, wrap=True, spacing=10),
                    ft.Container(
                        ft.Row(
                            spacing=20,
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.TextButton(
                                    width=100,
                                    height=40,
                                    icon=ft.Icons.SAVE,
                                    icon_color="white",
                                    style=ft.ButtonStyle(
                                        color="white",
                                        bgcolor="#007AFF",
                                        shape=ft.RoundedRectangleBorder(radius=10),
                                    ),
                                    on_click=self.add_data,
                                ),
                                ft.TextButton(
                                    width=100,
                                    height=40,
                                    icon=ft.Icons.UPDATE,
                                    icon_color="white",
                                    style=ft.ButtonStyle(
                                        color="white",
                                        bgcolor="#007AFF",
                                        shape=ft.RoundedRectangleBorder(radius=10),
                                    ),
                                    on_click=self.update_data,
                                ),
                                ft.TextButton(
                                    width=100,
                                    height=40,
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="white",
                                    style=ft.ButtonStyle(
                                        color="white",
                                        bgcolor="#007AFF",
                                        shape=ft.RoundedRectangleBorder(radius=10),
                                    ),
                                    on_click=self.delete_data,
                                ),
                            ],
                        )
                    ),
                ],
            ),
        )

        self.table = ft.Container(
            bgcolor="#222222",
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
                                ft.IconButton(tooltip="PDF", icon_color="#007AFF", icon=ft.Icons.PICTURE_AS_PDF, on_click=self.save_pdf),
                                ft.IconButton(tooltip="Excel", icon_color="#007AFF", icon=ft.Icons.SAVE_AS, on_click=self.save_excel),
                            ],
                        ),
                    ),
                    ft.Column(
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                        controls=[ft.ResponsiveRow([self.data_table], expand=True)],
                    ),
                ],
            ),
        )

        self.content = ft.Column(
            controls=[self.form, self.table],
            expand=True,
            alignment=ft.MainAxisAlignment.START,
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def did_mount(self):
        """Called when the control is added to the page. Safe to call self.update() here."""
        self.show_data()

    # --- Data Operations ---

    def show_data(self):
        self.data_table.rows = []
        for row in self.data.get_info():
            self.data_table.rows.append(
                ft.DataRow(
                    on_select_change=self.get_index,
                    cells=[
                        ft.DataCell(ft.Text(str(row["id"]))),
                        ft.DataCell(ft.Text(row["rig_name"] or "")),
                        ft.DataCell(ft.Text(row["well_name"] or "")),
                        ft.DataCell(ft.Text(row["job_number"] or "")),
                        ft.DataCell(ft.Text(row["client"] or "")),
                        ft.DataCell(ft.Text(row["well_type"] or "")),
                        ft.DataCell(ft.Text(row["date_in"] or "")),
                        ft.DataCell(ft.Text(row["date_out"] or "")),
                        ft.DataCell(ft.Text(str(row["days_on_job"] or ""))),
                        ft.DataCell(ft.Text(str(row["section_size"] or ""))),
                        ft.DataCell(ft.Text(row["section_type"] or "")),
                        ft.DataCell(ft.Text(row["tool_category"] or "")),
                        ft.DataCell(ft.Text(row["specific_tool"] or "")),
                        ft.DataCell(ft.Text(row["service"] or "")),
                        ft.DataCell(ft.Text(row["reservoir"] or "")),
                        ft.DataCell(ft.Text(str(row["ddi"] or ""))),
                        ft.DataCell(ft.Text(row["notes"] or "")),
                    ],
                )
            )
        self.update()

    def add_data(self, e):
        required = [self.rig_name, self.well_name, self.job_number, self.client]
        if not all(f.value for f in required):
            return

        # Check duplicate
        for row in self.data.get_info():
            if row["rig_name"] == self.rig_name.value and row["well_name"] == self.well_name.value:
                return

        self.clean_fields()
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

    def get_index(self, e):
        if e.control.selected:
            e.control.selected = False
        else:
            e.control.selected = True
        row_id = int(e.control.cells[0].content.value)
        for row in self.data.get_info():
            if row["id"] == row_id:
                self.selected_row = row
                break
        self.update()

    def edit_filled_text(self, e):
        if not self.selected_row:
            return
        r = self.selected_row
        self.rig_name.value = r["rig_name"]
        self.well_name.value = r["well_name"]
        self.job_number.value = r["job_number"]
        self.client.value = r["client"]
        self.well_type.value = r["well_type"]
        self.section_size.value = str(r["section_size"]) if r["section_size"] else ""
        self.section_type.value = r["section_type"]
        self.tool_category.value = r["tool_category"]
        self.specific_tool.value = r["specific_tool"]
        self.service.value = r["service"]
        self.reservoir.value = r["reservoir"]
        self.date_in.value = r["date_in"]
        self.date_out.value = r["date_out"]
        self.days_on_job.value = str(r["days_on_job"]) if r["days_on_job"] else ""
        self.ddi.value = str(r["ddi"]) if r["ddi"] else ""
        self.notes.value = r["notes"]
        self.update()

    def update_data(self, e):
        if not self.selected_row:
            return
        required = [self.rig_name, self.well_name, self.job_number, self.client]
        if not all(f.value for f in required):
            return

        self.clean_fields()
        self.data.update_info(
            self.selected_row["id"],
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
        self.data.delete_info(self.selected_row["id"])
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
                search in (row["rig_name"] or "").lower()
                or search in (row["well_name"] or "").lower()
                or search in (row["job_number"] or "").lower()
            ):
                self.data_table.rows.append(
                    ft.DataRow(
                        on_select_change=self.get_index,
                        cells=[
                            ft.DataCell(ft.Text(str(row["id"]))),
                            ft.DataCell(ft.Text(row["rig_name"] or "")),
                            ft.DataCell(ft.Text(row["well_name"] or "")),
                            ft.DataCell(ft.Text(row["job_number"] or "")),
                            ft.DataCell(ft.Text(row["client"] or "")),
                            ft.DataCell(ft.Text(row["well_type"] or "")),
                            ft.DataCell(ft.Text(row["date_in"] or "")),
                            ft.DataCell(ft.Text(row["date_out"] or "")),
                            ft.DataCell(ft.Text(str(row["days_on_job"] or ""))),
                            ft.DataCell(ft.Text(str(row["section_size"] or ""))),
                            ft.DataCell(ft.Text(row["section_type"] or "")),
                            ft.DataCell(ft.Text(row["tool_category"] or "")),
                            ft.DataCell(ft.Text(row["specific_tool"] or "")),
                            ft.DataCell(ft.Text(row["service"] or "")),
                            ft.DataCell(ft.Text(row["reservoir"] or "")),
                            ft.DataCell(ft.Text(str(row["ddi"] or ""))),
                            ft.DataCell(ft.Text(row["notes"] or "")),
                        ],
                    )
                )
        self.update()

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
                str(row["id"]),
                row["rig_name"] or "",
                row["well_name"] or "",
                row["job_number"] or "",
                row["client"] or "",
                row["well_type"] or "",
                row["date_in"] or "",
                row["date_out"] or "",
                str(row["days_on_job"] or ""),
                str(row["section_size"] or ""),
                row["section_type"] or "",
                row["tool_category"] or "",
                row["specific_tool"] or "",
                row["service"] or "",
                row["reservoir"] or "",
                str(row["ddi"] or ""),
                row["notes"] or "",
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
    page.add(Form())


if __name__ == "__main__":
    ft.run(main)

