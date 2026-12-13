<script setup lang="ts">
/** Cabinet header from the Figma file: black capsule, white logo pill, nav pills (active = blue). */
import type { NavItem } from '~/types/ui'

const props = defineProps<{ items: NavItem[]; home: string }>()

const route = useRoute()
const auth = useAuthStore()
const balance = useBalanceStore()
const notifications = useNotificationsStore()
const toast = useToast()
const open = ref(false)
const menu = ref(false)
const topup = ref(false)
const custom = ref('')
const sums = [1000, 3000, 5000]

const balanceLabel = computed(() => `${balance.amount.toLocaleString('ru-RU')} ₽`)
const customRub = computed(() => {
  const n = Number(custom.value)
  return Number.isInteger(n) && n > 0 ? n : 0
})

watch(
  () => auth.user?.id,
  (id) => {
    if (id) balance.hydrate(id)
  },
  { immediate: true },
)

watch(menu, (openMenu) => {
  if (!openMenu) {
    topup.value = false
    custom.value = ''
  }
})

const notifyPath = computed(() => `${props.home}/notifications`)

function isActive(item: NavItem) {
  if (item.exact) return route.path === item.to
  return route.path === item.to || route.path.startsWith(`${item.to}/`)
}

watch(
  () => route.fullPath,
  () => {
    open.value = false
    menu.value = false
  },
)

function logout() {
  auth.logout()
  navigateTo('/')
}

function add(rub: number) {
  const id = auth.user?.id
  if (!id || rub <= 0) return
  balance.add(id, rub)
  topup.value = false
  custom.value = ''
  toast.ok(`Баланс пополнен на ${rub.toLocaleString('ru-RU')} ₽`)
}

function onCustomInput(event: Event) {
  custom.value = (event.target as HTMLInputElement).value.replace(/\D/g, '').slice(0, 9)
}

function addCustom() {
  add(customRub.value)
}
</script>

<template>
  <header class="nav-wrap container">
    <div class="nav">
      <UiLogo :to="home" pill />

      <nav class="nav__links" :class="{ 'is-open': open }" aria-label="Разделы кабинета">
        <NuxtLink
          v-for="item in items"
          :key="item.to"
          :to="item.to"
          class="nav__link"
          :class="{ 'is-active': isActive(item) }"
        >
          {{ item.label }}
          <span v-if="item.badge" class="nav__count">{{ item.badge }}</span>
        </NuxtLink>
      </nav>

      <div class="nav__right">
        <NuxtLink
          :to="notifyPath"
          class="nav__bell"
          :class="{ 'is-active': route.path === notifyPath, 'has-new': notifications.unread > 0 }"
          :aria-label="`Уведомления: ${notifications.unread} новых`"
        >
          <UiIcon name="bell" :size="17" />
          <Transition name="fade" mode="out-in">
            <span :key="notifications.unread">{{ notifications.unread }}</span>
          </Transition>
        </NuxtLink>

        <div class="nav__me">
          <button type="button" class="nav__avatar" :aria-expanded="menu" @click="menu = !menu">
            {{ auth.initials }} <span class="dot" />
          </button>
          <Transition name="fade">
            <div v-if="menu" class="nav__menu">
              <p class="nav__menu-name">{{ auth.displayName }}</p>
              <p class="nav__menu-mail">{{ auth.email }}</p>
              <div class="nav__balance">
                <p class="caps">Баланс</p>
                <p class="nav__balance-sum">{{ balanceLabel }}</p>
                <button type="button" class="btn btn--sm btn--block" @click="topup = !topup">Пополнить</button>
                <div v-if="topup" class="nav__topup">
                  <div class="nav__sums">
                    <button v-for="n in sums" :key="n" type="button" class="nav__sum" @click="add(n)">
                      {{ n.toLocaleString('ru-RU') }}
                    </button>
                  </div>
                  <form class="nav__custom" @submit.prevent="addCustom">
                    <input
                      :value="custom"
                      inputmode="numeric"
                      placeholder="Своя сумма"
                      autocomplete="off"
                      aria-label="Своя сумма"
                      @input="onCustomInput"
                    />
                    <button type="submit" class="nav__sum" :disabled="!customRub">ОК</button>
                  </form>
                </div>
              </div>
              <NuxtLink :to="`${home}/profile`" class="nav__menu-item"><UiIcon name="user" :size="16" /> Профиль</NuxtLink>
              <button type="button" class="nav__menu-item" @click="logout"><UiIcon name="logout" :size="16" /> Выйти</button>
            </div>
          </Transition>
        </div>

        <button type="button" class="nav__burger" :aria-expanded="open" aria-label="Меню" @click="open = !open">
          <UiIcon :name="open ? 'close' : 'grid'" :size="18" />
          <span v-if="!open && items.some((i) => i.badge)" class="nav__burger-dot" />
        </button>
      </div>
    </div>
  </header>
</template>

<style scoped>
.nav-wrap {
  position: sticky;
  top: 0;
  z-index: 40;
  padding-top: 14px;
  padding-bottom: 6px;
  background: linear-gradient(var(--bg) 70%, transparent);
}

.nav {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 62px;
  padding: 7px;
  border-radius: var(--pill);
  background: var(--dark);
  animation: rise 0.6s var(--ease) both;
}

.nav__links {
  display: flex;
  flex: 1;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px;
}

.nav__link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 14px;
  border-radius: var(--pill);
  background: var(--dark-2);
  color: #d6d6d8;
  font-size: 13px;
  font-weight: 600;
  transition:
    background-color 0.25s var(--ease),
    color 0.2s,
    transform 0.25s var(--ease);
}

.nav__link:hover {
  color: #fff;
  background: var(--dark-3);
}

.nav__link.is-active {
  background: var(--accent);
  color: #fff;
}

.nav__count {
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: 9px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
  line-height: 18px;
  text-align: center;
}

.nav__link.is-active .nav__count {
  background: #fff;
  color: var(--accent);
}

.nav__right {
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav__bell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 12px;
  border-radius: var(--pill);
  background: var(--dark-2);
  color: #d6d6d8;
  font-size: 13px;
  font-weight: 700;
  transition: background-color 0.25s;
}

.nav__bell.is-active,
.nav__bell:hover {
  background: var(--accent);
  color: #fff;
}

.nav__bell.has-new :deep(svg) {
  animation: ring 2.6s var(--ease) infinite;
  transform-origin: 50% 10%;
}

.nav__me {
  position: relative;
}

.nav__avatar {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 14px;
  border: 0;
  border-radius: var(--pill);
  background: var(--dark-2);
  color: #fff;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
}

.nav__avatar .dot {
  width: 5px;
  height: 5px;
  color: #7fa6ff;
}

.nav__menu {
  position: absolute;
  top: calc(100% + 10px);
  right: 0;
  width: 260px;
  padding: 10px;
  border: 1px solid var(--frame);
  border-radius: 18px;
  background: #fff;
  box-shadow: var(--shadow-lg);
}

.nav__balance {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 4px 0 8px;
  padding: 12px;
  border-radius: 14px;
  background: var(--surface-2);
}

.nav__balance .caps {
  margin: 0;
  color: var(--muted);
}

.nav__balance-sum {
  margin: 0;
  font-family: var(--font-display);
  font-size: 22px;
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.1;
}

.nav__topup {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.nav__sums {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
}

.nav__custom {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 6px;
}

.nav__custom input {
  min-width: 0;
  min-height: 32px;
  padding: 0 10px;
  border: 0;
  border-radius: 10px;
  background: #fff;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
}

.nav__custom input:focus {
  outline: 2px solid var(--accent);
  outline-offset: 0;
}

.nav__sum:disabled {
  opacity: 0.4;
  cursor: default;
}

.nav__sum {
  min-height: 32px;
  padding: 0 4px;
  border: 0;
  border-radius: 10px;
  background: #fff;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.nav__sum:hover {
  background: var(--accent-soft);
  color: var(--accent-ink);
}

.nav__menu-name {
  margin: 6px 10px 0;
  font-weight: 800;
}

.nav__menu-mail {
  margin: 0 10px 8px;
  color: var(--muted);
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav__menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  font-size: 14px;
  font-weight: 600;
  text-align: left;
  cursor: pointer;
}

.nav__menu-item:hover {
  background: var(--surface-2);
}

.nav__burger-dot {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 9px;
  height: 9px;
  border: 2px solid var(--dark);
  border-radius: 50%;
  background: var(--accent);
}

.nav__burger {
  position: relative;
  display: none;
  width: 40px;
  height: 40px;
  border: 0;
  border-radius: 50%;
  background: var(--dark-2);
  color: #fff;
  cursor: pointer;
  place-items: center;
}

@keyframes ring {
  0%,
  86%,
  100% {
    transform: rotate(0);
  }
  89% {
    transform: rotate(14deg);
  }
  93% {
    transform: rotate(-12deg);
  }
  96% {
    transform: rotate(6deg);
  }
}

@media (max-width: 1100px) {
  .nav__burger {
    display: grid;
  }
  .nav__right {
    margin-left: auto;
  }
  .nav__links {
    position: absolute;
    top: calc(100% + 8px);
    left: 0;
    right: 0;
    flex-direction: column;
    gap: 4px;
    padding: 10px;
    border-radius: 22px;
    background: var(--dark);
    box-shadow: var(--shadow-lg);
    opacity: 0;
    pointer-events: none;
    transform: translateY(-8px);
    transition:
      opacity 0.25s var(--ease),
      transform 0.3s var(--ease);
  }
  .nav__links.is-open {
    opacity: 1;
    pointer-events: auto;
    transform: none;
  }
  .nav__link {
    min-height: 44px;
    justify-content: flex-start;
  }
}
</style>
