# Text Agent - AI Chat Agent с Думающими Моделями

Мощный агент для работы с AI моделями с поддержкой диалогового режима, сохранением контекста и **думающих моделей** (Thinking Mode).

## 🎯 Возможности

- ✅ **Думающая модель Claude Sonnet 4.5** с визуализацией процесса размышлений
- ✅ Работа с OpenAI Chat Completions API (o4-mini и другие)
- ✅ Переключение между думающей и обычной моделью
- ✅ Сохранение контекста диалога
- ✅ Поддержка системных промптов
- ✅ Управление историей разговора
- ✅ Красивый интерактивный режим чата с эмодзи
- ✅ Визуализация размышлений модели в реальном времени

## 📦 Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Получите API ключ на [ProxyAPI](https://api.proxyapi.ru)

3. Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```

4. Укажите ваш API ключ в файле `.env`:
```
API_KEY=your-api-key-here
```

## 🚀 Использование

### Интерактивный режим

Запустите скрипт для интерактивного диалога:

```bash
python text_agent.py
```

При запуске вам будет предложено выбрать режим:
- **1. Думающая модель** (Claude Sonnet 4.5) - **ПО УМОЛЧАНИЮ** ✨
- 2. Обычная модель (OpenAI o4-mini)

### Использование в коде

#### Думающая модель (по умолчанию)

```python
from text_agent import ChatAgent

# Создаем агента с думающей моделью (по умолчанию)
agent = ChatAgent()

# Устанавливаем системный промпт
agent.set_system_prompt("Ты - полезный помощник программиста.")

# Отправляем сообщение
response = agent.send_message("Объясни как работает рекурсия")
print(response)

# При ответе вы увидите размышления модели:
# 💭 [РАЗМЫШЛЕНИЯ МОДЕЛИ]:
# First, I need to explain recursion clearly...
# ────────────────────────────────────────
# 🤖 Ассистент: Рекурсия - это...
```

#### Обычная модель OpenAI

```python
# Создаем агента с обычной моделью
agent = ChatAgent(use_thinking=False, model="o4-mini")

# Устанавливаем системный промпт
agent.set_system_prompt("Ты - полезный помощник программиста.")

# Отправляем сообщения
response1 = agent.send_message("Привет! Как тебя зовут?")
print(response1)

response2 = agent.send_message("А какая погода сегодня?")
print(response2)  # Модель помнит предыдущий контекст!

# Получаем историю
history = agent.get_conversation_history()
print(f"Всего сообщений: {agent.get_message_count()}")

# Очищаем историю
agent.clear_history()
```

## 📚 API класса ChatAgent

### Инициализация

```python
ChatAgent(
    api_key: Optional[str] = None,  # API ключ (по умолчанию из .env)
    model: str = "o4-mini",          # Модель для OpenAI (по умолчанию o4-mini)
    use_thinking: bool = True        # Использовать думающую модель (по умолчанию True)
)
```

### Методы

- `set_system_prompt(prompt: str)` - Установить системный промпт
- `send_message(message: str, max_tokens: Optional[int] = None, thinking_budget: int = 1500)` - Отправить сообщение и получить ответ
- `get_conversation_history()` - Получить историю диалога
- `clear_history(keep_system_prompt: bool = True)` - Очистить историю
- `get_message_count()` - Получить количество сообщений

## 💡 Примеры

### Простой чат-бот с думающей моделью

```python
agent = ChatAgent()  # По умолчанию думающая модель
agent.set_system_prompt("Ты - дружелюбный бот.")

while True:
    user_input = input("Вы: ")
    if user_input.lower() == "выход":
        break
    response = agent.send_message(user_input)
    print(f"Бот: {response}")
```

### Переключение между моделями

```python
# Думающая модель Claude (по умолчанию)
agent_thinking = ChatAgent(use_thinking=True)

# Обычная модель OpenAI
agent_normal = ChatAgent(use_thinking=False, model="o4-mini")
```

### Настройка параметров генерации

```python
# Для думающей модели - настройка бюджета размышлений
response = agent.send_message(
    "Решите эту сложную задачу", 
    thinking_budget=3000  # Больше токенов для размышлений
)

# Ограничение длины ответа
response = agent.send_message(
    "Объясни квантовую физику", 
    max_tokens=500
)
```

### Работа с размышлениями модели

При использовании думающей модели вы автоматически увидите процесс размышлений:

```python
agent = ChatAgent(use_thinking=True)
response = agent.send_message("Как работает блокчейн?")

# Вывод:
# 💭 [РАЗМЫШЛЕНИЯ МОДЕЛИ]:
# I need to explain blockchain in a clear and structured way...
# First, I should cover the basic concept...
# ────────────────────────────────────────
# 🤖 Ассистент: Блокчейн - это распределённая...
```

## 📋 Требования

- Python 3.7+
- openai>=1.0.0
- anthropic
- python-dotenv>=1.0.0

## ✨ Особенности

### Думающая модель (Claude Sonnet 4.5)

- **Визуализация размышлений**: Видите, как модель думает перед ответом
- **Более глубокий анализ**: Модель рассуждает перед тем как дать ответ
- **Настраиваемый бюджет**: Контролируйте глубину размышлений через `thinking_budget`

### Обычная модель (OpenAI)

- **Быстрые ответы**: Без дополнительных размышлений
- **Поддержка различных моделей**: o4-mini и другие модели OpenAI

## 🔧 Конфигурация

Создайте файл `.env`:
```env
API_KEY=your-api-key-here
```

## 🤝 Вклад

Пул-реквесты приветствуются! Для больших изменений сначала откройте issue для обсуждения.

## 📝 Лицензия

MIT

