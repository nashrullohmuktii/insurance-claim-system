<template>
  <div class="min-h-screen flex items-center justify-center px-4 py-12">
    <div class="w-full max-w-md animate-slide-up">
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-600 mb-4 shadow-lg shadow-primary-600/30">
          <v-icon icon="mdi-shield-check" size="32" color="white" />
        </div>
        <h1 class="text-3xl font-bold text-white tracking-tight">ClaimGuard</h1>
        <p class="text-slate-400 mt-1 text-sm">Create your account</p>
      </div>

      <v-card class="glass px-6 py-8" elevation="0">
        <h2 class="text-xl font-semibold text-white mb-6 text-center">Register</h2>

        <v-alert v-if="error" type="error" variant="tonal" class="mb-4" density="compact">
          {{ error }}
        </v-alert>
        <v-alert v-if="success" type="success" variant="tonal" class="mb-4" density="compact">
          Account created! Redirecting to login…
        </v-alert>

        <v-form ref="formRef" @submit.prevent="handleRegister">
          <v-text-field v-model="fullName" label="Full Name" prepend-inner-icon="mdi-account-outline" :rules="[requiredRule]" class="mb-3" />
          <v-text-field v-model="email" label="Email address" type="email" prepend-inner-icon="mdi-email-outline" :rules="[requiredRule, emailRule]" class="mb-3" />
          <v-text-field
            v-model="password"
            label="Password"
            :type="showPassword ? 'text' : 'password'"
            prepend-inner-icon="mdi-lock-outline"
            :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
            @click:append-inner="showPassword = !showPassword"
            :rules="[requiredRule, minLengthRule]"
            class="mb-3"
          />
          <v-select
            v-model="role"
            label="Role"
            prepend-inner-icon="mdi-account-badge-outline"
            :items="roleOptions"
            :rules="[requiredRule]"
            class="mb-6"
          />

          <v-btn
            id="register-submit-btn"
            type="submit"
            block
            size="large"
            color="primary"
            :loading="loading"
            :disabled="loading"
            class="font-semibold"
          >
            Create Account
          </v-btn>
        </v-form>

        <p class="text-center text-slate-400 text-sm mt-4">
          Already have an account?
          <NuxtLink to="/login" class="text-primary-400 hover:text-primary-300 font-medium ml-1">Sign in</NuxtLink>
        </p>
      </v-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { UserRole } from "~/types";
definePageMeta({ layout: "auth" });

const authStore = useAuthStore();
const router = useRouter();

const formRef = ref();
const fullName = ref("");
const email = ref("");
const password = ref("");
const role = ref<UserRole>("user");
const showPassword = ref(false);
const loading = ref(false);
const error = ref<string | null>(null);
const success = ref(false);

const roleOptions = [
  { title: "User (Claimant)", value: "user" },
  { title: "Verifier", value: "verifier" },
  { title: "Approver", value: "approver" },
];

const requiredRule = (v: string) => !!v || "This field is required";
const emailRule = (v: string) => /.+@.+\..+/.test(v) || "Enter a valid email";
const minLengthRule = (v: string) => v.length >= 6 || "Minimum 6 characters";

onMounted(() => {
  if (authStore.isAuthenticated) router.push("/dashboard");
});

async function handleRegister() {
  const { valid } = await formRef.value.validate();
  if (!valid || loading.value) return;

  loading.value = true;
  error.value = null;
  try {
    await authStore.register({ email: email.value, full_name: fullName.value, password: password.value, role: role.value });
    success.value = true;
    setTimeout(() => router.push("/login"), 1500);
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Registration failed.";
  } finally {
    loading.value = false;
  }
}
</script>
