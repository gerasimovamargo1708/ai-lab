
import os
import json
import random
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv


# Завантажуємо змінні з файлу .env
load_dotenv()

# Отримуємо токен бота та ID сервера
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))

# Вказуємо сервер для реєстрації команд
GUILD = discord.Object(id=GUILD_ID)

# Вказуємо шляхи до файлів із даними
DATA_FILE = Path(__file__).parent / "data" / "character.json"
DIGEST_FILE = Path(__file__).parent / "data" / "digest.md"
CAPTIONS_FILE = Path(__file__).parent / "data" / "captions.json"
TEMPLATES_DIR = Path(__file__).parent.parent / "site" / "templates"
QUESTIONS_FILE = Path(__file__).parent / "data" / "questions.json"


# Створюємо бота зі стандартними інтенти
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


# Команда випадкового привітання
@bot.tree.command(
    name="hello",
    description="Привітання від Санаші",
    guild=GUILD
)
async def hello(interaction: discord.Interaction):
    # Читаємо дані персонажа
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        character = json.load(file)

    # Вибираємо випадкове привітання
    greeting = random.choice(character["greetings"])

    # Підставляємо ім'я користувача
    message = greeting.format(user=interaction.user.display_name)

    # Надсилаємо привітання
    await interaction.response.send_message(message)


# Команда показу дайджесту
@bot.tree.command(
    name="digest",
    description="Показати дайджест студії",
    guild=GUILD
)
async def digest(interaction: discord.Interaction):
    # Читаємо вступ із character.json
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        character = json.load(file)

    # Читаємо текст дайджесту
    with open(DIGEST_FILE, "r", encoding="utf-8") as file:
        digest_text = file.read()

    # Отримуємо вступ і обмежуємо довжину дайджесту
    intro = character["digest_intro"]
    digest_text = digest_text[:min(1800, 1998 - len(intro))]

    # Формуємо повідомлення з порожнім рядком між частинами
    message = f"{intro}\n\n{digest_text}"

    # Надсилаємо дайджест
    await interaction.response.send_message(message)


# Команда надсилає випадковий мем із підписом
@bot.tree.command(
    name="meme",
    description="Надіслати випадковий мем",
    guild=GUILD
)
async def meme(interaction: discord.Interaction):
    # Знаходимо доступні зображення у папці шаблонів
    image_paths = [
        TEMPLATES_DIR / filename
        for filename in os.listdir(TEMPLATES_DIR)
        if filename.lower().endswith((".jpg", ".jpeg", ".png"))
    ] if TEMPLATES_DIR.is_dir() else []

    # Якщо зображень немає, відповідаємо стандартною фразою
    if not image_paths:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            character = json.load(file)
        await interaction.response.send_message(character["unknown_reply"])
        return

    # Вибираємо випадкове зображення та підпис
    with open(CAPTIONS_FILE, "r", encoding="utf-8") as file:
        captions_data = json.load(file)
    captions = captions_data["captions"] if isinstance(captions_data, dict) else captions_data
    caption = random.choice(captions)
    image_path = random.choice(image_paths)

    # Надсилаємо картинку й підпис одним повідомленням
    await interaction.response.send_message(
        content=caption,
        file=discord.File(image_path, filename=image_path.name)
    )


# Кнопка з одним варіантом відповіді
class QuizButton(discord.ui.Button):
    def __init__(self, index, option):
        super().__init__(
            label=option,
            style=discord.ButtonStyle.primary,
            custom_id=f"quiz_option_{index}"
        )
        self.index = index

    async def callback(self, interaction: discord.Interaction):
        question = self.view.question
        is_correct = self.index == question["answer"]
        result = "✅ Правильно!" if is_correct else "❌ Неправильно."

        message = (
            f"{result}\n\n"
            f"Правильний варіант: **{question['options'][question['answer']]}**\n"
            f"Пояснення: {question['explanation']}\n"
            f"Джерело: {question['source']}"
        )

        await interaction.response.send_message(message, ephemeral=True)


# View показує чотири кнопки протягом п'яти хвилин
class QuizView(discord.ui.View):
    def __init__(self, question):
        super().__init__(timeout=300)
        self.question = question

        for index, option in enumerate(question["options"]):
            self.add_item(QuizButton(index, option))


# Команда надсилає випадкове запитання
@bot.tree.command(
    name="quiz",
    description="Відповісти на випадкове запитання",
    guild=GUILD
)
async def quiz(interaction: discord.Interaction):
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    question = random.choice(questions)
    view = QuizView(question)

    await interaction.response.send_message(
        f"**{question['question']}**",
        view=view
    )


# Синхронізуємо команди із сервером
@bot.event
async def setup_hook():
    await bot.tree.sync(guild=GUILD)


# Перевіряємо налаштування та запускаємо бота
if __name__ == "__main__":
    if not TOKEN:
        raise ValueError("У .env не знайдено DISCORD_TOKEN")

    if not GUILD_ID:
        raise ValueError("У .env не знайдено GUILD_ID")

    bot.run(TOKEN)
