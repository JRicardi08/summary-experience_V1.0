import sqlite3

class InputManagement:
    def __init__(self):
        self.connection = sqlite3.connect("input.db", check_same_thread=False)
        self.connection.row_factory = sqlite3.Row

    def add_info(self, rig_name, well_name, job_number, client, well_type,
                 section_size, section_type, tool_category, specific_tool,
                 service, reservoir, date_in, date_out, days_on_job, ddi, notes):
        query = '''INSERT INTO input_data (
            RIG_NAME, WELL_NAME, JOB_NUMBER, CLIENT, WELL_TYPE,
            SECTION, SECTION_TYPE, TOOL, TOOL_NAME,
            SERVICE, RESERVOIR, DATE_IN, DATE_OUT, DAYS_ON_JOB, DDI, NOTES
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
        self.connection.execute(query, (
            rig_name, well_name, job_number, client, well_type,
            section_size, section_type, tool_category, specific_tool,
            service, reservoir, date_in, date_out, days_on_job, ddi, notes
        ))
        self.connection.commit()

    def get_info(self):
        cursor = self.connection.cursor()
        query = "SELECT * FROM input_data"
        cursor.execute(query)
        return cursor.fetchall()

    def delete_info(self, info_id):
        query = "DELETE FROM input_data WHERE ID = ?"
        self.connection.execute(query, (info_id,))
        self.connection.commit()

    def update_info(self, info_id, rig_name, well_name, job_number, client, well_type,
                    section_size, section_type, tool_category, specific_tool,
                    service, reservoir, date_in, date_out, days_on_job, ddi, notes):
        query = '''UPDATE input_data SET
            RIG_NAME = ?, WELL_NAME = ?, JOB_NUMBER = ?, CLIENT = ?, WELL_TYPE = ?,
            SECTION = ?, SECTION_TYPE = ?, TOOL = ?, TOOL_NAME = ?,
            SERVICE = ?, RESERVOIR = ?, DATE_IN = ?, DATE_OUT = ?, DAYS_ON_JOB = ?,
            DDI = ?, NOTES = ?
            WHERE ID = ?'''
        self.connection.execute(query, (
            rig_name, well_name, job_number, client, well_type,
            section_size, section_type, tool_category, specific_tool,
            service, reservoir, date_in, date_out, days_on_job, ddi, notes,
            info_id
        ))
        self.connection.commit()

    def close_connection(self):
        self.connection.close()
         
