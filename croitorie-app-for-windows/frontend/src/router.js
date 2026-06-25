import { createRouter, createWebHistory } from 'vue-router'
import PotrivireView from './views/PotrivireView.vue'
import BazaDeDateView from './views/BazaDeDateView.vue'

const routes = [
  { path: '/', name: 'potrivire', component: PotrivireView, meta: { title: 'Potrivire' } },
  { path: '/baza-de-date', name: 'baza', component: BazaDeDateView, meta: { title: 'Bază de date' } },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
