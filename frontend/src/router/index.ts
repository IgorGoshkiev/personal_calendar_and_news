import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '@/views/DashboardView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: Dashboard,
      meta: { title: 'Кабинет' },
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('@/views/ProfileView.vue'),
      meta: { title: 'Профиль' },
    },
    {
      path: '/habits/:id/history',
      name: 'habit-history',
      component: () => import('@/views/HabitHistoryView.vue'),
      props: true,
      meta: { title: 'История привычки' },
    },
  ],
})

export default router