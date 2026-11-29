import pyodbc
from sqlserver_mcp.config import CONNECTION_STRING

def get_conncetion():
    """Craete a connection to SQL server"""
    return pyodbc.connect(
        CONNECTION_STRING,
        timeout=5,
        autocommit=True,
    )