<script setup>
import { t } from '../i18n'
import { computed, nextTick, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import ProductCard from '../components/ProductCard.vue'

const route = useRoute()
const router = useRouter()
const categories = ref([])
const data = ref({ results: [], count: 0, next: null, previous: null })
const loading = ref(true)

const f = reactive({
  search: route.query.search || '',
  ordering: route.query.ordering || 'newest',
  min_price: route.query.min_price || '',
  max_price: route.query.max_price || '',
  on_sale: route.query.on_sale === '1',
})
const page = computed(() => Number(route.query.page) || 1)
const slug = computed(() => route.params.slug || route.query.category || '')
const current = computed(() => categories.value.find((c) => c.slug === slug.value))
const pages = computed(() => Math.ceil(data.value.count / 12))
// On phones the filters fold away behind a button; the count says how many are in use.
const showFilters = ref(false)
const activeFilters = computed(() =>
  [route.query.search, route.query.min_price, route.query.max_price, route.query.on_sale, route.query.ordering, slug.value].filter(Boolean).length)

api('/categories/').then((d) => (categories.value = d))

async function load() {
  loading.value = true
  try {
    data.value = await api('/products/', {
      params: { ...f, on_sale: f.on_sale ? 1 : '', ordering: f.ordering, category: slug.value, page: page.value },
    })
  } finally {
    loading.value = false
  }
}
load()

function apply(p = 1) {
  showFilters.value = false
  router.push({
    path: route.path,
    query: { ...f, on_sale: f.on_sale ? 1 : '', ordering: f.ordering === 'newest' ? '' : f.ordering,
             category: route.params.slug ? '' : slug.value, page: p > 1 ? p : '' },
  })
}
watch(() => route.fullPath, load)
watch(current, (c) => c && (document.title = `${c.name} · Didostati`))

// A long collection description shows its first four lines; "Show more" opens the rest.
const desc = ref(null)
const descOpen = ref(false)
const descLong = ref(false)
function measure() {
  const el = desc.value
  descLong.value = !!el && el.scrollHeight > el.clientHeight + 1
}
watch(() => current.value?.description, () => nextTick(measure))
watch(desc, (el) => {
  if (!el) return
  measure()
  // pictures inside the text change its height once they load
  el.querySelectorAll('img').forEach((i) => i.addEventListener('load', measure, { once: true }))
})
</script>

<template>
  <h1>{{ current ? current.name : f.search ? t('Results for “{q}”', { q: f.search }) : t('All products') }}</h1>
  <template v-if="current?.description">
    <div ref="desc" class="muted rich desc" :class="{ open: descOpen, cut: descLong && !descOpen }" v-html="current.description"></div>
    <button v-if="descLong || descOpen" type="button" class="link more" :aria-expanded="descOpen" @click="descOpen = !descOpen">
      {{ descOpen ? t('Show less') : t('Show more') }}
    </button>
  </template>

  <div class="layout">
    <button type="button" class="btn ghost toggle" :aria-expanded="showFilters" aria-controls="filters" @click="showFilters = !showFilters">
      {{ showFilters ? t('Hide filters') : t('Filters') }}<span v-if="activeFilters && !showFilters" class="n">{{ activeFilters }}</span>
    </button>
    <aside id="filters" class="card" :class="{ open: showFilters }">
      <form @submit.prevent="apply()">
        <div class="field">
          <label for="s">{{ t('Search') }}</label>
          <input id="s" v-model="f.search" type="search" :placeholder="t('Name, colour, category…')" />
        </div>
        <div class="field">
          <label>{{ t('Category') }}</label>
          <div class="cats">
            <RouterLink to="/shop" :class="{ on: !slug }">{{ t('All') }}</RouterLink>
            <RouterLink v-for="c in categories" :key="c.id" :to="`/category/${c.slug}`" :class="{ on: slug === c.slug }">{{ c.name }}</RouterLink>
          </div>
        </div>
        <div class="field grid2">
          <div><label for="mn">{{ t('Min price') }}</label><input id="mn" v-model="f.min_price" type="number" min="0" /></div>
          <div><label for="mx">{{ t('Max price') }}</label><input id="mx" v-model="f.max_price" type="number" min="0" /></div>
        </div>
        <div class="field">
          <label for="o">{{ t('Sort by') }}</label>
          <select id="o" v-model="f.ordering">
            <option value="newest">{{ t('Newest') }}</option>
            <option value="price_asc">{{ t('Price: low to high') }}</option>
            <option value="price_desc">{{ t('Price: high to low') }}</option>
            <option value="name">{{ t('Name') }}</option>
          </select>
        </div>
        <div class="field"><label class="check"><input v-model="f.on_sale" type="checkbox" /> {{ t('On sale only') }}</label></div>
        <button class="btn" style="width: 100%">{{ t('Apply') }}</button>
      </form>
    </aside>

    <section>
      <p class="muted">{{ t('{n} products', { n: data.count }) }}</p>
      <div v-if="data.results.length" class="grid" :style="{ opacity: loading ? 0.5 : 1 }">
        <ProductCard v-for="p in data.results" :key="p.id" :product="p" />
      </div>
      <p v-else-if="!loading" class="card center">{{ t('Nothing found. Try different words or filters.') }}</p>

      <div v-if="pages > 1" class="pager">
        <button class="btn ghost small" :disabled="page <= 1" @click="apply(page - 1)">{{ t('← Previous') }}</button>
        <span class="muted">{{ t('Page {p} of {n}', { p: page, n: pages }) }}</span>
        <button class="btn ghost small" :disabled="page >= pages" @click="apply(page + 1)">{{ t('Next →') }}</button>
      </div>
    </section>
  </div>
</template>

<style scoped>
/* four lines of the description (line-height 1.7), fading out when there is more */
.desc { max-height: calc(1.7em * 4); overflow: hidden; }
.desc > :deep(:first-child) { margin-top: 0; }
.desc.cut { -webkit-mask-image: linear-gradient(#000 60%, transparent); mask-image: linear-gradient(#000 60%, transparent); }
.desc.open { max-height: none; }
.more { display: inline-block; margin-top: 6px; }
.layout { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 40px; align-items: start; margin-top: 18px; }
aside { position: sticky; top: 96px; }
.cats { display: flex; flex-direction: column; gap: 2px; }
.cats a { padding: 5px 10px; border-left: 2px solid transparent; color: var(--muted); }
.cats a:hover { color: var(--ink); }
.cats a.on { border-color: var(--gold); color: var(--wine); font-weight: 600; }
.pager { display: flex; justify-content: center; align-items: center; gap: 16px; margin-top: 30px; }
.layout > * { min-width: 0; }
.toggle { display: none; }
.toggle .n { display: inline-block; min-width: 22px; margin-left: 8px; padding: 0 6px; border-radius: 999px; background: var(--gold-light); color: var(--wine-deep); font-size: .8rem; }
@media (max-width: 800px) {
  .layout { grid-template-columns: minmax(0, 1fr); gap: 18px; }
  .toggle { display: block; width: 100%; }
  aside { position: static; display: none; }
  aside.open { display: block; }
}
@media (max-width: 600px) {
  .cats { flex-direction: row; flex-wrap: nowrap; overflow-x: auto; gap: 6px; padding-bottom: 4px; -webkit-overflow-scrolling: touch; }
  .cats a { white-space: nowrap; border: 1px solid var(--field-line); border-radius: var(--radius); padding: 6px 14px; }
  .cats a.on { background: var(--wine); border-color: var(--wine); color: var(--on-wine); }
  .pager { gap: 8px; }
  .pager .muted { font-size: .85rem; text-align: center; }
}
</style>
