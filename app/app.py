import socket
import time

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    """Page d'accueil : affiche le nom du conteneur (task) qui répond.

    Avec plusieurs tasks derrière l'ALB, rafraîchir la page fait changer
    le nom -> preuve visuelle du load balancing.
    """
    container_name = socket.gethostname()
    html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Projet 3 - ECS Fargate</title>
        <style>
            body {{
                font-family: -apple-system, Segoe UI, Roboto, sans-serif;
                background: linear-gradient(135deg, #1e3c72, #2a5298);
                color: #fff;
                display: flex;
                align-items: center;
                justify-content: center;
                min-height: 100vh;
                margin: 0;
            }}
            .card {{
                background: rgba(255, 255, 255, 0.1);
                padding: 40px 60px;
                border-radius: 16px;
                text-align: center;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            }}
            h1 {{ margin: 0 0 10px; font-size: 2rem; }}
            .host {{
                font-family: monospace;
                font-size: 1.3rem;
                background: rgba(0, 0, 0, 0.3);
                padding: 8px 16px;
                border-radius: 8px;
                display: inline-block;
                margin-top: 10px;
            }}
            .links {{ margin-top: 24px; font-size: 0.9rem; opacity: 0.85; }}
            a {{ color: #ffd966; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>🚀 Application déployée sur ECS Fargate</h1>
            <p>Cette réponse vient du conteneur :</p>
            <div class="host">{container_name}</div>
            <div class="links">
                Routes : <a href="/health">/health</a> &nbsp;|&nbsp;
                <a href="/load">/load</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html


@app.route("/health")
def health():
    """Route de santé appelée par le health check de l'ALB."""
    return jsonify(status="healthy"), 200


@app.route("/load")
def load():
    """Fait chauffer le CPU pendant ~15 secondes pour déclencher l'auto-scaling.

    À appeler plusieurs fois pendant la démo : le CPU grimpe, ECS ajoute
    automatiquement des tasks.
    """
    duration = 15  # secondes
    end = time.time() + duration
    count = 0
    while time.time() < end:
        count += 1
        _ = count * count  # calcul inutile, juste pour occuper le CPU
    return jsonify(
        message=f"Charge CPU terminée ({duration}s)",
        container=socket.gethostname(),
        iterations=count,
    ), 200


if __name__ == "__main__":
    # Mode développement uniquement. En production on utilise Gunicorn.
    app.run(host="0.0.0.0", port=5000)
