from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db
from app.models import Favorito

favoritos_bp = Blueprint('favoritos', __name__, url_prefix='/favoritos')

@favoritos_bp.route('/', methods=['POST'])
@jwt_required()
def guardar_favorito():
   
    try:
        usuario_id = get_jwt_identity()
        datos = request.get_json()
        
        if not datos:
            return jsonify({'error': 'No se enviaron datos'}), 400
        
        titulo = datos.get('titulo')
        fecha = datos.get('fecha')
        url_imagen = datos.get('url_imagen')
        
        if not titulo or not fecha or not url_imagen:
            return jsonify({'error': 'Faltan datos requeridos'}), 400
        
        favorito = Favorito(
            titulo=titulo,
            fecha=fecha,
            url_imagen=url_imagen,
            user_id=usuario_id
        )
        
        db.session.add(favorito)
        db.session.commit()
        
        return jsonify({
            'mensaje': '✅ Favorito guardado',
            'favorito': favorito.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@favoritos_bp.route('/', methods=['GET'])
@jwt_required()
def listar_favoritos():
    
    try:
        usuario_id = get_jwt_identity()
        favoritos = Favorito.query.filter_by(user_id=usuario_id).all()
        return jsonify([f.to_dict() for f in favoritos]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@favoritos_bp.route('/<int:favorito_id>', methods=['DELETE'])
@jwt_required()
def eliminar_favorito(favorito_id):
   
    try:
        usuario_id = get_jwt_identity()
        
        favorito = Favorito.query.filter_by(
            id=favorito_id, 
            user_id=usuario_id
        ).first()
        
        if not favorito:
            return jsonify({'error': 'Favorito no encontrado'}), 404
        
        db.session.delete(favorito)
        db.session.commit()
        
        return jsonify({'mensaje': '✅ Favorito eliminado'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500