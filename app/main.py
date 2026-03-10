from flask import Flask, jsonify, request
from flask_cors import CORS
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import requests
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

# Crear app
app = Flask(__name__)
CORS(app)

# Configuración

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///nasa.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key-123'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['NASA_API_KEY'] = os.getenv('NASA_API_KEY', 'DEMO_KEY')
app.config['NASA_APOD_URL'] = 'https://api.nasa.gov/planetary/apod'



# Inicializar extensiones
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Configuración de Swagger
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Sistema de Galería Especial NASA - API REST ",
        "description": "API para imágenes astronómicas",
        "version": "1.0.0",
        "contact": {
            "name": "NASA API"
        }
    },
    "basePath": "/",
    "schemes": ["http"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Bearer {token}"
        }
    }
}

# Inicializar Swagger
swagger = Swagger(app, config=swagger_config, template=swagger_template)

# ==================== MODELOS ====================
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Favorito(db.Model):
    __tablename__ = 'favoritos'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    fecha = db.Column(db.String(20), nullable=False)
    url_imagen = db.Column(db.String(500), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

class Historial(db.Model):
    __tablename__ = 'historial'
    id = db.Column(db.Integer, primary_key=True)
    fecha_consulta = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_imagen = db.Column(db.String(20), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

# ==================== RUTAS ====================
@app.route('/auth/register', methods=['POST'])
def register():
    """
    Registro de usuario
    ---
    tags:
      - Autenticación
    summary: Crear una nueva cuenta
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "usuario1"
            password:
              type: string
              example: "123456"
    responses:
      201:
        description: Usuario creado exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Usuario creado"
      400:
        description: Error en los datos
    """
    try:
        datos = request.get_json()
        if not datos or not datos.get('username') or not datos.get('password'):
            return jsonify({'error': 'Faltan datos'}), 400
        
        if Usuario.query.filter_by(username=datos['username']).first():
            return jsonify({'error': 'Usuario ya existe'}), 400
        
        password_hash = bcrypt.generate_password_hash(datos['password']).decode('utf-8')
        usuario = Usuario(username=datos['username'], password=password_hash)
        db.session.add(usuario)
        db.session.commit()
        
        return jsonify({'mensaje': 'Usuario creado exitosamente'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/auth/login', methods=['POST'])
def login():
    """
    Inicio de sesión
    ---
    tags:
      - Autenticación
    summary: Obtener token JWT
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "usuario1"
            password:
              type: string
              example: "123456"
    responses:
      200:
        description: Login exitoso
        schema:
          type: object
          properties:
            token:
              type: string
            mensaje:
              type: string
      401:
        description: Credenciales inválidas
    """
    try:
        datos = request.get_json()
        usuario = Usuario.query.filter_by(username=datos['username']).first()
        
        if usuario and bcrypt.check_password_hash(usuario.password, datos['password']):
            token = create_access_token(identity=str(usuario.id))
            return jsonify({'token': token, 'mensaje': 'Login exitoso'}), 200
        return jsonify({'error': 'Credenciales inválidas'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/nasa/apod', methods=['GET'])
@jwt_required()
def get_apod():
    """
    Obtener imagen astronómica del día
    ---
    tags:
      - NASA
    summary: Consulta la API de NASA
    security:
      - Bearer: []
    parameters:
      - name: fecha
        in: query
        type: string
        required: false
        description: Fecha en formato YYYY-MM-DD
    responses:
      200:
        description: Imagen obtenida
        schema:
          type: object
      500:
        description: Error en la consulta
    """
    try:
        user_id = int(get_jwt_identity())
        fecha = request.args.get('fecha')
        
        params = {'api_key': app.config['NASA_API_KEY']}
        if fecha:
            params['date'] = fecha
        
        response = requests.get(app.config['NASA_APOD_URL'], params=params)
        
        # Guardar en historial
        historial = Historial(
            fecha_imagen=response.json().get('date', datetime.now().strftime('%Y-%m-%d')),
            user_id=user_id
        )
        db.session.add(historial)
        db.session.commit()
        
        return jsonify(response.json()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/favoritos', methods=['GET'])
@jwt_required()
def get_favoritos():
    """
    Listar favoritos
    ---
    tags:
      - Favoritos
    summary: Obtiene todos los favoritos del usuario
    security:
      - Bearer: []
    responses:
      200:
        description: Lista de favoritos
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              titulo:
                type: string
              fecha:
                type: string
              url_imagen:
                type: string
    """
    try:
        user_id = get_jwt_identity()
        favoritos = Favorito.query.filter_by(user_id=user_id).all()
        return jsonify([{
            'id': f.id,
            'titulo': f.titulo,
            'fecha': f.fecha,
            'url_imagen': f.url_imagen
        } for f in favoritos]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/favoritos', methods=['POST'])
@jwt_required()
def add_favorito():
    """
    Guardar favorito
    ---
    tags:
      - Favoritos
    summary: Añade una imagen a favoritos
    security:
      - Bearer: []
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            titulo:
              type: string
              example: "Nebulosa de Orión"
            fecha:
              type: string
              example: "2024-01-15"
            url_imagen:
              type: string
              example: "https://apod.nasa.gov/image.jpg"
    responses:
      201:
        description: Favorito guardado
      400:
        description: Datos incompletos
    """
    try:
        user_id = get_jwt_identity()
        datos = request.get_json()
        
        if not datos or not datos.get('titulo') or not datos.get('fecha') or not datos.get('url_imagen'):
            return jsonify({'error': 'Faltan datos'}), 400
        
        favorito = Favorito(
            titulo=datos['titulo'],
            fecha=datos['fecha'],
            url_imagen=datos['url_imagen'],
            user_id=user_id
        )
        db.session.add(favorito)
        db.session.commit()
        
        return jsonify({'mensaje': 'Favorito guardado'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/favoritos/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_favorito(id):
    """
    Eliminar favorito
    ---
    tags:
      - Favoritos
    summary: Elimina un favorito por ID
    security:
      - Bearer: []
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Favorito eliminado
      404:
        description: Favorito no encontrado
    """
    try:
        user_id = get_jwt_identity()
        favorito = Favorito.query.filter_by(id=id, user_id=user_id).first()
        
        if not favorito:
            return jsonify({'error': 'No encontrado'}), 404
        
        db.session.delete(favorito)
        db.session.commit()
        return jsonify({'mensaje': 'Favorito eliminado'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/historial', methods=['GET'])
@jwt_required()
def get_historial():
    """
    Ver historial
    ---
    tags:
      - Historial
    summary: Obtiene el historial de consultas
    security:
      - Bearer: []
    responses:
      200:
        description: Historial de consultas
        schema:
          type: array
          items:
            type: object
            properties:
              fecha_consulta:
                type: string
              fecha_imagen:
                type: string
    """
    try:
        user_id = get_jwt_identity()
        historial = Historial.query.filter_by(user_id=user_id).order_by(Historial.fecha_consulta.desc()).all()
        return jsonify([{
            'fecha_consulta': h.fecha_consulta.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_imagen': h.fecha_imagen
        } for h in historial]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


with app.app_context():
    db.create_all()
    print("✅ Base de datos lista")

if __name__ == '__main__':
    print("🚀 Servidor en http://localhost:5000")
    print("📚 Swagger UI en http://localhost:5000")
    app.run(debug=True, port=5000)