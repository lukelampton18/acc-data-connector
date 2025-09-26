import json
import pyodbc

from constants import *

class Db_Actions():
    def fetch_access_token_from_fabric(self, company):
        if company not in ['awc', 'leo']:
            raise SystemExit("invalid company code. Required to be one of 'awc' or 'leo'")
            
        db = self.__connect_fabric_database()
        query = f"select top 1 token_json from auth.{company}_access_tokens order by created_date desc"
        cursor = db.cursor()
        cursor.execute(query)

        rows = cursor.fetchall()
        row = rows[0]
        token = row[0]

        cursor.close()

        return json.loads(token) 

    def write_new_access_token(self, token, company):
        if company not in ['awc', 'leo']:
            raise SystemExit("invalid company code. Required to be one of 'awc' or 'leo'")

        db = self.__connect_fabric_database()
        token_json = json.dumps(token)
        query = f"""
            insert into auth.{company}_access_tokens (
                token_json
            )
            select '{token_json}' as token_json       
        """

        cursor = db.cursor()
        cursor.execute(query).commit()

        cursor.close()

    def __connect_fabric_database(self):
        conn_str = (
            "Driver={ODBC Driver 18 for SQL Server};"
            f"Server={FABRIC_DB_CONNECTION_STRING};"
            f"Database={FABRIC_DB_ID};"
            f"UID={FABRIC_SP_CLIENT_ID};"  # Azure AD Application (Service Principal) Client ID
            f"PWD={FABRIC_SP_CLIENT_SECRET};"  # Azure AD Application Secret
            "Authentication=ActiveDirectoryServicePrincipal;"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
        )

        # Step 3: Connect using the access token
        sql_conn = pyodbc.connect(conn_str)

        return sql_conn 
    
        
