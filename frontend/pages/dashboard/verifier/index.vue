<template>
  <div class="min-h-screen py-8 px-4 max-w-5xl mx-auto animate-fade-in">
    <div class="mb-8">
      <div class="flex items-center gap-3 mb-1">
        <div class="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
          <v-icon icon="mdi-clipboard-check-outline" color="primary" size="20" />
        </div>
        <h1 class="text-2xl font-bold text-white">Verification Queue</h1>
      </div>
      <p class="text-slate-400 text-sm ml-13">Claims pending your review</p>
    </div>

    <v-alert v-if="claimStore.error" type="error" variant="tonal" class="mb-4" density="compact">{{ claimStore.error }}</v-alert>

    <div v-if="claimStore.loading" class="flex justify-center py-16">
      <v-progress-circular indeterminate color="primary" size="48" />
    </div>

    <div v-else-if="claimStore.claims.length === 0" class="text-center py-20">
      <v-icon icon="mdi-check-all" size="64" color="success" class="opacity-40 mb-4" />
      <p class="text-slate-400 text-lg font-medium">All caught up!</p>
      <p class="text-slate-500 text-sm mt-1">No claims awaiting verification</p>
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
              :id="`review-claim-${claim.id}`"
              size="small"
              color="info"
              variant="tonal"
              prepend-icon="mdi-clipboard-check"
              :loading="claimStore.isSubmitting(claim.id)"
              :disabled="claimStore.isSubmitting(claim.id)"
              @click.stop="openReviewDialog(claim.id)"
            >
              Mark Reviewed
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
          color="primary"
          rounded="circle"
        ></v-pagination>
      </div>
    </div>

    <!-- Review Notes Dialog -->
    <v-dialog v-model="reviewDialog" max-width="480" persistent>
      <v-card class="glass" elevation="0">
        <v-card-title class="px-6 pt-6 font-semibold">Add Review Notes</v-card-title>
        <v-card-text class="px-6 pb-2">
          <v-textarea v-model="reviewNotes" label="Notes (optional)" rows="4" />
        </v-card-text>
        <v-card-actions class="px-6 pb-6 gap-2">
          <v-spacer />
          <v-btn variant="tonal" @click="reviewDialog = false">Cancel</v-btn>
          <v-btn
            color="info"
            :loading="claimStore.isSubmitting(`review-${selectedClaimId}`)"
            :disabled="claimStore.isSubmitting(`review-${selectedClaimId}`)"
            @click="handleReview"
          >
            Confirm Review
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup lang="ts">
import { roleGuard } from "~/middleware/role";
import type { Claim } from "~/types";
definePageMeta({ middleware: ["auth", roleGuard("verifier")] });

const router = useRouter();
const claimStore = useClaimStore();

const reviewDialog = ref(false);
const reviewNotes = ref("");
const selectedClaimId = ref<string | null>(null);

onMounted(() => claimStore.fetchClaims());

function openReviewDialog(id: string) {
  selectedClaimId.value = id;
  reviewNotes.value = "";
  reviewDialog.value = true;
}

async function handleReview() {
  if (!selectedClaimId.value) return;
  const ok = await claimStore.reviewClaim(selectedClaimId.value, reviewNotes.value || undefined);
  if (ok) {
    reviewDialog.value = false;
    claimStore.claims = claimStore.claims.filter((c: Claim) => c.id !== selectedClaimId.value);
  }
}
</script>
