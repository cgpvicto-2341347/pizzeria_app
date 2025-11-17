from database import get_conn
import os

print("HOST utilisé:", os.getenv("DB_HOST"))

try:
    conn = get_conn()
    print("Connexion OK")
    conn.close()
except Exception as e:
    print("Erreur :", e)
