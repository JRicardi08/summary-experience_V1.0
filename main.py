import flet as ft
import datetime
from input_management import InputManagement
from fpdf import FPDF
import pandas as pd

class PDF(FPDF):
    def header(self):
        self.set_font("Arial","B",12)
        self.cell(0,10,"Summary Experience",0,1,"C")

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial","I",8)
        self.cell(0,10,f"page{self.page_no()}",0,0,"C")

class Form(ft.Container):
    def __init__(self, page):
        super().__init__(expand=True)

        self.page = page
        self.data = InputManagement()
        self.selected_row = None
        self.search_field = ft.TextField(
            hint_text="Search",
            suffix_icon=ft.icons.SEARCH,
            border_color="#007AFF",
            border=ft.InputBorder.OUTLINE,
            label_style=ft.TextStyle(color="white"),
            on_change=self.search_data
            )
        self.rig_name = ft.TextField(
            hint_text="Rig Name",
            width=250,height=50, 
            border_color="#007AFF"
            )
        self.well_name = ft.TextField(
            hint_text="Well Name",
            width=250,height=50,
            border_color="#007AFF"
            )
        self.job_number = ft.TextField(
            hint_text="Job Number",
            width=250,height=50,
            border_color="#007AFF"
            )
        self.client = ft.TextField(
            hint_text="Client",
            width=250,height=50,
            border_color="#007AFF"
            )
        self.section = ft.Dropdown(
            width=250,
            border_color="#007AFF",
            options=[
            ft.dropdown.Option('36"'),
            ft.dropdown.Option('26"'),
            ft.dropdown.Option('17.5"'),
            ft.dropdown.Option('16"'),
            ft.dropdown.Option('12.25"'),
            ft.dropdown.Option('8.5"'),
            ft.dropdown.Option('6"'),
        ])
        self.tool= ft.Dropdown(
            width=250,
            border_color="#007AFF",
            options=[
            ft.dropdown.Option("RSS Push the Bit"),
            ft.dropdown.Option("RSS Point the Bit"),
            ft.dropdown.Option("Motor"),
        ])
        self.service = ft.Dropdown(
            width=250,
            border_color="#007AFF",
            options=[
            ft.dropdown.Option("Vertical"),
            ft.dropdown.Option("Build section"),
            ft.dropdown.Option("Lateral"),
            ft.dropdown.Option("Conductor sharing"),
            ft.dropdown.Option("Whipstock"),
            ft.dropdown.Option("Multilateral"),
        ])
        self.reservoir=ft.Dropdown(
            width=250,
            border_color="#007AFF",
            options=[
            ft.dropdown.Option("Conventional"),
            ft.dropdown.Option("Unconventional"),
        ])
        self.data_table = ft.DataTable(
            expand=True,
            border=ft.border.all(2,"#007AFF"),
            data_row_color= {
                "primary_color":"#007AFF",
                "secondary_color":"black",
                },
            border_radius=5,
            show_checkbox_column=True,
            columns=[
                ft.DataColumn(ft.Text("Rig Name",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Well Name",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Job Number",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Client",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Hole Section",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Tool Type",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Service",color="white",weight="bold")),
                ft.DataColumn(ft.Text("Reservoir",color="white",weight="bold")),
            ]

        )


        self.show_data()

        self.form = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=30,
            content= ft.Column(
                horizontal_alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                    alignment = ft.MainAxisAlignment.SPACE_AROUND,
                    controls=[  
                    #self.date_in_container,
                    self.rig_name,
                    self.well_name,
                    self.job_number,
                    self.client,

                ]),
                    ft.Row(
                    alignment = ft.MainAxisAlignment.SPACE_AROUND,
                    controls=[
                    #self.date_out,
                    self.section,
                    self.tool,
                    self.service,
                    self.reservoir,
                ]),
                ft.Container(
                    ft.Row(
                        spacing=90,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.TextButton(
                                width=90,
                                height=40,
                                icon=ft.Icons.SAVE,
                                icon_color= "white",
                                style= ft.ButtonStyle(color = "white",  bgcolor ="#007AFF",shape=ft.RoundedRectangleBorder(radius=10)
                                ),
                                on_click =self.add_data

                            ),
                            ft.TextButton(
                                width=90,
                                height=40,
                                icon=ft.Icons.UPDATE_SHARP,
                                icon_color= "white",
                                style= ft.ButtonStyle(color = "white",  bgcolor ="#007AFF",shape=ft.RoundedRectangleBorder(radius=10)
                                ),
                                on_click=self.update_data 
                            ),
                            ft.TextButton(
                                width=90,
                                height=40,
                                icon=ft.Icons.DELETE_OUTLINED,
                                icon_color= "white",
                                style= ft.ButtonStyle(color = "white",  bgcolor ="#007AFF",shape=ft.RoundedRectangleBorder(radius=10)
                                ),
                                on_click=self.delete_data
                            ),
                        ]
                    )
                )

                ]
            )
            
        )
        self.table = ft.Container(
            bgcolor="#222222",
            border_radius=10,
            padding=10,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Container(
                        alignment=ft.alignment.top_center,
                        padding=ft.padding.only(top=1),
                        content=ft.Row(
                            alignment = ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                self.search_field,
                                ft.IconButton(
                                    tooltip="Edit",
                                    icon_color="#007AFF",
                                    icon=ft.Icons.MODE_EDIT_OUTLINED,
                                    on_click=self.edit_filled_text
                                ),
                                    ft.IconButton(
                                    tooltip="PDF",
                                    icon_color="#007AFF",
                                    icon=ft.Icons.PICTURE_AS_PDF_OUTLINED,
                                    on_click=self.save_pdf
                                ),
                                    ft.IconButton(
                                    tooltip="Excel",
                                    icon_color="#007AFF",
                                    icon=ft.Icons.SAVE_AS_OUTLINED,
                                    on_click=self.save_excel
                                ),
                            ]
                        )
                    ),
                    ft.Column(
                        expand=True,
                        scroll="auto",
                        controls=[
                            ft.ResponsiveRow(
                                [self.data_table],
                                expand=True,

                            ),
                        ]
                    )
                ]
            )
            )
        

        self.content = ft.Column(
            controls=[
                self.form,
                self.table
            ],
            expand=True,
            alignment=ft.MainAxisAlignment.START,
            spacing=10
        )
    def show_data(self):
        self.data_table.rows = []
        for x in self.data.get_info():
            self.data_table.rows.append(
                ft.DataRow(
                    on_select_changed=self.get_index,
                    cells=[
                        ft.DataCell(ft.Text(x[1])),
                        ft.DataCell(ft.Text(x[2])),
                        ft.DataCell(ft.Text(x[3])),
                        ft.DataCell(ft.Text(x[4])),
                        ft.DataCell(ft.Text(x[5])),
                        ft.DataCell(ft.Text(x[6])),
                        ft.DataCell(ft.Text(x[7])),
                        ft.DataCell(ft.Text(x[8])),
                    ]
                )
            )
        self.update()
    
    def add_data(self, e):
        rig_name = self.rig_name.value
        well_name = self.well_name.value
        job_number = self.job_number.value
        client = self.client.value
        section = self.section.value
        tool = self.tool.value
        service = self.service.value
        reservoir = self.reservoir.value

        if len(rig_name) and len(well_name) and len(job_number) and len(client) and len(section) and len(tool) and len(service) and len(reservoir) > 0:
            information_exists = False
            for row in self.data.get_info():
                if row[1] == rig_name:
                    information_exists = True
                    break
            if not information_exists:
                self.clean_fields()
                self.data.add_info(rig_name,well_name,job_number,client,section,tool,service,reservoir)
                self.show_data()

    def get_index(self,e):
        if e.control.selected:
            e.control.selected  = False
        else:
            e.control.selected = True
        rig_name = e.control.cells[0].content.value
        for row in self.data.get_info():
            if row[1]==rig_name:
                self.selected_row = row
                break

        self.update()

    def edit_filled_text(self,e):
        try:
            self.rig_name.value = self.selected_row[1]
            self.well_name.value = self.selected_row[2]
            self.job_number.value = self.selected_row[3]
            self.client.value = self.selected_row[4]
            self.section.value = self.selected_row[5]
            self.tool.value = self.selected_row[6]
            self.service.value = self.selected_row[7]
            self.reservoir.value = self.selected_row[8]
            self.update()
        except TypeError:
            print("Error")

    def update_data(self,e):
        rig_name = self.rig_name.value
        well_name = self.well_name.value
        job_number = self.job_number.value
        client = self.client.value
        section = self.section.value
        tool = self.tool.value
        service = self.service.value
        reservoir = self.reservoir.value

        if len(rig_name) and len(well_name) and len(job_number) and len(client) and len(section) and len(tool) and len(service) and len(reservoir) > 0:
            self.clean_fields()
            self.data.update_info(self.selected_row[0],rig_name,well_name,job_number,client,section,tool,service,reservoir)
            self.show_data()

    def delete_data(self,e):
        self.data.delete_info(self.selected_row[2])
        self.show_data()

    def search_data(self,e):
        search = self.search_field.value.lower()
        rig_name = list(filter(lambda x:search in x[1].lower(), self.data.get_info()))
        self.data_table.rows = []
        if not self.search_field.value == "":
            if len(rig_name) >0:
                for x in rig_name:
                    self.data_table.rows.append(
                        ft.DataRow(
                            on_select_changed=self.get_index,
                            cells=[
                                ft.DataCell(ft.Text(x[1])),
                                ft.DataCell(ft.Text(x[2])),
                                ft.DataCell(ft.Text(x[3])),
                                ft.DataCell(ft.Text(x[4])),
                                ft.DataCell(ft.Text(x[5])),
                                ft.DataCell(ft.Text(x[6])),
                                ft.DataCell(ft.Text(x[7])),
                                ft.DataCell(ft.Text(x[8])),                                                                                                                               
                            ]
                        )
                    )
                    self.update()
        else:
            self.show_data()
        
    def handle_change_date():
        pass


    def clean_fields(self):
        self.rig_name.value = ""
        self.well_name.value = ""
        self.job_number.value = ""
        self.client.value = ""
        self.section.value = ""
        self.tool.value = ""
        self.service.value = ""
        self.reservoir.value = ""

    def save_pdf(self,e):
        pdf = PDF(orientation="landscape")
        pdf.add_page()
        column_width = [10,25,25,40,40,20,40,40,40]
        data = self.data.get_info()
        header = ["ID","Rig Name","Well Name","Job Number","Client","Section","Tool","Service","Reservoir"]
        data.insert(0,header)
        for row in data:
            for item, width in zip(row, column_width):
                pdf.cell(width,10,str(item),border=1)
            pdf.ln()
        file_name = datetime.datetime.now()
        file_name = file_name.strftime("DATA %Y-%m-%d-%H-%M-%S")+".pdf"
        pdf.output(file_name)

    def save_excel(self,e):
        file_name = datetime.datetime.now()
        file_name = file_name.strftime("DATA %Y-%m-%d-%H-%M-%S")+".xlsx"
        data = self.data.get_info()
        df = pd.DataFrame(data, columns=["ID","Rig Name","Well Name","Job Number","Client","Section","Tool","Service","Reservoir"])
        df.to_excel(file_name,index=False)


def main(page: ft.Page):
    page.title = "Summary Experience V-1.0"
    page.window_width = 1200
    page.window_height = 760
    page.add(Form(page))

ft.app(target=main)

