<script setup>
defineProps({
  differences: { type: Array, required: true },
})

function deltaClass(delta) {
  if (delta === null || delta === undefined) return 'delta--na'
  const a = Math.abs(delta)
  if (a <= 1) return 'delta--ok'
  if (a <= 2.5) return 'delta--mid'
  return 'delta--hi'
}

function fmtDelta(delta) {
  if (delta === null || delta === undefined) return '—'
  const s = Number.isInteger(delta) ? String(delta) : delta.toFixed(1)
  return (delta > 0 ? '+' : '') + s
}

function fmtVal(value) {
  return value === null || value === undefined ? '—' : value
}
</script>

<template>
  <table class="diff-table">
    <thead>
      <tr>
        <th>Măsurătoare</th>
        <th>Client</th>
        <th>Referință</th>
        <th>Δ cm</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="d in differences" :key="d.key" :class="{ 'diff-priority': d.priority }">
        <td>
          <span v-if="d.priority" class="prio-dot" title="Măsurătoare prioritară"></span>
          {{ d.label }}
        </td>
        <td class="val">{{ fmtVal(d.client) }}</td>
        <td class="val">{{ fmtVal(d.reference) }}</td>
        <td><span class="delta" :class="deltaClass(d.delta)">{{ fmtDelta(d.delta) }}</span></td>
      </tr>
    </tbody>
  </table>
</template>
