<script setup>
import { reactive, ref, watch, computed } from 'vue'
import { FORM_GROUPS, FIELD_BY_KEY, FIELDS } from '../fields.js'
import { api } from '../api.js'
import Icon from './Icon.vue'

const props = defineProps({
  person: { type: Object, default: null }, // null => create
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['save', 'close', 'changed'])

const isEdit = computed(() => !!(props.person && props.person.id))
const localError = ref('')
const uploadError = ref('')
const uploading = reactive({ veston: false, pantaloni: false })

function blankForm() {
  return Object.fromEntries(FIELDS.map((f) => [f.key, '']))
}

const form = reactive(blankForm())

watch(
  () => props.person,
  (p) => {
    const base = blankForm()
    if (p) {
      for (const f of FIELDS) {
        base[f.key] = p[f.key] === null || p[f.key] === undefined ? '' : p[f.key]
      }
    }
    Object.assign(form, base)
    localError.value = ''
    uploadError.value = ''
  },
  { immediate: true }
)

function fieldOf(key) {
  return FIELD_BY_KEY[key]
}

function submit() {
  if (!String(form.nume || '').trim()) {
    localError.value = 'Câmpul „Nume” este obligatoriu.'
    return
  }
  const payload = {}
  for (const f of FIELDS) {
    const value = form[f.key]
    payload[f.key] = value === '' ? null : value
  }
  emit('save', payload)
}

async function onUpload(garment, event) {
  const file = event.target.files && event.target.files[0]
  if (!file) return
  uploading[garment] = true
  uploadError.value = ''
  try {
    const res = await api.uploadGemx(garment, props.person.id, file)
    form[garment === 'veston' ? 'jacket_file' : 'pants_file'] = res.filename
    emit('changed', res.person)
  } catch (e) {
    if (!e.isNetwork) uploadError.value = e.message
  } finally {
    uploading[garment] = false
    event.target.value = ''
  }
}
</script>

<template>
  <div class="dialog-overlay" @click.self="emit('close')">
    <div class="dialog" role="dialog" aria-modal="true">
      <div class="dialog__header">
        <h3>{{ isEdit ? 'Editează persoană' : 'Adaugă persoană' }}</h3>
        <button class="btn btn--icon" @click="emit('close')" aria-label="Închide">
          <Icon name="close" :size="20" />
        </button>
      </div>
      <div class="dialog__body">
        <div v-if="localError" class="alert alert--error"><Icon name="error" :size="18" /> {{ localError }}</div>
        <form @submit.prevent="submit">
          <div class="form-group" v-for="group in FORM_GROUPS" :key="group.title">
            <p class="fieldset-title">{{ group.title }}</p>
            <div class="field-grid">
              <div class="field" v-for="key in group.keys" :key="key">
                <label :for="`f-${key}`">{{ fieldOf(key).label }}</label>
                <div class="input-wrap">
                  <input
                    :id="`f-${key}`"
                    v-model="form[key]"
                    :type="fieldOf(key).kind === 'number' ? 'number' : 'text'"
                    :step="fieldOf(key).kind === 'number' ? '0.1' : undefined"
                    :class="{ 'has-unit': fieldOf(key).unit }"
                    autocomplete="off"
                  />
                  <span class="unit" v-if="fieldOf(key).unit">{{ fieldOf(key).unit }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- .gemx upload, only for an existing person -->
          <div class="form-group" v-if="isEdit">
            <p class="fieldset-title">Încarcă fișier tipar (.gemx)</p>
            <p class="muted" style="margin-top: 0; font-size: 12.5px">
              Fișierul se mută în arhivă cu un nume generat automat după numele persoanei.
              Fișierul asociat anterior nu este șters.
            </p>
            <div v-if="uploadError" class="alert alert--error"><Icon name="error" :size="18" /> {{ uploadError }}</div>
            <div class="upload-row">
              <div class="meta">
                <div class="lbl">Veston</div>
                <div class="name">{{ form.jacket_file || '— neasociat —' }}</div>
              </div>
              <label class="btn btn--sm">
                <Icon name="upload_file" :size="16" />
                {{ uploading.veston ? 'Se încarcă…' : 'Încarcă' }}
                <input type="file" accept=".gemx" style="display: none" :disabled="uploading.veston"
                       @change="(e) => onUpload('veston', e)" />
              </label>
            </div>
            <div class="upload-row">
              <div class="meta">
                <div class="lbl">Pantaloni</div>
                <div class="name">{{ form.pants_file || '— neasociat —' }}</div>
              </div>
              <label class="btn btn--sm">
                <Icon name="upload_file" :size="16" />
                {{ uploading.pantaloni ? 'Se încarcă…' : 'Încarcă' }}
                <input type="file" accept=".gemx" style="display: none" :disabled="uploading.pantaloni"
                       @change="(e) => onUpload('pantaloni', e)" />
              </label>
            </div>
          </div>
        </form>
      </div>
      <div class="dialog__footer">
        <button class="btn" @click="emit('close')" :disabled="saving">Anulează</button>
        <button class="btn btn--primary" @click="submit" :disabled="saving">
          <Icon name="save" :size="18" /> {{ saving ? 'Se salvează…' : 'Salvează' }}
        </button>
      </div>
    </div>
  </div>
</template>
