"""Crea credenciales locales solo la primera vez."""
import os
from pathlib import Path
from secrets import token_hex
ruta = Path(__file__).with_name('.env')
if ruta.exists():
    print('Se conserva el archivo .env existente.')
else:
    with os.fdopen(os.open(ruta, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600), 'w') as f:
        for nombre, n in [('ADMIN_PASSWORD', 12), ('DB_PASSWORD', 20),
                          ('SECRET_KEY_BASE', 64), ('API_KEY', 20)]:
            print(nombre + '=' + token_hex(n), file=f)
    print('Credenciales creadas en .env. No compartir este archivo.')
