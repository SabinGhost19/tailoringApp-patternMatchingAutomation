<script setup>
import Icon from './Icon.vue'

defineProps({
  persons: { type: Array, default: () => [] },
})
const emit = defineEmits(['open'])

function fmt(value) {
  return value === null || value === undefined || value === '' ? '—' : value
}
</script>

<template>
  <div class="table-wrap">
    <table class="data">
      <thead>
        <tr>
          <th>Nume</th>
          <th>Fișier veston</th>
          <th>Fișier pantaloni</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in persons" :key="p.id" class="clickable" @click="emit('open', p)">
          <td>{{ p.nume }}</td>
          <td class="mono">{{ fmt(p.jacket_file) }}</td>
          <td class="mono">{{ fmt(p.pants_file) }}</td>
          <td class="chev"><Icon name="chevron_right" :size="20" /></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
