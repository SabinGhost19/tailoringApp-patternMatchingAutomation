<script setup>
import { ref, computed } from 'vue'
import { api } from '../api.js'
import Icon from './Icon.vue'
import DiffTable from './DiffTable.vue'

const props = defineProps({
  garment: { type: String, required: true }, // 'veston' | 'pantaloni'
  title: { type: String, required: true },
  data: { type: Object, required: true }, // { feature_set, used_features, results, note }
})

const best = computed(() => props.data.results && props.data.results[0])
const others = computed(() => (props.data.results ? props.data.results.slice(1) : []))

const expanded = ref(new Set())
function toggle(id) {
  const next = new Set(expanded.value)
  next.has(id) ? next.delete(id) : next.add(id)
  expanded.value = next
}

function badgeClass(closeness) {
  if (closeness === 'Foarte apropiat' || closeness === 'Apropiat') return 'badge--good'
  if (closeness === 'Acceptabil') return 'badge--mid'
  return 'badge--far'
}
</script>

<template>
  <div class="card">
    <div class="card__header">
      <Icon :name="garment === 'veston' ? 'apparel' : 'checkroom'" :size="18" />
      {{ title }}
    </div>
    <div class="card__body">
      <div v-if="data.note" class="empty-state" style="padding: 28px">
        <Icon name="info" :size="30" />
        {{ data.note }}
      </div>
      <div v-else-if="!best" class="empty-state" style="padding: 28px">
        <Icon name="search_off" :size="30" />
        Nicio potrivire disponibilă.
      </div>
      <template v-else>
        <div class="result-best">
          <div class="result-head">
            <div class="percent-box">
              <div class="pct">{{ best.match_percent }}<small>%</small></div>
              <div class="lbl">potrivire</div>
            </div>
            <div class="result-head__main">
              <div class="file">{{ best.file }}</div>
              <div class="who">Tipar de la {{ best.name }}</div>
              <div class="actions">
                <span class="badge" :class="badgeClass(best.closeness)">{{ best.closeness }}</span>
                <a class="btn btn--sm" :href="api.fileUrl(garment, best.person_id)" style="margin-left: 8px">
                  <Icon name="download" :size="16" /> Descarcă .gemx
                </a>
              </div>
            </div>
          </div>

          <div class="diff">
            <h4>Diferențe față de client (cm)</h4>
            <DiffTable :differences="best.differences" />
          </div>
        </div>

        <div class="candidates" v-if="others.length">
          <h4>Alte potriviri apropiate</h4>
          <div class="candidate" v-for="c in others" :key="c.person_id">
            <div class="candidate__row" @click="toggle(c.person_id)">
              <span class="candidate__pct">{{ c.match_percent }}%</span>
              <div class="candidate__main">
                <div class="file">{{ c.file }}</div>
                <div class="who">{{ c.name }} · {{ c.closeness }}</div>
              </div>
              <a
                class="btn btn--icon"
                :href="api.fileUrl(garment, c.person_id)"
                @click.stop
                title="Descarcă .gemx"
              ><Icon name="download" :size="18" /></a>
              <Icon :name="expanded.has(c.person_id) ? 'expand_less' : 'expand_more'" :size="20" />
            </div>
            <div class="candidate__body" v-if="expanded.has(c.person_id)">
              <DiffTable :differences="c.differences" />
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>
