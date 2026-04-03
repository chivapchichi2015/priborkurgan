from flask import Blueprint, request, jsonify, render_template
from datetime import datetime

chat_bp = Blueprint('chat', __name__)

# глобальные объекты будут установлены из app.py
llm = None
db = None


def init_routes(llm_instance, db_instance):
    """инициализация зависимостей для роутов"""
    global llm, db
    llm = llm_instance
    db = db_instance


@chat_bp.route('/')
def index():
    conversations = db.get_all_conversations()
    return render_template('index.html', conversations=conversations)


@chat_bp.route('/conversations')
def get_conversations():
    return jsonify(db.get_all_conversations())


@chat_bp.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    conversation_id = data.get('conversation_id')

    if conversation_id:
        conv = db.load_conversation(conversation_id)
        if conv:
            messages = conv['messages']
            name = conv['name']
        else:
            messages = []
            name = f"чат {datetime.now().strftime('%H:%M')}"
    else:
        messages = []
        name = f"чат {datetime.now().strftime('%H:%M')}"

    messages.append({"role": "user", "content": message})

    try:
        bot_response = llm.generate_response(messages)
        messages.append({"role": "assistant", "content": bot_response})

        conversation_id = db.save_conversation(conversation_id, name, messages)

        return jsonify({
            "response": bot_response,
            "conversation_id": conversation_id,
            "history": messages
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route('/load/<int:conversation_id>')
def load(conversation_id):
    conv = db.load_conversation(conversation_id)
    if conv:
        return jsonify({"name": conv['name'], "messages": conv['messages']})
    return jsonify({"error": "not found"}), 404


@chat_bp.route('/delete/<int:conversation_id>', methods=['DELETE'])
def delete(conversation_id):
    db.delete_conversation(conversation_id)
    return jsonify({"success": True})


@chat_bp.route('/rename/<int:conversation_id>', methods=['POST'])
def rename(conversation_id):
    new_name = request.json.get('name')
    db.rename_conversation(conversation_id, new_name)
    return jsonify({"success": True})