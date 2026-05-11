from aiogram.utils.keyboard import ReplyKeyboardBuilder


def main_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="Аккаунт")
    builder.button(text="ASF")
    builder.button(text="Статистика")
    builder.button(text="Система")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def sys_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="Вимкнути ПК")
    builder.button(text="Повернутися на домашню сторінку")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def asf_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="Запустити ASF")
    builder.button(text="Статистика ASF")
    builder.button(text="Повернутися на домашню сторінку")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def acccount_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="Почати парсинг SteamDB")
    builder.button(text="Отримати список ігор в корзині")
    builder.button(text="Підтвердити оплату корзин")
    builder.button(text="Продати всі картки")
    builder.button(text="Перевірити переціненні картки")
    builder.button(text="Повернутися на домашню сторінку")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def stats_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="Дізнатись баланс аккаунтів")
    builder.button(text="Прибуток")
    builder.button(text="Повернутися на домашню сторінку")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)
