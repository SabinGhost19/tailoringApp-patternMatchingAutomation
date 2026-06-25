import { ref } from 'vue'

const STORAGE_KEY = 'croitor-theme'
export const theme = ref('light')

function systemPreference() {
  return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light'
}

export function applyTheme(value) {
  theme.value = value
  document.documentElement.dataset.theme = value
  try {
    localStorage.setItem(STORAGE_KEY, value)
  } catch (e) {
    /* ignore storage errors */
  }
}

export function initTheme() {
  let stored = null
  try {
    stored = localStorage.getItem(STORAGE_KEY)
  } catch (e) {
    /* ignore */
  }
  applyTheme(stored || systemPreference())
}

export function toggleTheme() {
  applyTheme(theme.value === 'dark' ? 'light' : 'dark')
}
