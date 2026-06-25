import { ref } from 'vue'

// Whether the local app server (backend) is reachable. Updated by every API
// call and by a periodic health check in App.vue. Starts optimistic so there is
// no banner flash before the first request resolves.
export const backendOnline = ref(true)

export function setBackendOnline(value) {
  backendOnline.value = value
}

// Friendly message shown when the server is not running / not reachable.
export const OFFLINE_MESSAGE =
  'Aplicația nu este pornită. Verificați că este pornită, apoi reveniți pe această pagină.'
