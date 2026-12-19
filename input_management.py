import sqlite3

class InputManagement:
    def __init__(self):
        self.connection = sqlite3.connect("input.db", check_same_thread=False)
        self.connection.row_factory = sqlite3.Row

    def add_info(self, rig_name, well_name, job_number, client, well_type,
                 section_size, section_type, tool_category, specific_tool,
                 service, reservoir, date_in, date_out, days_on_job, ddi, notes):
        query = '''INSERT INTO input_data (
            rig_name, well_name, job_number, client, well_type,
            section_size, section_type, tool_category, specific_tool,
            service, reservoir, date_in, date_out, days_on_job, ddi, notes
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
        query = "DELETE FROM input_data WHERE id = ?"
        self.connection.execute(query, (info_id,))
        self.connection.commit()

    def update_info(self, info_id, rig_name, well_name, job_number, client, well_type,
                    section_size, section_type, tool_category, specific_tool,
                    service, reservoir, date_in, date_out, days_on_job, ddi, notes):
        query = '''UPDATE input_data SET
            rig_name = ?, well_name = ?, job_number = ?, client = ?, well_type = ?,
            section_size = ?, section_type = ?, tool_category = ?, specific_tool = ?,
            service = ?, reservoir = ?, date_in = ?, date_out = ?, days_on_job = ?,
            ddi = ?, notes = ?
            WHERE id = ?'''
        self.connection.execute(query, (
            rig_name, well_name, job_number, client, well_type,
            section_size, section_type, tool_category, specific_tool,
            service, reservoir, date_in, date_out, days_on_job, ddi, notes,
            info_id
        ))
        self.connection.commit()

    def close_connection(self):
        self.connection.close()
         
