<script setup lang="ts">
definePageMeta({ layout: false })

const auth = useAuthStore()

const modules = [
  { n: '01', label: 'AI-АНАЛИЗ', icon: '' },
  { n: '02', label: 'ТЕХЗАДАНИЕ', icon: '/figma-icons/file-text.svg' },
  { n: '03', label: 'MATCHING', icon: '/figma-icons/scan-search.svg' },
  { n: '04', label: 'ПИЛОТ', icon: '/figma-icons/rocket.svg' },
  { n: '05', label: 'КЛЮЧ', icon: '/figma-icons/key.svg' },
  { n: '06', label: 'РЕЗУЛЬТАТ', icon: '/figma-icons/circle-check.svg' },
] as const

const process = [
  { n: '01', title: 'Сформулируйте', text: 'AI превращает описание проблемы в ТЗ.', icon: '' },
  { n: '02', title: 'Найдите совпадение', text: 'AI подбирает разработчиков с проверенным опытом.', icon: '/figma-icons/scan2.svg' },
  { n: '03', title: 'Запустите пилот', text: 'Согласуйте план, сроки и KPI.', icon: '/figma-icons/rocket2.svg' },
  { n: '04', title: 'Подтвердите эффект', text: 'За успешный пилот разработчик получает ключ категории.', icon: '/figma-icons/clipboard.svg' },
] as const

onMounted(() => {
  if (auth.isAuthenticated && auth.onboardingDone) {
    navigateTo(auth.homePath)
  }
})
</script>

<template>
  <div class="landing-v2">
    <header class="lv2-header">
      <NuxtLink class="logo" to="/" aria-label="Ключ — на главную">
        <img src="/figma-icons/logo-mark.svg" alt="" width="20" height="20" />
        КЛЮЧ
      </NuxtLink>
      <nav>
        <a href="#platform">Платформа</a>
        <a href="#roles">Для кого</a>
        <a href="#key">Один ключ</a>
        <a href="#process">Как это работает</a>
      </nav>
      <NuxtLink class="register" to="/auth/register">РЕГИСТРАЦИЯ →</NuxtLink>
    </header>

    <main class="lv2-main">
      <section id="platform" class="lv2-hero">
        <p class="lv2-kicker">AI-ПЛАТФОРМА «КЛЮЧ»</p>
        <div class="lv2-hero-top">
          <h1>
            Есть проблема.<br />
            <span class="blue">Есть решение.</span>
          </h1>
          <p>«Ключ» соединяет бизнес с проверенными разработчиками: от ТЗ до пилота с KPI.</p>
        </div>

        <div class="lv2-roles">
          <NuxtLink class="lv2-role business" to="/auth/register?role=entrepreneur">
            <div class="lv2-role-head">
              <span>01 / ДЛЯ БИЗНЕСА</span>
              <img src="/figma-icons/building.svg" alt="" />
            </div>
            <h2>У меня есть<br />проблема</h2>
            <p>AI поможет описать задачу и найти проверенного исполнителя.</p>
            <span class="lv2-role-cta">
              ОПИСАТЬ ЗАДАЧУ
              <img src="/figma-icons/arrow-right.svg" alt="" />
            </span>
          </NuxtLink>

          <div class="lv2-match" aria-hidden="true">
            <i class="diamond" />
            <span>AI<br />MATCH</span>
          </div>

          <NuxtLink class="lv2-role dev" to="/auth/register?role=developer">
            <div class="lv2-role-head">
              <span>02 / ДЛЯ РАЗРАБОТЧИКОВ</span>
              <img src="/figma-icons/code-xml.svg" alt="" />
            </div>
            <h2>У меня есть<br />решение</h2>
            <p>Подтвердите опыт и получайте подходящие задачи.</p>
            <span class="lv2-role-cta">
              ПОКАЗАТЬ ЭКСПЕРТИЗУ
              <img src="/figma-icons/arrow-right.svg" alt="" />
            </span>
          </NuxtLink>
        </div>

        <a class="lv2-how" href="#process">КАК РАБОТАЕТ ПЛАТФОРМА ↓</a>
      </section>

      <section class="lv2-ticker" aria-label="Возможности платформы">
        <span>AI-АНАЛИЗ ТЗ</span>
        <span>+</span>
        <span>ПРОВЕРЕННЫЕ КОМПЕТЕНЦИИ</span>
        <span>+</span>
        <span>ПИЛОТЫ С KPI</span>
        <span>+</span>
        <span>ONE KEY PER PAIN™</span>
      </section>

      <section class="lv2-about">
        <div>
          <p class="lv2-kicker">01 / ПЛАТФОРМА</p>
          <h2>Не биржа.<br />Экосистема<br />результатов.</h2>
        </div>
        <div class="lv2-about-copy">
          <p>
            AI помогает составить ТЗ, сверить бюджет и сроки, подобрать проверенных специалистов и
            провести пилот с KPI.
          </p>
          <div class="lv2-stats">
            <div>
              <b>92%</b>
              <span>средняя полнота<br />AI-техзадания</span>
            </div>
            <div>
              <b>30</b>
              <span>дней действует<br />ключ категории</span>
            </div>
          </div>
        </div>
      </section>

      <section id="roles" class="lv2-scenarios">
        <article class="lv2-scenario business">
          <h2>От проблемы<br />к работающему<br />решению.</h2>
          <div class="lv2-steps">
            <div><span>01</span> Составьте ТЗ с AI</div>
            <div><span>02</span> Найдите проверенных разработчиков</div>
            <div><span>03</span> Измерьте эффект на пилоте</div>
          </div>
          <NuxtLink class="lv2-pill" to="/auth/register?role=entrepreneur">Я ПРЕДПРИНИМАТЕЛЬ →</NuxtLink>
        </article>
        <article class="lv2-scenario dev">
          <h2>Докажите<br />экспертизу<br />на деле.</h2>
          <div class="lv2-steps">
            <div><span>01</span> Подтвердите опыт проектами</div>
            <div><span>02</span> Получайте подходящие задачи</div>
            <div><span>03</span> Получайте ключи за успешные пилоты</div>
          </div>
          <NuxtLink class="lv2-pill" to="/auth/register?role=developer">Я РАЗРАБОТЧИК →</NuxtLink>
        </article>
      </section>

      <section class="lv2-system">
        <div>
          <p class="muted">SYSTEM / 06 MODULES</p>
          <h2>Одна система.<br />Весь путь.</h2>
          <p>AI проверяет каждый этап: от описания задачи до результата.</p>
        </div>
        <div class="lv2-modules">
          <article v-for="m in modules" :key="m.n">
            <span class="n">{{ m.n }}</span>
            <i v-if="!m.icon" class="diamond" />
            <img v-else :src="m.icon" alt="" />
            <b>{{ m.label }}</b>
          </article>
        </div>
      </section>

      <section id="key" class="lv2-keyband">
        <div class="lv2-key-card">
          <img src="/figma-icons/key-lg.svg" alt="" />
          <span>K—0482</span>
        </div>
        <div>
          <h2>Один ключ<br />на одну боль.</h2>
          <p>
            За успешный пилот разработчик получает эксклюзивный ключ: 30 дней похожие задачи
            направляются ему.
          </p>
        </div>
        <div class="lv2-timer">
          <div class="label">ОСТАЛОСЬ</div>
          <b>18</b>
          <div class="label">ДНЕЙ</div>
          <div class="clock">06:42:18</div>
        </div>
      </section>

      <section id="process" class="lv2-process">
        <p class="lv2-kicker">02 / ПРОЦЕСС</p>
        <h2>От задачи<br />до результата.</h2>
        <div class="lv2-process-grid">
          <article v-for="step in process" :key="step.n">
            <span class="n">{{ step.n }}</span>
            <i v-if="!step.icon" class="diamond" />
            <img v-else :src="step.icon" alt="" />
            <h3>{{ step.title }}</h3>
            <p>{{ step.text }}</p>
          </article>
        </div>
      </section>

      <section class="lv2-final">
        <p class="muted">ГОТОВЫ НАЧАТЬ?</p>
        <h2>Найдите ключ<br />к своей задаче.</h2>
        <NuxtLink class="lv2-pill" to="/auth/register">СОЗДАТЬ ПРОФИЛЬ →</NuxtLink>
      </section>

      <footer class="lv2-footer">
        <span class="brand">◆ КЛЮЧ</span>
        <span>AI-ПЛАТФОРМА ИЗМЕРИМЫХ<br />БИЗНЕС-РЕЗУЛЬТАТОВ</span>
        <a href="#platform">НАВЕРХ ↑ · © 2025 / МОСКВА</a>
      </footer>
    </main>
  </div>
</template>
