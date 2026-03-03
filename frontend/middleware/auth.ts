// Redirect unauthenticated users to /login
export default defineNuxtRouteMiddleware((to) => {
    const tokenCookie = useCookie<string | null>("auth_token");
    if (!tokenCookie.value && to.path !== "/login" && to.path !== "/register") {
        return navigateTo("/login");
    }
});
