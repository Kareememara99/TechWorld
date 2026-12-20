import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "TechWorldDB")
    trusted = os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() in ("yes", "true", "1")

    parts = [f"DRIVER={{{driver}}}", f"SERVER={server}", f"DATABASE={database}"]
    if trusted:
        parts.append("Trusted_Connection=yes")
    else:
        parts.extend([f"UID={os.getenv('DB_USERNAME', '')}", f"PWD={os.getenv('DB_PASSWORD', '')}"])
    parts.append(f"TrustServerCertificate={os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes')}")
    return pyodbc.connect(";".join(parts) + ";", timeout=10)


if __name__ == "__main__":
    try:
        with get_connection() as connection:
            print("Connected to TechWorldDB successfully!")
    except Exception as exc:
        print("Database connection failed:")
        print(exc)
