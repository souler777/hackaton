"""Ready-to-run request examples for Swagger (dropdown «Examples» above each body).
IDs and accounts come from the demo seed (app/seed.py), so «Execute» works without edits."""

from typing import Any


def ex(summary: str, value: Any, description: str = "") -> dict:
    out = {"summary": summary, "value": value}
    if description:
        out["description"] = description
    return out


LOGIN = {
    "developer_maxim": ex("Разработчик Максим (ключ на боль, эксклюзивный заказ)", {"email": "maxim@example.com", "password": "demo1234"}),
    "developer_anna": ex("Разработчица Анна (видит закрытые ключом заказы)", {"email": "anna@example.com", "password": "demo1234"}),
    "developer_ilya": ex("Разработчик Илья (ключ на отток, пилот ждёт подтверждения)", {"email": "ilya@example.com", "password": "demo1234"}),
    "entrepreneur_demo": ex("Заказчик «Северная линия» (pilot-1 ждёт confirm)", {"email": "demo@example.com", "password": "demo1234"}),
    "entrepreneur_owner": ex("Заказчик «Продукт и сервис» (открытые заказы ленты)", {"email": "owner@example.com", "password": "demo1234"}),
}

REGISTER = {
    "entrepreneur": ex("Новый заказчик", {"email": "new.owner@example.com", "password": "secret123", "displayName": "ООО «Ромашка»"}),
    "developer": ex("Новый разработчик", {"email": "new.dev@example.com", "password": "secret123", "displayName": "Иван Петров"}),
    "weak": ex("Слабый пароль — 422", {"email": "weak@example.com", "password": "123456", "displayName": "Тест"}),
}

PROFILE_PATCH = {
    "entrepreneur": ex(
        "Заказчик: название компании и телефон",
        {"displayName": "Анна Соколова", "companyName": "ООО «Северная линия»", "phone": "+7 900 000-00-00"},
    ),
}

MAGIC_LINK = {
    "register": ex(
        "Регистрация по ссылке: впишите свою почту",
        {"email": "you@example.com", "displayName": "Иван Петров"},
        "Письмо придёт на указанный адрес. Код из письма — в POST /auth/magic-link/verify.",
    ),
}

MAGIC_VERIFY = {
    "token": ex("Код из письма", {"token": "вставьте-код-подтверждения-из-письма-сюда"}),
}

REFRESH = {"token": ex("refreshToken из ответа входа", {"refreshToken": "вставьте refreshToken"})}

ONBOARDING = {
    "developer": ex("Тип аккаунта: разработчик", {"role": "developer"}),
    "entrepreneur": ex("Тип аккаунта: работодатель", {"role": "entrepreneur"}),
    "developer_solo": ex("Разработчик-одиночка (роль + формат)", {"role": "developer", "workFormat": "solo"}),
    "entrepreneur_company": ex(
        "Работодатель-компания, подтверждено Госуслугами (мок)",
        {"role": "entrepreneur", "workFormat": "company", "companyVerified": True},
    ),
}

TASK_GOOD = {
    "title": "Авторазбор жалоб покупателей",
    "industry": "ритейл",
    "pain": "Операторы тратят 4 часа в день на ручную сортировку 900 жалоб в месяц",
    "constraints": "Без передачи персональных данных наружу, интеграция с amoCRM",
    "expectedResult": "Пилот 2 недели, бюджет до 120 тыс. ₽, на выходе классификатор и отчёт",
    "kpi": "accuracy ≥ 85% на 200 размеченных жалобах",
}

TASK_CREATE = {
    "good": ex("Хорошее ТЗ — пройдёт AI-проверку", TASK_GOOD),
    "forecast": ex(
        "Прогноз спроса (логистика)",
        {
            "title": "Прогноз спроса по SKU",
            "industry": "логистика",
            "pain": "Дефицит по 12% позиций и пересорт на складе",
            "constraints": "Данные — выгрузки 1С в Excel за 2 года",
            "expectedResult": "Пилот 3 недели, бюджет 180 тыс. ₽, прогноз на 2 категории",
            "kpi": "MAPE ≤ 15% на отложенной выборке за 30 дней",
        },
    ),
    "unrealistic": ex(
        "Плохое ТЗ — publish вернёт 400 task_unrealistic",
        {"title": "Внедрить ИИ для сотрудников", "industry": "hr", "pain": "", "constraints": "", "expectedResult": "как можно быстрее", "kpi": ""},
    ),
    "draft": ex("Пустой черновик для пошагового roadmap", {"title": "Новая задача"}),
}

TASK_PATCH = {
    "kpi": ex("Шаг roadmap «KPI»", {"kpi": "accuracy ≥ 90% на 300 размеченных жалобах"}),
    "conditions": ex("Шаг roadmap «Условия»", {"expectedResult": "Пилот 10 дней, бюджет 90 тыс. ₽, прототип + отчёт по KPI"}),
    "pain": ex("Шаг roadmap «Боли»", {"pain": "Бухгалтер вручную сверяет 300 накладных в неделю, 3 минуты на документ"}),
}

FREEZE = {"reason": ex("Пауза с причиной", {"reason": "Сузим задачу до одного филиала"})}

PROOF = {
    "project": ex("Проект", {"kind": "project", "title": "Классификатор обращений для сети магазинов", "note": "NLP, точность 87%, интеграция с amoCRM"}),
    "repo": ex("Репозиторий", {"kind": "repo", "title": "github.com/souler777/hackaton", "url": "https://github.com/souler777/hackaton", "note": "FastAPI + Nuxt, тесты"}),
    "certificate": ex("Сертификат", {"kind": "certificate", "title": "Сертификат по прогнозированию временных рядов", "note": "Курс, 2026"}),
}

DEVELOPER_PATCH = {"profile": ex("Имя и компания", {"name": "Максим Ветров", "company": "Студия внедрения"})}

ROLE_SWAP_CREATE = {
    "owner_anna": ex(
        "Под owner@example.com: рокировка с Анной по задаче task-quality",
        {"taskId": "task-quality", "developerId": "dev-2"},
    ),
}

ROLE_SWAP_SUBMIT = {
    "entrepreneur": ex(
        "Заказчик отвечает «как исполнитель» (под owner@example.com)",
        {
            "asRole": "entrepreneur_as_developer",
            "answers": [
                "Разметил бы 300 фото брака и посчитал долю пойманного брака детектором",
                "Начал бы с одной категории товаров, интеграцию с 1С отложил бы на второй этап",
            ],
        },
    ),
    "developer": ex(
        "Разработчик отвечает «как владелец бизнеса» (под anna@example.com)",
        {
            "asRole": "developer_as_entrepreneur",
            "answers": [
                "Брак замечают слишком поздно, это 7% возвратов поставок",
                "Приму пилот, если детектор ловит не меньше 85% брака на 300 фото",
            ],
        },
    ),
    "lazy": ex("Отписка — рокировка не пройдёт", {"asRole": "developer_as_entrepreneur", "answers": ["ок", "норм"]}),
}

PILOT_CREATE = {
    "from_chat": ex(
        "Начать работу с разработчиком из чата (под owner@example.com)",
        {"taskId": "task-quality", "developerId": "dev-2"},
    ),
}

CODE_REVIEW = {
    "repo": ex("Публичный репозиторий (ветка по умолчанию)", {"githubUrl": "https://github.com/souler777/hackaton", "consent": True}),
    "branch": ex("Конкретная ветка", {"githubUrl": "https://github.com/souler777/hackaton/tree/back", "consent": True}),
    "no_consent": ex("Без согласия — 400 consent_required", {"githubUrl": "https://github.com/souler777/hackaton", "consent": False}),
}

DEMO_REVIEW = {
    "good": ex(
        "Демо с цифрами по KPI (под demo@example.com)",
        {"pilotId": "pilot-1", "demoText": "Прогноз на 2 категории, MAPE 12,4% на отложенной выборке 30 дней. Дефицит снизился на 18%."},
    ),
    "url_only": ex("Только ссылка — AI её не открывает", {"pilotId": "pilot-1", "demoUrl": "https://example.com/demo"}),
}

DEMO_PREFLIGHT = {
    "draft": ex(
        "Проверка демо до отправки (под anna@example.com)",
        {"taskId": "task-quality", "demoText": "Детектор брака на 300 фото: поймано 87% брака, ложных срабатываний 4%."},
    ),
}

TASK_REWRITE = {
    "step": ex("Подсказки для шага «Результат и условия» (под demo@example.com)", {"taskId": "task-3", "fields": ["kpi", "expectedResult"]}),
    "all": ex("Все поля", {"taskId": "task-3"}),
}

TASK_ID_ENTREPRENEUR = {"task3": ex("Черновик HR-бота (под demo@example.com)", {"taskId": "task-3"})}
TASK_ID_DEVELOPER = {
    "quality": ex("Открытый заказ про контроль качества", {"taskId": "task-quality"}),
    "claims": ex("Заказ под ключом Максима", {"taskId": "task-claims"}),
}
PILOT_ID = {"pilot1": ex("Пилот прогноза остатков (под demo@example.com)", {"pilotId": "pilot-1"})}

TRANSLATE = {
    "tech": ex("Техника → бизнес", {"text": "Latency API 200 ms, accuracy модели 92% на тестовой выборке, uptime 99.9%", "direction": "tech_to_business"}),
    "business": ex("Бизнес → техника", {"text": "Хотим, чтобы клиенты не ждали ответа дольше минуты", "direction": "business_to_tech"}),
}

CHAT_CREATE = {
    "from_matches": ex(
        "Заказчик пишет разработчику из подборки (под owner@example.com)",
        {"taskId": "task-quality", "developerId": "dev-2"},
    ),
    "from_order": ex("Разработчик откликается на заказ (под anna@example.com)", {"taskId": "task-quality"}),
    "pilot1": ex("Чат по пилоту прогноза остатков (под demo@example.com, исполнитель — Илья)", {"pilotId": "pilot-1"}),
}

CHAT_MESSAGE = {
    "entrepreneur": ex(
        "Заказчик предлагает следующий шаг",
        {"text": "Результат пилота понравился. Готовы обсудить внедрение на все категории — когда удобно созвониться?"},
    ),
    "developer": ex(
        "Разработчик отвечает",
        {"text": "Спасибо! Могу завтра с 11 до 13. Для масштабирования понадобится выгрузка из 1С за весь ассортимент."},
    ),
}
