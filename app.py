from flask import Flask
import config
from models.llm_model import LocalLLM
from database.db_manager import DatabaseManager
from routes.chat_routes import chat_bp, init_routes

app = Flask(__name__)
app.secret_key = config.secret_key

# инициализация компонентов
llm = LocalLLM()
db = DatabaseManager()

# подключаем роуты с зависимостями
init_routes(llm, db)
app.register_blueprint(chat_bp)

if __name__ == '__main__':
    app.run(debug=config.debug_mode, port=config.port)