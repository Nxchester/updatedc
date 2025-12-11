<!-- src/pages/Settings.vue -->
<template>
  <div class="dashboard-page">
    <Sidebar :show-logout="true" />

    <main class="dashboard-main" role="main">
      <header class="header">
        <h1> Configuración de Aplicaciones</h1>
      </header>

      <section class="settings-section">
        <div class="action-buttons">
          <button @click="refreshRunningApps" class="btn-refresh">🔄 Actualizar Apps</button>
          <button @click="showConfigured = !showConfigured" class="btn-view">
            {{ showConfigured ? '📋 Ver Apps en Ejecución' : '📋 Ver Apps Configuradas' }}
          </button>
          <button @click="confirmReset" class="btn-reset">⚠️ Resetear Todo</button>
        </div>

        <!-- Apps en Ejecución -->
        <div v-if="!showConfigured" class="running-apps-section">
          <div class="section-header">
            <div>
              <h2> Aplicaciones en Ejecución</h2>
              <p class="help-text">Clasifica las aplicaciones que tienes abiertas ahora mismo</p>
            </div>
            <div class="search-box">
              <input 
                type="text" 
                v-model="searchQuery" 
                placeholder=" Buscar aplicación..." 
                class="search-input"
              />
              <span class="search-count">{{ filteredApps.length }} de {{ runningApps.length }}</span>
            </div>
          </div>
          
          <div class="running-apps-grid">
            <div v-for="app in filteredApps" :key="app.process_name" class="running-app-card">
              <div class="app-header">
                <div class="app-info">
                  <h3>{{ app.display_name }}</h3>
                  <span class="app-process">{{ app.process_name }}</span>
                </div>
                <div class="app-status" :class="getAppStatus(app.process_name)">
                  {{ getAppStatusText(app.process_name) }}
                </div>
              </div>
              
              <div class="classification-buttons">
                <button 
                  @click="classifyApp(app.process_name, app.display_name, 'productive')" 
                  class="btn-classify productive"
                  :class="{ active: isProductiveApp(app.process_name) }"
                >
                   Productiva
                </button>
                <button 
                  @click="classifyApp(app.process_name, app.display_name, 'distraction')" 
                  class="btn-classify distraction"
                  :class="{ active: isDistractionApp(app.process_name) }"
                >
                   Distractora
                </button>
                <button 
                  @click="classifyApp(app.process_name, app.display_name, 'neutral')" 
                  class="btn-classify neutral"
                  :class="{ active: !isProductiveApp(app.process_name) && !isDistractionApp(app.process_name) }"
                >
                   Neutral
                </button>
              </div>
            </div>
          </div>

          <div v-if="filteredApps.length === 0 && runningApps.length > 0" class="empty-state">
            <p>🔍 No se encontraron aplicaciones con "{{ searchQuery }}"</p>
            <button @click="searchQuery = ''" class="btn-refresh">Limpiar búsqueda</button>
          </div>

          <div v-if="runningApps.length === 0" class="empty-state">
            <p>🔍 No se encontraron aplicaciones en ejecución</p>
            <button @click="refreshRunningApps" class="btn-refresh">🔄 Actualizar</button>
          </div>
        </div>

        <!-- Apps Configuradas -->
        <div v-else class="configured-apps-section">
          <div class="configured-columns">
            <div class="configured-column productive">
              <h2>✅ Aplicaciones Productivas ({{ Object.keys(config.productive).length }})</h2>
              <div class="apps-list">
                <div v-for="(name, process) in config.productive" :key="process" class="app-item">
                  <div class="app-details">
                    <strong>{{ name }}</strong>
                    <span>{{ process }}</span>
                  </div>
                  <button @click="removeApp('productive', process)" class="btn-delete">🗑️</button>
                </div>
                <div v-if="Object.keys(config.productive).length === 0" class="empty-list">
                  No hay apps productivas configuradas
                </div>
              </div>
            </div>

            <div class="configured-column distraction">
              <h2>🚫 Aplicaciones Distractoras ({{ Object.keys(config.distraction).length }})</h2>
              <div class="apps-list">
                <div v-for="(name, process) in config.distraction" :key="process" class="app-item">
                  <div class="app-details">
                    <strong>{{ name }}</strong>
                    <span>{{ process }}</span>
                  </div>
                  <button @click="removeApp('distraction', process)" class="btn-delete">🗑️</button>
                </div>
                <div v-if="Object.keys(config.distraction).length === 0" class="empty-list">
                  No hay apps distractoras configuradas
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import Sidebar from '../components/Sidebar.vue'
import checkIcon from '../assets/images/check.png'
import flameIcon from '../assets/images/flame.png'
import negativeIcon from '../assets/images/negative.png'
import phoneIcon from '../assets/images/phone.png'
import settingsIcon from '../assets/images/settings.png'
import targetIcon from '../assets/images/target.png'
import timerIcon from '../assets/images/timer.png'
import rangeIcon from '../assets/images/daterange.png'

const config = ref({
  productive: {},
  distraction: {}
})

const runningApps = ref([])
const showConfigured = ref(false)
const searchQuery = ref('')

// Computed property para filtrar apps
const filteredApps = computed(() => {
  if (!searchQuery.value.trim()) {
    return runningApps.value
  }
  
  const query = searchQuery.value.toLowerCase()
  return runningApps.value.filter(app => 
    app.display_name.toLowerCase().includes(query) || 
    app.process_name.toLowerCase().includes(query)
  )
})

async function loadConfig() {
  try {
    const appConfig = await invoke('get_app_config')
    config.value = {
      productive: appConfig.productive_apps || {},
      distraction: appConfig.distraction_apps || {}
    }
  } catch (error) {
    console.error('Error loading config:', error)
  }
}

async function refreshRunningApps() {
  try {
    const result = await invoke('get_running_apps')
    const systemApps = ['svchost.exe', 'csrss.exe', 'smss.exe', 'wininit.exe', 'services.exe', 
                       'lsass.exe', 'lsaiso.exe', 'dwm.exe', 'winlogon.exe', 'fontdrvhost.exe',
                       'conhost.exe', 'runtimebroker.exe', 'sihost.exe', 'taskhostw.exe',
                       'searchindexer.exe', 'searchhost.exe', 'textinputhost.exe', 'explorer.exe',
                       'applicationframehost.exe', 'startmenuexperiencehost.exe']
    
    runningApps.value = (result.apps || []).filter(app => 
      !systemApps.includes(app.process_name.toLowerCase())
    )
    searchQuery.value = '' // Limpiar búsqueda al actualizar
  } catch (error) {
    console.error('Error loading running apps:', error)
  }
}

async function classifyApp(processName, appName, classification) {
  try {
    await invoke('set_app_classification', { 
      processName, 
      appName, 
      classification 
    })
    await loadConfig()
  } catch (error) {
    console.error('Error classifying app:', error)
    alert('Error al clasificar la aplicación')
  }
}

async function removeApp(type, processName) {
  if (confirm(`¿Eliminar esta aplicación de la lista de ${type === 'productive' ? 'productivas' : 'distractoras'}?`)) {
    try {
      await invoke('set_app_classification', { 
        processName, 
        appName: config.value[type][processName],
        classification: 'neutral' 
      })
      await loadConfig()
    } catch (error) {
      console.error('Error removing app:', error)
      alert('Error al eliminar la aplicación')
    }
  }
}

function isProductiveApp(processName) {
  return processName in config.value.productive
}

function isDistractionApp(processName) {
  return processName in config.value.distraction
}

function getAppStatus(processName) {
  if (isProductiveApp(processName)) return 'status-productive'
  if (isDistractionApp(processName)) return 'status-distraction'
  return 'status-neutral'
}

function getAppStatusText(processName) {
  if (isProductiveApp(processName)) return '✅ Productiva'
  if (isDistractionApp(processName)) return '🚫 Distractora'
  return '⚪ Sin clasificar'
}

async function confirmReset() {
  if (confirm('⚠️ ¿Estás seguro de resetear TODOS los datos?\n\nEsto eliminará:\n- Todas las estadísticas\n- Toda la configuración de apps\n- Historial de sesiones\n\nEsta acción no se puede deshacer.')) {
    try {
      await invoke('reset_all_data')
      await loadConfig()
      await refreshRunningApps()
      alert('✅ Datos reestablecidos correctamente')
    } catch (error) {
      console.error('Error resetting data:', error)
      alert('❌ Error al reestablecer los datos')
    }
  }
}

onMounted(() => {
  loadConfig()
  refreshRunningApps()
})
</script>