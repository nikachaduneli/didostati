<script setup>
import { t } from '../i18n'
import { money } from '../config'
defineProps({ product: Object })
</script>

<template>
  <span class="price">
    <template v-if="product.final_price != null">
      <s v-if="product.discount_percent">{{ money(product.price) }}</s>
      <span class="now" :class="{ sale: product.discount_percent }">{{ money(product.final_price) }}</span>
    </template>
    <span v-else class="now muted">{{ t('Coming soon') }}</span>
  </span>
</template>
