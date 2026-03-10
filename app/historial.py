from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import Historial

historial_bp = Blueprint('historial', __name__, url_prefix='/historial')

@historial_bp.route('/', methods=['GET'])
@jwt_required()
def ver_historial():
   
    try:
        usuario_id = get_jwt_identity()
        
        historial = Historial.query.filter_by(user_id=usuario_id)\
                                   .order_by(Historial.fecha_consulta.desc())\
                                   .all()
        
        return jsonify([h.to_dict() for h in historial]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500