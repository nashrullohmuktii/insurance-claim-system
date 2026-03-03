<template>
  <div class="min-h-screen flex items-center justify-center px-4 py-12">
    <div class="w-full max-w-md animate-slide-up">
      <!-- Logo / Brand -->
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-600 mb-4 shadow-lg shadow-primary-600/30">
          <v-icon icon="mdi-shield-check" size="32" color="white" />
        </div>
        <h1 class="text-3xl font-bold text-white tracking-tight">ClaimGuard</h1>
        <p class="text-slate-400 mt-1 text-sm">Insurance Claim Approval System</p>
      </div>

      <!-- Card -->
      <v-card class="glass px-6 py-8" elevation="0">
        <h2 class="text-xl font-semibold text-white mb-6 text-center">Sign in to your account</h2>

        <v-alert
          v-if="error"
          type="error"
          variant="tonal"
          class="mb-4"
          density="compact"
          icon="mdi-alert-circle"
        >
          {{ error }}
        </v-alert>

        <v-form ref="formRef" @submit.prevent="handleLogin">
          <v-text-field
            v-model="email"
            label="Email address"
            type="email"
            prepend-inner-icon="mdi-email-outline"
            :rules="[requiredRule, emailRule]"
            autocomplete="email"
            class="mb-3"
          />
          <v-text-field
            v-model="password"
            label="Password"
            :type="showPassword ? 'text' : 'password'"
            prepend-inner-icon="mdi-lock-outline"
            :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
            @click:append-inner="showPassword = !showPassword"
            :rules="[requiredRule]"
            autocomplete="current-password"
            class="mb-6"
          />

          <v-btn
            id="login-submit-btn"
            type="submit"
            block
            size="large"
            color="primary"
            :loading="loading"
            :disabled="loading"
            class="font-semibold"
          >
            Sign In
          </v-btn>
        </v-form>

        <p class="text-center text-slate-400 text-sm mt-4">
          Don't have an account?
          <NuxtLink to="/register" class="text-primary-400 hover:text-primary-300 font-medium ml-1">
            Create one
          </NuxtLink>
        </p>
      </v-card>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: "auth" });

const authStore = useAuthStore();
const router = useRouter();

const formRef = ref();
const email = ref("");
const password = ref("");
const showPassword = ref(false);
const loading = ref(false);
const error = ref<string | null>(null);

const requiredRule = (v: string) => !!v || "This field is required";
const emailRule = (v: string) => /.+@.+\..+/.test(v) || "Enter a valid email";

// Redirect if already authenticated
onMounted(() => {
  if (authStore.isAuthenticated) router.push("/dashboard");
});

async function handleLogin() {
  const { valid } = await formRef.value.validate();
  if (!valid || loading.value) return;

  loading.value = true;
  error.value = null;
  try {
    await authStore.login(email.value, password.value);
    await router.push("/dashboard");
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Login failed. Please try again.";
  } finally {
    loading.value = false;
  }
}
</script>
