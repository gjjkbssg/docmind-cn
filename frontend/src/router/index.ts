import { createRouter, createWebHistory } from 'vue-router'

import DocumentsView from '../views/DocumentsView.vue'
import AskView from '../views/AskView.vue'
import SettingsView from '../views/SettingsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/documents' },
    { path: '/documents', component: DocumentsView },
    { path: '/ask', component: AskView },
    { path: '/settings', component: SettingsView },
  ],
})

export default router
