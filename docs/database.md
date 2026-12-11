# Структура базы данных (PostgreSQL)

## Основные сущности

- **users** — все пользователи (бизнес, исполнители, молодые специалисты, наставники)
- **companies** — компании-заказчики
- **executor_profiles** — профили исполнителей с навыками, отраслями и репутацией
- **tasks** — задачи от бизнеса (включая микрозадачи)
- **diagnostic_sessions** — сессии AI-диагноста (условно)
- **pilots** — пилоты в песочнице
- **escrow** — удержание средств до подтверждения результата
- **confirmed_cases** — подтверждённые кейсы (основа репутации)
- **reputation_events** — события, влияющие на репутацию
- **learning_modules** + **user_learning_progress** — микрообучение

## Полная схема

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

CREATE TYPE user_role AS ENUM ('business', 'executor', 'young_executor', 'mentor', 'admin');
CREATE TYPE company_size AS ENUM ('micro', 'small', 'medium', 'large');
CREATE TYPE task_status AS ENUM ('draft', 'open', 'matching', 'pilot', 'completed', 'cancelled');
CREATE TYPE pilot_status AS ENUM ('pending', 'in_progress', 'awaiting_confirmation', 'confirmed', 'failed', 'disputed');
CREATE TYPE escrow_status AS ENUM ('created', 'funded', 'released', 'refunded', 'disputed');
CREATE TYPE reputation_event AS ENUM ('pilot_confirmed', 'kpi_achieved', 'mentorship', 'dispute_lost');

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,
    full_name       TEXT,
    role            user_role NOT NULL,
    phone           TEXT,
    telegram        TEXT,
    avatar_url      TEXT,
    is_verified     BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE companies (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            TEXT NOT NULL,
    inn             TEXT UNIQUE,
    industry        TEXT,
    size            company_size,
    description     TEXT,
    website         TEXT,
    owner_id        UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE executor_profiles (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    headline            TEXT,
    bio                 TEXT,
    skills              TEXT[],
    industries          TEXT[],
    hourly_rate         INTEGER,
    is_young            BOOLEAN DEFAULT FALSE,
    mentor_id           UUID REFERENCES users(id),
    reputation_score    INTEGER DEFAULT 0,
    completed_pilots    INTEGER DEFAULT 0,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE tasks (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id      UUID REFERENCES companies(id),
    title           TEXT NOT NULL,
    description     TEXT,
    industry        TEXT,
    required_skills TEXT[],
    budget_min      INTEGER,
    budget_max      INTEGER,
    status          task_status DEFAULT 'draft',
    is_micro        BOOLEAN DEFAULT FALSE,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE diagnostic_sessions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id),
    company_id      UUID REFERENCES companies(id),
    answers         JSONB,
    generated_task  TEXT,
    suggested_executors UUID[],
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE pilots (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id         UUID REFERENCES tasks(id),
    executor_id     UUID REFERENCES users(id),
    mentor_id       UUID REFERENCES users(id),
    status          pilot_status DEFAULT 'pending',
    kpi_description TEXT,
    kpi_target      JSONB,
    kpi_result      JSONB,
    start_date      DATE,
    end_date        DATE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE escrow (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pilot_id        UUID UNIQUE REFERENCES pilots(id),
    amount          INTEGER NOT NULL,
    status          escrow_status DEFAULT 'created',
    funded_at       TIMESTAMPTZ,
    released_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE confirmed_cases (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pilot_id        UUID UNIQUE REFERENCES pilots(id),
    executor_id     UUID REFERENCES users(id),
    title           TEXT,
    industry        TEXT,
    skills_used     TEXT[],
    kpi_achieved    BOOLEAN,
    result_summary  TEXT,
    is_public       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE reputation_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    executor_id     UUID REFERENCES users(id),
    event_type      reputation_event,
    points          INTEGER,
    related_pilot_id UUID REFERENCES pilots(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE learning_modules (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title           TEXT NOT NULL,
    content         TEXT,
    industry        TEXT,
    related_skills  TEXT[],
    duration_min    INTEGER,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE user_learning_progress (
    user_id         UUID REFERENCES users(id),
    module_id       UUID REFERENCES learning_modules(id),
    completed       BOOLEAN DEFAULT FALSE,
    completed_at    TIMESTAMPTZ,
    PRIMARY KEY (user_id, module_id)
);

-- Индексы для матчинга
CREATE INDEX idx_executor_skills ON executor_profiles USING GIN (skills);
CREATE INDEX idx_executor_industries ON executor_profiles USING GIN (industries);
CREATE INDEX idx_tasks_industry ON tasks (industry);
CREATE INDEX idx_confirmed_cases_executor ON confirmed_cases (executor_id);
CREATE INDEX idx_reputation_executor ON reputation_events (executor_id);
```

## Ключевые связи

- Репутация исполнителя = сумма `reputation_events` + количество `confirmed_cases`
- Пилот связан с эскроу 1:1
- Подтверждённый кейс создаётся только после успешного пилота
- Молодые специалисты имеют `mentor_id` и флаг `is_young`
