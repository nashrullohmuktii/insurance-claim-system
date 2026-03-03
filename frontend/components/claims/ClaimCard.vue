<template>
  <v-card
    class="cursor-pointer transition-all duration-200 hover:border-primary-500/50"
    elevation="0"
    @click="$emit('click')"
  >
    <v-card-text class="p-5">
      <div class="flex items-start justify-between gap-3">
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-2 flex-wrap">
            <StatusBadge :status="claim.status" />
            <span class="text-slate-500 text-xs">
              #{{ claim.id.slice(-8).toUpperCase() }}
            </span>
          </div>
          <h3 class="text-white font-semibold text-base leading-snug truncate mb-1">
            {{ claim.title }}
          </h3>
          <p class="text-slate-400 text-sm line-clamp-2">{{ claim.description }}</p>
          <div class="flex items-center gap-4 mt-3 text-xs text-slate-500">
            <span class="flex items-center gap-1">
              <v-icon icon="mdi-account-outline" size="12" />
              {{ claim.owner_name }}
            </span>
            <span class="flex items-center gap-1">
              <v-icon icon="mdi-calendar-outline" size="12" />
              {{ formatDate(claim.created_at) }}
            </span>
          </div>
        </div>
        <div class="text-right flex-shrink-0">
          <p class="text-white font-bold text-lg">
            {{ formatCurrency(claim.claimant_amount) }}
          </p>
          <p class="text-slate-500 text-xs mt-0.5">Claim Amount</p>
        </div>
      </div>

      <!-- Slot for role-specific action buttons -->
      <div v-if="$slots.actions" class="mt-4 pt-4 border-t border-slate-700/50 flex justify-end gap-2">
        <slot name="actions" />
      </div>
    </v-card-text>
  </v-card>
</template>

<script setup lang="ts">
import type { Claim } from "~/types";

defineProps<{ claim: Claim }>();
defineEmits<{ click: [] }>();

const formatCurrency = (amount: number) =>
  new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(amount);

const formatDate = (dateStr: string) =>
  new Date(dateStr).toLocaleDateString("id-ID", { day: "numeric", month: "short", year: "numeric" });
</script>
