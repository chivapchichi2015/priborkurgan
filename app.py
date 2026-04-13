from flask import Flask
import config
from models.llm_model import LocalLLM
from database.db_manager import DatabaseManager
from routes.chat_routes import chat_bp, init_routes

# ллм запускается на процессоре, т.к. для 3.14 версии питона
# ещё не вышла cuda (запускает всё на видюшке)
# доработать при появлении новой версии cuda

app = Flask(__name__)
app.secret_key = config.secret_key

llm = LocalLLM()
db = DatabaseManager()

init_routes(llm, db)
app.register_blueprint(chat_bp)

if __name__ == '__main__':
    app.run(debug=config.debug_mode, port=config.port)