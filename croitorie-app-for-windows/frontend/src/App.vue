<script setup>
import { RouterLink, RouterView } from 'vue-router'
import Icon from './components/Icon.vue'
import Logo from './components/Logo.vue'
import { theme, toggleTheme } from './theme.js'
import { backendOnline } from './connection.js'

// No polling: the offline banner is driven purely by real requests. The api
// wrapper sets backendOnline=false when a call fails with a network error and
// back to true on the next successful call.
function reloadPage() {
  window.location.reload()
}
</script>

<template>
  <header class="app-header">
    <div class="app-header__inner">
      <div class="app-brand">
        <Logo :size="36" />
        <span class="app-brand__text">
          <span class="app-brand__name">Croitor</span>
          <span class="app-brand__tag">Potrivire tipare</span>
        </span>
      </div>
      <nav class="app-nav">
        <RouterLink to="/"><Icon name="search" :size="18" /> Potrivire</RouterLink>
        <RouterLink to="/baza-de-date"><Icon name="database" :size="18" /> Bază de date</RouterLink>
      </nav>
      <div class="app-header__spacer"></div>
      <button
        class="theme-toggle"
        type="button"
        @click="toggleTheme"
        :title="theme === 'dark' ? 'Comută pe tema deschisă' : 'Comută pe tema închisă'"
        :aria-label="theme === 'dark' ? 'Temă deschisă' : 'Temă închisă'"
      >
        <Icon :name="theme === 'dark' ? 'light_mode' : 'dark_mode'" :size="20" />
      </button>
    </div>
  </header>
  <div v-if="!backendOnline" class="offline-banner" role="alert">
    <Icon name="cloud_off" :size="18" />
    <span>Aplicația nu este pornită. Verificați că este pornită, apoi reveniți pe această pagină.</span>
    <button class="btn btn--sm" type="button" @click="reloadPage">Reîncarcă</button>
  </div>
  <main class="app-main">
    <RouterView v-slot="{ Component }">
      <keep-alive>
        <component :is="Component" />
      </keep-alive>
    </RouterView>
  </main>
</template>
