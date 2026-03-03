<template>
  <v-chip
    :color="statusConfig[status].color"
    :prepend-icon="statusConfig[status].icon"
    size="small"
    variant="tonal"
    class="font-medium capitalize"
  >
    {{ status }}
  </v-chip>
</template>

<script setup lang="ts">
import type { ClaimStatus } from "~/types";

defineProps<{ status: ClaimStatus }>();

const statusConfig: Record<ClaimStatus, { color: string; icon: string }> = {
  draft: { color: "default", icon: "mdi-pencil-outline" },
  submitted: { color: "info", icon: "mdi-send-outline" },
  reviewed: { color: "warning", icon: "mdi-clipboard-check-outline" },
  approved: { color: "success", icon: "mdi-check-circle-outline" },
  rejected: { color: "error", icon: "mdi-close-circle-outline" },
};
</script>
