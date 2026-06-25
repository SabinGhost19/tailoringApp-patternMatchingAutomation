<script setup>
import { ref } from 'vue'
import { api } from '../api.js'
import Icon from '../components/Icon.vue'
import MeasurementForm from '../components/MeasurementForm.vue'
import MatchResults from '../components/MatchResults.vue'

const loading = ref(false)
const error = ref('')
const result = ref(null)

async function onSubmit(measurements) {
  if (Object.keys(measurements).length === 0) {
    error.value = 'Introduceți cel puțin o măsurătoare.'
    result.value = null
    return
  }
  loading.value = true
  error.value = ''
  try {
    result.value = await api.match(measurements)
  } catch (e) {
    if (!e.isNetwork) error.value = e.message
    result.value = null
  } finally {
    loading.value = false
  }
}

function onClear() {
  result.value = null
  error.value = ''
}
</script>

<template>
  <div>
    <h1 class="page-title">Potrivire client nou</h1>
    <p class="page-subtitle">
      Introduceți măsurătorile clientului. Aplicația caută în baza de date cel mai apropiat tipar
      pentru veston și pentru pantaloni (cei mai apropiați vecini).
    </p>

    <div v-if="error" class="alert alert--error"><Icon name="error" :size="18" /> {{ error }}</div>

    <MeasurementForm :loading="loading" @submit="onSubmit" @clear="onClear" />

    <div v-if="result" style="margin-top: 24px">
      <div v-if="result.warning" class="alert alert--warn"><Icon name="warning" :size="18" /> {{ result.warning }}</div>
      <div class="grid-2">
        <MatchResults garment="veston" title="Veston recomandat" :data="result.veston" />
        <MatchResults garment="pantaloni" title="Pantaloni recomandați" :data="result.pantaloni" />
      </div>
    </div>
  </div>
</template>
