import { createRouter, createWebHistory } from 'vue-router'
import AppShell from './AppShell.vue'
import { menuPages } from './menuPages'

const routes = [
  { path: '/', name: 'home', component: AppShell },
  ...Object.entries(menuPages).map(([name, page]) => ({
    path: page.path,
    name,
    component: AppShell,
  })),
  { path: '/:pathMatch(.*)*', name: 'notFound', component: AppShell },
]

export default createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})
