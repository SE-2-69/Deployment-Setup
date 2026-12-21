import { createRouter, createWebHistory } from 'vue-router'
import HomePage from './pages/HomePage.vue'
import AboutPage from './pages/AboutPage.vue'

export const router = createRouter({
  // [DEPLOY] ใช้ BASE_URL เสมอ (มาจาก --base ตอน build) เผื่อเว็บอยู่ใต้ path ย่อย
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', component: HomePage },
    { path: '/about', component: AboutPage },
  ],
})
