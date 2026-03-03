<template>
  <div class="min-h-screen flex flex-col">
    <AppNavbar />
    <v-main class="flex-1">
      <slot />
    </v-main>
    <footer class="py-4 text-center text-slate-600 text-xs border-t border-slate-800/50">
      © 2026 ClaimGuard Insurance System
    </footer>
  </div>
</template>
