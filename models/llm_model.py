from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import config


class LocalLLM:
    """обёртка для локальной языковой модели"""

    def __init__(self):
        self.tokenizer = None
        self.model = None
        self._load_model()

    def _load_model(self):
        print(f"загрузка модели {config.model_name}...")
        self.tokenizer = AutoTokenizer.from_pretrained(
            config.model_name,
            trust_remote_code=True
        )

        # явно указываем cpu, чтобы избежать проблем с cuda
        self.model = AutoModelForCausalLM.from_pretrained(
            config.model_name,
            torch_dtype=torch.float32,  # принудительно float32
            device_map="cpu",  # принудительно cpu
            trust_remote_code=True,
            low_cpu_mem_usage=True  # экономим память при загрузке
        )

        if not torch.cuda.is_available():
            self.model = self.model.to('cpu')

        print("модель загружена")

    def generate_response(self, messages):
        """генерирует ответ на основе истории диалога"""
        prompt = self._format_prompt(messages)
        inputs = self.tokenizer(prompt, return_tensors="pt",
                                truncation=True, max_length=config.max_history_length)

        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=config.max_new_tokens,
                temperature=config.temperature,
                do_sample=True,
                top_p=config.top_p,
                pad_token_id=self.tokenizer.eos_token_id
            )

        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = response.split("ассистент: ")[-1].strip()
        return response

    def _format_prompt(self, messages):
        """превращает список сообщений в строку для модели"""
        prompt = ""
        for msg in messages:
            if msg["role"] == "user":
                prompt += f"человек: {msg['content']}\n"
            else:
                prompt += f"ассистент: {msg['content']}\n"
        prompt += "ассистент: "
        return prompt