<template>
  <div class="min-h-screen py-8 px-4 max-w-5xl mx-auto animate-fade-in">
    <div class="mb-8">
      <div class="flex items-center gap-3 mb-1">
        <div class="w-10 h-10 rounded-xl bg-purple-500/20 flex items-center justify-center">
          <v-icon icon="mdi-gavel" color="secondary" size="20" />
        </div>
        <h1 class="text-2xl font-bold text-white">Approval Queue</h1>
      </div>
      <p class="text-slate-400 text-sm">Claims awaiting your final decision</p>
    </div>

    <v-alert v-if="claimStore.error" type="error" variant="tonal" class="mb-4" density="compact">{{ claimStore.error }}</v-alert>

    <div v-if="claimStore.loading" class="flex justify-center py-16">
      <v-progress-circular indeterminate color="secondary" size="48" />
    </div>

    <div v-else-if="claimStore.claims.length === 0" class="text-center py-20">
      <v-icon icon="mdi-gavel" size="64" color="secondary" class="opacity-40 mb-4" />
      <p class="text-slate-400 text-lg font-medium">No pending decisions</p>
      <p class="text-slate-500 text-sm mt-1">All reviewed claims have been decided</p>
    </div>

    <div v-else class="flex flex-col gap-4">
      <div class="grid gap-4">
        <ClaimCard
          v-for="claim in claimStore.claims"
          :key="claim.id"
          :claim="claim"
          @click="router.push(`/claims/${claim.id}`)"
        >
          <template #actions>
            <v-btn
              :id="`approve-claim-${claim.id}`"
              size="small"
              color="success"
              variant="tonal"
              prepend-icon="mdi-check-circle-outline"
              :loading="claimStore.isSubmitting(`decide-${claim.id}`)"
              :disabled="claimStore.isSubmitting(`decide-${claim.id}`)"
              @click.stop="openDecideDialog(claim.id, 'approved')"
            >
              Approve
            </v-btn>
            <v-btn
              :id="`reject-claim-${claim.id}`"
              size="small"
              color="error"
              variant="tonal"
              prepend-icon="mdi-close-circle-outline"
              :loading="claimStore.isSubmitting(`decide-${claim.id}`)"
              :disabled="claimStore.isSubmitting(`decide-${claim.id}`)"
              @click.stop="openDecideDialog(claim.id, 'rejected')"
            >
              Reject
            </v-btn>
          </template>
        </ClaimCard>
      </div>

      <!-- Pagination -->
      <div v-if="Math.ceil(claimStore.totalClaims / claimStore.itemsPerPage) > 1" class="mt-4 flex justify-center">
        <v-pagination
          v-model="claimStore.currentPage"
          :length="Math.ceil(claimStore.totalClaims / claimStore.itemsPerPage)"
          @update:model-value="claimStore.fetchClaims"
          color="secondary"
          rounded="circle"
        ></v-pagination>
      </div>
    </div>

    <!-- Decision Dialog -->
    <v-dialog v-model="decideDialog" max-width="480" persistent>
      <v-card class="glass" elevation="0">
        <v-card-title class="px-6 pt-6 font-semibold">
          {{ pendingDecision === 'approved' ? '✅ Approve Claim' : '❌ Reject Claim' }}
        </v-card-title>
        <v-card-text class="px-6 pb-2">
          <v-textarea v-model="decisionNotes" label="Notes / Reason (optional)" rows="4" />
        </v-card-text>
        <v-card-actions class="px-6 pb-6 gap-2">
          <v-spacer />
          <v-btn variant="tonal" @click="decideDialog = false">Cancel</v-btn>
          <v-btn
            :color="pendingDecision === 'approved' ? 'success' : 'error'"
            :loading="claimStore.isSubmitting(`decide-${selectedClaimId}`)"
            :disabled="claimStore.isSubmitting(`decide-${selectedClaimId}`)"
            @click="handleDecide"
          >
            Confirm {{ pendingDecision === 'approved' ? 'Approval' : 'Rejection' }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup lang="ts">
import { roleGuard } from "~/middleware/role";
import type { Claim } from "~/types";
definePageMeta({ middleware: ["auth", roleGuard("approver")] });

const router = useRouter();
const claimStore = useClaimStore();

const decideDialog = ref(false);
const decisionNotes = ref("");
const selectedClaimId = ref<string | null>(null);
const pendingDecision = ref<"approved" | "rejected">("approved");

onMounted(() => claimStore.fetchClaims());

function openDecideDialog(id: string, decision: "approved" | "rejected") {
  selectedClaimId.value = id;
  pendingDecision.value = decision;
  decisionNotes.value = "";
  decideDialog.value = true;
}

async function handleDecide() {
  if (!selectedClaimId.value) return;
  const ok = await claimStore.decideClaim(selectedClaimId.value, {
    decision: pendingDecision.value,
    notes: decisionNotes.value || undefined,
  });
  if (ok) {
    decideDialog.value = false;
    claimStore.claims = claimStore.claims.filter((c: Claim) => c.id !== selectedClaimId.value);
  }
}
</script>
