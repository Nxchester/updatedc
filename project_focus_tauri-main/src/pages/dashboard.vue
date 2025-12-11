import check from @/assets/images/check.png
import flame from @/assets/images/flame.png
import phone from @/assets/images/phone.png
import settings from @assets/images/settings.png
import target from @assets/images/target.png
import negative from @assets/images/negative.png

<!-- Dashboard.vue -->
<template>
  <div class="dashboard-page">
    <Sidebar />

    <main class="dashboard-main" role="main">
      <header class="header">
        <h1> Resumen de Productividad</h1>
      </header>

      <!-- Métricas principales -->
      <div class="metrics-grid">
        <div class="metric-card productive">
          <div class="metric-header">
            <img class="metric-icon" :src="timerIcon" alt="tiempo"/>
            <h3>Horas Productivas</h3>
          </div>
          <div class="metric-value">{{ productiveHours }}</div>
          <div class="metric-detail">Hoy</div>
        </div>

        <div class="metric-card distraction">
          <div class="metric-header">
            <img class="metric-icon" :src="phoneIcon" alt="distracciones"/>
            <h3>Distracciones</h3>
          </div>
          <div class="metric-value">{{ distractionHours }}</div>
          <div class="metric-detail">Hoy</div>
        </div>                                  

        <div class="metric-card focus">
          <div class="metric-header">
                <img class="metric-icon" :src="targetIcon" alt="Índice FOQUS"/>

            <h3>Índice FOQUS</h3>
          </div>
          <div class="metric-value">{{ focusScore }}%</div>
          <div class="metric-detail">Efectividad</div>
        </div>

        <div class="metric-card streak">
          <div class="metric-header">
            <img class="metric-icon" :src="flameIcon" alt="rachas"/>
            <h3>Racha</h3>
          </div>
          <div class="metric-value">{{ streakDays }}</div>
          <div class="metric-detail">Días consecutivos</div>
        </div>
      </div>

      <!-- Progreso semanal -->
      <section class="progress-section">
        <h2> Progreso de la Semana</h2>
        <div class="progress-cards">
          <div class="progress-card">
            <div class="progress-header">
              <h3>Tiempo Productivo</h3>
              <span class="progress-value">{{ weeklyProductiveHours }} / {{ weeklyTotalHours }}</span>
            </div>
            <div class="progress-bar-container">
              <div 
                class="progress-bar productive" 
                :style="{ width: productivePercentage + '%' }"
              >
                <span class="progress-label">{{ productivePercentage }}%</span>
              </div>
            </div>
          </div>

          <div class="progress-card">
            <div class="progress-header">
              <h3>Tiempo de Distracción</h3>
              <span class="progress-value">{{ weeklyDistractionHours }} / {{ weeklyTotalHours }}</span>
            </div>
            <div class="progress-bar-container">
              <div 
                class="progress-bar distraction" 
                :style="{ width: distractionPercentage + '%' }"
              >
                <span class="progress-label">{{ distractionPercentage }}%</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Apps más usadas -->
      <section class="apps-section">
        <div class="apps-column">
           <img class="metric-icon" :src="checkIcon" alt="productividad"/>
          <h3>Apps Productivas más Usadas</h3>
          <div class="apps-list" v-if="productiveApps.length > 0">
            <div v-for="(app, index) in productiveApps" :key="app.name" class="app-item productive">
              <div class="app-rank">{{ index + 1 }}</div>
              <div class="app-info">
                <span class="app-name">{{ app.name }}</span>
                <span class="app-time">{{ formatMinutes(app.total_minutes) }}</span>
              </div>
              <div class="app-bar">
                <div 
                  class="app-bar-fill productive" 
                  :style="{ width: calculateAppPercentage(app.total_minutes, maxProductiveMinutes) + '%' }"
                ></div>
              </div>
            </div>
          </div>
          <p v-else class="empty-state">No hay datos de apps productivas aún</p>
        </div>

        <div class="apps-column">
          <img class="metric-icon" :src="negativeIcon" alt="distraction"/>
          <h3> Apps que más Distraen</h3>
          <div class="apps-list" v-if="distractionApps.length > 0">
            <div v-for="(app, index) in distractionApps" :key="app.name" class="app-item distraction">
              <div class="app-rank">{{ index + 1 }}</div>
              <div class="app-info">
                <span class="app-name">{{ app.name }}</span>
                <span class="app-time">{{ formatMinutes(app.total_minutes) }}</span>
              </div>
              <div class="app-bar">
                <div 
                  class="app-bar-fill distraction" 
                  :style="{ width: calculateAppPercentage(app.total_minutes, maxDistractionMinutes) + '%' }"
                ></div>
              </div>
            </div>
          </div>
          <p v-else class="empty-state">No hay datos de apps distractoras aún</p>
        </div>
      </section>

      <!-- Sesiones recientes -->
      <section class="recent-sessions" v-if="recentSessions.length > 0">
        <img class="metric-icon" :src="rangeIcon" alt="sesiones"/>
        <h2> Sesiones Recientes</h2>
        <div class="sessions-list">
          <div v-for="session in recentSessions" :key="session.id" 
               :class="['session-item', session.is_productive ? 'productive' : 'distraction']">
            <div class="session-icon">
              {{ session.is_productive ? '✅' : '🚫' }}
            </div>
            <div class="session-info">
              <h4>{{ session.app_name }}</h4>
              <p class="session-time">{{ formatSessionTime(session) }}</p>
            </div>
            <div class="session-duration">
              {{ formatMinutes(session.duration_minutes) }}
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


const productiveHours = ref(0)
const distractionHours = ref(0)
const focusScore = ref(0)
const streakDays = ref(0)
const weeklyProductiveSeconds = ref(0)
const weeklyDistractionSeconds = ref(0)
const weeklyTotalSeconds = ref(0)
const productiveApps = ref([])
const distractionApps = ref([])
const recentSessions = ref([])

const productivePercentage = computed(() => {
  if (weeklyTotalSeconds.value === 0) return 0
  return Math.round((weeklyProductiveSeconds.value / weeklyTotalSeconds.value) * 100)
})

const distractionPercentage = computed(() => {
  if (weeklyTotalSeconds.value === 0) return 0
  return Math.round((weeklyDistractionSeconds.value / weeklyTotalSeconds.value) * 100)
})

const weeklyProductiveHours = computed(() => formatTime(weeklyProductiveSeconds.value))
const weeklyDistractionHours = computed(() => formatTime(weeklyDistractionSeconds.value))
const weeklyTotalHours = computed(() => formatTime(weeklyTotalSeconds.value))

const maxProductiveMinutes = computed(() => {
  if (productiveApps.value.length === 0) return 0
  return Math.max(...productiveApps.value.map(app => app.total_minutes))
})

const maxDistractionMinutes = computed(() => {
  if (distractionApps.value.length === 0) return 0
  return Math.max(...distractionApps.value.map(app => app.total_minutes))
})

async function loadStats() {
  try {
    const stats = await invoke('get_app_stats')
    console.log('Stats loaded:', stats)
    
    // Datos diarios - usar formatTime para mostrar segundos/minutos/horas
    if (stats.today) {
      const prodSec = stats.today.productive_seconds || 0
      const distSec = stats.today.distraction_seconds || 0
      
      productiveHours.value = formatTime(prodSec)
      distractionHours.value = formatTime(distSec)
      focusScore.value = Math.round(stats.today.focus_score || 0)
    }

    // Datos semanales
    if (stats.weekly_totals) {
      const prodSec = stats.weekly_totals.productive_seconds || 0
      const distSec = stats.weekly_totals.distraction_seconds || 0
      const totalSec = prodSec + distSec
      
      weeklyProductiveSeconds.value = prodSec
      weeklyDistractionSeconds.value = distSec
      weeklyTotalSeconds.value = totalSec

      console.log('Weekly totals - Productive:', prodSec, 'Distraction:', distSec, 'Total:', totalSec)
    }

    // Apps más usadas
    if (stats.most_used_productive && Array.isArray(stats.most_used_productive)) {
      productiveApps.value = stats.most_used_productive.slice(0, 5)
    }

    if (stats.most_used_distractions && Array.isArray(stats.most_used_distractions)) {
      distractionApps.value = stats.most_used_distractions.slice(0, 5)
    }

    // Sesiones recientes
    if (stats.recent_sessions && Array.isArray(stats.recent_sessions)) {
      recentSessions.value = stats.recent_sessions.slice(0, 10)
    }

    // Racha (calcular días consecutivos con actividad)
    streakDays.value = calculateStreak(stats)
  } catch (error) {
    console.error('Error loading stats:', error)
  }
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

function calculateAppPercentage(minutes, maxMinutes) {
  if (maxMinutes === 0) return 0
  return Math.round((minutes / maxMinutes) * 100)
}

function formatSessionTime(session) {
  if (!session.start_time) return ''
  
  const date = new Date(session.start_time)
  return date.toLocaleString('es-ES', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function calculateStreak(stats) {
  // Implementación simple - mejorar según necesidad
  if (stats.today && stats.today.productive_hours > 0) {
    return stats.current_streak || 1
  }
  return 0
}

onMounted(() => {
  loadStats()
  // Recargar stats cada 5 minutos
  setInterval(loadStats, 5 * 60 * 1000)
})
</script>