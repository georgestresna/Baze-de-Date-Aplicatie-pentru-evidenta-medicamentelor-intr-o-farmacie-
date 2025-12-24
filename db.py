import mysql.connector
from mysql.connector import Error

def get_db_connection(config):
    """
    Creează o conexiune la baza de date folosind un dicționar de configurare.
    Configurarea vine din sesiunea utilizatorului (după login).
    """
    try:
        connection = mysql.connector.connect(
            host=config.get('host', 'localhost'),
            user=config.get('user'),
            password=config.get('password'),
            database='GestiuneBD'
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None