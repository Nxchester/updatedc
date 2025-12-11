<!-- src/components/Sidebar.vue -->
<template>
  <aside class="sidebar" role="navigation" aria-label="Main Navigation">
    <div class="logo">FoQus</div>
    
    <!-- Monitor control -->
    <div class="monitor-control">
      <div class="monitor-status">
        <span :class="['status-indicator', { active: isMonitoring }]"></span>
        <span class="status-text">{{ isMonitoring ? 'Monitoreando' : 'Inactivo' }}</span>
      </div>
      <button 
        @click="toggleMonitoring" 
        :class="['btn-toggle-monitor', { active: isMonitoring }]"
      >
        {{ isMonitoring ? '⏸️ Detener' : '▶️ Iniciar' }}
      </button>
    </div>
    
    <nav class="navigation">
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'dashboard' }"
        @click="navigateTo('/dashboard')"
      >
        Resumen
      </button>
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'planner' }"
        @click="navigateTo('/planner')"
      >
        Planner
      </button>
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'report' }"
        @click="navigateTo('/report')"
      >
        Reporte de actividad
      </button>
      <button 
        class="nav-item focus" 
        :class="{ active: currentRoute === 'focus' }"
        @click="navigateTo('/focus')"
      >
        FOCUS
      </button>
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'settings' }"
        @click="navigateTo('/settings')"
      >
         Configuración
      </button>
    </nav>

    <div class="sidebar-footer">
      <button class="nav-item logout" @click="handleLogout">
        🚪 Cerrar Sesión
      </button>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { invoke } from '@tauri-apps/api/core'

const router = useRouter()
const route = useRoute()
const isMonitoring = ref(false)

const currentRoute = computed(() => {
  const path = route.path
  if (path === '/dashboard') return 'dashboard'
  if (path === '/planner') return 'planner'
  if (path === '/report') return 'report'
  if (path === '/focus') return 'focus'
  if (path === '/settings') return 'settings'
  return ''
})

function navigateTo(path) {
  router.push(path)
}

function handleLogout() {
  // Limpiar datos de sesión
  localStorage.removeItem('foqus_user')
  localStorage.removeItem('foqus_onboarding_complete')
  
  // Detener monitoreo si está activo
  if (isMonitoring.value) {
    invoke('stop_monitoring').catch(err => console.error('Error stopping monitor:', err))
  }
  
  // Redirigir a login
  router.push('/login')
}

async function toggleMonitoring() {
  try {
    if (isMonitoring.value) {
      await invoke('stop_monitoring')
      isMonitoring.value = false
    } else {
      await invoke('start_monitoring')
      isMonitoring.value = true
    }
  } catch (error) {
    console.error('Error al cambiar el estado del monitoreo:', error)
    alert('Error al cambiar el estado del monitoreo: ' + error)
  }
}

async function checkMonitoringStatus() {
  try {
    // Intentar obtener el estado actual del monitoreo
    const status = await invoke('get_monitoring_status')
    isMonitoring.value = status
  } catch (error) {
    // Si no existe el comando, asumir que está inactivo
    isMonitoring.value = false
  }
}

onMounted(() => {
  checkMonitoringStatus()
})
</script>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 250px;
  height: 100vh;
  background: white;
  padding: 2rem 1rem;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1);
  z-index: 100;
  overflow-y: auto;
}

.logo {
  font-family: 'Baloo 2', cursive;
  font-size: 2rem;
  font-weight: 800;
  color: #FFAA4E;
  text-align: center;
  margin-bottom: 3rem;
}

.navigation {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.nav-item {
  padding: 1rem 1.5rem;
  background: #CAE4F6;
  color: #1E69C2;
  font-weight: 600;
  border: none;
  border-radius: 40px;
  text-align: left;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.nav-item.active {
  background: #1E69C2;
  color: #fff;
  font-weight: 600;
  box-shadow: 0 4px 15px rgba(0, 217, 255, 0.3);
}

.nav-item.focus {
  background: linear-gradient(135deg, #FDA539 0%, #FB9202 100%);
  color: #fff;
  font-weight: bold;
  margin-top: 0rem;
}

.nav-item.focus.active {
  background: linear-gradient(135deg, #FFD8A9 0%, #F98000 100%);
  box-shadow: 0 4px 20px rgba(255, 107, 107, 0.5);
}

.sidebar-footer {
  margin-top: auto;
  padding-top: 1rem;
  border-top: 1px solid rgba(30, 105, 194, 0.1);
}

.nav-item.logout {
  background: rgba(255, 107, 107, 0.1);
  color: #ff6b6b;
  border: 1px solid rgba(255, 107, 107, 0.3);
  width: 100%;
}

.nav-item.logout:hover {
  background: rgba(255, 107, 107, 0.2);
  transform: translateX(4px);
}

</style>
