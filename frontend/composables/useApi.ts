// Axios-based API client with JWT interceptor
import axios, { type AxiosInstance, type AxiosError } from "axios";

export const useApi = () => {
    // Avoid global singleton in SSR to prevent cross-request state pollution
    const nuxtApp = useNuxtApp();

    // Return cached instance for this specific request context if exists
    if (nuxtApp._apiInstance) {
        return nuxtApp._apiInstance as AxiosInstance;
    }

    const config = useRuntimeConfig();

    // In SSR (Node.js), use the internal Docker base URL. 
    // In Browser, use the public base URL.
    const baseURL = (import.meta.server ? config.apiBase : config.public.apiBase) as string;

    const api = axios.create({
        baseURL,
        headers: { "Content-Type": "application/json" },
        timeout: 15000,
    });

    // Request interceptor: attach Bearer token
    api.interceptors.request.use((cfg) => {
        const cookieToken = useCookie<string | null>("auth_token");
        if (cookieToken.value) {
            (cfg.headers as any).Authorization = `Bearer ${cookieToken.value}`;
        }
        return cfg;
    });

    // Response interceptor: handle 401 globally with silent refresh
    api.interceptors.response.use(
        (res) => res,
        async (error: AxiosError) => {
            const originalRequest = error.config as any;

            // If 401 and we haven't retried yet
            if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
                // If the failed request was login or refresh itself, don't retry to avoid infinite loops
                if (originalRequest.url?.includes('/auth/login') || originalRequest.url?.includes('/auth/refresh')) {
                    useCookie("auth_token").value = null;
                    useCookie("refresh_token").value = null;
                    navigateTo("/login");
                    return Promise.reject(error);
                }

                originalRequest._retry = true;

                try {
                    const refreshCookie = useCookie<string | null>("refresh_token");
                    if (!refreshCookie.value) throw new Error("No refresh token");

                    // Request new access token
                    const res = await axios.post(`${baseURL}/auth/refresh`, {
                        refresh_token: refreshCookie.value
                    });

                    // Success! Save new tokens
                    if (res.data?.access_token) {
                        const tokenCookie = useCookie<string | null>("auth_token", { maxAge: 60 * 15 });
                        tokenCookie.value = res.data.access_token;

                        if (res.data.refresh_token) {
                            const newRefreshCookie = useCookie<string | null>("refresh_token", { maxAge: 60 * 60 * 24 * 7 });
                            newRefreshCookie.value = res.data.refresh_token;
                        }

                        // Retry original request with new token
                        originalRequest.headers.Authorization = `Bearer ${res.data.access_token}`;
                        return api(originalRequest);
                    }
                } catch (refreshError) {
                    // Refresh failed (e.g. expired refresh token), force logout
                    useCookie("auth_token").value = null;
                    useCookie("refresh_token").value = null;
                    navigateTo("/login");
                    return Promise.reject(refreshError);
                }
            }
            return Promise.reject(error);
        }
    );

    // Cache to Nuxt context payload for reuse
    nuxtApp._apiInstance = api;
    return api;
};
