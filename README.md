# 🚀 API Sistema Galería NASA

API REST desarrollada para consumir y gestionar información de imágenes espaciales utilizando datos de la API pública de NASA.  
Este proyecto permite explorar contenido astronómico, organizar imágenes y ofrecer servicios backend para aplicaciones que requieran información espacial.

## 🌌 Descripción del Proyecto

**API Sistema Galería NASA** es un servicio backend diseñado para obtener, procesar y gestionar información proveniente de las APIs públicas de NASA.

El sistema permite:

- Obtener imágenes espaciales
- Consultar información astronómica
- Gestionar datos mediante endpoints REST
- Integrar datos espaciales en aplicaciones web

Este proyecto fue desarrollado como práctica de desarrollo backend y consumo de APIs externas.

---

## 🛠️ Tecnologías Utilizadas

- **Python**
- **Flask / FastAPI** 
- **REST API**
- **JWT Authentication**
- **SQLAlchemy**
- **SQLite / MySQL**
- **Postman** (para pruebas de endpoints)
- **Git & GitHub**

---


---

## ⚙️ Instalación

### 1️⃣ Clonar el repositorio

---bash
git clone https://github.com/MariaFer-dev/API-SISTEMA-GALERIA-NASA.git

### 2️⃣ Entrar al proyecto

cd API-SISTEMA-GALERIA-NASA

### 3️⃣ Crear entorno virtual
python -m venv venv

### Activar el entorno
---Windows

venv\Scripts\activate

---Linux / Mac

source venv/bin/activate

4️⃣ Instalar dependencias

pip install -r requirements.txt

🔑 Variables de Entorno

Crear un archivo .env con la configuración necesaria:

NASA_API_KEY=""
SECRET_KEY= ""
DATABASE_URL=""

▶️ Ejecutar el proyecto
python main.py

🧪 Pruebas de la API

-- Puedes probar los endpoints utilizando:

Postman

Thunder Client

Insomnia
