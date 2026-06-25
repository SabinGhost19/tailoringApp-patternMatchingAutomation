<script setup>
defineProps({
  size: { type: [Number, String], default: 34 },
})
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 32 32"
    xmlns="http://www.w3.org/2000/svg"
    class="logo-mark"
    role="img"
    aria-label="Croitor"
  >
    <defs>
      <linearGradient :id="`logo-grad`" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#27608a" />
        <stop offset="1" stop-color="#143a5a" />
      </linearGradient>
    </defs>
    <rect width="32" height="32" rx="7.5" :fill="`url(#logo-grad)`" />
    <rect x="0.5" y="0.5" width="31" height="31" rx="7" fill="none" stroke="#ffffff" stroke-opacity="0.08" />
    <path
      d="M21 8.4 C 25 11, 17.5 13.8, 21 16.8 C 24 19.2, 18.6 21.2, 21.3 23.8"
      fill="none"
      stroke="#d7e3f1"
      stroke-width="1.5"
      stroke-linecap="round"
    />
    <path d="M10 22 L20.6 11.4" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" />
    <circle cx="21.8" cy="10.2" r="1.9" fill="none" stroke="#ffffff" stroke-width="1.5" />
  </svg>
</template>

<style scoped>
.logo-mark {
  display: block;
  border-radius: 7.5px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.18);
  flex-shrink: 0;
}
</style>
