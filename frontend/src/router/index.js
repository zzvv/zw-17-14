import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'communities', component: () => import('../views/Communities.vue') },
      { path: 'houses', component: () => import('../views/Houses.vue') },
      { path: 'bills', component: () => import('../views/Bills.vue') },
      { path: 'repairs', component: () => import('../views/Repairs.vue') },
      { path: 'announcements', component: () => import('../views/Announcements.vue') },
      { path: 'visitors', component: () => import('../views/Visitors.vue') },
      { path: 'users', component: () => import('../views/Users.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (!to.meta.public && !store.isLoggedIn) {
    return '/login'
  }
})

export default router
