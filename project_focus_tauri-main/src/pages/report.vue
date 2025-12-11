<!-- src/pages/Report.vue -->
<template>
  <div class="report-page">
    <Sidebar />

    <main class="report-main">
      <header class="report-header">
        <h1> Reporte de Actividad</h1>
        <div class="date-selector">
          <button class="nav-arrow" @click="previousWeek">←</button>
          <time class="date">{{ dateStr }}</time>
          <button class="nav-arrow" @click="nextWeek">→</button>
        </div>
      </header>

      <!-- Actividades pendientes del planner -->
      <section class="pending-activities">
        <h2> Actividades Pendientes del Planner</h2>
        <div v-if="pendingActivities.length > 0" class="activities-list">
          <div v-for="activity in pendingActivities" :key="activity.id" class="activity-card">
            <div class="activity-icon">{{ getActivityIcon(activity.activity_type) }}</div>
            <div class="activity-info">
              <h3>{{ activity.title }}</h3>
              <p class="activity-time">{{ formatActivityTime(activity) }}</p>
            </div>
            <div class="activity-type">{{ getActivityTypeLabel(activity.activity_type) }}</div>
          </div>
        </div>
        <p v-else class="all-clear">✅ ¡Todo listo! No hay actividades pendientes.</p>
      </section>

      <!-- Resumen semanal -->
      <section class="weekly-summary">
        <h2> Resumen de la Semana</h2>
        <div class="summary-cards">
          <div class="summary-card productive">
            <img class="metric-icon" :src="timerIcon" alt="tiempo"/>
            <div class="summary-content">
              <h3>Tiempo Productivo</h3>
              <div class="summary-value">{{ weeklyProductiveHours }}</div>
              <div class="summary-detail">{{ productivePercentage }}% del total</div>
            </div>
          </div>

          <div class="summary-card distraction">
            <img class="metric-icon" :src="phoneIcon" alt="distracciones"/>
            <div class="summary-content">
              <h3>Distracciones</h3>
              <div class="summary-value">{{ weeklyDistractionHours }}</div>
              <div class="summary-detail">{{ distractionPercentage }}% del total</div>
            </div>
          </div>

          <div class="summary-card focus">
          <img class="metric-icon" :src="targetIcon" alt="Índice FOQUS"/>
            <div class="summary-content">
              <h3>Efectividad</h3>
              <div class="summary-value">{{ focusScore }}%</div>
              <div class="summary-detail">Índice FOQUS</div>
            </div>
          </div>

          <div class="summary-card sessions">
            <img class="metric-icon" :src="rangeIcon" alt="sesiones"/>
            <div class="summary-content">
              <h3>Sesiones</h3>
              <div class="summary-value">{{ totalSessions }}</div>
              <div class="summary-detail">Esta semana</div>
            </div>
          </div>
        </div>
      </section>

      <!-- Barras de progreso -->
      <section class="progress-section">
        <h2> Distribución del Tiempo</h2>
        <div class="progress-details">
          <div class="progress-item">
            <div class="progress-info">
              <span class="progress-label">Tiempo Productivo</span>
              <span class="progress-value">{{ weeklyProductiveHours }}</span>
            </div>
            <div class="progress-bar-container">
              <div 
                class="progress-bar productive" 
                :style="{ width: productivePercentage + '%' }"
              >
                <span class="progress-percentage">{{ productivePercentage }}%</span>
              </div>
            </div>
          </div>

          <div class="progress-item">
            <div class="progress-info">
              <span class="progress-label">Tiempo de Distracción</span>
              <span class="progress-value">{{ weeklyDistractionHours }}</span>
            </div>
            <div class="progress-bar-container">
              <div 
                class="progress-bar distraction" 
                :style="{ width: distractionPercentage + '%' }"
              >
                <span class="progress-percentage">{{ distractionPercentage }}%</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Apps más usadas -->
      <section class="apps-usage">
        <div class="apps-column">
          <img class="metric-icon" :src="checkIcon" alt="productividad"/>
          <h3> Top Apps Productivas</h3>
          <div v-if="mostUsedProductiveApps.length > 0" class="apps-detailed-list">
            <div v-for="(app, index) in mostUsedProductiveApps" :key="app.name" 
                 class="app-detailed-item productive">
              <div class="app-rank">{{ index + 1 }}</div>
              <div class="app-icon-placeholder">
                {{ app.name.substring(0, 2).toUpperCase() }}
              </div>
              <div class="app-details">
                <h4>{{ app.name }}</h4>
                <p class="app-stats">
                  {{ formatMinutes(app.total_minutes) }} · 
                  {{ app.session_count || 0 }} sesiones
                </p>
              </div>
              <div class="app-time-badge productive">
                {{ formatMinutes(app.total_minutes) }}
              </div>
            </div>
          </div>
          <p v-else class="empty-state">No hay datos disponibles</p>
        </div>

        <div class="apps-column">
          <img class="metric-icon" :src="negativeIcon" alt="distraction"/>
          <h3> Apps que más Distraen</h3>
          <div v-if="mostUsedDistractionApps.length > 0" class="apps-detailed-list">
            <div v-for="(app, index) in mostUsedDistractionApps" :key="app.name" 
                 class="app-detailed-item distraction">
              <div class="app-rank">{{ index + 1 }}</div>
              <div class="app-icon-placeholder">
                {{ app.name.substring(0, 2).toUpperCase() }}
              </div>
              <div class="app-details">
                <h4>{{ app.name }}</h4>
                <p class="app-stats">
                  {{ formatMinutes(app.total_minutes) }} · 
                  {{ app.session_count || 0 }} sesiones
                </p>
              </div>
              <div class="app-time-badge distraction">
                {{ formatMinutes(app.total_minutes) }}
              </div>
            </div>
          </div>
          <p v-else class="empty-state">No hay datos disponibles</p>
        </div>
      </section>

      <!-- Historial de sesiones -->
      <section class="sessions-history" v-if="recentSessions.length > 0">
        <img class="metric-icon" :src="rangeIcon" alt="sesiones"/>
        <h2> Historial de Sesiones</h2>
        <div class="sessions-table">
          <div class="session-row header">
            <div>Aplicación</div>
            <div>Inicio</div>
            <div>Duración</div>
            <div>Tipo</div>
          </div>
          <div v-for="session in recentSessions" :key="session.id" 
               :class="['session-row', session.is_productive ? 'productive' : 'distraction']">
            <div class="session-app">
              <span :class="['session-badge', session.is_productive ? 'productive' : 'distraction']">
                {{ session.is_productive ? '✅' : '🚫' }}
              </span>
              {{ session.app_name }}
            </div>
            <div class="session-time">{{ formatSessionTime(session.start_time) }}</div>
            <div class="session-duration">{{ formatMinutes(session.duration_minutes) }}</div>
            <div class="session-type">{{ session.is_productive ? 'Productiva' : 'Distracción' }}</div>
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

const today = ref(new Date())
const dateStr = computed(() => 
  `Semana del ${today.value.toLocaleDateString('es-ES', { day: 'numeric', month: 'short' })}`
)

const pendingActivities = ref([])
const weeklyProductiveSeconds = ref(0)
const weeklyDistractionSeconds = ref(0)
const weeklyTotalSeconds = ref(0)
const focusScore = ref(0)
const totalSessions = ref(0)
const mostUsedProductiveApps = ref([])
const mostUsedDistractionApps = ref([])
const recentSessions = ref([])

const productivePercentage = computed(() => {
  const total = weeklyProductiveSeconds.value + weeklyDistractionSeconds.value
  if (total === 0) return 0
  return Math.round((weeklyProductiveSeconds.value / total) * 100)
})

const distractionPercentage = computed(() => {
  const total = weeklyProductiveSeconds.value + weeklyDistractionSeconds.value
  if (total === 0) return 0
  return Math.round((weeklyDistractionSeconds.value / total) * 100)
})

const weeklyProductiveHours = computed(() => formatTime(weeklyProductiveSeconds.value))
const weeklyDistractionHours = computed(() => formatTime(weeklyDistractionSeconds.value))

async function loadStats() {
  try {
    const stats = await invoke('get_app_stats')
    console.log('Report stats:', stats)
    
    // Datos semanales - usar formatTime para mostrar segundos/minutos/horas
    if (stats.weekly_totals) {
      const prodSec = stats.weekly_totals.productive_seconds || 0
      const distSec = stats.weekly_totals.distraction_seconds || 0
      
      weeklyProductiveSeconds.value = prodSec
      weeklyDistractionSeconds.value = distSec
      weeklyTotalSeconds.value = prodSec + distSec
      focusScore.value = Math.round(stats.weekly_totals.focus_score || 0)
      totalSessions.value = stats.weekly_totals.total_sessions || 0
    }

    // Apps más usadas
    if (stats.most_used_productive && Array.isArray(stats.most_used_productive)) {
      mostUsedProductiveApps.value = stats.most_used_productive.slice(0, 10)
    }

    if (stats.most_used_distractions && Array.isArray(stats.most_used_distractions)) {
      mostUsedDistractionApps.value = stats.most_used_distractions.slice(0, 10)
    }

    // Sesiones recientes
    if (stats.recent_sessions && Array.isArray(stats.recent_sessions)) {
      recentSessions.value = stats.recent_sessions.slice(0, 20)
    }
  } catch (error) {
    console.error('Error loading stats:', error)
  }
}

async function loadPendingActivities() {
  try {
    const activities = await invoke('load_activities')
    const now = new Date()
    
    pendingActivities.value = activities
      .filter(activity => !activity.completed && new Date(activity.start) > now)
      .sort((a, b) => new Date(a.start) - new Date(b.start))
      .slice(0, 5)
  } catch (error) {
    console.error('Error loading activities:', error)
  }
}

function getActivityIcon(type) {
  const icons = {
    work: '💼',
    study: '📚',
    creative: '🎨',
    break: '☕',
    meeting: '👥',
    exercise: '🏃',
    personal: '🏠',
    other: '📌'
  }
  return icons[type] || '📌'
}

function getActivityTypeLabel(type) {
  const labels = {
    work: 'Trabajo',
    study: 'Estudio',
    creative: 'Creativo',
    break: 'Descanso',
    meeting: 'Reunión',
    exercise: 'Ejercicio',
    personal: 'Personal',
    other: 'Otro'
  }
  return labels[type] || 'Otro'
}

function formatActivityTime(activity) {
  const start = new Date(activity.start)
  const end = new Date(activity.end)
  
  return `${start.toLocaleDateString('es-ES', { 
    weekday: 'short', 
    month: 'short', 
    day: 'numeric' 
  })} · ${start.toLocaleTimeString('es-ES', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })} - ${end.toLocaleTimeString('es-ES', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })}`
}

function formatMinutes(minutes) {
  if (!minutes || minutes < 0.1) return '0s'
  
  // Si es menos de 1 minuto, mostrar en segundos
  if (minutes < 1) {
    const seconds = Math.round(minutes * 60)
    return `${seconds}s`
  }
  
  // Si es menos de 60 minutos, mostrar en minutos
  if (minutes < 60) {
    return `${Math.round(minutes)} min`
  }
  
  // Si es más de 60 minutos, mostrar en horas y minutos
  const hours = Math.floor(minutes / 60)
  const mins = Math.round(minutes % 60)
  
  if (mins === 0) return `${hours}h`
  return `${hours}h ${mins}m`
}

function formatTime(seconds) {
  if (!seconds || seconds < 1) return '0s'
  
  // Si es menos de 60 segundos
  if (seconds < 60) {
    return `${Math.round(seconds)}s`
  }
  
  // Si es menos de 1 hora
  if (seconds < 3600) {
    const minutes = Math.floor(seconds / 60)
    const secs = Math.round(seconds % 60)
    if (secs === 0) return `${minutes} min`
    return `${minutes} min ${secs}s`
  }
  
  // Si es más de 1 hora
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (minutes === 0) return `${hours}h`
  return `${hours}h ${minutes}m`
}

function formatSessionTime(timestamp) {
  if (!timestamp) return ''
  
  const date = new Date(timestamp)
  return date.toLocaleString('es-ES', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function previousWeek() {
  alert('Navegación a semana anterior en desarrollo')
}

function nextWeek() {
  alert('Navegación a semana siguiente en desarrollo')
}

onMounted(() => {
  loadStats()
  loadPendingActivities()
})
</script>