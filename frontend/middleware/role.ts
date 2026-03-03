import type { UserRole } from "~/types";

// Usage: definePageMeta({ middleware: [roleGuard('verifier')] })
export const roleGuard = (requiredRole: UserRole) => {
    return defineNuxtRouteMiddleware(() => {
        const authStore = useAuthStore();
        if (!authStore.isAuthenticated) return navigateTo("/login");
        if (authStore.role !== requiredRole) return navigateTo("/dashboard");
    });
};
