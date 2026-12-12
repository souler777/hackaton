"""Demo data for the hackathon. IDs match frontend/mocks/* (branch front) so the UI can switch to the API as is.

Accounts (password demo1234):
  entrepreneur  demo@example.com      ООО «Северная линия»  (task-1..3)
  entrepreneur  owner@example.com     ООО «Продукт и сервис» (order feed tasks)
  developer     maxim@example.com     dev-1 Максим Ветров — holds key-claims (exclusive-you)
  developer     anna@example.com      dev-2 Анна Котова
  developer     ilya@example.com      dev-3 Илья Орлов — holds key-churn (locked-by-other for the rest)
"""

from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app import models as m
from app.core import clock
from app.core.security import hash_password
from app.services import expertise
from app.services.ai import MockAi

PASSWORD = "demo1234"


async def seed_if_empty(maker: async_sessionmaker[AsyncSession]) -> bool:
    async with maker() as session:
        if (await session.execute(select(func.count(m.User.id)))).scalar_one():
            return False
        await _seed(session)
        await session.commit()
        return True


async def _seed(session: AsyncSession) -> None:
    now = clock.now()
    days = lambda n: now - timedelta(days=n)  # noqa: E731
    pw = hash_password(PASSWORD)

    def user(uid, email, name, role, fmt="company", verified=True):
        return m.User(id=uid, email=email, password_hash=pw, display_name=name, role=role, work_format=fmt, company_verified=verified)

    ent1 = user("u-ent-1", "demo@example.com", "ООО «Северная линия»", "entrepreneur")
    ent2 = user("u-ent-2", "owner@example.com", "ООО «Продукт и сервис»", "entrepreneur")
    users = [
        ent1,
        ent2,
        user("u-dev-1", "maxim@example.com", "Максим Ветров", "developer", "company", True),
        user("u-dev-2", "anna@example.com", "Анна Котова", "developer", "company", True),
        user("u-dev-3", "ilya@example.com", "Илья Орлов", "developer", "solo", False),
    ]
    session.add_all(users)
    await session.flush()
    session.add_all([
        m.DeveloperProfile(id="dev-1", user_id="u-dev-1", name="Максим Ветров", company="Студия внедрения"),
        m.DeveloperProfile(id="dev-2", user_id="u-dev-2", name="Анна Котова", company="Northline"),
        m.DeveloperProfile(id="dev-3", user_id="u-dev-3", name="Илья Орлов"),
    ])
    session.add_all([
        m.Proof(id="proof-1", developer_id="dev-1", kind="project", title="Снижение простоя линии на 20%",
                note="Пилот на производстве, классификатор остановок"),
        m.Proof(id="proof-2", developer_id="dev-1", kind="repo", title="github.com/maxim/line-kpi",
                url="https://github.com/souler777/hackaton", note="Репозиторий с разметкой простоев"),
        m.Proof(id="proof-3", developer_id="dev-1", kind="certificate", title="Сертификат по интеграции LLM",
                note="Практикум, 2025: ассистенты и RAG"),
        m.Proof(id="proof-4", developer_id="dev-1", kind="project", title="Автоматизация обработки заявок в CRM",
                note="Классификация и маршрутизация обращений, интеграция с Битрикс24"),
        m.Proof(id="proof-anna", developer_id="dev-2", kind="project", title="Прогноз оттока для подписки",
                note="Удержание за 30 дней, классификация клиентов по риску"),
        m.Proof(id="proof-anna-2", developer_id="dev-2", kind="repo", title="NLP-разбор отзывов",
                url="https://github.com/souler777/hackaton", note="Тональность и темы отзывов, BERT"),
        m.Proof(id="proof-ilya", developer_id="dev-3", kind="project", title="Прогноз спроса для дистрибьютора",
                note="Прогноз остатков по SKU, сезонность"),
    ])

    def task(tid, owner, title, industry, pain, constraints, conditions, kpi, status, pain_id=None, published=None, flags=None, unrealistic=False):
        t = m.Task(
            id=tid, entrepreneur_id=owner.id, title=title, industry=industry, pain=pain, constraints=constraints,
            expected_result=conditions, kpi=kpi, status=status, pain_id=pain_id, ai_flags=flags or [], unrealistic=unrealistic,
        )
        if published is not None:
            t.published_at = days(published)
            t.expires_at = days(published) + timedelta(days=21)
        return t

    session.add_all([
        # ООО «Северная линия» — matches frontend/mocks/tasks.ts
        task("task-1", ent1, "Авторазбор претензий клиентов", "ритейл", "Операторы тратят 4 часа в день на ручной разбор жалоб в поддержке",
             "1 неделя, без доступа к ПДн, интеграция с CRM", "Пилот 2 недели, бюджет до 120 тыс. ₽, черновик классификатора обращений",
             "accuracy ≥ 80% на 50 размеченных кейсах", "in_pilot", "pain-claims-retail", published=5, flags=["уточните объём истории обращений"]),
        task("task-2", ent1, "Прогноз остатков на складе", "логистика", "Пересорт и дефицит по SKU: 12% заказов без товара",
             "бюджет до 150 тыс., данные в Excel", "Пилот 3 недели, бюджет 150 тыс. ₽, прогноз на 2 категории",
             "MAPE ≤ 15% на тестовой выборке 30 дней", "in_pilot", "pain-stock-logistics", published=9),
        task("task-3", ent1, "Черновик ТЗ: чат-бот для HR", "hr", "Очередь вопросов новичков к HR", "", "", "", "draft",
             flags=["не задан KPI", "нет ограничений"], unrealistic=True),
        # ООО «Продукт и сервис» — the order feed from frontend/mocks/orders.ts
        task("task-downtime", ent2, "Сократить простой оборудования на 20%", "производство", "Линия встаёт, причину ищут вручную по 3 часа",
             "Данные MES за 6 месяцев, без остановки линии", "Пилот 1 день, бесплатно, отчёт по причинам простоев",
             "простой линии −20% за 2 недели после внедрения", "published", published=1),
        task("task-quality", ent2, "Автоматизировать контроль качества поставок", "логистика", "Брак замечают слишком поздно: 7% возвратов",
             "Фото с приёмки, интеграция с 1С", "Пилот 2 недели, бюджет 180 тыс. ₽, прототип детектора брака",
             "доля пойманного брака ≥ 85% на 300 фото", "published", published=2),
        task("task-churn-old", ent2, "Ранний сигнал оттока подписчиков", "подписки", "Подписка уходит без раннего сигнала",
             "Данные биллинга", "Пилот 2 недели, бюджет 200 тыс. ₽", "recall ≥ 70% на 30 днях истории", "done", "pain-churn", published=20),
        task("task-churn", ent2, "Прогнозировать отток клиентов за 30 дней", "подписки", "Подписка уходит без раннего сигнала",
             "Данные биллинга и поддержки", "Пилот 3 недели, бюджет 240 тыс. ₽", "recall ≥ 75% на 30 днях истории", "published", "pain-churn", published=1),
        task("task-claims-old", ent2, "Автоматизация обработки заявок", "сервис", "Заявки разбирают вручную, ответ через 2 дня",
             "Интеграция с Битрикс24", "Пилот 2 недели, бюджет 150 тыс. ₽", "время обработки −40% за 2 недели", "done", "pain-claims", published=25),
        task("task-claims", ent2, "Автоматизация обработки заявок: второй филиал", "сервис", "Заявки разбирают вручную",
             "Интеграция с Битрикс24", "Пилот 18 дней, бюджет по договорённости", "время обработки −35% за 3 недели", "published", "pain-claims", published=1),
    ])
    await session.flush()

    session.add_all([
        m.RoleSwap(id="swap-1", task_id="task-2", developer_id="dev-3", entrepreneur_id="u-ent-1", status="passed",
                   entrepreneur_answers=["Проверил бы MAPE на 30 днях отложенной выборки", "Начал бы с двух категорий с наибольшим дефицитом"],
                   developer_answers=["Дефицит SKU стоит нам 12% заказов", "Я бы принял пилот, если MAPE не выше 15%"]),
        m.RoleSwap(id="swap-2", task_id="task-1", developer_id="dev-1", entrepreneur_id="u-ent-1", status="passed",
                   entrepreneur_answers=["Разметил бы 50 жалоб и считал accuracy классификатора", "Интеграцию с CRM отложил бы на второй этап"],
                   developer_answers=["Операторы теряют 4 часа в день на разбор жалоб", "Приму, если accuracy на 50 кейсах не ниже 80%"]),
        m.RoleSwap(id="swap-old-1", task_id="task-claims-old", developer_id="dev-1", entrepreneur_id="u-ent-2", status="passed"),
        m.RoleSwap(id="swap-old-3", task_id="task-churn-old", developer_id="dev-3", entrepreneur_id="u-ent-2", status="passed"),
    ])
    await session.flush()
    session.add_all([
        m.Pilot(id="pilot-1", task_id="task-2", developer_id="dev-3", role_swap_id="swap-1",
                kpi="MAPE ≤ 15% на тестовой выборке 30 дней", status="awaiting_confirm", created_at=days(8), submitted_at=days(1)),
        m.Pilot(id="pilot-2", task_id="task-1", developer_id="dev-1", role_swap_id="swap-2",
                kpi="accuracy ≥ 80% на 50 размеченных кейсах", status="active", created_at=days(3)),
        m.Pilot(id="pilot-old-1", task_id="task-claims-old", developer_id="dev-1", role_swap_id="swap-old-1",
                kpi="время обработки −40% за 2 недели", status="confirmed", created_at=days(20), closed_at=days(6)),
        m.Pilot(id="pilot-old-3", task_id="task-churn-old", developer_id="dev-3", role_swap_id="swap-old-3",
                kpi="recall ≥ 70% на 30 днях истории", status="confirmed", created_at=days(16), closed_at=days(2)),
    ])
    await session.flush()
    session.add_all([
        m.Key(id="key-claims", pain_id="pain-claims", pain_label="Автоматизация обработки заявок", industry="сервис",
              holder_developer_id="dev-1", pilot_id="pilot-old-1", granted_at=days(6), expires_at=days(6) + timedelta(days=14),
              confirmed_effect="−43% времени обработки", last_order_touch_at=days(1)),
        m.Key(id="key-churn", pain_id="pain-churn", pain_label="Прогнозировать отток клиентов за 30 дней", industry="подписки",
              holder_developer_id="dev-3", pilot_id="pilot-old-3", granted_at=days(2), expires_at=days(2) + timedelta(days=14),
              confirmed_effect="Ранний сигнал оттока, recall 74%", last_order_touch_at=days(2)),
        m.Key(id="key-old", pain_id="pain-receipts", pain_label="Ручной разбор чеков", industry="ритейл",
              holder_developer_id="dev-1", granted_at=days(70), expires_at=days(56), confirmed_effect="Пилот не подтвердили",
              revoked=True, revoked_at=days(60), revoked_reason="kpi_failed"),
    ])
    session.add_all([
        m.Notification(user_id="u-dev-1", type="order_match", text="Совпадение по заказу «Сократить простой оборудования на 20%».", created_at=days(0)),
        m.Notification(user_id="u-dev-1", type="key_granted", text="Ключ на «Автоматизация обработки заявок» активен ещё 8 дней.", created_at=days(1)),
        m.Notification(user_id="u-ent-1", type="pilot_awaiting_confirm", text="Исполнитель отправил результат пилота «Прогноз остатков на складе». Проверьте KPI и подтвердите.", created_at=days(1)),
        m.Notification(user_id="u-dev-3", type="key_granted", text="Ключ на боль «Прогнозировать отток клиентов за 30 дней» выдан на 14 дней.", created_at=days(2)),
    ])
    await session.flush()

    mock = MockAi()
    for dev_id in ("dev-1", "dev-2", "dev-3"):
        profile = (
            await session.execute(select(m.DeveloperProfile).where(m.DeveloperProfile.id == dev_id))
        ).scalars().first()
        await session.refresh(profile, ["proofs", "categories"])
        await expertise.recompute(session, profile, ai=mock)
