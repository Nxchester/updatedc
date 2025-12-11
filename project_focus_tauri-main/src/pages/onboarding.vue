<!-- src/pages/Onboarding.vue -->
<template>
  <div class="onboarding-page">
    <div v-if="currentStep === 0" class="intro-step">
      <div class="onboarding-header">
        <div class="logo">FoQus</div>
      </div>

      <div class="onboarding-content">
        <h1 class="main-title">Tu día, simplificado con Foqus</h1>
        <p class="main-subtitle">
          Monitoreo inteligente, recordatorios amables y un planner que se adapta a ti.<br>
          Todo lo que necesitas para concentrarte sin agobiarte.
        </p>

        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">⏱️</div>
            <h3>Monitoreo de apps</h3>
            <p>Foqus detecta cuánto tiempo pasas en cada aplicación y si hay una distracción.</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">🔔</div>
            <h3>Alertas</h3>
            <p>Recibe recordatorios amables cuando se note distracción.</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">📅</div>
            <h3>Planner digital personalizable</h3>
            <p>Organiza tu día arrastrando de trabajo, breaks y personal.</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">👤</div>
            <h3>Reconocimiento facial</h3>
            <p>Usamos la cámara de tu dispositivo para identificar tu atención y energía a lo largo del día.</p>
          </div>
        </div>

        <div class="navigation-buttons">
          <button class="btn-continue" @click="nextStep">
            Continuar
            <span class="arrow">▶</span>
          </button>
        </div>
      </div>
    </div>

    <div v-else-if="currentStep === 1" class="consent-step">
      <div class="onboarding-header">
        <div class="logo">FoQus</div>
      </div>

      <div class="onboarding-content">
        <div class="left-illustration">
          <img src="../assets/images/consentment.png" alt="Foqus Character" class="character-consentment" />
        </div>

        <div class="consent-content">
          <h1 class="main-title-left">Otorga tu consentimiento</h1>
          <p class="main-subtitle-left">Autoriza las funciones de manera local, tus datos no se compartirán.</p>

          <div class="permissions-grid-consent">
            <div class="permission-card-white">
              <div class="permission-header">
                <div class="permission-icon">⏱️</div>
                <h3>Monitoreo de apps</h3>
              </div>
              <p>Para hacer seguimiento del tiempo que pasas en cada aplicación.</p>
              <label class="checkbox-label-consent">
                <input type="checkbox" v-model="consent.monitor" class="consent-checkbox" />
                <span>Autorizo</span>
              </label>
            </div>

            <div class="permission-card-white">
              <div class="permission-header">
                <div class="permission-icon">🔔</div>
                <h3>Alertas</h3>
              </div>
              <p>Para enviarte recordatorios de concentración y descansos.</p>
              <label class="checkbox-label-consent">
                <input type="checkbox" v-model="consent.alerts" class="consent-checkbox" />
                <span>Autorizo</span>
              </label>
            </div>

            <div class="permission-card-white">
              <div class="permission-header">
                <div class="permission-icon">📅</div>
                <h3>Planner digital personalizable</h3>
              </div>
              <p>Doy mi consentimiento para que Foqus gestione mis horarios y me ayude a equilibrar trabajo, pausas y momentos personales.</p>
              <label class="checkbox-label-consent">
                <input type="checkbox" v-model="consent.planner" class="consent-checkbox" />
                <span>Autorizo</span>
              </label>
            </div>

            <div class="permission-card-white">
              <div class="permission-header">
                <div class="permission-icon">👤</div>
                <h3>Reconocimiento facial</h3>
              </div>
              <p>Permitir reconocimiento facial local para medir concentración (sin guardar imágenes).</p>
              <label class="checkbox-label-consent">
                <input type="checkbox" v-model="consent.facial" class="consent-checkbox" />
                <span>Autorizo</span>
              </label>
            </div>
          </div>

          <div class="navigation-buttons">
            <button class="btn-continue" @click="saveConsent(); nextStep()">
              Continuar
              <span class="arrow">▶</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="currentStep === 2" class="how-it-works-step">
      <div class="onboarding-header">
        <div class="logo">FoQus</div>
      </div>

      <div class="onboarding-content">
        <h1 class="main-title-left">¿Cómo funcionas tú?</h1>
        
        <div class="questions-container">
          <div class="question-card">
            <label class="question-label">¿Cuántas horas trabajas al día?</label>
            <select class="dropdown-blue" v-model="userConfig.workHours">
              <option value="" disabled>Dropdown</option>
              <option value="4">4 horas</option>
              <option value="6">6 horas</option>
              <option value="8">8 horas</option>
              <option value="10">10 horas</option>
              <option value="12">12+ horas</option>
            </select>

            <label class="question-label">¿Qué apps te distraen más?</label>
            <select class="dropdown-blue" v-model="userConfig.distractionApps">
              <option value="" disabled>Dropdown</option>
              <option value="social">Redes sociales</option>
              <option value="streaming">Streaming/Video</option>
              <option value="games">Videojuegos</option>
              <option value="messaging">Mensajería</option>
            </select>

            <label class="question-label">¿Cuánto tiempo pierdes la concentración?</label>
            <select class="dropdown-blue" v-model="userConfig.distractionTime">
              <option value="" disabled>Dropdown</option>
              <option value="15">15-30 minutos</option>
              <option value="30">30-60 minutos</option>
              <option value="60">1-2 horas</option>
              <option value="120">Más de 2 horas</option>
            </select>
          </div>

          <div class="question-card">
            <label class="question-label">¿En qué momento del día trabajas más?</label>
            <select class="dropdown-blue" v-model="userConfig.peakTime">
              <option value="" disabled>Dropdown</option>
              <option value="morning">Mañana (6am-12pm)</option>
              <option value="afternoon">Tarde (12pm-6pm)</option>
              <option value="evening">Noche (6pm-12am)</option>
              <option value="night">Madrugada (12am-6am)</option>
            </select>

            <label class="question-label">¿En qué momento del día trabajas mejor?</label>
            <select class="dropdown-blue" v-model="userConfig.bestTime">
              <option value="" disabled>Dropdown</option>
              <option value="morning">Mañana</option>
              <option value="afternoon">Tarde</option>
              <option value="evening">Noche</option>
            </select>

            <label class="question-label">¿En qué momento te desconcentras más?</label>
            <select class="dropdown-blue" v-model="userConfig.worstTime">
              <option value="" disabled>Dropdown</option>
              <option value="morning">Mañana</option>
              <option value="afternoon">Tarde</option>
              <option value="evening">Noche</option>
            </select>
          </div>
        </div>

        <div class="navigation-buttons">
          <button class="btn-continue" @click="saveConfig(); nextStep()">
            Continuar
            <span class="arrow">▶</span>
          </button>
        </div>
      </div>
    </div>

    <div v-else-if="currentStep === 3" class="planner-setup-step">
      <div class="onboarding-header">
        <div class="logo">FoQus</div>
      </div>

      <div class="onboarding-content">
        <h1 class="main-title-planner">Configuremos tu planner diario</h1>
        <p class="subtitle-planner">¿Qué vas a hacer hoy?</p>

        <div class="activity-buttons-grid">
          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('creative') }"
            @click="toggleActivity('creative')"
          >
            <span class="activity-icon">🎨</span>
            <span class="activity-name">Proceso creativo</span>
          </button>

          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('freelance') }"
            @click="toggleActivity('freelance')"
          >
            <span class="activity-icon">💻</span>
            <span class="activity-name">Trabajo freelance</span>
          </button>

          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('delivery') }"
            @click="toggleActivity('delivery')"
          >
            <span class="activity-icon">📦</span>
            <span class="activity-name">Entrega de proyecto</span>
          </button>

          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('rest') }"
            @click="toggleActivity('rest')"
          >
            <span class="activity-icon">👤</span>
            <span class="activity-name">Descanso activo</span>
          </button>

          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('break') }"
            @click="toggleActivity('break')"
          >
            <span class="activity-icon">☕</span>
            <span class="activity-name">Break/Café</span>
          </button>

          <button 
            class="activity-btn" 
            :class="{ 'active': selectedActivities.includes('study') }"
            @click="toggleActivity('study')"
          >
            <span class="activity-icon">📚</span>
            <span class="activity-name">Estudio/Investigación</span>
          </button>
        </div>

        <div class="custom-activity-section">
          <p class="custom-activity-text">O agrega algo más personalizado...</p>
          <input 
            type="text" 
            v-model="customActivity" 
            class="custom-activity-input" 
            placeholder="Escribe aquí"
            @keyup.enter="addCustomActivity"
          />
        </div>

        <div class="navigation-buttons">
          <button class="btn-continue" @click="completePlanner">
            Continuar
            <span class="arrow">▶</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const currentStep = ref(0)

const consent = ref({
  monitor: true,
  alerts: true,
  planner: true,
  facial: false
})

const userConfig = ref({
  workHours: '',
  distractionApps: '',
  distractionTime: '',
  peakTime: '',
  bestTime: '',
  worstTime: ''
})

const selectedActivities = ref([])
const customActivity = ref('')

function nextStep() {
  currentStep.value++
}

function prevStep() {
  currentStep.value--
}

function saveConsent() {
  localStorage.setItem('foqus_consent', JSON.stringify(consent.value))
}

function saveConfig() {
  localStorage.setItem('foqus_user_config', JSON.stringify(userConfig.value))
}

function toggleActivity(activity) {
  const index = selectedActivities.value.indexOf(activity)
  if (index > -1) {
    selectedActivities.value.splice(index, 1)
  } else {
    selectedActivities.value.push(activity)
  }
}

function addCustomActivity() {
  if (customActivity.value.trim()) {
    selectedActivities.value.push(customActivity.value.trim())
    customActivity.value = ''
  }
}

function savePlannerConfig() {
  localStorage.setItem('foqus_planner_activities', JSON.stringify(selectedActivities.value))
  localStorage.setItem('foqus_onboarding_complete', 'true')
}

function completePlanner() {
  savePlannerConfig()
  router.push('/dashboard')
}
</script>