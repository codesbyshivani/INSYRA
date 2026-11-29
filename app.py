from pathlib import Path
from flask import Flask, jsonify
from config import Config
from db.connection import get_db_connection
from routes.upload import upload_bp


def create_app(config_class=Config):
    """Application factory for SRS Vision AI Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure upload folder exists
    upload_folder = Path(app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)

    # Register blueprints
    app.register_blueprint(upload_bp)

    # Health check endpoint
    @app.route("/health", methods=["GET"])
    def health_check():
        db_status = "unreachable"
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 AS ok;")
                row = cursor.fetchone()
                if row and row.get("ok") == 1:
                    db_status = "connected"
            conn.close()
        except Exception as e:
            db_status = f"error: {str(e)}"

        return jsonify({
            "status": "healthy",
            "database": db_status
        })

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.DEBUG)
