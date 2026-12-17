<script setup lang="ts">
definePageMeta({ layout: 'default' })
useHead({ title: 'Ключ — есть проблема, есть решение' })

const auth = useAuthStore()
const cabinet = computed(() => (auth.isAuthenticated ? auth.homePath : '/auth/register'))
const ctaLabel = computed(() => (auth.isAuthenticated ? 'В кабинет' : 'Регистрация'))

const anchors = [
  { href: '#platform', label: 'Платформа' },
  { href: '#who', label: 'Для кого' },
  { href: '#key', label: 'Один ключ' },
  { href: '#process', label: 'Как это работает' },
]

const ticker = ['AI-проверка задачи', 'Проверенные навыки', 'Оплата за результат', 'Один ключ на одну задачу']

const modules = [
  { n: '01', icon: 'spark', label: 'AI-анализ' },
  { n: '02', icon: 'doc', label: 'Техзадание' },
  { n: '03', icon: 'search', label: 'Matching' },
  { n: '04', icon: 'chat', label: 'Пилот' },
  { n: '05', icon: 'keyline', label: 'Ключ' },
  { n: '06', icon: 'confirmed', label: 'Результат' },
]

const process = [
  { n: '01', icon: 'spark', title: 'Сформулируйте', text: 'AI превращает описание проблемы в задачу с результатом в цифрах.' },
  { n: '02', icon: 'search', title: 'Найдите совпадение', text: 'Подбор разработчиков с проверенным опытом по похожей боли.' },
  { n: '03', icon: 'chat', title: 'Договоритесь в чате', text: 'Обсудите детали с исполнителем, срок и цену — и начните работу.' },
  { n: '04', icon: 'check', title: 'Подтвердите эффект', text: 'Когда результат принят, исполнитель получает ключ на такие задачи.' },
]

// demo countdown on the key banner: 14 days from the moment the page opened
const keyDemoTo = new Date(Date.now() + 14 * 86400000 - 3 * 3600000).toISOString()

function forBusiness() {
  if (auth.isAuthenticated) return navigateTo(auth.homePath)
  auth.pendingRole = 'entrepreneur'
  navigateTo('/auth/register')
}

function forDevelopers() {
  if (auth.isAuthenticated) return navigateTo(auth.homePath)
  auth.pendingRole = 'developer'
  navigateTo('/auth/register')
}
</script>

<template>
  <div class="land">
    <!-- nav -->
    <header class="container land__navwrap">
      <div class="land__nav">
        <UiLogo pill />
        <nav class="land__links">
          <a v-for="a in anchors" :key="a.href" :href="a.href"><UiIcon name="plus" :size="14" /> {{ a.label }}</a>
        </nav>
        <div class="land__cta">
          <NuxtLink v-if="!auth.isAuthenticated" to="/auth/login" class="land__login">Вход</NuxtLink>
          <NuxtLink :to="cabinet" class="btn land__reg">{{ ctaLabel }} <UiIcon name="arrow" :size="16" class="arrow" /></NuxtLink>
        </div>
      </div>
    </header>

    <main class="container stack" style="gap: 14px">
      <!-- hero -->
      <section class="card card--hero land__hero">
        <div class="row row--between">
          <p class="eyebrow">AI-платформа «Ключ»</p>
          <p class="eyebrow">01 / Выберите свой путь</p>
        </div>
        <div class="land__hero-head">
          <h1 class="display land__title title-in">
            <span><span>Есть проблема.</span></span>
            <span><span class="accent">Есть решение.</span></span>
          </h1>
          <p class="lead land__hero-lead">
            Платформа соединяет компании с проверенными разработчиками — от точной задачи до результата, который можно проверить.
          </p>
        </div>

        <div class="land__paths">
          <button type="button" class="card card--dark card--hover land__path" @click="forBusiness">
            <div class="card__top">
              <p class="eyebrow">01 / Для бизнеса</p>
              <UiIcon name="files" :size="26" />
            </div>
            <h2 class="land__path-title">У меня есть<br />проблема</h2>
            <p class="muted">AI поможет описать задачу и найти проверенного исполнителя.</p>
            <span class="land__path-cta">Описать задачу <UiIcon name="arrow" :size="18" /></span>
          </button>

          <div class="land__match" aria-hidden="true">
            <span class="land__diamond" />
            <small>AI<br />подбор</small>
          </div>

          <button type="button" class="card card--blue card--hover land__path" @click="forDevelopers">
            <div class="card__top">
              <p class="eyebrow">02 / Для разработчиков</p>
              <UiIcon name="code" :size="26" />
            </div>
            <h2 class="land__path-title">У меня есть<br />решение</h2>
            <p class="muted">Подтвердите опыт и получайте подходящие бизнес-задачи.</p>
            <span class="land__path-cta">Показать экспертизу <UiIcon name="arrow" :size="18" /></span>
          </button>
        </div>

        <a href="#platform" class="caps land__down">Как работает платформа ↓</a>
      </section>

      <!-- ticker -->
      <div class="land__ticker" aria-hidden="true">
        <div class="land__ticker-track">
          <template v-for="k in 4" :key="k">
            <span v-for="t in ticker" :key="`${k}-${t}`">{{ t }} <b>+</b></span>
          </template>
        </div>
      </div>

      <!-- platform -->
      <section id="platform" class="card card--hero land__platform">
        <p v-reveal class="eyebrow">01 / Платформа</p>
        <div class="land__platform-grid">
          <h2 v-reveal class="display display--md">Не биржа.<br />Экосистема<br />результатов.</h2>
          <div v-reveal="2" class="land__platform-side">
            <p class="land__text">
              AI помогает описать задачу, сверить бюджет и сроки, подобрать проверенных исполнителей и проверить результат.
            </p>
            <div class="land__stats">
              <div>
                <span class="land__stat text-accent"><UiCountUp :value="92" />%</span>
                <p>средняя полнота AI-техзадания</p>
              </div>
              <div>
                <span class="land__stat"><UiCountUp :value="30" /></span>
                <p>дней действует ключ категории</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- who -->
      <section id="who" class="grid-2">
        <article v-reveal class="card card--dark card--hero land__who">
          <h2 class="display display--md">От проблемы<br />к работающему<br />решению.</h2>
          <div class="land__who-body">
            <ol class="land__steps">
              <li><b>01</b> Составьте ТЗ с AI</li>
              <li><b>02</b> Найдите проверенных разработчиков</li>
              <li><b>03</b> Измерьте эффект на пилоте</li>
            </ol>
            <div class="land__art land__art--dark">
              <UiIcon name="doc" :size="34" />
              <span class="land__bars"><i /><i /><i /></span>
            </div>
          </div>
          <button type="button" class="btn btn--light" @click="forBusiness">
            Я предприниматель <UiIcon name="arrow" :size="16" class="arrow" />
          </button>
        </article>
        <article v-reveal="2" class="card card--blue card--hero land__who">
          <h2 class="display display--md">Докажите<br />экспертизу<br />на деле.</h2>
          <div class="land__who-body">
            <ol class="land__steps land__steps--blue">
              <li><b>01</b> Подтвердите опыт проектами</li>
              <li><b>02</b> Получайте подходящие задачи</li>
              <li><b>03</b> Получайте ключи за успешные пилоты</li>
            </ol>
            <div class="land__art land__art--light">
              <span class="land__code">&lt;/&gt;</span>
              <span class="land__ok"><UiIcon name="check" :size="20" /></span>
            </div>
          </div>
          <button type="button" class="btn btn--light" @click="forDevelopers">
            Я разработчик <UiIcon name="arrow" :size="16" class="arrow" />
          </button>
        </article>
      </section>

      <!-- modules -->
      <section v-reveal class="card card--dark card--hero land__modules">
        <div>
          <p class="eyebrow">System / 05 modules</p>
          <h2 class="display display--md">Одна система.<br />Весь путь.</h2>
          <p class="lead" style="color: var(--on-dark-muted)">AI проверяет каждый этап: от описания задачи до результата.</p>
        </div>
        <div class="land__mods stagger">
          <div v-for="m in modules" :key="m.n" class="land__mod">
            <small>{{ m.n }}</small>
            <UiIcon :name="m.icon" :size="26" />
            <span class="caps">{{ m.label }}</span>
          </div>
        </div>
      </section>

      <!-- key -->
      <section id="key" v-reveal class="card card--blue card--hero land__key">
        <div class="land__keytile">
          <img class="land__keymark" src="/key-mark.png" alt="" />
          <span class="caps">K—0482</span>
        </div>
        <div>
          <h2 class="display display--md">Один ключ<br />на одну боль.</h2>
          <p class="lead" style="color: rgba(255, 255, 255, 0.85)">
            За принятый результат исполнитель получает ключ: 14 дней похожие задачи направляются ему. Ключ нельзя купить
            или передать — только заработать.
          </p>
        </div>
        <div class="land__timer">
          <p class="caps muted" style="margin: 0 0 6px">Осталось</p>
          <UiCountdown :to="keyDemoTo" />
        </div>
      </section>

      <!-- process -->
      <section id="process" class="card card--hero">
        <p v-reveal class="eyebrow">02 / Процесс</p>
        <h2 v-reveal class="display display--md" style="margin-bottom: 32px">От задачи<br />до результата.</h2>
        <div class="grid-4">
          <article v-for="(p, i) in process" :key="p.n" v-reveal="i + 1" class="card card--grey land__proc">
            <small class="caps muted">{{ p.n }}</small>
            <span class="text-accent"><UiIcon :name="p.icon" :size="24" /></span>
            <h3 class="h3">{{ p.title }}</h3>
            <p class="muted small" style="margin: 0">{{ p.text }}</p>
          </article>
        </div>
      </section>

      <!-- final cta -->
      <section v-reveal class="card card--dark card--hero land__final">
        <p class="eyebrow">Готовы начать?</p>
        <h2 class="display">Найдите ключ<br />к своей задаче.</h2>
        <NuxtLink :to="cabinet" class="btn" style="margin-top: 32px">
          {{ auth.isAuthenticated ? 'Открыть кабинет' : 'Создать профиль' }} <UiIcon name="arrow" :size="16" class="arrow" />
        </NuxtLink>
      </section>
    </main>

    <footer class="container">
      <div class="land__foot">
        <UiLogo />
        <p>AI-платформа измеримых<br />бизнес-результатов</p>
        <a href="#" class="caps">Наверх ↑</a>
        <span class="caps">© {{ new Date().getFullYear() }} / Краснодар</span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.land {
  /* Figma 1HfdlMktRebypGlxQPrj4D, frame «Главная»: SF Pro Expanded, tight display. */
  font-family: 'SF Pro Expanded', 'Manrope', system-ui, sans-serif;
}

.land :deep(.display),
.land .display {
  font-family: 'SF Pro Expanded', 'Manrope', system-ui, sans-serif;
  font-weight: 600;
  line-height: 0.92;
  letter-spacing: -0.045em;
}

.land .land__title {
  max-width: 1062px;
  font-size: 80.5px;
  line-height: 0.89;
  letter-spacing: -0.06em;
  color: #151515;
}

.land__who .display {
  font-size: clamp(32px, 3vw, 46px);
  overflow-wrap: break-word;
}

.land :deep(.big-num) {
  font-family: 'SF Pro Expanded', 'Manrope', system-ui, sans-serif;
  font-weight: 600;
  letter-spacing: -0.06em;
}

.land__navwrap {
  position: sticky;
  top: 0;
  z-index: 30;
  padding-top: 14px;
  padding-bottom: 10px;
  background: linear-gradient(var(--bg) 70%, transparent);
}

.land__nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 7px;
  border-radius: var(--pill);
  background: var(--dark);
  animation: rise 0.6s var(--ease) both;
}

.land__links {
  display: flex;
  gap: 4px;
}

.land__links a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-right: 1px solid var(--dark-3);
  color: #d6d6d8;
  font-size: 13px;
  transition: color 0.2s;
}

.land__links a:last-child {
  border-right: 0;
}

.land__links a:hover {
  color: #fff;
}

.land__links a :deep(svg) {
  padding: 2px;
  border: 1px solid currentColor;
  border-radius: 4px;
}

.land__cta {
  display: flex;
  flex: none;
  align-items: center;
  gap: 6px;
}

.land__login {
  padding: 0 16px;
  white-space: nowrap;
  color: #d6d6d8;
  font-size: 13px;
  font-weight: 700;
}

.land__login:hover {
  color: #fff;
}

.land__hero {
  padding-bottom: 24px;
}

.land__hero-head {
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(0, 0.7fr);
  align-items: end;
  gap: 32px;
  margin: 18px 0 40px;
}

.land__title {
  font-size: 80.5px;
}

.land__hero-lead {
  margin: 0;
}

.land__paths {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: stretch;
  gap: 14px;
}

.land__path {
  display: flex !important;
  flex-direction: column;
  min-height: 300px;
  padding: 26px;
}

.land__path-title {
  margin: auto 0 14px;
  font-family: var(--font-display);
  font-size: clamp(26px, 3vw, 40px);
  font-weight: 600;
  line-height: 1;
  letter-spacing: -0.06em;
}

.land__path .muted {
  margin: 0 0 24px;
  max-width: 340px;
}

.land__path-cta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 18px;
  border-top: 1px solid rgba(255, 255, 255, 0.35);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.land__path-cta :deep(svg) {
  transition: transform 0.35s var(--ease);
}

.land__path:hover .land__path-cta :deep(svg) {
  transform: translateX(6px);
}

.land__match {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  align-self: center;
  width: 70px;
  height: 190px;
  border: 1px solid var(--frame);
  border-radius: var(--pill);
  text-align: center;
}

.land__match small {
  font-size: 10px;
  font-weight: 800;
  line-height: 1.2;
  text-transform: uppercase;
}

.land__diamond {
  width: 18px;
  height: 18px;
  border: 2px solid var(--accent);
  border-radius: 3px;
  animation: spin-diamond 3.2s var(--ease) infinite;
}

.land__down {
  display: inline-block;
  margin-top: 24px;
  transition: color 0.2s;
}

.land__down:hover {
  color: var(--accent);
}

.land__ticker {
  overflow: hidden;
  border: 1px solid var(--frame);
  border-radius: var(--r-sm);
  background: var(--surface-3);
  padding: 20px 0;
}

.land__ticker-track {
  display: flex;
  width: max-content;
  animation: marquee 30s linear infinite;
}

.land__ticker-track span {
  display: inline-flex;
  align-items: center;
  gap: 48px;
  padding-right: 48px;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  white-space: nowrap;
}

.land__ticker-track b {
  font-size: 20px;
}

.land__platform {
  overflow: visible;
}

.land__platform-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  gap: 28px 40px;
  align-items: end;
}

.land__platform .display {
  font-size: clamp(34px, 3.6vw, 52px);
  overflow-wrap: break-word;
}

.land__platform-side {
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.land__text {
  margin: 0;
  font-size: clamp(16px, 1.4vw, 18px);
  line-height: 1.35;
  letter-spacing: -0.02em;
}

.land__stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px 28px;
}

.land__stat {
  display: block;
  font-family: 'SF Pro Expanded', 'Manrope', system-ui, sans-serif;
  font-size: clamp(40px, 4vw, 56px);
  font-weight: 600;
  line-height: 0.9;
  letter-spacing: -0.06em;
}

.land__stats p {
  max-width: 16ch;
  margin: 8px 0 0;
  color: var(--muted);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.25;
}

.land__who {
  display: flex;
  flex-direction: column;
  gap: 28px;
  min-height: 520px;
}

.land__who .btn {
  align-self: flex-start;
  margin-top: auto;
}

.land__who-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 150px;
  gap: 14px;
  align-items: center;
}

.land__steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.land__steps li {
  display: flex;
  gap: 10px;
  align-items: center;
  padding: 10px 14px;
  border-radius: 12px;
  background: var(--dark-2);
  font-size: 14px;
  font-weight: 600;
  transition: transform 0.3s var(--ease);
}

.land__steps li:hover {
  transform: translateX(6px);
}

.land__steps b {
  color: var(--on-dark-muted);
  font-size: 11px;
}

.land__steps--blue li {
  background: rgba(255, 255, 255, 0.14);
}

.land__steps--blue b {
  color: rgba(255, 255, 255, 0.75);
}

.land__art {
  display: grid;
  place-items: center;
  position: relative;
  height: 130px;
  border-radius: 16px;
  animation: float 5s ease-in-out infinite;
}

.land__art--dark {
  background: var(--dark-2);
  color: #9db8ff;
}

.land__art--light {
  background: #fff;
  color: var(--accent);
}

.land__bars {
  position: absolute;
  right: 18px;
  bottom: 18px;
  display: flex;
  align-items: flex-end;
  gap: 4px;
}

.land__bars i {
  width: 8px;
  background: var(--accent);
  border-radius: 2px;
  animation: grow 2.4s var(--ease) infinite alternate;
}

.land__bars i:nth-child(1) { height: 12px; }
.land__bars i:nth-child(2) { height: 22px; animation-delay: 0.3s; }
.land__bars i:nth-child(3) { height: 32px; animation-delay: 0.6s; }

.land__code {
  font-family: var(--font-display);
  font-size: 34px;
  font-weight: 600;
}

.land__ok {
  position: absolute;
  right: 14px;
  bottom: 14px;
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff;
}

.land__modules {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 24px;
  align-items: center;
}

.land__mods {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.land__mod {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  border-radius: 16px;
  background: var(--dark-2);
  transition:
    background-color 0.3s,
    transform 0.35s var(--ease);
}

.land__mod:hover {
  background: var(--accent);
  transform: translateY(-4px);
}

.land__mod small {
  color: var(--on-dark-muted);
  font-size: 11px;
  font-weight: 700;
}

.land__key {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr) 240px;
  gap: 28px;
  align-items: center;
}

.land__keytile {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 220px;
  padding: 12px 14px 16px;
  border-radius: 22px;
  background: var(--dark);
  color: var(--accent);
}

.land__keymark {
  width: 160px;
  height: 160px;
  object-fit: contain;
  align-self: center;
  animation: float 4s ease-in-out infinite;
  filter:
    drop-shadow(0 0 4px rgba(150, 210, 255, 0.5))
    drop-shadow(0 0 10px rgba(120, 196, 255, 0.28));
}

.land__keytile .caps {
  color: #fff;
}

.land__timer {
  padding: 22px;
  border-radius: 22px;
  background: #fff;
  color: var(--ink);
}

.land__proc {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 250px;
  transition:
    transform 0.35s var(--ease),
    background-color 0.3s;
}

.land__proc:hover {
  transform: translateY(-4px);
  background: var(--accent-soft);
}

.land__proc .h3 {
  margin-top: 8px;
}

.land__final .display {
  font-size: clamp(38px, 7vw, 96px);
}

.land__foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin: 14px 0 24px;
  padding: 18px 24px;
  border: 1px solid var(--frame);
  border-radius: var(--pill);
  background: #fff;
}

.land__foot p {
  margin: 0;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  line-height: 1.3;
  text-transform: uppercase;
}

@keyframes grow {
  to {
    transform: scaleY(1.35);
    transform-origin: bottom;
  }
}

@media (max-width: 1000px) {
  .land__links {
    display: none;
  }
  .land__key {
    grid-template-columns: minmax(0, 1fr);
  }
  .land__keytile {
    height: 160px;
    width: 200px;
  }
  .land__keymark {
    width: 108px;
    height: 108px;
  }
  .land__modules {
    grid-template-columns: minmax(0, 1fr);
  }
  .land__platform-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 600px) {
  .land__nav {
    padding: 5px;
  }
  .land__nav :deep(.logo--pill) {
    height: 40px;
  }
  .land__login {
    padding: 0 8px;
  }
  .land__reg {
    min-height: 40px;
    padding: 0 14px;
    font-size: 11px;
    letter-spacing: 0.03em;
  }
  .land__reg .arrow {
    display: none;
  }
}

@media (max-width: 760px) {
  .land .display {
    font-size: 40px;
  }
  .land__hero-head {
    grid-template-columns: minmax(0, 1fr);
  }
  .land__paths {
    grid-template-columns: minmax(0, 1fr);
  }
  .land__match {
    width: auto;
    height: 56px;
    flex-direction: row;
  }
  .land__who-body {
    grid-template-columns: minmax(0, 1fr);
  }
  .land__art {
    display: none;
  }
  .land__mods {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
