<template>
  <div class="relative">
    <!-- Vertical line -->
    <div class="absolute left-4 top-0 bottom-0 w-0.5 bg-gradient-to-b from-primary-500/60 via-slate-700/40 to-transparent" />

    <div
      v-for="(log, index) in logs"
      :key="log.id"
      class="relative flex gap-4 pb-6 last:pb-0"
    >
      <!-- Icon dot -->
      <div
        class="relative z-10 flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center border-2 shadow-lg"
        :class="actionConfig[log.action]?.bgClass ?? 'bg-slate-700 border-slate-600'"
      >
        <v-icon :icon="actionConfig[log.action]?.icon ?? 'mdi-circle'" size="14" :color="actionConfig[log.action]?.iconColor ?? 'white'" />
      </div>

      <!-- Content -->
      <div class="flex-1 pt-0.5">
        <div class="flex items-center justify-between gap-2 flex-wrap">
          <p class="text-white text-sm font-semibold capitalize">
            {{ actionLabel[log.action] ?? log.action.replace(/_/g, " ") }}
          </p>
          <span class="text-slate-500 text-xs">
            {{ formatDateTime(log.timestamp) }}
          </span>
        </div>
        <p class="text-slate-400 text-xs mt-0.5">
          {{ log.performed_by_name }}
          <span class="text-slate-600 capitalize">({{ log.performed_by_role }})</span>
        </p>
        <div v-if="log.from_status" class="flex items-center gap-1 mt-1.5 text-xs">
          <v-chip size="x-small" variant="tonal" class="capitalize">{{ log.from_status }}</v-chip>
          <v-icon icon="mdi-arrow-right" size="12" color="slate-500" />
          <v-chip size="x-small" variant="tonal" :color="toStatusColor(log.to_status)" class="capitalize">
            {{ log.to_status }}
          </v-chip>
        </div>
        <p v-if="log.notes" class="text-slate-400 text-xs mt-1.5 italic border-l-2 border-slate-700 pl-2">
          {{ log.notes }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ActivityLog, ActivityAction } from "~/types";

defineProps<{ logs: ActivityLog[] }>();

const actionConfig: Record<ActivityAction, { bgClass: string; icon: string; iconColor: string }> = {
  claim_created:   { bgClass: "bg-slate-700 border-slate-600",    icon: "mdi-file-plus-outline",    iconColor: "grey-lighten-1" },
  claim_submitted: { bgClass: "bg-blue-500/20 border-blue-500",   icon: "mdi-send-outline",          iconColor: "info" },
  claim_reviewed:  { bgClass: "bg-amber-500/20 border-amber-500", icon: "mdi-clipboard-check",       iconColor: "warning" },
  claim_approved:  { bgClass: "bg-green-500/20 border-green-500", icon: "mdi-check-circle",          iconColor: "success" },
  claim_rejected:  { bgClass: "bg-red-500/20 border-red-500",     icon: "mdi-close-circle",          iconColor: "error" },
};

const actionLabel: Record<ActivityAction, string> = {
  claim_created:   "Claim Created",
  claim_submitted: "Claim Submitted",
  claim_reviewed:  "Claim Reviewed",
  claim_approved:  "Claim Approved",
  claim_rejected:  "Claim Rejected",
};

const toStatusColor = (status: string | null) => {
  const map: Record<string, string> = { approved: "success", rejected: "error", reviewed: "warning", submitted: "info" };
  return map[status ?? ""] ?? "default";
};

const formatDateTime = (d: string) =>
  new Date(d).toLocaleString("id-ID", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
</script>
