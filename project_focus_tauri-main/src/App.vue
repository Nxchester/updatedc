<template>
  <router-view></router-view>
</template>

<script setup>
import { onMounted } from 'vue';
import { invoke } from '@tauri-apps/api/core';
import { useRouter } from 'vue-router';

const router = useRouter();

// Inicializar archivos de datos al cargar la app
onMounted(async () => {
  try {
    await invoke('initialize_data');
    console.log('Data files initialized');
    
    // Verificar si hay usuario logueado
    const user = localStorage.getItem('foqus_user');
    const onboardingComplete = localStorage.getItem('foqus_onboarding_complete');
    
    if (!user) {
      // No hay usuario, ir a login
      router.push('/login');
    } else if (!onboardingComplete) {
      // Usuario existe pero no completó onboarding
      router.push('/onboarding');
    } else if (router.currentRoute.value.path === '/' || router.currentRoute.value.path === '/login') {
      // Usuario logueado y onboarding completo, ir a dashboard
      router.push('/dashboard');
    }
  } catch (error) {
    console.error('Error initializing data:', error);
  }
});
</script>

<style>
/* Los estilos globales están en main.css */
</style>
