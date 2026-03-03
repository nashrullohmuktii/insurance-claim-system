<template>
  <v-app-bar flat class="border-b border-slate-800/80" style="background-color: rgba(15, 23, 42, 0.95); backdrop-filter: blur(12px);">
    <div class="flex items-center w-full px-4 md:px-6 max-w-7xl mx-auto">
      <!-- Brand -->
      <NuxtLink to="/dashboard" class="flex items-center gap-2 no-underline">
        <div class="w-8 h-8 rounded-lg bg-primary-600 flex items-center justify-center">
          <v-icon icon="mdi-shield-check" size="18" color="white" />
        </div>
        <span class="text-white font-bold text-lg tracking-tight">ClaimGuard</span>
      </NuxtLink>

      <v-spacer />

      <!-- Role Badge -->
      <v-chip
        :color="roleColor"
        size="small"
        variant="tonal"
        :prepend-icon="roleIcon"
        class="mr-3 capitalize hidden sm:flex"
      >
        {{ authStore.role }}
      </v-chip>

      <!-- User Menu -->
      <v-menu>
        <template #activator="{ props }">
          <v-btn
            v-bind="props"
            variant="text"
            class="text-slate-300"
            :prepend-icon="'mdi-account-circle'"
          >
            <span class="hidden sm:inline">{{ authStore.user?.full_name }}</span>
          </v-btn>
        </template>
        <v-list bg-color="surface" min-width="180">
          <v-list-item
            prepend-icon="mdi-view-dashboard-outline"
            title="Dashboard"
            @click="router.push('/dashboard')"
          />
          <v-divider />
          <v-list-item
            prepend-icon="mdi-logout"
            title="Logout"
            @click="authStore.logout()"
          />
        </v-list>
      </v-menu>
    </div>
  </v-app-bar>
</template>

<script setup lang="ts">
const authStore = useAuthStore();
const router = useRouter();

const roleColor = computed(() => ({
  user: "primary", verifier: "info", approver: "secondary",
}[authStore.role ?? "user"] ?? "default"));

const roleIcon = computed(() => ({
  user: "mdi-account-outline", verifier: "mdi-magnify", approver: "mdi-gavel",
}[authStore.role ?? "user"] ?? "mdi-account"));
</script>
