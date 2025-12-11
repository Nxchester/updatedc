<!-- src/pages/Planner.vue -->
<template>
  <div class="planner-page">
    <Sidebar />

    <main class="planner-main">
      <header class="planner-header">
        <h1 class="planner-title">📅 Planificador de Actividades</h1>
        <div class="header-actions">
          <button class="btn-add" @click="showAddModal = true">+ Nueva Actividad</button>
          <button class="btn-view" @click="toggleView">
            {{ calendarView === 'timeGridWeek' ? '📅 Vista Mes' : '📋 Vista Semana' }}
          </button>
        </div>
      </header>

      <section class="calendar-section">
        <FullCalendar ref="fullCalendar" :options="calendarOptions" />
      </section>

      <!-- Modal para agregar/editar actividad -->
      <div v-if="showAddModal" class="modal-overlay" @click.self="closeModal">
        <div class="modal-content">
          <div class="modal-header">
            <h2>{{ editingActivity ? 'Editar Actividad' : 'Nueva Actividad' }}</h2>
            <button class="btn-close" @click="closeModal">×</button>
          </div>
          
          <form @submit.prevent="saveActivity" class="activity-form">
            <div class="form-group">
              <label for="title">Título</label>
              <input 
                type="text" 
                id="title" 
                v-model="formData.title" 
                placeholder="Ej: Reunión con cliente"
                required
              />
            </div>

            <div class="form-row">
              <div class="form-group">
                <label for="start-date">Fecha Inicio</label>
                <input 
                  type="date" 
                  id="start-date" 
                  v-model="formData.startDate" 
                  required
                />
              </div>
              <div class="form-group">
                <label for="start-time">Hora Inicio</label>
                <input 
                  type="time" 
                  id="start-time" 
                  v-model="formData.startTime" 
                  required
                />
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label for="end-date">Fecha Fin</label>
                <input 
                  type="date" 
                  id="end-date" 
                  v-model="formData.endDate" 
                  required
                />
              </div>
              <div class="form-group">
                <label for="end-time">Hora Fin</label>
                <input 
                  type="time" 
                  id="end-time" 
                  v-model="formData.endTime" 
                  required
                />
              </div>
            </div>

            <div class="form-group">
              <label for="type">Tipo de Actividad</label>
              <select id="type" v-model="formData.type" required>
                <option value="work">💼 Trabajo</option>
                <option value="study">📚 Estudio</option>
                <option value="creative">🎨 Creativo</option>
                <option value="break">☕ Descanso</option>
                <option value="meeting">👥 Reunión</option>
                <option value="exercise">🏃 Ejercicio</option>
                <option value="personal">🏠 Personal</option>
                <option value="other">📌 Otro</option>
              </select>
            </div>

            <div class="form-group">
              <label for="description">Descripción (opcional)</label>
              <textarea 
                id="description" 
                v-model="formData.description" 
                placeholder="Detalles adicionales..."
                rows="3"
              ></textarea>
            </div>

            <div class="form-actions">
              <button type="button" class="btn-cancel" @click="closeModal">Cancelar</button>
              <button type="submit" class="btn-save">
                {{ editingActivity ? 'Actualizar' : 'Guardar' }}
              </button>
            </div>
          </form>
        </div>
      </div>

      <!-- Modal de detalles -->
      <div v-if="showDetailsModal" class="modal-overlay" @click.self="showDetailsModal = false">
        <div class="modal-content details-modal">
          <div class="modal-header">
            <h2>{{ selectedActivity?.title }}</h2>
            <button class="btn-close" @click="showDetailsModal = false">×</button>
          </div>
          
          <div class="activity-details">
            <div class="detail-row">
              <span class="detail-label">Tipo:</span>
              <span class="detail-value">{{ getTypeLabel(selectedActivity?.extendedProps?.activity_type) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Inicio:</span>
              <span class="detail-value">{{ formatDateTime(selectedActivity?.start) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Fin:</span>
              <span class="detail-value">{{ formatDateTime(selectedActivity?.end) }}</span>
            </div>
            <div v-if="selectedActivity?.extendedProps?.description" class="detail-row">
              <span class="detail-label">Descripción:</span>
              <p class="detail-description">{{ selectedActivity.extendedProps.description }}</p>
            </div>
            <div class="detail-row">
              <span class="detail-label">Estado:</span>
              <span class="detail-value">
                <input 
                  type="checkbox" 
                  v-model="selectedActivity.extendedProps.completed"
                  @change="toggleCompleted"
                />
                {{ selectedActivity?.extendedProps?.completed ? '✅ Completada' : '⏳ Pendiente' }}
              </span>
            </div>
          </div>

          <div class="form-actions">
            <button class="btn-delete" @click="confirmDelete">🗑️ Eliminar</button>
            <button class="btn-edit" @click="editActivity">✏️ Editar</button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import Sidebar from '../components/Sidebar.vue'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import timeGridPlugin from '@fullcalendar/timegrid'
import interactionPlugin from '@fullcalendar/interaction'
import listPlugin from '@fullcalendar/list'

const fullCalendar = ref(null)
const calendarView = ref('timeGridWeek')
const showAddModal = ref(false)
const showDetailsModal = ref(false)
const editingActivity = ref(null)
const selectedActivity = ref(null)
const activities = ref([])

const formData = ref({
  title: '',
  startDate: '',
  startTime: '',
  endDate: '',
  endTime: '',
  type: 'work',
  description: ''
})

const activityTypeColors = {
  work: '#4CAF50',      // Verde sólido - productivo
  study: '#2196F3',     // Azul sólido - aprendizaje
  creative: '#FF9800',  // Naranja sólido - creatividad
  break: '#9C27B0',     // Púrpura sólido - descanso
  meeting: '#F44336',   // Rojo sólido - reuniones
  exercise: '#00BCD4',  // Cian sólido - ejercicio
  personal: '#795548',  // Marrón sólido - personal
  other: '#607D8B'      // Gris azulado - otros
}

const calendarOptions = computed(() => ({
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin, listPlugin],
  initialView: calendarView.value,
  headerToolbar: {
    left: 'prev,next today',
    center: 'title',
    right: 'dayGridMonth,timeGridWeek,timeGridDay,listWeek'
  },
  locale: 'es',
  buttonText: {
    today: 'Hoy',
    month: 'Mes',
    week: 'Semana',
    day: 'Día',
    list: 'Lista'
  },
  slotMinTime: '06:00:00',
  slotMaxTime: '24:00:00',
  allDaySlot: false,
  editable: true,
  selectable: true,
  selectMirror: true,
  dayMaxEvents: true,
  weekends: true,
  events: activities.value,
  select: handleDateSelect,
  eventClick: handleEventClick,
  eventDrop: handleEventDrop,
  eventResize: handleEventResize,
  eventContent: renderEventContent
}))

function renderEventContent(arg) {
  const icon = getTypeIcon(arg.event.extendedProps.activity_type)
  const completed = arg.event.extendedProps.completed ? '✓ ' : ''
  return {
    html: `<div class="custom-event">${icon} ${completed}${arg.event.title}</div>`
  }
}

function getTypeIcon(type) {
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

function getTypeLabel(type) {
  const labels = {
    work: '💼 Trabajo',
    study: '📚 Estudio',
    creative: '🎨 Creativo',
    break: '☕ Descanso',
    meeting: '👥 Reunión',
    exercise: '🏃 Ejercicio',
    personal: '🏠 Personal',
    other: '📌 Otro'
  }
  return labels[type] || '📌 Otro'
}

function formatDateTime(date) {
  if (!date) return ''
  return new Date(date).toLocaleString('es-ES', {
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function handleDateSelect(selectInfo) {
  const start = new Date(selectInfo.start)
  const end = new Date(selectInfo.end)
  
  formData.value = {
    title: '',
    startDate: start.toISOString().split('T')[0],
    startTime: start.toTimeString().substring(0, 5),
    endDate: end.toISOString().split('T')[0],
    endTime: end.toTimeString().substring(0, 5),
    type: 'work',
    description: ''
  }
  
  showAddModal.value = true
}

function handleEventClick(clickInfo) {
  selectedActivity.value = clickInfo.event
  showDetailsModal.value = true
}

async function handleEventDrop(dropInfo) {
  const activity = {
    id: dropInfo.event.id,
    title: dropInfo.event.title,
    start: dropInfo.event.start.toISOString(),
    end: dropInfo.event.end.toISOString(),
    activity_type: dropInfo.event.extendedProps.activity_type,
    description: dropInfo.event.extendedProps.description,
    completed: dropInfo.event.extendedProps.completed
  }
  
  try {
    await invoke('update_activity', { activity })
    await loadActivities()
  } catch (error) {
    console.error('Error updating activity:', error)
    dropInfo.revert()
  }
}

async function handleEventResize(resizeInfo) {
  const activity = {
    id: resizeInfo.event.id,
    title: resizeInfo.event.title,
    start: resizeInfo.event.start.toISOString(),
    end: resizeInfo.event.end.toISOString(),
    activity_type: resizeInfo.event.extendedProps.activity_type,
    description: resizeInfo.event.extendedProps.description,
    completed: resizeInfo.event.extendedProps.completed
  }
  
  try {
    await invoke('update_activity', { activity })
    await loadActivities()
  } catch (error) {
    console.error('Error updating activity:', error)
    resizeInfo.revert()
  }
}

async function saveActivity() {
  const startDateTime = `${formData.value.startDate}T${formData.value.startTime}:00`
  const endDateTime = `${formData.value.endDate}T${formData.value.endTime}:00`
  
  const activity = {
    id: editingActivity.value?.id || Date.now().toString(),
    title: formData.value.title,
    start: new Date(startDateTime).toISOString(),
    end: new Date(endDateTime).toISOString(),
    activity_type: formData.value.type,
    description: formData.value.description || null,
    completed: editingActivity.value?.extendedProps?.completed || false
  }
  
  try {
    await invoke('update_activity', { activity })
    await loadActivities()
    closeModal()
  } catch (error) {
    alert('Error al guardar la actividad: ' + error)
  }
}

function editActivity() {
  if (!selectedActivity.value) return
  
  const start = new Date(selectedActivity.value.start)
  const end = new Date(selectedActivity.value.end)
  
  editingActivity.value = selectedActivity.value
  formData.value = {
    title: selectedActivity.value.title,
    startDate: start.toISOString().split('T')[0],
    startTime: start.toTimeString().substring(0, 5),
    endDate: end.toISOString().split('T')[0],
    endTime: end.toTimeString().substring(0, 5),
    type: selectedActivity.value.extendedProps.activity_type,
    description: selectedActivity.value.extendedProps.description || ''
  }
  
  showDetailsModal.value = false
  showAddModal.value = true
}

async function confirmDelete() {
  if (!selectedActivity.value) return
  
  if (confirm('¿Estás seguro de eliminar esta actividad?')) {
    try {
      await invoke('delete_activity', { activityId: selectedActivity.value.id })
      await loadActivities()
      showDetailsModal.value = false
    } catch (error) {
      alert('Error al eliminar la actividad: ' + error)
    }
  }
}

async function toggleCompleted() {
  if (!selectedActivity.value) return
  
  const activity = {
    id: selectedActivity.value.id,
    title: selectedActivity.value.title,
    start: selectedActivity.value.start.toISOString(),
    end: selectedActivity.value.end.toISOString(),
    activity_type: selectedActivity.value.extendedProps.activity_type,
    description: selectedActivity.value.extendedProps.description,
    completed: selectedActivity.value.extendedProps.completed
  }
  
  try {
    await invoke('update_activity', { activity })
    await loadActivities()
  } catch (error) {
    console.error('Error updating activity:', error)
  }
}

function closeModal() {
  showAddModal.value = false
  editingActivity.value = null
  formData.value = {
    title: '',
    startDate: '',
    startTime: '',
    endDate: '',
    endTime: '',
    type: 'work',
    description: ''
  }
}

function toggleView() {
  calendarView.value = calendarView.value === 'timeGridWeek' ? 'dayGridMonth' : 'timeGridWeek'
  if (fullCalendar.value) {
    const calendarApi = fullCalendar.value.getApi()
    calendarApi.changeView(calendarView.value)
  }
}

async function loadActivities() {
  try {
    const loadedActivities = await invoke('load_activities')
    activities.value = loadedActivities.map(activity => ({
      id: activity.id,
      title: activity.title,
      start: activity.start,
      end: activity.end,
      backgroundColor: activityTypeColors[activity.activity_type] || '#607D8B',
      borderColor: activityTypeColors[activity.activity_type] || '#607D8B',
      extendedProps: {
        activity_type: activity.activity_type,
        description: activity.description,
        completed: activity.completed
      }
    }))
  } catch (error) {
    console.error('Error loading activities:', error)
  }
}

onMounted(() => {
  loadActivities()
  
  // Establecer fecha y hora por defecto
  const now = new Date()
  formData.value.startDate = now.toISOString().split('T')[0]
  formData.value.startTime = now.toTimeString().substring(0, 5)
  
  const later = new Date(now.getTime() + 60 * 60 * 1000)
  formData.value.endDate = later.toISOString().split('T')[0]
  formData.value.endTime = later.toTimeString().substring(0, 5)
})
</script>
