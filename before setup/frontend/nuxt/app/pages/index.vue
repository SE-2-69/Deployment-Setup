<script setup lang="ts">
const { data, error } = await useApi<{ status: string }>('/health')
</script>

<template>
  <div>
    <h1>Nuxt 4</h1>
    <p>API = <code>http://localhost:3000</code></p>
    <p v-if="data">API ตอบกลับ: {{ data.status }}</p>
    <p v-else-if="error">เรียก API ไม่สำเร็จ: {{ error.message }}</p>
  </div>
</template>
