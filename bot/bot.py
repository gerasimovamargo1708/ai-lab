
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
try:
    GUILD_ID = int(os.getenv("GUILD_ID", "0"))
except ValueError:
    GUILD_ID = 0

# Вказуємо сервер для реєстрації команд
GUILD = discord.Object(id=GUILD_ID)

# Вказуємо шляхи до файлів із даними
DATA_FILE = Path(__file__).parent / "data" / "character.json"
DIGEST_FILE = Path(__file__).parent / "data" / "digest.md"
CAPTIONS_FILE = Path(__file__).parent / "data" / "captions.json"
TEMPLATES_DIR = Path(__file__).parent.parent / "site" / "templates"
QUESTIONS_FILE = Path(__file__).parent / "data" / "questions.json"
WIFI_JOKES_FILE = Path(__file__).parent / "data" / "wifi-jokes.json"
EIGHT_BALL_FILE = Path(__file__).parent / "data" / "8ball.json"


# Створюємо бота зі стандартними інтенти
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


# Безпечно читаємо JSON із файлу даних
def load_json(path, fallback):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return fallback


# Команда випадкового привітання
@bot.tree.command(
    name="hello",
    description="Привітання від Санаші",
    guild=GUILD
)
async def hello(interaction: discord.Interaction):
    # Читаємо дані персонажа
    character = load_json(DATA_FILE, {})
    greetings = character.get("greetings", []) if isinstance(character, dict) else []

    # Вибираємо випадкове привітання
    if not isinstance(greetings, list) or not greetings or not all(
        isinstance(greeting, str) for greeting in greetings
    ):
        await interaction.response.send_message(
            "Ой, не можу знайти дані. Якось так, мур мяв",
            allowed_mentions=discord.AllowedMentions.none()
        )
        return
    greeting = random.choice(greetings)

    # Підставляємо ім'я користувача
    message = greeting.format(user=interaction.user.display_name)

    # Надсилаємо привітання
    await interaction.response.send_message(
        message, allowed_mentions=discord.AllowedMentions.none()
    )


# Команда показу дайджесту
@bot.tree.command(
    name="digest",
    description="Показати дайджест студії",
    guild=GUILD
)
async def digest(interaction: discord.Interaction):
    # Читаємо вступ із character.json
    character = load_json(DATA_FILE, {})

    # Читаємо текст дайджесту
    try:
        with open(DIGEST_FILE, "r", encoding="utf-8") as file:
            digest_text = file.read()
    except OSError:
        digest_text = ""

    # Отримуємо вступ і обмежуємо довжину дайджесту
    intro = character.get("digest_intro", "Мур-мур!") if isinstance(character, dict) else "Мур-мур!"
    if not isinstance(intro, str):
        intro = "Мур-мур!"
    if not digest_text.strip():
        await interaction.response.send_message(
            "Ой, не можу знайти дані. Якось так, мур мяв",
            allowed_mentions=discord.AllowedMentions.none()
        )
        return
    digest_text = digest_text[:min(1800, 1998 - len(intro))]

    # Формуємо повідомлення з порожнім рядком між частинами
    message = f"{intro}\n\n{digest_text}"

    # Надсилаємо дайджест
    await interaction.response.send_message(
        message, allowed_mentions=discord.AllowedMentions.none()
    )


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
        character = load_json(DATA_FILE, {})
        reply = (
            character.get(
                "unknown_reply",
                "Ой, не можу знайти дані. Якось так, мур мяв"
            )
            if isinstance(character, dict)
            else "Ой, не можу знайти дані. Якось так, мур мяв"
        )
        await interaction.response.send_message(
            reply, allowed_mentions=discord.AllowedMentions.none()
        )
        return

    # Вибираємо випадкове зображення та підпис
    captions_data = load_json(CAPTIONS_FILE, [])
    captions = captions_data.get("captions", []) if isinstance(captions_data, dict) else captions_data
    if not isinstance(captions, list) or not captions or not all(
        isinstance(caption, str) for caption in captions
    ):
        await interaction.response.send_message(
            "Ой, не можу знайти дані. Якось так, мур мяв",
            allowed_mentions=discord.AllowedMentions.none()
        )
        return
    caption = random.choice(captions)
    image_path = random.choice(image_paths)

    # Надсилаємо картинку й підпис одним повідомленням
    await interaction.response.send_message(
        content=caption,
        file=discord.File(image_path, filename=image_path.name),
        allowed_mentions=discord.AllowedMentions.none()
    )


# Команда випадкового жарту про Wi-Fi
@bot.tree.command(
    name="wifi",
    description="Розповісти випадковий жарт про Wi-Fi",
    guild=GUILD
)
async def wifi(interaction: discord.Interaction):
    # Читаємо жарти з файлу даних
    jokes = load_json(WIFI_JOKES_FILE, [])
    character = load_json(DATA_FILE, {})
    intro = character.get("wifi_intro", "") if isinstance(character, dict) else ""

    # Вибираємо жарт або готуємо відповідь, якщо даних немає
    if isinstance(jokes, list) and jokes and all(isinstance(joke, str) for joke in jokes):
        message = f"{intro}{random.choice(jokes)} Якось так, мур мяв"
    else:
        message = "Ой, не можу знайти дані. Якось так, мур мяв"

    # Надсилаємо відповідь без згадок користувачів
    await interaction.response.send_message(
        message,
        allowed_mentions=discord.AllowedMentions.none()
    )


# Команда випадкової відповіді магічної кулі
@bot.tree.command(
    name="8ball",
    description="Запитати магічну кулю",
    guild=GUILD
)
async def eight_ball(interaction: discord.Interaction):
    # Читаємо відповіді магічної кулі
    answers = load_json(EIGHT_BALL_FILE, [])
    character = load_json(DATA_FILE, {})
    character_name = character.get("name", "Санаша") if isinstance(character, dict) else "Санаша"

    # Вибираємо відповідь або повідомляємо, якщо даних немає
    if isinstance(answers, list) and answers and all(
        isinstance(answer, str) for answer in answers
    ):
        message = f"{character_name} каже: {random.choice(answers)} Якось так, мур мяв"
    else:
        message = "Ой, не можу знайти дані. Якось так, мур мяв"

    # Надсилаємо відповідь без згадок користувачів
    await interaction.response.send_message(
        message,
        allowed_mentions=discord.AllowedMentions.none()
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

        await interaction.response.send_message(
            message,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )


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
    questions = load_json(QUESTIONS_FILE, [])
    if not isinstance(questions, list) or not questions:
        await interaction.response.send_message(
            "Ой, не можу знайти дані. Якось так, мур мяв",
            allowed_mentions=discord.AllowedMentions.none()
        )
        return

    question = random.choice(questions)
    if (
        not isinstance(question, dict)
        or not isinstance(question.get("question"), str)
        or not isinstance(question.get("options"), list)
        or not question["options"]
        or not isinstance(question.get("answer"), int)
        or not 0 <= question["answer"] < len(question["options"])
        or not isinstance(question.get("explanation"), str)
        or not isinstance(question.get("source"), str)
    ):
        await interaction.response.send_message(
            "Ой, не можу знайти дані. Якось так, мур мяв",
            allowed_mentions=discord.AllowedMentions.none()
        )
        return

    view = QuizView(question)

    await interaction.response.send_message(
        f"**{question['question']}**",
        view=view,
        allowed_mentions=discord.AllowedMentions.none()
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
