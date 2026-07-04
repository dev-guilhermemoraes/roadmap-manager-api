from flask_openapi3 import OpenAPI, Info
from flask_cors import CORS
from .models import init_db

def create_app():
    info = Info(
        title='Learning Roadmap Manager',
        version='1.0.0',
        description='API para gerenciar roadmaps de aprendizado e seus tópicos'
    )
    
    app = OpenAPI(__name__, info=info)
    CORS(app, origins="*", supports_credentials=False)

    @app.after_request
    def after_request(response):
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PATCH,DELETE,OPTIONS'
        return response

    init_db()

    from .routes import register_routes
    register_routes(app)

    return app
