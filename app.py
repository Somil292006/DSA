from flask import Flask
from config import Config
from extensions import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    # Import Blueprints
    from routes.auth import auth_bp
    from routes.post import post_bp
    from routes.user import user_bp
    from routes.search import search_bp
    from routes.chat import chat_bp
    
    import models.message # Ensure model is registered for db.create_all
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(post_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(chat_bp)
    
    @app.context_processor
    def inject_user():
        from flask import session
        from models.user import User
        user = None
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
        return dict(current_user=user)
        
    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
