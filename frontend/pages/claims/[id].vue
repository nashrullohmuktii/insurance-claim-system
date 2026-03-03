<template>
  <div class="min-h-screen py-8 px-4 max-w-4xl mx-auto animate-fade-in">
    <!-- Back button -->
    <v-btn variant="text" prepend-icon="mdi-arrow-left" class="mb-6 text-slate-400" @click="router.back()">
      Back to Dashboard
    </v-btn>

    <div v-if="claimStore.loading" class="flex justify-center py-20">
      <v-progress-circular indeterminate color="primary" size="48" />
    </div>

    <div v-else-if="!claimStore.currentClaim" class="text-center py-20">
      <p class="text-slate-400">Claim not found.</p>
    </div>

    <div v-else class="grid gap-6">
      <!-- Claim Header -->
      <v-card class="glass" elevation="0">
        <v-card-text class="p-6">
          <div class="flex items-start justify-between gap-4 flex-wrap">
            <div class="flex-1">
              <div class="flex items-center gap-3 mb-3 flex-wrap">
                <StatusBadge :status="claimStore.currentClaim.status" />
                <span class="text-slate-500 text-xs font-mono">
                  #{{ claimStore.currentClaim.id.slice(-12).toUpperCase() }}
                </span>
              </div>
              <h1 class="text-2xl font-bold text-white mb-2">{{ claimStore.currentClaim.title }}</h1>
              <p class="text-slate-400">{{ claimStore.currentClaim.description }}</p>
            </div>
            <div class="text-right">
              <p class="text-3xl font-extrabold text-white">{{ formatCurrency(claimStore.currentClaim.claimant_amount) }}</p>
              <p class="text-slate-500 text-sm">Claim Amount</p>
            </div>
          </div>

          <!-- Meta info -->
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-700/50">
            <div>
              <p class="text-slate-500 text-xs uppercase tracking-wider mb-1">Claimant</p>
              <p class="text-white text-sm font-medium">{{ claimStore.currentClaim.owner_name }}</p>
            </div>
            <div>
              <p class="text-slate-500 text-xs uppercase tracking-wider mb-1">Email</p>
              <p class="text-white text-sm font-medium">{{ claimStore.currentClaim.owner_email }}</p>
            </div>
            <div>
              <p class="text-slate-500 text-xs uppercase tracking-wider mb-1">Created</p>
              <p class="text-white text-sm font-medium">{{ formatDate(claimStore.currentClaim.created_at) }}</p>
            </div>
            <div>
              <p class="text-slate-500 text-xs uppercase tracking-wider mb-1">Updated</p>
              <p class="text-white text-sm font-medium">{{ formatDate(claimStore.currentClaim.updated_at) }}</p>
            </div>
          </div>

          <!-- Notes -->
          <div v-if="claimStore.currentClaim.notes" class="mt-4 p-3 rounded-lg bg-slate-800/50 border border-slate-700/50">
            <p class="text-slate-400 text-xs uppercase tracking-wider mb-1">Notes</p>
            <p class="text-slate-300 text-sm">{{ claimStore.currentClaim.notes }}</p>
          </div>
        </v-card-text>
      </v-card>

      <!-- Activity Timeline -->
      <v-card class="glass" elevation="0">
        <v-card-title class="px-6 pt-6 pb-4 text-lg font-semibold text-white flex items-center gap-2">
          <v-icon icon="mdi-timeline-clock-outline" color="primary" />
          Activity Timeline
        </v-card-title>
        <v-card-text class="px-6 pb-6">
          <ActivityTimeline v-if="claimStore.activityLogs.length" :logs="claimStore.activityLogs" />
          <p v-else class="text-slate-500 text-sm">No activity recorded yet.</p>
        </v-card-text>
      </v-card>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ["auth"] });

const router = useRouter();
const route = useRoute();
const claimStore = useClaimStore();

const claimId = route.params.id as string;

onMounted(() => claimStore.fetchClaim(claimId));

const formatCurrency = (amount: number) =>
  new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(amount);

const formatDate = (d: string) =>
  new Date(d).toLocaleDateString("id-ID", { day: "numeric", month: "short", year: "numeric" });
</script>
