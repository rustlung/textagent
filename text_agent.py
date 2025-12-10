"""
Модуль для работы с OpenAI Chat Completions API с поддержкой диалогового режима
"""

import os
from openai import OpenAI
from typing import List, Dict, Optional
from dotenv import load_dotenv
import anthropic

# Загружаем переменные окружения из .env файла
load_dotenv()


class ChatAgent:
    """
    Класс для работы с OpenAI Chat Completions API и Anthropic Claude с сохранением контекста диалога
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "o4-mini", use_thinking: bool = True):
        """
        Инициализация агента
        
        Args:
            api_key: API ключ (если None, берется из переменной окружения API_KEY)
            model: Модель для использования (по умолчанию o4-mini для OpenAI, claude-sonnet-4-5 для Anthropic)
            use_thinking: Использовать думающую модель Claude (по умолчанию True)
        """
        self.api_key = api_key or os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError("API ключ не найден. Укажите api_key или установите API_KEY")
        
        self.use_thinking = use_thinking
        
        if use_thinking:
            # Инициализация клиента Anthropic для думающей модели
            self.client = anthropic.Anthropic(
                api_key=self.api_key,
                base_url="https://api.proxyapi.ru/anthropic"
            )
            self.model = "claude-sonnet-4-5"
        else:
            # Инициализация клиента OpenAI для обычной модели
            self.client = OpenAI(api_key=self.api_key, base_url="https://api.proxyapi.ru/openai/v1")
            self.model = model
        
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt: Optional[str] = None
    
    def set_system_prompt(self, system_prompt: str):
        """
        Установить системный промпт для управления поведением модели
        
        Args:
            system_prompt: Текст системного промпта
        """
        if self.use_thinking:
            # Для Claude сохраняем системный промпт отдельно
            self.system_prompt = system_prompt
        else:
            # Для OpenAI добавляем в историю сообщений
            if self.conversation_history and self.conversation_history[0]["role"] == "system":
                self.conversation_history[0]["content"] = system_prompt
            else:
                self.conversation_history.insert(0, {"role": "system", "content": system_prompt})
    
    def send_message(self, user_message: str, max_tokens: Optional[int] = None, 
                     thinking_budget: int = 1500) -> str:
        """
        Отправить сообщение в чат и получить ответ
        
        Args:
            user_message: Сообщение пользователя
            max_tokens: Максимальное количество токенов в ответе
            thinking_budget: Бюджет токенов для thinking mode (только для Claude)
            
        Returns:
            Ответ от модели
        """
        # Добавляем сообщение пользователя в историю
        self.conversation_history.append({"role": "user", "content": user_message})
        
        try:
            if self.use_thinking:
                # Используем думающую модель Claude
                assistant_message = self._send_with_thinking(user_message, max_tokens, thinking_budget)
            else:
                # Используем обычную модель OpenAI
                assistant_message = self._send_with_openai(max_tokens)
            
            # Добавляем ответ в историю
            self.conversation_history.append({"role": "assistant", "content": assistant_message})
            
            return assistant_message
            
        except Exception as e:
            # В случае ошибки удаляем последнее сообщение пользователя
            self.conversation_history.pop()
            raise Exception(f"Ошибка при обращении к API: {str(e)}")
    
    def _send_with_thinking(self, user_message: str, max_tokens: Optional[int], thinking_budget: int) -> str:
        """
        Отправка сообщения с использованием думающей модели Claude
        
        Args:
            user_message: Сообщение пользователя
            max_tokens: Максимальное количество токенов
            thinking_budget: Бюджет токенов для размышлений
            
        Returns:
            Текстовый ответ от модели
        """
        # Формируем сообщения для Anthropic API
        messages = []
        for msg in self.conversation_history:
            if msg["role"] != "system":
                messages.append({
                    "role": msg["role"],
                    "content": [{"type": "text", "text": msg["content"]}]
                })
        
        # Создаем запрос с thinking mode
        # Anthropic требует явное значение для max_tokens (не принимает None)
        kwargs = {
            "model": self.model,
            "thinking": {
                "type": "enabled",
                "budget_tokens": thinking_budget,
            },
            "max_tokens": max_tokens if max_tokens is not None else 2000,
            "messages": messages
        }
        
        # Добавляем системный промпт если есть
        if self.system_prompt:
            kwargs["system"] = self.system_prompt
        
        response = self.client.messages.create(**kwargs)
        
        # Извлекаем текстовый ответ и thinking блоки
        thinking_text = ""
        response_text = ""
        
        for block in response.content:
            if block.type == "thinking":
                thinking_text = block.thinking
            elif block.type == "text":
                response_text = block.text
        
        # Выводим thinking блок если есть
        if thinking_text:
            print(f"\n💭 [РАЗМЫШЛЕНИЯ МОДЕЛИ]:\n{thinking_text}\n")
            print("─" * 80)
        
        return response_text
    
    def _send_with_openai(self, max_tokens: Optional[int]) -> str:
        """
        Отправка сообщения с использованием обычной модели OpenAI
        
        Args:
            max_tokens: Максимальное количество токенов
            
        Returns:
            Ответ от модели
        """
        # Формируем параметры запроса
        kwargs = {
            "model": self.model,
            "messages": self.conversation_history
        }
        
        # Добавляем max_tokens только если он указан
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        
        response = self.client.chat.completions.create(**kwargs)
        
        return response.choices[0].message.content
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Получить историю диалога
        
        Returns:
            Список сообщений в формате [{"role": "...", "content": "..."}, ...]
        """
        return self.conversation_history.copy()
    
    def clear_history(self, keep_system_prompt: bool = True):
        """
        Очистить историю диалога
        
        Args:
            keep_system_prompt: Сохранить системный промпт (если есть)
        """
        if keep_system_prompt and self.conversation_history and self.conversation_history[0]["role"] == "system":
            system_prompt = self.conversation_history[0]
            self.conversation_history = [system_prompt]
        else:
            self.conversation_history = []
    
    def get_message_count(self) -> int:
        """
        Получить количество сообщений в истории (без учета системного промпта)
        
        Returns:
            Количество сообщений
        """
        count = len(self.conversation_history)
        if self.conversation_history and self.conversation_history[0]["role"] == "system":
            count -= 1
        return count


def simple_chat_example():
    """
    Простой пример использования чат-агента
    """
    print("=" * 80)
    print("🤖 ЧАТ-АГЕНТ С ПОДДЕРЖКОЙ ДУМАЮЩИХ МОДЕЛЕЙ")
    print("=" * 80)
    
    # Выбор режима работы
    print("\nВыберите режим работы:")
    print("1. Думающая модель (Claude Sonnet 4.5 с Thinking Mode) - ПО УМОЛЧАНИЮ")
    print("2. Обычная модель (OpenAI o4-mini)")
    print()
    
    choice = input("Ваш выбор (нажмите Enter для режима по умолчанию): ").strip()
    
    if choice == "2":
        use_thinking = False
        model_name = "o4-mini"
        print("\n✅ Выбрана обычная модель OpenAI")
    else:
        use_thinking = True
        model_name = "claude-sonnet-4-5"
        print("\n✅ Выбрана думающая модель Claude")
    
    print("=" * 80)
    
    # Создаем агента
    agent = ChatAgent(use_thinking=use_thinking)
    
    # Устанавливаем системный промпт
    agent.set_system_prompt("Ты - дружелюбный помощник, который отвечает кратко и по делу.")
    
    print(f"\n🎯 Модель: {model_name}")
    print("📝 Системный промпт установлен!")
    print("\n💬 Начинаем диалог (введите 'выход' для завершения):\n")
    
    while True:
        # Получаем ввод пользователя
        user_input = input("Вы: ")
        
        if user_input.lower() in ['выход', 'exit', 'quit']:
            print("\nЗавершение работы...")
            break
        
        if not user_input.strip():
            continue
        
        try:
            # Отправляем сообщение и получаем ответ
            response = agent.send_message(user_input)
            print(f"\n🤖 Ассистент: {response}\n")
            
            # Показываем количество сообщений в истории
            print(f"📊 [Сообщений в диалоге: {agent.get_message_count()}]")
            print("─" * 80)
            
        except Exception as e:
            print(f"\n❌ Ошибка: {e}\n")
    
    # Показываем историю диалога
    print("\n" + "=" * 50)
    print("История диалога:")
    print("=" * 50)
    for msg in agent.get_conversation_history():
        role = msg["role"].upper()
        content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
        print(f"\n[{role}]: {content}")


if __name__ == "__main__":
    # Проверяем наличие API ключа
    if not os.getenv("API_KEY"):
        print("⚠️  ВНИМАНИЕ: Переменная окружения API_KEY не установлена!")
        print("\nДля работы программы необходимо установить API ключ:")
        print("1. Получите ключ на https://api.proxyapi.ru")
        print("2. Установите переменную окружения:")
        print("   - Windows: set API_KEY=your-api-key")
        print("   - Linux/Mac: export API_KEY=your-api-key")
        print("\nИли создайте файл .env с содержимым:")
        print("   API_KEY=your-api-key")
    else:
        # Запускаем пример
        simple_chat_example()

