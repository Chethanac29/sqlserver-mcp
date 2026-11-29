
import pyodbc

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=master;"
    "Trusted_Connection=yes;"
    "Encrypt=no;"
)

try:
    print("Available ODBC drivers:")
    print(pyodbc.drivers())

    print("\nConnecting to LocalDB...")

    conn = pyodbc.connect(connection_string, timeout=15)

    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            @@SERVERNAME AS server_name,
            DB_NAME() AS database_name,
            SUSER_SNAME() AS login_name,
            @@VERSION AS sql_version;
    """)

    row = cursor.fetchone()

    print("\nConnection successful!")
    print("Server:", row.server_name)
    print("Database:", row.database_name)
    print("Login:", row.login_name)
    print("SQL Version:", row.sql_version)

    cursor.close()
    conn.close()

except pyodbc.Error as error:
    print("\nSQL Server connection failed!")
    print("Error details:", error)
