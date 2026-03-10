from flask import Blueprint, request, jsonify
from app.database import db
from app.models import Usuario
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


bcrypt = Bcrypt()

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        datos = request.get_json()
        
        if not datos or not datos.get('username') or not datos.get('password'):
            return jsonify({'error': 'Falta username o password'}), 400
        
        username = datos['username']
        password = datos['password']
        
        if Usuario.query.filter_by(username=username).first():
            return jsonify({'error': 'El usuario ya existe'}), 400
        
        password_encriptada = bcrypt.generate_password_hash(password).decode('utf-8')
        nuevo_usuario = Usuario(username=username, password=password_encriptada)
        
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        return jsonify({
            'mensaje': '✅ Usuario creado exitosamente',
            'usuario': username
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        datos = request.get_json()
        
        if not datos or not datos.get('username') or not datos.get('password'):
            return jsonify({'error': 'Falta username o password'}), 400
        
        username = datos['username']
        password = datos['password']
        
        usuario = Usuario.query.filter_by(username=username).first()
        
        if not usuario or not bcrypt.check_password_hash(usuario.password, password):
            return jsonify({'error': '❌ Credenciales inválidas'}), 401
        
        token = create_access_token(identity=str(usuario.id))
        
        return jsonify({
            'token': token,
            'mensaje': '✅ Login exitoso',
            'usuario': usuario.username
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500