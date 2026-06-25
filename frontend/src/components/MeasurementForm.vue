<script setup>
import { reactive } from 'vue'
import { vestonFields, pantaloniFields } from '../fields.js'
import Icon from './Icon.vue'

const props = defineProps({
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['submit', 'clear'])

// Veston and pantaloni measurements are independent keys (v_* / p_*).
const allFields = [...vestonFields, ...pantaloniFields]
const form = reactive(Object.fromEntries(allFields.map((f) => [f.key, ''])))

function submit() {
  const measurements = {}
  for (const key of Object.keys(form)) {
    const value = form[key]
    if (value !== '' && value !== null && value !== undefined) measurements[key] = value
  }
  emit('submit', measurements)
}

function reset() {
  for (const key of Object.keys(form)) form[key] = ''
  emit('clear')
}
</script>

<template>
  <form class="card meas-card" @submit.prevent="submit">
    <div class="card__header">
      <Icon name="straighten" :size="18" />
      Măsurători client nou
    </div>

    <div class="card__body">
      <div class="grid-2 meas-grid">
        <section class="meas-section">
          <div class="meas-section__head">
            <span class="meas-section__title">Veston</span>
            <span class="meas-section__count">{{ vestonFields.length }} măsurători</span>
          </div>
          <div class="meas-list">
            <div class="meas-field" v-for="f in vestonFields" :key="f.key">
              <label :for="`m-${f.key}`">{{ f.label }}</label>
              <div class="input-wrap">
                <input
                  :id="`m-${f.key}`"
                  v-model="form[f.key]"
                  type="number"
                  step="0.1"
                  inputmode="decimal"
                  class="has-unit meas-input"
                  autocomplete="off"
                />
                <span class="unit">{{ f.unit }}</span>
              </div>
            </div>
          </div>
        </section>

        <section class="meas-section">
          <div class="meas-section__head">
            <span class="meas-section__title">Pantaloni</span>
            <span class="meas-section__count">{{ pantaloniFields.length }} măsurători</span>
          </div>
          <div class="meas-list">
            <div class="meas-field" v-for="f in pantaloniFields" :key="f.key">
              <label :for="`p-${f.key}`">{{ f.label }}</label>
              <div class="input-wrap">
                <input
                  :id="`p-${f.key}`"
                  v-model="form[f.key]"
                  type="number"
                  step="0.1"
                  inputmode="decimal"
                  class="has-unit meas-input"
                  autocomplete="off"
                />
                <span class="unit">{{ f.unit }}</span>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>

    <div class="meas-footer">
      <span class="muted meas-hint">
        <Icon name="info" :size="16" />
        Talie, șold și bust se introduc ca valori 1/2 (jumătate). Câmpurile goale sunt ignorate.
      </span>
      <div class="btn-row">
        <button type="button" class="btn" @click="reset" :disabled="loading">Golește</button>
        <button type="submit" class="btn btn--primary" :disabled="loading">
          <Icon name="search" :size="18" /> {{ loading ? 'Se caută…' : 'Caută potrivire' }}
        </button>
      </div>
    </div>
  </form>
</template>
