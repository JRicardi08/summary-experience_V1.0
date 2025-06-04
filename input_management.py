import sqlite3

class InputManagement:
    def __init__(self):
        self.connection = sqlite3.connect("input.db",check_same_thread=False)

    def add_info(self,rig_name,well_name,job_number,client,section,tool,service,reservoir):
        query = '''INSERT INTO input_data (RIG_NAME,WELL_NAME,JOB_NUMBER,CLIENT,SECTION,TOOL,SERVICE,RESERVOIR)
                VALUES(?,?,?,?,?,?,?,?)
                '''
        self.connection.execute(query,(rig_name,well_name,job_number,client,section,tool,service,reservoir))
        self.connection.commit()

    def get_info(self):
        cursor = self.connection.cursor()
        query = "SELECT * FROM input_data"
        cursor.execute(query)
        information = cursor.fetchall()
        return information
    
    def delete_info(self,well_name):
        query = "DELETE FROM input_data WHERE WELL_NAME = ?"
        self.connection.execute(query,(well_name,))
        self.connection.commit()

    def update_info(self,info_id,rig_name,well_name,job_number,client,section,tool,service,reservoir):
            query = '''UPDATE input_data SET RIG_NAME = ?, WELL_NAME = ?, JOB_NUMBER = ?, CLIENT = ?, SECTION = ?, TOOL = ?, SERVICE = ?, RESERVOIR = ? WHERE ID = ?'''
            self.connection.execute(query,(rig_name,well_name,job_number,client,section,tool,service,reservoir,info_id))
            self.connection.commit()

    def close_connection(self):
         self.connection.close()
         
