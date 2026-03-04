from users.views import app
from users.models import db  # tu objeto SQLAlchemy
import time
from sqlalchemy.exc import OperationalError

if __name__ == '__main__':
    # Retry para esperar a que MySQL esté listo
    retries = 20
    while retries > 0:
        try:
            db.create_all()  # crea las tablas si no existen
            print("Conexión a DB exitosa, tablas listas")
            break
        except OperationalError as e:
            print(f"MySQL no listo, reintentando en 5s... ({retries} intentos restantes)")
            retries -= 1
            time.sleep(5)
    else:
        raise Exception("No se pudo conectar a MySQL después de múltiples intentos")

    app.run(host='0.0.0.0', port=5002)
