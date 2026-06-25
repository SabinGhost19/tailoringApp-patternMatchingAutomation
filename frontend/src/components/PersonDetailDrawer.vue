<script setup>
import { api } from '../api.js'
import Icon from './Icon.vue'
import { MEASUREMENT_GROUPS, FIELD_BY_KEY } from '../fields.js'

const props = defineProps({
  person: { type: Object, required: true },
})
const emit = defineEmits(['close', 'edit', 'delete'])

function label(key) {
  return FIELD_BY_KEY[key] ? FIELD_BY_KEY[key].label : key
}
function val(key) {
  const v = props.person[key]
  return v === null || v === undefined || v === '' ? null : v
}
</script>

<template>
  <div class="drawer-overlay" @click.self="emit('close')">
    <aside class="drawer" role="dialog" aria-modal="true">
      <div class="drawer__header">
        <h3>{{ person.nume }}</h3>
        <button class="btn btn--icon" @click="emit('close')" aria-label="Închide">
          <Icon name="close" :size="20" />
        </button>
      </div>

      <div class="drawer__body">
        <!-- Essentials -->
        <div class="detail-section">
          <p class="fieldset-title">Detalii esențiale</p>
          <div class="detail-grid">
            <div class="detail-item">
              <span class="k">Cod veston (VST)</span>
              <span class="v" :class="{ empty: !val('vst') }">{{ val('vst') || '—' }}</span>
            </div>
            <div class="detail-item">
              <span class="k">Cod pantaloni (PNT)</span>
              <span class="v" :class="{ empty: !val('pnt') }">{{ val('pnt') || '—' }}</span>
            </div>
          </div>
        </div>

        <!-- Pattern files -->
        <div class="detail-section">
          <p class="fieldset-title">Fișiere tipar</p>
          <div class="file-row">
            <div class="meta">
              <div class="lbl">Veston</div>
              <div class="name">{{ person.jacket_file || '— neasociat —' }}</div>
            </div>
            <a
              v-if="person.jacket_file"
              class="btn btn--sm"
              :href="api.fileUrl('veston', person.id)"
            ><Icon name="download" :size="16" /> Descarcă</a>
          </div>
          <div class="file-row">
            <div class="meta">
              <div class="lbl">Pantaloni</div>
              <div class="name">{{ person.pants_file || '— neasociat —' }}</div>
            </div>
            <a
              v-if="person.pants_file"
              class="btn btn--sm"
              :href="api.fileUrl('pantaloni', person.id)"
            ><Icon name="download" :size="16" /> Descarcă</a>
          </div>
        </div>

        <!-- All measurements -->
        <div class="detail-section" v-for="group in MEASUREMENT_GROUPS" :key="group.title">
          <p class="fieldset-title">{{ group.title }}</p>
          <div class="detail-grid">
            <div class="detail-item" v-for="key in group.keys" :key="key">
              <span class="k">{{ label(key) }}</span>
              <span class="v" :class="{ empty: val(key) === null }">
                <template v-if="val(key) !== null">{{ val(key) }} <span class="muted">cm</span></template>
                <template v-else>—</template>
              </span>
            </div>
          </div>
        </div>

        <!-- Notes -->
        <div class="detail-section" v-if="val('note')">
          <p class="fieldset-title">Observații</p>
          <div class="muted">{{ person.note }}</div>
        </div>
      </div>

      <div class="drawer__footer">
        <button class="btn btn--danger" @click="emit('delete', person)">
          <Icon name="delete" :size="18" /> Șterge
        </button>
        <button class="btn btn--primary" @click="emit('edit', person)">
          <Icon name="edit" :size="18" /> Editează
        </button>
      </div>
    </aside>
  </div>
</template>
