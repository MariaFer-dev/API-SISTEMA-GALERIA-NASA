swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Sistema de Galería Especial NASA - API REST",
        "description": "API para explorar la imagen astronómica del día de NASA",
        "version": "1.0.0"
    },
    "host": "localhost:5000",
    "basePath": "/",
    "schemes": ["http"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Ingresa tu token: Bearer &lt;token&gt;"
        }
    },
    "security": [{"Bearer": []}],
    "tags": [
        {"name": "Autenticación", "description": "Registro y login"},
        {"name": "NASA", "description": "Consultar NASA APOD"},
        {"name": "Favoritos", "description": "Gestionar favoritos"},
        {"name": "Historial", "description": "Ver historial"}
    ]
}