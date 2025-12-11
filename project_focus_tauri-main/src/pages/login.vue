<!-- Login.vue -->
<template>
  <div class="login-page">
    <div class="login-left">
      <div class="login-form-container">
        <div class="login-prompt">
          <span class="login-text">¿Ya tienes una cuenta?</span>
          <a href="#" class="login-link" @click.prevent="toggleLoginMode">Inicia Sesión acá</a>
        </div>

        <section class="signup-form" aria-labelledby="form-header">
          <h1 id="form-header" class="form-header">Crea tu cuenta de Foqus</h1>

          <div class="form-group">
            <label class="form-label" for="name">Nombre</label>
            <input type="text" id="name" v-model="formData.name" class="form-input" required />
          </div>

          <div class="form-group">
            <label class="form-label" for="email">Email</label>
            <input type="email" id="email" v-model="formData.email" class="form-input" required />
          </div>

          <div class="form-row">
            <div class="form-group">
              <label class="form-label" for="password">Contraseña</label>
              <input type="password" id="password" v-model="formData.password" class="form-input" required />
            </div>

            <div class="form-group">
              <label class="form-label" for="confirm-password">Confirmar Contraseña</label>
              <input type="password" id="confirm-password" v-model="formData.confirmPassword" class="form-input" required />
            </div>
          </div>

          <div class="terms-wrapper">
            <input type="checkbox" id="terms" v-model="formData.terms" class="terms-checkbox" required />
            <label for="terms" class="terms-text">
              Confirmo que he leído y acepto los Términos de Servicio y la Política de Privacidad de Foqus.
              Foqus procesa tus datos de forma local y segura, sin compartirlos con terceros. Puedes cambiar
              tu consentimiento en cualquier momento.
            </label>
          </div>

          <button class="signup-button" @click="handleSignup">Registrarse</button>

          <div class="divider">
            <span>o</span>
          </div>

          <button class="google-button" @click="handleGoogleSignup">Continuar con Google</button>
        </section>
      </div>
    </div>

    <div class="login-right">
      <div class="illustration-container">
        <img src="../assets/images/login_person.png" alt="Foqus Illustration" class="illustration" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const formData = ref({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
  terms: false
})

function handleSignup() {
  if (!formData.value.name || !formData.value.email || !formData.value.password || !formData.value.confirmPassword) {
    alert('Por favor completa todos los campos')
    return
  }

  if (formData.value.password !== formData.value.confirmPassword) {
    alert('Las contraseñas no coinciden')
    return
  }

  if (!formData.value.terms) {
    alert('Debes aceptar los términos y condiciones')
    return
  }

  const userData = { 
    name: formData.value.name, 
    email: formData.value.email, 
    createdAt: new Date().toISOString() 
  }
  localStorage.setItem('foqus_user', JSON.stringify(userData))

  router.push('/onboarding')
}

function toggleLoginMode() {
  alert('Función de login pendiente de implementar')
}

function handleGoogleSignup() {
  alert('Autenticación con Google pendiente de implementar')
}
</script>