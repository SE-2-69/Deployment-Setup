<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, API_URL } from '../lib/api'

const status = ref('กำลังเรียก API...')
onMounted(async () => {
  try {
    const data = await api<{ status: string }>('/health')
    status.value = `API ตอบกลับ: ${data.status}`
  } catch (e) {
    status.value = `เรียก API ไม่สำเร็จ (${(e as Error).message})`
  }
})
</script>

<template>
  <h1>Vue + Vite</h1>
  <p>API_URL = <code>{{ API_URL || '(โดเมนเดียวกับหน้าเว็บ)' }}</code></p>
  <p>{{ status }}</p>
</template>
