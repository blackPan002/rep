import asyncio
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram import Bot,Dispatcher, F
from aiogram.types import ReplyKeyboardMarkup,KeyboardButton, InlineKeyboardButton,InlineKeyboardMarkup,CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State,StatesGroup

TOKEN='8322782866:AAGIVaPDeU_dU601ryIm2qJltWXBBVcIV5M'
bot=Bot(token=TOKEN)
dp=Dispatcher()

button1 = KeyboardButton(text="➕ Добавить расход")
button2 = KeyboardButton(text="📋 История")
button3 = KeyboardButton(text="📊 Статистика")
button4 = KeyboardButton(text="⚙️ Удалить категорию")

product1=InlineKeyboardButton(text="🍔 Еда",callback_data='🍔 Еда')
product2=InlineKeyboardButton(text="🚕 Транспорт",callback_data='🚕 Транспорт')
product3=InlineKeyboardButton(text="🏠 Дом",callback_data='🏠 Дом')
product4=InlineKeyboardButton(text="🎮 Развлечения",callback_data='🎮 Развлечения')
product5=InlineKeyboardButton(text="💊 Здоровье",callback_data='💊 Здоровье')
product6=InlineKeyboardButton(text="📦 Другое",callback_data='📦 Другое')

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [button1],
        [button2,button3],
        [button4]
    ],
    resize_keyboard=True
)

keyboard_1 = InlineKeyboardMarkup(
    inline_keyboard=[
        [product1,product2],
        [product3,product4],
        [product5,product6]
    ]
)

class ExpenseStates(StatesGroup):
    category = State()
    amount = State()
    delete = State()

tasks={}

def add_expenses(user_id,category, amount):
    if user_id not in tasks:
        tasks[user_id] = []
    
    tasks[user_id].append({
        'id': len(tasks[user_id])+1,
        'category': category,
        'trat': amount,
        'done': False
        }
    )
    

def total(user_id):
    lines=[]
    total_money=0
    user_tasks = tasks.get(user_id, [])
    for task in user_tasks:
        lines.append(f"{str(task['id'])}. {str(task['category'])} - {str(task['trat'])}")
        total_money+=task['trat']
    if len(lines)==0:
        return '''
📋 Пока история расходов пуста.
Добавьте первый расход.'''
    return "📋 История расходов\n\n" + "\n".join(lines) + f"\n\n💰 Всего: {total_money} ₽"


def statistics(user_id):
    user_tasks = tasks.get(user_id, [])

    if len(user_tasks) == 0:
        return "📊 Пока нет расходов для анализа."

    categories = {}
    total_money = 0

    for task in user_tasks:
        category = task["category"]
        amount = task["trat"]

        total_money += amount

        if category not in categories:
            categories[category] = 0

        categories[category] += amount

    text = "📊 Ваша статистика:\n\n"

    for category, amount in categories.items():
        text += f"{category}: {amount} ₽\n"

    text += f"\n💰 Всего потрачено: {total_money} ₽"

    return text

@dp.message(CommandStart())
async def strat(message: Message):
    await message.answer('''
👋 Добро пожаловать в Expense Tracker!

💰 Я помогу тебе легко контролировать личные финансы и всегда знать, куда уходят деньги.

С моей помощью ты можешь:

➕ Добавлять расходы — записывай каждую покупку за несколько секунд.

📋 Просматривать историю — смотри все свои расходы в удобном списке.

📊 Анализировать статистику — узнавай, на что тратишь больше всего.

⚙️ Настраивать категории и параметры — сделай бота удобным именно для себя.

Начни прямо сейчас — выбери действие с помощью кнопок ниже. 🚀''',reply_markup=keyboard)
    
@dp.message(F.text == '➕ Добавить расход')
async def add_expense(message: Message):
    await message.answer('''
Выберите категорию расхода: 
''',reply_markup=keyboard_1)

@dp.callback_query(F.data.in_([
        "🍔 Еда",
        "🚕 Транспорт",
        "🏠 Дом",
        "🎮 Развлечения",
        "💊 Здоровье",
        "📦 Другое"
]))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(f"Вы выбрали категорию: {callback.data}")
    category=callback.data
    await state.update_data(category=category)
    await callback.answer()
    await callback.message.answer('Введите сумму: ')
    await state.set_state(ExpenseStates.amount)
    await callback.answer()

@dp.message(ExpenseStates.amount)
async def get_amount(message:Message,state:FSMContext):
    if message.text.isdigit():
        try:
            amount = int(message.text)
        except ValueError:
            await message.answer("Введите корректную сумму!")
            return

        data = await state.get_data()

        add_expenses(
            message.from_user.id,
            data["category"],
            amount
        )

        await state.clear()

        await message.answer("✅ Расход добавлен!")

    else:
        await message.answer("Введите число!")



@dp.message(F.text == '📋 История')
async def show_history(message: Message):
    await message.answer(total(message.from_user.id))


@dp.message(F.text == '📊 Статистика')
async def show_statistics(message: Message):
    await message.answer(statistics(message.from_user.id))

@dp.message(F.text == '⚙️ Удалить категорию')
async def delet(message: Message,state: FSMContext):
    await state.set_state(ExpenseStates.delete)
    await message.answer(f"Введите номер расхода, который хотите удалить:\n\n"+
f"{total(message.from_user.id)}")

@dp.message(ExpenseStates.delete)
async def open_settings(message: Message,state: FSMContext):
    user_tasks = tasks.get(message.from_user.id, [])
    if message.text.isdigit():
        number=int(message.text)
        if 1<=number<=len(user_tasks):
            del user_tasks[number-1]
            for index,task in enumerate(user_tasks):
                task['id'] = index + 1
            await state.clear()
            await message.answer('✅ Расход удалён!')
        else:
            await message.answer(f"Ведите значение от {1} до {len(user_tasks)}")
    else:
        await message.answer('Ведите число!!!')


async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())