from flask import Flask
from routes import register_routes
from config import Config

app = Flask(__name__)

# Charger toute la configuration depuis la classe Config
app.config.from_object(Config)

register_routes(app)

if __name__ == "__main__":
    app.run(debug=Config.DEBUG)
