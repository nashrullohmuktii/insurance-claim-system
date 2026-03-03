<template>
  <v-app>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </v-app>
</template>

<script setup lang="ts">
const authStore = useAuthStore();

// Restore auth state from cookie on app init
onMounted(async () => {
  await authStore.initFromCookie();
});
</script>
