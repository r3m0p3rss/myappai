import asyncio
import requests # Нужна эта библиотека (pip install requests)
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Твои токены
TELEGRAM_TOKEN = "8731532845:AAESGlwWf7LRKQBNnQmOVs8HbdztK5JpDTw"
OPENROUTER_KEY = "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"

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

def ask_openrouter(text):
    # Прямой HTTP запрос без лишних библиотек
    url = "https://openrouter.ai"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "mistralai/mistral-7b-instruct:free",
        "messages": [{"role": "user", "content": text}]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=20)
        # Если пришел не JSON, а каша (как у тебя на скрине), мы это увидим
        if response.status_code != 200:
            return f"Ошибка сервера ({response.status_code})"
        
        json_data = response.json()
        if "choices" in json_data:
            return json_data["choices"][0]["message"]["content"]
        else:
            return f"API ответило странно: {str(json_data)[:100]}"
    except Exception as e:
        return f"Ошибка сети: {str(e)}"

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("✅ Бот ожил! Пиши вопрос.")

@dp.message()
async def handle(message: types.Message):
    await bot.send_chat_action(message.chat.id, "typing")
    # Выполняем тяжелый запрос в фоне
    loop = asyncio.get_event_loop()
    answer = await loop.run_in_executor(None, ask_openrouter, message.text)
    await message.answer(answer)

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен! Пиши в телегу.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
