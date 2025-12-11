<!-- src/pages/Focus.vue -->
<template>
  <div class="focus-page">
    <Sidebar />

    <main class="focus-main">
      <div class="focus-hero">
        <div class="focus-icon">🎯</div>
        <h1>MODO FOCUS</h1>
        <time class="date">{{ dateStr }}</time>
      </div>

      <section class="energy-card">
        <div class="energy-header">
          <div class="energy-icon">💡</div>
          <div>
            <h2>Estado de Energía</h2>
            <p class="energy-subtitle">Esta semana</p>
          </div>
        </div>
        
        <div class="energy-level">
          <div class="energy-emoji">{{ energyEmoji }}</div>
          <div class="energy-text">
            <div class="energy-status">{{ energyStatus }}</div>
            <p class="energy-description">{{ energyDescription }}</p>
          </div>
        </div>
      </section>

      <section class="focus-gauge-section">
        <h2>⚡ Índice de Efectividad</h2>
        <div class="gauge-container">
          <div class="circular-progress">
            <svg class="progress-ring" width="200" height="200">
              <circle
                class="progress-ring-circle-bg"
                stroke="#E8ECF0"
                stroke-width="15"
                fill="transparent"
                r="85"
                cx="100"
                cy="100"
              />
              <circle
                class="progress-ring-circle"
                :stroke="gaugeColor"
                stroke-width="15"
                fill="transparent"
                r="85"
                cx="100"
                cy="100"
                :style="{ strokeDashoffset: progressOffset }"
              />
            </svg>
            <div class="progress-value">
              <div class="percentage">{{ focusPercentage }}%</div>
              <div class="label">FOQUS</div>
            </div>
          </div>
          <div class="gauge-legend">
            <div class="legend-item">
              <span class="legend-dot productive"></span>
              <span>Tiempo Productivo</span>
            </div>
            <div class="legend-item">
              <span class="legend-dot distraction"></span>
              <span>Distracciones</span>
            </div>
          </div>
        </div>
      </section>

      <section class="patterns-section">
        <h2>🧠 Tus Patrones de Trabajo</h2>
        <div class="patterns-grid">
          <div class="pattern-card">
            <div class="pattern-icon">🌅</div>
            <h3>Mejor Momento</h3>
            <p class="pattern-value">Mañanas</p>
            <p class="pattern-detail">8:00 AM - 12:00 PM</p>
          </div>

          <div class="pattern-card">
            <div class="pattern-icon">⏱️</div>
            <h3>Sesión Ideal</h3>
            <p class="pattern-value">45 minutos</p>
            <p class="pattern-detail">Con descansos de 10 min</p>
          </div>

          <div class="pattern-card">
            <div class="pattern-icon">🔥</div>
            <h3>Racha Actual</h3>
            <p class="pattern-value">{{ streakDays }} días</p>
            <p class="pattern-detail">¡Sigue así!</p>
          </div>
        </div>
      </section>

      <section class="recommendations">
        <h2>💡 Recomendaciones</h2>
        <div class="recommendation-list">
          <div class="recommendation-item">
            <span class="rec-icon">✅</span>
            <div class="rec-content">
              <strong>Mantén tu ritmo</strong>
              <p>Tu patrón de trabajo actual es efectivo</p>
            </div>
          </div>
          <div class="recommendation-item">
            <span class="rec-icon">⏰</span>
            <div class="rec-content">
              <strong>Programa tareas difíciles</strong>
              <p>Aprovecha las mañanas para trabajo profundo</p>
            </div>
          </div>
          <div class="recommendation-item">
            <span class="rec-icon">🎯</span>
            <div class="rec-content">
              <strong>Define objetivos claros</strong>
              <p>Usa el planner para organizar tu día</p>
            </div>
          </div>
        </div>

        <button class="btn-planner" @click="$router.push('/planner')">
          📅 Ir al Planner
        </button>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import Sidebar from '../components/Sidebar.vue'

const today = ref(new Date())
const dateStr = computed(() => 
  today.value.toLocaleDateString('es-ES', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  })
)

const focusPercentage = ref(0)
const streakDays = ref(0)

const energyStatus = computed(() => {
  if (focusPercentage.value >= 70) return 'ALTO'
  if (focusPercentage.value >= 40) return 'MODERADO'
  return 'BAJO'
})

const energyEmoji = computed(() => {
  if (focusPercentage.value >= 70) return '🚀'
  if (focusPercentage.value >= 40) return '⚡'
  return '🔋'
})

const energyDescription = computed(() => {
  if (focusPercentage.value >= 70) return 'Tu energía se mantiene estable y en nivel óptimo. Excelente momento para tareas complejas.'
  if (focusPercentage.value >= 40) return 'Nivel de energía bueno. Considera pausas regulares para mantener el rendimiento.'
  return 'Tu energía está baja. Toma un descanso y retoma con fuerza.'
})

const gaugeColor = computed(() => {
  if (focusPercentage.value >= 70) return '#4CAF50'
  if (focusPercentage.value >= 40) return '#FFAA4E'
  return '#F44336'
})

const progressOffset = computed(() => {
  const circumference = 2 * Math.PI * 85
  const progress = focusPercentage.value / 100
  return circumference * (1 - progress)
})

async function loadFocusData() {
  try {
    const stats = await invoke('get_app_stats')
    if (stats) {
      if (stats.weekly_totals) {
        focusPercentage.value = Math.round(stats.weekly_totals.focus_score || 0)
      }
      if (stats.today) {
        streakDays.value = stats.current_streak || 0
      }
    }
  } catch (error) {
    console.error('Error loading focus data:', error)
  }
}

onMounted(() => {
  loadFocusData()
})
</script>

<style scoped>
.focus-page {
  background: #71B1FF;
  min-height: 100vh;
}

.focus-main {
  margin-left: 250px;
  padding: 2rem;
  max-width: 1200px;
}

.focus-hero {
  text-align: center;
  padding: 2rem 0;
  margin-bottom: 2rem;
}

.focus-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.focus-hero h1 {
  font-size: 3rem;
  font-weight: 800;
  color: white;
  margin-bottom: 0.5rem;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

.date {
  color: rgba(255, 255, 255, 0.9);
  font-size: 1.1rem;
  text-transform: capitalize;
}

/* Energy Card */
.energy-card {
  background: #005BB5;
  border-radius: 20px;
  padding: 2rem;
  margin-bottom: 2rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.energy-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.energy-icon {
  font-size: 2.5rem;
}

.energy-header h2 {
  color: rgb(255, 255, 255);
  font-size: 1.5rem;
  margin: 0;
}

.energy-subtitle {
  color: #ffffff;
  font-size: 0.9rem;
  margin: 0;
}

.energy-level {
  display: flex;
  align-items: center;
  gap: 2rem;
  padding: 1.5rem;
  background: #97C7FF;
  border-radius: 15px;
}

.energy-emoji {
  font-size: 5rem;
}

.energy-text {
  flex: 1;
}

.energy-status {
  font-size: 2rem;
  font-weight: 700;
  color: #FB9202;
  margin-bottom: 0.5rem;
}

.energy-description {
  color: #130000;
  line-height: 1.6;
}

/* Focus Gauge Section */
.focus-gauge-section {
  background: #005BB5;
  border-radius: 20px;
  padding: 2rem;
  margin-bottom: 2rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.focus-gauge-section h2 {
  color: #ffffff;
  font-size: 1.5rem;
  margin-bottom: 2rem;
  text-align: center;
}

.gauge-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rem;
}

.circular-progress {
  position: relative;
  width: 200px;
  height: 200px;
}

.progress-ring {
  transform: rotate(-90deg);
}

.progress-ring-circle {
  stroke-dasharray: 534.07;
  stroke-dashoffset: 534.07;
  transition: stroke-dashoffset 1s ease;
  stroke-linecap: round;
}

.progress-value {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.percentage {
  font-size: 2.5rem;
  font-weight: 700;
  color: #F98000;
}

.label {
  font-size: 0.9rem;
  color: #ffffff;
  font-weight: 600;
}

.gauge-legend {
  display: flex;
  gap: 2rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
  color: #ffffff;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.legend-dot.productive {
  background: #81f885;
}

.legend-dot.distraction {
  background: #fd8e86;
}

/* Patterns Section */
.patterns-section {
  background: #005BB5;
  border-radius: 20px;
  padding: 2rem;
  margin-bottom: 2rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.patterns-section h2 {
  color: #ffffff;
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
}

.patterns-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.pattern-card {
  background: #97C7FF;
  padding: 1.5rem;
  border-radius: 15px;
  text-align: center;
}

.pattern-icon {
  font-size: 3rem;
  margin-bottom: 0.5rem;
}

.pattern-card h3 {
  color: #1E69C2;
  font-size: 1rem;
  margin-bottom: 0.5rem;
}

.pattern-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #1E69C2;
  margin: 0.5rem 0;
}

.pattern-detail {
  color: #000000;
  font-size: 1rem;
  margin: 0;
}

/* Recommendations */
.recommendations {
  background: #005BB5;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.recommendations h2 {
  color: #ffffff;
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
}

.recommendation-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2rem;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem;
  background: #FFD8A9;
  border-radius: 10px;
  border-left: 4px solid #FFD8A9;
}

.rec-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.rec-content strong {
  color: #1E69C2;
  display: block;
  margin-bottom: 0.25rem;
}

.rec-content p {
  color: #666;
  margin: 0;
  font-size: 0.9rem;
}

.btn-planner {
  width: 100%;
  padding: 1rem 2rem;
  background: #FDA539;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-planner:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  background: #F98000;
}
</style>