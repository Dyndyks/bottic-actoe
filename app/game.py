from aiogram import Router, F, types
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


router = Router()
user = ''
board = [' ' for _ in range(9)]

# функция создания доски
async def create_board() -> InlineKeyboardMarkup:
    """Создание инлайн-клавиатуры с текущим состоянием доски"""
    builder = InlineKeyboardBuilder()
    for i in range(9):
        
        text = board[i] if board[i] in ['❌', '⭕'] else ' '
        builder.add(InlineKeyboardButton(text=text, callback_data=f'cell_{i}'))
    builder.adjust(3)
    return builder.as_markup()

# функция сброса доски
def reset_board():
    """Полный сброс игрового поля"""
    global board
    board = [' ' for _ in range(9)]

def check_winner(b):
    """Проверка победителя"""
    # Проверка строк
    for i in range(0, 9, 3):
        if b[i] == b[i+1] == b[i+2] != ' ':
            return b[i]
    
    # Проверка столбцов
    for i in range(3):
        if b[i] == b[i+3] == b[i+6] != ' ':
            return b[i]
    
    # Проверка диагоналей
    if b[0] == b[4] == b[8] != ' ':
        return b[0]
    if b[2] == b[4] == b[6] != ' ':
        return b[2]
    
    # Проверка на ничью
    if ' ' not in b:
        return 'draw'
    
def get_bot_move():
    """Получение лучшего хода для бота с использованием Minimax"""
    best_score = -float('inf')
    best_move = None
    
    for i in range(9):
        if board[i] == ' ':
            board[i] = '⭕'
            score = minimax(board, 0, False)
            board[i] = ' '
            if score > best_score:
                best_score = score
                best_move = i
    
    return best_move

def minimax(b, depth, is_maximizing):
    """Реализация алгоритма Minimax"""
    result = check_winner(b)
    if result is not None:
        if result == '❌':
            return -10 + depth
        elif result == '⭕':
            return 10 - depth
        else:
            return 0
    
    if is_maximizing:
        best_score = -float('inf')
        for i in range(9):
            if b[i] == ' ':
                b[i] = '⭕'
                score = minimax(b, depth + 1, False)
                b[i] = ' '
                best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for i in range(9):
            if b[i] == ' ':
                b[i] = '❌'
                score = minimax(b, depth + 1, True)
                b[i] = ' '
                best_score = min(score, best_score)
        return best_score

@router.message(CommandStart())
async def cmd_start(message: Message):
    reset_board()  # Сбрасываем доску при старте
    await message.answer(text="Привет, я бот для игры в крестики-нолики")

@router.message(Command("game"))
async def cmd_game(message: Message):
    reset_board()  # Сбрасываем доску при начале новой игры
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='❌'), KeyboardButton(text='⭕')]
        ],
        resize_keyboard=True,
    )
    await message.answer(text='За кого будешь играть?', reply_markup=keyboard)

@router.message(F.text.in_(['❌', '⭕']))
async def choiceismade(message: Message):
    global user
    user = message.text
    reset_board()  # Сбрасываем доску при выборе стороны
    await message.answer(text='Выбор сделан, играем', reply_markup=types.ReplyKeyboardRemove())
    await message.answer(text='Игра началась', reply_markup=await create_board())

@router.callback_query(lambda c: c.data.startswith('cell_'))
async def process_callback(callback_query: CallbackQuery):
    cell_id = int(callback_query.data.split('_')[1])
    
    if board[cell_id] != ' ':
        await callback_query.answer("Эта клетка уже занята!")
        return
    
    # Ход игрока
    board[cell_id] = user
    
    # Проверка на победу игрока
    winner = check_winner(board)
    if winner == user:
        await callback_query.message.edit_text(
            "Вы победили! 🎉\nНажмите снова на поле куда хотите сходить",
            reply_markup=await create_board()
        )
        await callback_query.answer()
        reset_board()  # Сбрасываем доску после игры
        return
    elif winner == 'draw':
        await callback_query.message.edit_text(
            "Ничья! 🤝\nНажмите снова на поле куда хотите сходить",
            reply_markup=await create_board()
        )
        await callback_query.answer()
        reset_board()  # Сбрасываем доску после игры
        return
    
    # Ход бота
    bot_move = get_bot_move()
    if bot_move is not None:
        board[bot_move] = '⭕' if user == '❌' else '❌'
    
        # Проверка на победу бота
        winner = check_winner(board)
        if winner == board[bot_move]:
            await callback_query.message.edit_text(
                "Бот победил! 🤖\nНажмите снова на поле куда хотите сходить",
                reply_markup=await create_board()
            )
            await callback_query.answer()
            reset_board()  # Сбрасываем доску после игры
            return
        elif winner == 'draw':
            await callback_query.message.edit_text(
                "Ничья! 🤝\nНажмите снова на поле куда хотите сходить",
                reply_markup=await create_board()
            )
            await callback_query.answer()
            reset_board()  # Сбрасываем доску после игры
            return
    
    # Обновление доски
    await callback_query.message.edit_text(
        "Ваш ход:",
        reply_markup=await create_board()
    )
    await callback_query.answer()

