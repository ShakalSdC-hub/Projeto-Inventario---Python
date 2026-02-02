from flask import Flask
from backend.database import engine, Base

# Create tables
Base.metadata.create_all(bind=engine)

def create_app():
    app = Flask(__name__)
    
    # Register blueprints
    from backend.routes_flask import institutions, credit_lines, simulator
    app.register_blueprint(institutions.bp)
    app.register_blueprint(credit_lines.bp)
    app.register_blueprint(simulator.bp)
    
    return app

if __name__ == "__main__":
    app = create_app()
    print("Running Flask on 8000...")
    app.run(host="127.0.0.1", port=8000, debug=True)
