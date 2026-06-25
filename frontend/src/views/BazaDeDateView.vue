<script setup>
import { ref, onActivated } from 'vue'
import { api } from '../api.js'
import Icon from '../components/Icon.vue'
import PersonTable from '../components/PersonTable.vue'
import PersonDetailDrawer from '../components/PersonDetailDrawer.vue'
import PersonFormDialog from '../components/PersonFormDialog.vue'
import CsvImport from '../components/CsvImport.vue'

const persons = ref([])
const loading = ref(false)
const error = ref('')
const search = ref('')

const detailPerson = ref(null)
const editOpen = ref(false)
const editPerson = ref(null)
const saving = ref(false)

let searchTimer = null

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await api.listPersons(search.value.trim())
    persons.value = data.persons
    // keep an open detail drawer in sync with refreshed data
    if (detailPerson.value) {
      const fresh = persons.value.find((p) => p.id === detailPerson.value.id)
      detailPerson.value = fresh || null
    }
  } catch (e) {
    if (!e.isNetwork) error.value = e.message
  } finally {
    loading.value = false
  }
}

function onSearchInput() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(load, 200)
}

function openDetail(person) {
  detailPerson.value = person
}
function closeDetail() {
  detailPerson.value = null
}

function openCreate() {
  editPerson.value = null
  editOpen.value = true
}
function openEdit(person) {
  editPerson.value = person
  detailPerson.value = null // avoid stacking drawer under dialog
  editOpen.value = true
}
function closeEdit() {
  editOpen.value = false
  editPerson.value = null
}

async function onSave(payload) {
  saving.value = true
  error.value = ''
  try {
    if (editPerson.value && editPerson.value.id) {
      await api.updatePerson(editPerson.value.id, payload)
    } else {
      await api.createPerson(payload)
    }
    closeEdit()
    await load()
  } catch (e) {
    if (!e.isNetwork) error.value = e.message
  } finally {
    saving.value = false
  }
}

// .gemx uploaded from within the edit dialog -> refresh underlying data quietly
async function onUploaded() {
  await load()
}

async function onDelete(person) {
  if (!window.confirm(`Ștergeți definitiv persoana „${person.nume}”?`)) return
  error.value = ''
  try {
    await api.deletePerson(person.id)
    closeDetail()
    await load()
  } catch (e) {
    if (!e.isNetwork) error.value = e.message
  }
}

// Runs on first mount and on every return to this tab (kept alive), so the
// table reflects any changes made elsewhere.
onActivated(load)
</script>

<template>
  <div>
    <h1 class="page-title">Bază de date de referință</h1>
    <p class="page-subtitle">
      Persoanele cu măsurători reale și fișierele de tipar asociate, folosite la potrivirea
      clienților noi. Apăsați pe o linie pentru a vedea toate măsurătorile.
    </p>

    <div v-if="error" class="alert alert--error"><Icon name="error" :size="18" /> {{ error }}</div>

    <CsvImport @imported="load" style="margin-bottom: 18px" />

    <div class="card">
      <div class="card__body">
        <div class="toolbar">
          <div class="search-wrap">
            <Icon name="search" :size="20" />
            <input
              v-model="search"
              class="search-input"
              type="search"
              placeholder="Caută după nume…"
              @input="onSearchInput"
            />
          </div>
          <button class="btn btn--primary" @click="openCreate">
            <Icon name="person_add" :size="18" /> Adaugă persoană
          </button>
        </div>

        <div v-if="loading" class="spinner">Se încarcă…</div>
        <PersonTable v-else-if="persons.length" :persons="persons" @open="openDetail" />
        <div v-else class="empty-state">
          <Icon name="inbox" :size="34" />
          {{ search ? 'Niciun rezultat pentru căutare.' : 'Baza de date este goală.' }}
        </div>
      </div>
    </div>

    <PersonDetailDrawer
      v-if="detailPerson"
      :person="detailPerson"
      @close="closeDetail"
      @edit="openEdit"
      @delete="onDelete"
    />

    <PersonFormDialog
      v-if="editOpen"
      :person="editPerson"
      :saving="saving"
      @save="onSave"
      @close="closeEdit"
      @changed="onUploaded"
    />
  </div>
</template>
