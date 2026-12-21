<script setup lang="ts">
const config = useRuntimeConfig()
const { data, error } = await useApi<{ status: string }>('/health')
</script>

<template>
  <div>
    <h1>Nuxt 4</h1>
    <p>apiBase = <code>{{ config.public.apiBase }}</code></p>
    <p v-if="data">API ตอบกลับ: {{ data.status }}</p>
    <p v-else-if="error">เรียก API ไม่สำเร็จ: {{ error.message }}</p>
  </div>
</template>
