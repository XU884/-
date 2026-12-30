<template>
  <div />
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'

const router = useRouter()
const store = useUserStore()

const roleHome = { ADMIN: '/admin/dashboard', TEACHER: '/teacher/courses', STUDENT: '/student/scores' }

onMounted(() => {
  router.replace(roleHome[store.role] || '/login')
})
</script>
