from app.database import db
from datetime import datetime

class Usuario(db.Model):
    
 
    __tablename__ = 'usuarios'
    
    
    id = db.Column(db.Integer, primary_key=True)        
    username = db.Column(db.String(80), unique=True, nullable=False)  
    password = db.Column(db.String(200), nullable=False)    
    
   
    favoritos = db.relationship('Favorito', backref='usuario', lazy=True, cascade='all, delete-orphan')
    historiales = db.relationship('Historial', backref='usuario', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        
        return f'<Usuario {self.username}>'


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