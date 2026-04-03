import os
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'

# настройки приложения

model_name = "Qwen/Qwen2-1.5B-Instruct"
database_path = "chats.db"
secret_key = "change-this-key"
port = 5000
debug_mode = False

# параметры генерации
max_new_tokens = 256
temperature = 0.7
top_p = 0.9
max_history_length = 2000