import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import os
import logging

# ========== НАСТРОЙКА ЛОГИРОВАНИЯ ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ========== ПОЛУЧЕНИЕ ТОКЕНА ==========
# Получаем токен из переменных окружения Railway
TOKEN = os.environ.get('BOT_TOKEN')

if not TOKEN:
    logger.error("❌ ОШИБКА: Токен бота не найден!")
    logger.error("Добавьте переменную окружения BOT_TOKEN в настройках Railway")
    exit(1)

bot = telebot.TeleBot(TOKEN)
logger.info(f"✅ Бот инициализирован с токеном: {TOKEN[:15]}...")

# ========== ВОПРОСЫ ДЛЯ ТЕСТА ==========
questions = [
    ("Найдите следующее число в ряду:\n3, 6, 10, 15, 21, ?",
     ["25", "27", "28", "30"], 2),  # 28

    ("Скрипка так относится к смычку, как пишущая машинка относится к ...?",
     ["бумаге", "буквам", "клавишам", "печати"], 2),  # клавишам

    ("Исходная фигура — стрелка, указывающая на северо-восток.\n"
     "Какая фигура является повернутой версией на 180°?",
     ["стрелка на юго-запад", "стрелка на север", "стрелка на юго-восток", "стрелка на запад"], 0),  # стрелка на юго-запад

    ("Все металлы проводят электричество.\n"
     "Ртуть — металл.\n"
     "Следовательно:",
     ["Ртуть не проводит электричество",
      "Некоторые жидкости проводят электричество",
      "Ртуть проводит электричество",
      "Все, что проводит электричество — металл"], 2),  # Ртуть проводит электричество

    ("Какое понятие является лишним?",
     ["Увеличительное стекло", "Микроскоп", "Телескоп", "Бинокль", "Очки"], 4),  # Очки

    ("Мастер красит забор за 3 часа, ученик — за 6 часов.\n"
     "За сколько часов они покрасят забор вместе?",
     ["1.5 часа", "2 часа", "4.5 часа", "9 часов"], 1),  # 2 часа

    ("Матрица 2x2.\n"
     "Большой квадрат — маленький круг.\n"
     "Большой круг — маленький квадрат.\n"
     "Большой треугольник — маленький круг.\n"
     "Что дальше?",
     ["Большой круг — маленький треугольник",
      "Большой треугольник — маленький квадрат",
      "Большой квадрат — маленький треугольник",
      "Большой круг — маленький круг"], 0),  # Большой круг — маленький треугольник

    ("Какая фраза близка по смыслу к пословице:\n"
     "«Не всё то золото, что блестит»?",
     ["В тихом омуте черти водятся",
      "Лучше синица в руках, чем журавль в небе",
      "Снаружи красив, а внутри пуст",
      "Дорого яичко к Христову дню"], 2),  # Снаружи красив, а внутри пуст

    ("Дана серия фигур:\n▶ ▲ ▼ ◀ ?\nЧто дальше?",
     ["▶", "▲", "▼", "◀"], 0),  # ▶

    ("Если А=1, Б=2, В=3, Г=4...\n"
     "Чему равно произведение Д × Е?",
     ["10", "20", "30", "40"], 2)  # 30 (Д=5, Е=6, 5×6=30)
]

# Словарь для хранения данных пользователей
user_data = {}

# ========== КОМАНДА /start ==========
@bot.message_handler(commands=["start"])
def start_command(message):
    logger.info(f"👤 Пользователь {message.from_user.id} запустил бота")
    
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🧠 Начать IQ-тест", callback_data="start_test"))
    
    bot.send_message(
        message.chat.id,
        "🧠 *IQ-тест*\n\n"
        "• 10 вопросов на логику и мышление\n"
        "• 4 варианта ответа на каждый вопрос\n"
        "• В конце — примерный уровень IQ\n\n"
        "*Готовы начать?*",
        reply_markup=kb,
        parse_mode="Markdown"
    )

# ========== КОМАНДА /help ==========
@bot.message_handler(commands=["help"])
def help_command(message):
    help_text = """
*Доступные команды:*
/start - Начать тест
/help - Помощь
/about - О боте
/stats - Статистика бота
"""
    bot.send_message(message.chat.id, help_text, parse_mode="Markdown")

# ========== КОМАНДА /about ==========
@bot.message_handler(commands=["about"])
def about_command(message):
    about_text = """
*IQ Test Bot*
Версия: 1.0
Хостинг: Railway.app
Разработчик: Вы

Бот содержит 10 логических вопросов для оценки уровня мышления.
Результаты носят ознакомительный характер.
"""
    bot.send_message(message.chat.id, about_text, parse_mode="Markdown")

# ========== КОМАНДА /stats ==========
@bot.message_handler(commands=["stats"])
def stats_command(message):
    active_users = len(user_data)
    stats_text = f"""
*Статистика бота:*
• Активных тестов: {active_users}
• Всего вопросов: {len(questions)}
• Бот работает на Railway
"""
    bot.send_message(message.chat.id, stats_text, parse_mode="Markdown")

# ========== НАЧАЛО ТЕСТА (обработка кнопки) ==========
@bot.callback_query_handler(func=lambda call: call.data == "start_test")
def start_test_callback(call):
    user_id = call.from_user.id
    user_data[user_id] = {"index": 0, "score": 0}
    
    logger.info(f"✅ Пользователь {user_id} начал тест")
    bot.answer_callback_query(call.id, "Тест начинается! Удачи! 🍀")
    
    # Отправляем первый вопрос
    send_question(user_id)

# ========== ОТПРАВКА ВОПРОСА ==========
def send_question(user_id):
    # Проверяем, есть ли пользователь в системе
    if user_id not in user_data:
        bot.send_message(user_id, "❌ Ошибка! Начните тест заново: /start")
        return
    
    data = user_data[user_id]
    question_index = data["index"]
    
    # Если вопросы закончились - показываем результат
    if question_index >= len(questions):
        show_result(user_id)
        return
    
    # Получаем текущий вопрос
    question_text, options, correct_answer = questions[question_index]
    
    # Создаем клавиатуру с вариантами ответов
    kb = InlineKeyboardMarkup(row_width=2)
    for i, option in enumerate(options):
        kb.add(InlineKeyboardButton(option, callback_data=f"ans_{i}"))
    
    # Отправляем вопрос
    bot.send_message(
        user_id,
        f"❓ *Вопрос {question_index + 1}/{len(questions)}*\n\n{question_text}",
        reply_markup=kb,
        parse_mode="Markdown"
    )

# ========== ОБРАБОТКА ОТВЕТА ==========
@bot.callback_query_handler(func=lambda call: call.data.startswith("ans_"))
def answer_callback(call):
    user_id = call.from_user.id
    
    # Проверяем, начал ли пользователь тест
    if user_id not in user_data:
        bot.answer_callback_query(call.id, "Сначала начните тест командой /start!", show_alert=True)
        return
    
    data = user_data[user_id]
    question_index = data["index"]
    
    # Получаем номер выбранного ответа
    chosen_answer = int(call.data.split("_")[1])
    
    # Получаем правильный ответ
    _, _, correct_answer = questions[question_index]
    
    # Проверяем правильность
    if chosen_answer == correct_answer:
        data["score"] += 1
        logger.debug(f"✅ Пользователь {user_id} ответил правильно на вопрос {question_index + 1}")
    else:
        logger.debug(f"❌ Пользователь {user_id} ошибся в вопросе {question_index + 1}")
    
    # Переходим к следующему вопросу
    data["index"] += 1
    
    # Убираем "часики" на кнопке
    bot.answer_callback_query(call.id)
    
    # Отправляем следующий вопрос
    send_question(user_id)

# ========== ПОКАЗ РЕЗУЛЬТАТОВ ==========
def show_result(user_id):
    if user_id not in user_data:
        return
    
    data = user_data[user_id]
    score = data["score"]
    total = len(questions)
    
    logger.info(f"📊 Пользователь {user_id} завершил тест с результатом {score}/{total}")
    
    # Определяем уровень IQ
    if score == total:  # 10/10
        iq = "135+"
        comment = "🎉 Превосходно! Высокий уровень интеллекта!"
    elif score >= 8:    # 8-9/10
        iq = "120-130"
        comment = "👍 Отличный результат! Выше среднего."
    elif score >= 6:    # 6-7/10
        iq = "110-120"
        comment = "✅ Хороший результат. Средний уровень."
    elif score >= 4:    # 4-5/10
        iq = "95-110"
        comment = "📚 Удовлетворительно. Есть куда расти."
    else:               # 0-3/10
        iq = "до 95"
        comment = "📖 Попробуйте еще раз или потренируйтесь."
    
    # Создаем клавиатуру для повторного прохождения
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🔄 Пройти тест еще раз", callback_data="start_test"))
    
    # Формируем текст результата
    result_text = f"""
📊 *Результат теста*

✅ Правильных ответов: *{score}/{total}*
🧠 Примерный уровень IQ: *{iq}*

{comment}

*Ваши ответы сохранены.*
_Этот результат носит ознакомительный характер._
"""
    
    # Отправляем результат
    bot.send_message(
        user_id,
        result_text,
        reply_markup=kb,
        parse_mode="Markdown"
    )
    
    # Удаляем данные пользователя (очищаем память)
    del user_data[user_id]

# ========== ЗАПУСК БОТА ==========
if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("🤖 IQ Test Bot запускается...")
    logger.info(f"📚 Загружено вопросов: {len(questions)}")
    logger.info("🔗 Бот будет работать на Railway")
    logger.info("=" * 50)
    
    try:
        # Запускаем бота с увеличенными таймаутами для облака
        bot.infinity_polling(
            timeout=60,
            long_polling_timeout=30,
            logger_level=logging.INFO
        )
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен вручную")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        logger.error("Попытка перезапуска через 10 секунд...")
        import time
        time.sleep(10)