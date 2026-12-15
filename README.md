# Sistema de tickets con Redmine

El formulario envía el asunto, la descripción y una captura opcional a Redmine. Al terminar, muestra el número de ticket.

## Ejecutar con Docker Compose y Python 3

```bash
git clone https://github.com/Eliasegg/sistema-tickets-redmine.git
cd sistema-tickets-redmine
python preparar.py
docker compose up -d --build
```

Abre [Redmine](http://127.0.0.1:3000) con el usuario `admin` y la contraseña `ADMIN_PASSWORD` de `.env`. Envía un reporte desde el [formulario](http://127.0.0.1:8080) y búscalo en **Soporte GTI → Peticiones**.

## Probar la API

```bash
python pruebas/api.py list
python pruebas/api.py send
python pruebas/api.py list
```

El segundo comando crea un ticket de prueba en el proyecto 1.
