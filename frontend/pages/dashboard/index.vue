<template>
  <!-- Role-based dashboard redirect -->
</template>

<script setup lang="ts">
definePageMeta({ middleware: ["auth"] });

const authStore = useAuthStore();
const router = useRouter();

onMounted(() => {
  if (!authStore.isAuthenticated) {
    router.push("/login");
    return;
  }
  // Redirect to role-specific dashboard
  const role = authStore.role;
  if (role === "user") router.push("/dashboard/user");
  else if (role === "verifier") router.push("/dashboard/verifier");
  else if (role === "approver") router.push("/dashboard/approver");
  else router.push("/login");
});
</script>
