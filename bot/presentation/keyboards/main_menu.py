from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from bot.localization.translator import Translator


def build_main_menu_keyboard(translator: Translator) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=translator.get("buttons.add_task"))],
            [
                KeyboardButton(text=translator.get("buttons.today_summary")),
                KeyboardButton(text=translator.get("buttons.weather_currency")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.send_email")),
                KeyboardButton(text=translator.get("buttons.change_email")),
            ],
            [KeyboardButton(text=translator.get("buttons.business_project"))],
        ],
        resize_keyboard=True,
    )


def build_cancel_keyboard(translator: Translator) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=translator.get("buttons.cancel"))]],
        resize_keyboard=True,
    )


def build_task_duration_keyboard(translator: Translator) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=translator.get("buttons.time_15m")),
                KeyboardButton(text=translator.get("buttons.time_30m")),
                KeyboardButton(text=translator.get("buttons.time_45m")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.time_1h")),
                KeyboardButton(text=translator.get("buttons.time_2h")),
                KeyboardButton(text=translator.get("buttons.time_3h")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.time_4h")),
                KeyboardButton(text=translator.get("buttons.time_5h")),
                KeyboardButton(text=translator.get("buttons.time_6h")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.time_7h")),
                KeyboardButton(text=translator.get("buttons.time_8h")),
                KeyboardButton(text=translator.get("buttons.cancel")),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder=translator.get("messages.select_time_placeholder"),
    )


def build_task_title_keyboard(
    translator: Translator,
    recent_titles: list[str],
) -> ReplyKeyboardMarkup:
    cancel_btn = KeyboardButton(text=translator.get("buttons.cancel"))
    titles = recent_titles[:7]
    count = len(titles)

    if count == 0:
        rows = [[cancel_btn]]
    elif count <= 3:
        rows = [[KeyboardButton(text=title)] for title in titles]
        rows.append([cancel_btn])
    elif count == 4:
        rows = [
            [KeyboardButton(text=titles[0])],
            [KeyboardButton(text=titles[1])],
            [KeyboardButton(text=titles[2]), KeyboardButton(text=titles[3])],
            [cancel_btn],
        ]
    elif count == 5:
        rows = [
            [KeyboardButton(text=titles[0])],
            [KeyboardButton(text=titles[1])],
            [KeyboardButton(text=titles[2]), KeyboardButton(text=titles[3])],
            [KeyboardButton(text=titles[4]), cancel_btn],
        ]
    elif count == 6:
        rows = [
            [KeyboardButton(text=titles[0])],
            [KeyboardButton(text=titles[1]), KeyboardButton(text=titles[2])],
            [KeyboardButton(text=titles[3]), KeyboardButton(text=titles[4])],
            [KeyboardButton(text=titles[5]), cancel_btn],
        ]
    else:
        rows = [
            [KeyboardButton(text=titles[0]), KeyboardButton(text=titles[1])],
            [KeyboardButton(text=titles[2]), KeyboardButton(text=titles[3])],
            [KeyboardButton(text=titles[4]), KeyboardButton(text=titles[5])],
            [KeyboardButton(text=titles[6]), cancel_btn],
        ]

    return ReplyKeyboardMarkup(
        keyboard=rows,
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def build_lead_budget_keyboard(translator: Translator) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=translator.get("buttons.budget_s")),
                KeyboardButton(text=translator.get("buttons.budget_m")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.budget_l")),
                KeyboardButton(text=translator.get("buttons.budget_xl")),
            ],
            [
                KeyboardButton(text=translator.get("buttons.budget_discuss")),
                KeyboardButton(text=translator.get("buttons.cancel")),
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
