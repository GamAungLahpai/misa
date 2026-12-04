from flask import Flask, jsonify


def create_app():
    app = Flask(__name__)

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