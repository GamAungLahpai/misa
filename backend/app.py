from flask import Flask, jsonify
from backend.routes.conversation import conversation_bp
from backend.routes.courses import courses_bp
from backend.routes.curriculum import curriculum_bp
from backend.routes.feedback import feedback_bp
from backend.routes.chat import chat_bp


def create_app():
    app = Flask(__name__)

    app.register_blueprint(courses_bp)
    app.register_blueprint(curriculum_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(conversation_bp)

    @app.get("/api/health")
    def health():
        return jsonify({
            "service": "MISA Backend",
            "status": "running"
        })

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)