import requests
from flask import current_app

def consultar_nasa_api(fecha=None):

    try:
  
        api_key = current_app.config['NASA_API_KEY']
        base_url = current_app.config['NASA_APOD_URL']
        
        
        params = {
            'api_key': api_key,
            'thumbs': True  
        }
        
        
        if fecha:
            params['date'] = fecha
        
      
        print(f"🌐 Consultando NASA API para fecha: {fecha or 'hoy'}")
        response = requests.get(base_url, params=params, timeout=10)
        
   
        response.raise_for_status()
        
      
        return response.json(), None
        
    except requests.exceptions.Timeout:
        return None, "La NASA está tardando mucho en responder (timeout)"
    except requests.exceptions.ConnectionError:
        return None, "No se pudo conectar con la NASA (problema de red)"
    except requests.exceptions.HTTPError as e:
        if response.status_code == 404:
            return None, "No hay imagen para esa fecha"
        elif response.status_code == 403:
            return None, "API key inválida o límite excedido"
        else:
            return None, f"Error HTTP: {str(e)}"
    except Exception as e:
        return None, f"Error inesperado: {str(e)}"