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

app = Flask(__name__)
CORS(app)

# Configuración
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key-123'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['NASA_API_KEY'] = os.getenv('NASA_API_KEY', 'DEMO_KEY')
app.config['NASA_APOD_URL'] = 'https://api.nasa.gov/planetary/apod'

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
    "specs_route": "/docs/"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "NASA Gallery API",
        "description": "API para imágenes astronómicas",
        "version": "1.0.0"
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
    },
    "security": [
        {
            "Bearer": []
        }
    ]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# Modelos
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
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'fecha': self.fecha,
            'url_imagen': self.url_imagen
        }

class Historial(db.Model):
    __tablename__ = 'historial'
    id = db.Column(db.Integer, primary_key=True)
    fecha_consulta = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_imagen = db.Column(db.String(20), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'fecha_consulta': self.fecha_consulta.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_imagen': self.fecha_imagen
        }

# ==================== RUTAS ====================

@app.route('/auth/register', methods=['POST'])
def register():
    """
    Registrar usuario
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "maria"
            password:
              type: string
              example: "123456"
    responses:
      201:
        description: Usuario creado
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Usuario creado exitosamente"
      400:
        description: Error en los datos
    """
    try:
        datos = request.get_json()
        
        if not datos or not datos.get('username') or not datos.get('password'):
            return jsonify({'error': 'Faltan username o password'}), 400
        
        username = datos['username']
        password = datos['password']
        
        # Verificar si el usuario ya existe
        if Usuario.query.filter_by(username=username).first():
            return jsonify({'error': 'El usuario ya existe'}), 400
        
        # Encriptar contraseña
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Crear usuario
        usuario = Usuario(username=username, password=password_hash)
        db.session.add(usuario)
        db.session.commit()
        
        return jsonify({'mensaje': 'Usuario creado exitosamente'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/auth/login', methods=['POST'])
def login():
    """
    Iniciar sesión
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "maria"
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
            usuario:
              type: string
      401:
        description: Credenciales inválidas
    """
    try:
        datos = request.get_json()
        
        if not datos or not datos.get('username') or not datos.get('password'):
            return jsonify({'error': 'Faltan username o password'}), 400
        
        username = datos['username']
        password = datos['password']
        
        # Buscar usuario
        usuario = Usuario.query.filter_by(username=username).first()
        
        
        if not usuario or not bcrypt.check_password_hash(usuario.password, password):
            return jsonify({'error': 'Credenciales inválidas'}), 401
        
        
        token = create_access_token(identity=str(usuario.id))
        
        return jsonify({
            'token': token,
            'mensaje': 'Login exitoso',
            'usuario': usuario.username
        }), 200
        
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
    security:
      - Bearer: []
    parameters:
      - in: query
        name: fecha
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
        # 🔴 Obtener identity como string y convertir a int para la BD
        identity = get_jwt_identity()
        user_id = int(identity)  # Convertir string a int
        
        fecha = request.args.get('fecha')
        
        # Consultar NASA API
        params = {'api_key': app.config['NASA_API_KEY']}
        if fecha:
            params['date'] = fecha
        
        response = requests.get(app.config['NASA_APOD_URL'], params=params)
        response.raise_for_status()
        data = response.json()
        
        # Guardar en historial
        historial = Historial(
            fecha_imagen=data.get('date', datetime.now().strftime('%Y-%m-%d')),
            user_id=user_id
        )
        db.session.add(historial)
        db.session.commit()
        
        return jsonify(data), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/favoritos', methods=['GET'])
@jwt_required()
def get_favoritos():
    """
    Listar favoritos
    ---
    tags:
      - Favoritos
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
        identity = get_jwt_identity()
        user_id = int(identity)
        
        favoritos = Favorito.query.filter_by(user_id=user_id).all()
        return jsonify([f.to_dict() for f in favoritos]), 200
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
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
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
        schema:
          type: object
          properties:
            mensaje:
              type: string
            favorito:
              type: object
    """
    try:
        identity = get_jwt_identity()
        user_id = int(identity)
        
        datos = request.get_json()
        
        if not datos or not datos.get('titulo') or not datos.get('fecha') or not datos.get('url_imagen'):
            return jsonify({'error': 'Faltan datos requeridos'}), 400
        
        favorito = Favorito(
            titulo=datos['titulo'],
            fecha=datos['fecha'],
            url_imagen=datos['url_imagen'],
            user_id=user_id
        )
        
        db.session.add(favorito)
        db.session.commit()
        
        return jsonify({
            'mensaje': 'Favorito guardado',
            'favorito': favorito.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/favoritos/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_favorito(id):
    """
    Eliminar favorito
    ---
    tags:
      - Favoritos
    security:
      - Bearer: []
    parameters:
      - in: path
        name: id
        type: integer
        required: true
        description: ID del favorito a eliminar
    responses:
      200:
        description: Favorito eliminado
        schema:
          type: object
          properties:
            mensaje:
              type: string
      404:
        description: Favorito no encontrado
    """
    try:
        identity = get_jwt_identity()
        user_id = int(identity)
        
        favorito = Favorito.query.filter_by(id=id, user_id=user_id).first()
        
        if not favorito:
            return jsonify({'error': 'Favorito no encontrado'}), 404
        
        db.session.delete(favorito)
        db.session.commit()
        
        return jsonify({'mensaje': 'Favorito eliminado'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/historial', methods=['GET'])
@jwt_required()
def get_historial():
    """
    Ver historial
    ---
    tags:
      - Historial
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
              id:
                type: integer
              fecha_consulta:
                type: string
              fecha_imagen:
                type: string
    """
    try:
        identity = get_jwt_identity()
        user_id = int(identity)
        
        historial = Historial.query.filter_by(user_id=user_id)\
                                   .order_by(Historial.fecha_consulta.desc())\
                                   .all()
        return jsonify([h.to_dict() for h in historial]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Crear tablas
with app.app_context():
    db.create_all()
    print("✅ Base de datos creada/verificada")

if __name__ == '__main__':
    print("🚀 Servidor en http://localhost:5000")
    print("📚 Documentación en http://localhost:5000/docs/")
    app.run(debug=True, port=5000)