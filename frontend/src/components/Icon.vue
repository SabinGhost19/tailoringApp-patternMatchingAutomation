<script setup>
defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 20 },
  fill: { type: Boolean, default: false },
})
</script>

<template>
  <span
    class="material-symbols-outlined icon"
    :style="{ fontSize: typeof size === 'number' ? size + 'px' : size, '--icon-fill': fill ? 1 : 0 }"
    aria-hidden="true"
  >{{ name }}</span>
</template>
