<template>
  <div class="min-h-screen py-8 px-4 max-w-5xl mx-auto animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-2xl font-bold text-white">My Claims</h1>
        <p class="text-slate-400 text-sm mt-1">Manage and track your insurance claims</p>
      </div>
      <v-btn id="new-claim-btn" color="primary" prepend-icon="mdi-plus" @click="router.push('/claims/create')" class="font-semibold">
        New Claim
      </v-btn>
    </div>

    <!-- Error Alert -->
    <v-alert v-if="claimStore.error" type="error" variant="tonal" class="mb-4" dismissible density="compact">
      {{ claimStore.error }}
    </v-alert>

    <!-- Claims List -->
    <div v-if="claimStore.loading" class="flex justify-center py-16">
      <v-progress-circular indeterminate color="primary" size="48" />
    </div>

    <div v-else-if="claimStore.claims.length === 0" class="text-center py-20">
      <v-icon icon="mdi-file-document-outline" size="64" color="slate-600" class="opacity-40 mb-4" />
      <p class="text-slate-400 text-lg font-medium">No claims yet</p>
      <p class="text-slate-500 text-sm mt-1">Create your first claim to get started</p>
    </div>

    <div v-else class="flex flex-col gap-4">
      <div class="grid gap-4">
        <ClaimCard
          v-for="claim in claimStore.claims"
          :key="claim.id"
          :claim="claim"
          @click="router.push(`/claims/${claim.id}`)"
        >
          <!-- Submit button for draft claims -->
          <template #actions>
            <v-btn
              v-if="claim.status === 'draft'"
              :id="`submit-claim-${claim.id}`"
              size="small"
              color="primary"
              variant="tonal"
              :loading="claimStore.isSubmitting(`submit-${claim.id}`)"
              :disabled="claimStore.isSubmitting(`submit-${claim.id}`)"
              @click.stop="handleSubmitClaim(claim.id)"
            >
              Submit Claim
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


  </div>
</template>

<script setup lang="ts">
import { roleGuard } from "~/middleware/role";
import type { Claim } from "~/types";
definePageMeta({ middleware: ["auth", roleGuard("user")] });

const router = useRouter();
const claimStore = useClaimStore();

onMounted(() => claimStore.fetchClaims());

async function handleSubmitClaim(id: string) {
  await claimStore.submitClaim(id);
}
</script>
