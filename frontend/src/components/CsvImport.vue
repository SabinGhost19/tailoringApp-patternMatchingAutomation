<script setup>
import { ref } from 'vue'
import { api } from '../api.js'
import Icon from './Icon.vue'

const emit = defineEmits(['imported'])

const fileInput = ref(null)
const importing = ref(false)
const result = ref(null)
const error = ref('')

async function onFile(event) {
  const file = event.target.files && event.target.files[0]
  if (!file) return
  importing.value = true
  error.value = ''
  result.value = null
  try {
    result.value = await api.importFile(file)
    emit('imported')
  } catch (e) {
    if (!e.isNetwork) error.value = e.message
  } finally {
    importing.value = false
    if (fileInput.value) fileInput.value.value = ''
  }
}
</script>

<template>
  <div class="card">
    <div class="card__header"><Icon name="upload" :size="18" /> Import din CSV</div>
    <div class="card__body">
      <p class="muted" style="margin-top: 0">
        Fișier CSV cu antet pe numele câmpurilor (separator <span class="mono">;</span> sau
        <span class="mono">,</span>). Descărcați șablonul pentru coloanele corecte.
        Persoanele se identifică după <span class="mono">nume</span>: cele existente se actualizează,
        cele noi se adaugă.
      </p>
      <div class="btn-row">
        <label class="btn btn--primary">
          <Icon name="table_view" :size="18" />
          {{ importing ? 'Se importă…' : 'Alege fișier CSV' }}
          <input
            ref="fileInput"
            type="file"
            accept=".csv,text/csv"
            style="display: none"
            :disabled="importing"
            @change="onFile"
          />
        </label>
        <a class="btn" :href="api.templateUrl()"><Icon name="download" :size="18" /> Descarcă șablon CSV</a>
      </div>

      <div v-if="error" class="alert alert--error" style="margin-top: 14px">
        <Icon name="error" :size="18" /> {{ error }}
      </div>
      <div v-if="result" class="alert alert--ok" style="margin-top: 14px">
        <Icon name="check_circle" :size="18" />
        <span>
          Import finalizat: {{ result.inserted }} adăugate, {{ result.updated }} actualizate.
          <template v-if="result.errors && result.errors.length">
            <br />{{ result.errors.length }} rânduri cu erori:
            <span class="mono" v-for="(er, i) in result.errors" :key="i">
              [rând {{ er.row }}: {{ er.message }}]
            </span>
          </template>
        </span>
      </div>
    </div>
  </div>
</template>
