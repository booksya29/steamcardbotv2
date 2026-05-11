from aiogram.types import Message


async def acc_in_use(message: Message, self):
    await message.answer(
        text=f"❌Аккаунт {self.login} зараз виконує іншу функцію.. Закриваю доступ.."
    )
    return
