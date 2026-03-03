<template>
  <div class="min-h-screen py-8 px-4 max-w-2xl mx-auto animate-fade-in">
    <!-- Header -->
    <div class="flex items-center gap-4 mb-8">
      <v-btn icon="mdi-arrow-left" variant="text" @click="router.push('/dashboard/user')"></v-btn>
      <div>
        <h1 class="text-2xl font-bold text-white">New Insurance Claim</h1>
        <p class="text-slate-400 text-sm mt-1">Submit a new claim for review</p>
      </div>
    </div>

    <!-- Error Alert -->
    <v-alert v-if="claimStore.error" type="error" variant="tonal" class="mb-6" dismissible density="compact">
      {{ claimStore.error }}
    </v-alert>

    <v-card class="glass" elevation="0">
      <v-card-text class="pa-6">
        <v-form ref="createFormRef" @submit.prevent="handleCreateClaim">
          <v-text-field 
            v-model="newClaim.title" 
            label="Claim Title" 
            :rules="[requiredRule]" 
            class="mb-4" 
            variant="outlined"
            placeholder="e.g. Broken Screen Replacement"
          />
          <v-textarea 
            v-model="newClaim.description" 
            label="Description" 
            :rules="[requiredRule]" 
            rows="4" 
            class="mb-4" 
            variant="outlined"
            placeholder="Provide details about the incident or claim reason..."
          />
          <v-text-field
            v-model.number="newClaim.claimant_amount"
            label="Claim Amount (IDR)"
            type="number"
            prefix="Rp"
            :rules="[requiredRule, positiveRule]"
            variant="outlined"
            class="mb-2"
          />
        </v-form>
      </v-card-text>
      
      <v-divider></v-divider>
      
      <v-card-actions class="pa-6 gap-3">
        <v-spacer />
        <v-btn 
          variant="tonal" 
          @click="router.push('/dashboard/user')"
          size="large"
          class="px-6"
        >
          Cancel
        </v-btn>
        <v-btn
          id="create-claim-submit-btn"
          color="primary"
          size="large"
          class="px-8 font-semibold"
          :loading="claimStore.isSubmitting('create')"
          :disabled="claimStore.isSubmitting('create')"
          @click="handleCreateClaim"
        >
          Create Claim
        </v-btn>
      </v-card-actions>
    </v-card>
  </div>
</template>

<script setup lang="ts">
import { roleGuard } from "~/middleware/role";

// Middleware checks
definePageMeta({
  middleware: ["auth", roleGuard("user")],
});

const router = useRouter();
const claimStore = useClaimStore();
const createFormRef = ref();

const newClaim = reactive({
  title: "",
  description: "",
  claimant_amount: 0,
});

const requiredRule = (v: any) => !!v || "Required";
const positiveRule = (v: number) => v > 0 || "Must be greater than 0";

async function handleCreateClaim() {
  const { valid } = await createFormRef.value.validate();
  if (!valid) return;

  const claim = await claimStore.createClaim({ ...newClaim });
  if (claim) {
    // If successful, go back to dashboard
    router.push("/dashboard/user");
  }
}
</script>
