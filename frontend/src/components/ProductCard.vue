<script setup>
import { computed, ref } from 'vue'
import { t } from '../i18n'
import PriceTag from './PriceTag.vue'
const props = defineProps({ product: Object })

// Hovering a card plays the product's video over its picture; the picture stays until the video is playing.
const hover = ref(false)
const ready = ref(false)
const soon = computed(() => props.product.status === 'coming_soon')
function leave() {
  hover.value = false
  ready.value = false
}
</script>

<template>
  <RouterLink :to="`/product/${product.slug}`" class="card-p" @mouseenter="hover = true" @mouseleave="leave">
    <div class="pic">
      <img v-if="product.image" :src="product.image" :alt="product.name" loading="lazy" />
      <video v-if="product.video && hover" :src="product.video" :class="{ ready }" autoplay muted loop playsinline preload="auto" aria-hidden="true" @playing="ready = true"></video>
      <span v-if="product.is_collection" class="tag coll">{{ t('Collection') }}</span>
      <span v-if="product.discount_percent && !soon" class="tag">-{{ product.discount_percent }}%</span>
      <span v-if="soon" class="ribbon">{{ t('Coming soon') }}</span>
    </div>
    <div class="info">
      <small class="muted">{{ product.category_name }}</small>
      <h3>{{ product.name }}</h3>
      <div class="row">
        <PriceTag :product="product" />
        <span class="dots">
          <i v-for="c in product.colors" :key="c.id" :style="{ background: c.hex }" :title="c.name"></i>
        </span>
      </div>
    </div>
  </RouterLink>
</template>

<style scoped>
.card-p { display: block; }
.pic { position: relative; aspect-ratio: 1; background: var(--plate); border-radius: var(--radius); overflow: hidden; }
.pic img, .pic video { width: 100%; height: 100%; object-fit: cover; transition: transform .4s ease; }
.pic video { position: absolute; inset: 0; opacity: 0; transition: opacity .3s ease; }
.pic video.ready { opacity: 1; }
.card-p:hover .pic img { transform: scale(1.03); }
.card-p:hover h3 { text-decoration: underline; text-decoration-color: var(--gold); text-decoration-thickness: 1.5px; text-underline-offset: 4px; }
.tag { position: absolute; top: 10px; left: 10px; background: var(--gold-light); color: var(--wine-deep); font-size: .8rem; font-weight: 600; padding: 2px 8px; border-radius: var(--radius); font-variant-numeric: tabular-nums; }
.tag.coll { background: var(--wine); color: var(--on-wine); left: auto; right: 10px; }
/* diagonal band across the top-left corner, same as on the product page */
.ribbon { position: absolute; top: 16px; left: -40px; width: 160px; transform: rotate(-45deg); text-align: center; background: var(--ribbon); color: var(--on-wine); border-block: 2px solid var(--gold-light); font-size: .72rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; padding: 4px 0; box-shadow: 0 2px 6px rgba(43, 26, 33, .25); pointer-events: none; }
.info { padding-top: 12px; }
small { font-size: .85rem; }
h3 { font-size: 1.3rem; margin: 0 0 6px; }
.row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.dots { display: flex; gap: 5px; }
.dots i { width: 12px; height: 12px; border-radius: 50%; box-shadow: inset 0 0 0 1px rgba(43, 26, 33, .2); display: block; }
@media (max-width: 600px) {
  h3 { font-size: 1.1rem; }
  .tag { top: 6px; left: 6px; font-size: .72rem; }
  .ribbon { top: 11px; left: -34px; width: 124px; font-size: .58rem; padding: 3px 0; }
  .row { flex-wrap: wrap; gap: 4px; }
}
@media (prefers-reduced-motion: reduce) { .pic img, .pic video { transition: none; } }
</style>
