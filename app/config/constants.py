from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BotTexts:
    WELCOME: str = (
        "Привет! Я бот автомойки. Я помогу записаться на удобное время."
    )
    MAIN_MENU: str = "Выберите действие:"
    BOOKING_CANCELED: str = "Ок, отменено."
    UNKNOWN_ERROR: str = "Произошла ошибка. Попробуйте ещё раз чуть позже."
    NO_SLOTS: str = "На эту дату нет свободных слотов. Выберите другую дату."
    ENTER_PHONE: str = (
        "Введите номер телефона текстом или нажмите кнопку «Отправить контакт»."
    )
    INVALID_PHONE: str = "Неверный номер. Пример: +79991234567"
    CHOOSE_BODY_TYPE: str = "Выберите тип кузова:"
    CONFIRM: str = "Проверьте данные и подтвердите запись:"
    SUCCESS: str = (
        "✅ Запись создана!

"
        "{summary}

"
        "Чтобы отменить, откройте «Мои записи»."
    )
    NO_APPOINTMENTS: str = "У вас нет будущих записей."
    CANCELED_OK: str = "✅ Запись отменена, слот освобождён."
