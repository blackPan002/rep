import asyncio

from aiogram.fsm.state import State,StatesGroup
from aiogram import Bot,Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

TOKEN='8322782866:AAGIVaPDeU_dU601ryIm2qJltWXBBVcIV5M'
bot = Bot(token=TOKEN)
dp=Dispatcher()



tasks={}


class TaskStates(StatesGroup):
    
    adding_title= State()
    deleting_task = State()

def add_total(user_id, title):
    if user_id not in tasks:
        tasks[user_id] = []

    tasks[user_id].append(
        {
            'id': len(tasks[user_id]) + 1,
            'title': title,
            'done': False
        }
    )

def total(user_id):
    lines=[]
    user_tasks = tasks.get(user_id, [])
    for task in user_tasks:
        lines.append(f"{str(task['id'])}. {task['title']}")
    if len(lines)==0:
        return 'Нету задач'
    return '\n'.join(lines)
    

@dp.message(Command('start'))
async def command_strat(message: Message):
    await message.answer('''
==================== 
     TODO APP 
==================== 
1. Показать задачи - /list
2. Добавить задачу - /add
3. Удалить задачу - /delete
''')

@dp.message(Command('add'),)
async def adding_list(message:Message, state: FSMContext):
    await state.set_state(TaskStates.adding_title)
    await message.answer('Введите название задачи')

@dp.message(TaskStates.adding_title)
async def add_title(message: Message,state: FSMContext):
    add_total(message.from_user.id,message.text)
    await state.clear()
    await message.answer('Задача добавлена!!!')
    

@dp.message(Command('delete'))
async def delete_number(message: Message,state: FSMContext):
    await state.set_state(TaskStates.deleting_task)
    await message.answer(f'''Ведите номер задачи для удаления: 
{total()}''')

@dp.message(TaskStates.deleting_task)
async def delet_title(message: Message,state: FSMContext):
    if message.text.isdigit():
        number=int(message.text)
        if 1<=number<=len(tasks):
            del tasks[number-1]
            for index,task in enumerate(tasks):
                task['id'] = index + 1
            await state.clear()
            await message.answer('Задача удалена!!!')
        else:
            await message.answer(f"Ведите значение от {1} до {len(tasks)}")
    else:
        await message.answer('Ведите число!!!')


@dp.message(Command('list'))
async def todolist(message: Message):
    user_id= message.from_user.id
    await message.answer(total(message.from_user.id))

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())