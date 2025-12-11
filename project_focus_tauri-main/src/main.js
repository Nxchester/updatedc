// src/main.js
import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import App from './App.vue'
import './styles/main.css'

// Importar componentes
import Login from './pages/login.vue'
import Onboarding from './pages/onboarding.vue'
import Dashboard from './pages/dashboard.vue'
import Planner from './pages/planner.vue'
import Report from './pages/report.vue'
import Focus from './pages/focus.vue'
import Settings from './pages/settings.vue'

// Crear router
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', component: Login, meta: { requiresGuest: true } },
    { path: '/onboarding', component: Onboarding, meta: { requiresAuth: true } },
    { path: '/dashboard', component: Dashboard, meta: { requiresAuth: true } },
    { path: '/planner', component: Planner, meta: { requiresAuth: true } },
    { path: '/report', component: Report, meta: { requiresAuth: true } },
    { path: '/focus', component: Focus, meta: { requiresAuth: true } },
    { path: '/settings', component: Settings, meta: { requiresAuth: true } }
  ]
})

// Guard de navegación para verificar autenticación
router.beforeEach((to, from, next) => {
  const user = localStorage.getItem('foqus_user')
  const onboardingComplete = localStorage.getItem('foqus_onboarding_complete')
  
  // Si la ruta requiere autenticación
  if (to.meta.requiresAuth) {
    if (!user) {
      // No hay usuario, redirigir a login
      next('/login')
    } else if (to.path !== '/onboarding' && !onboardingComplete) {
      // Usuario existe pero no completó onboarding
      next('/onboarding')
    } else {
      // Usuario autenticado y onboarding completo
      next()
    }
  } 
  // Si la ruta requiere ser invitado (login/registro)
  else if (to.meta.requiresGuest) {
    if (user) {
      // Ya hay usuario logueado
      if (onboardingComplete) {
        next('/dashboard')
      } else {
        next('/onboarding')
      }
    } else {
      next()
    }
  } 
  // Ruta sin restricciones
  else {
    next()
  }
})

// Crear App Vue
const app = createApp(App)
app.use(router)
app.mount('#app')