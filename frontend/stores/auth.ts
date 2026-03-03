import { defineStore } from "pinia";
import type { User, TokenResponse, UserRole } from "~/types";

interface AuthState {
    user: User | null;
    token: string | null;
    role: UserRole | null;
}

export const useAuthStore = defineStore("auth", {
    state: (): AuthState => ({
        user: null,
        token: null,
        role: null,
    }),

    getters: {
        isAuthenticated: (state) => !!state.token,
        isUser: (state) => state.role === "user",
        isVerifier: (state) => state.role === "verifier",
        isApprover: (state) => state.role === "approver",
    },

    actions: {
        async login(email: string, password: string) {
            const api = useApi();
            const response = await api.post<TokenResponse>("/auth/login", {
                email,
                password,
            });
            const data = response.data;

            this.token = data.access_token;
            this.role = data.role;

            // Persist token in cookie
            const tokenCookie = useCookie<string | null>("auth_token", {
                maxAge: 60 * 15, // 15 mins
                secure: false,
                sameSite: "lax",
            });
            tokenCookie.value = data.access_token;

            const refreshCookie = useCookie<string | null>("refresh_token", {
                maxAge: 60 * 60 * 24 * 7, // 7 days
                secure: false,
                sameSite: "lax",
            });
            refreshCookie.value = data.refresh_token;

            // Fetch user profile
            await this.fetchMe();
        },

        async register(payload: {
            email: string;
            full_name: string;
            password: string;
            role: UserRole;
        }) {
            const api = useApi();
            await api.post("/auth/register", payload);
        },

        async fetchMe() {
            const api = useApi();
            const response = await api.get<User>("/auth/me");
            this.user = response.data;
            this.role = response.data.role;
        },

        async initFromCookie() {
            const tokenCookie = useCookie<string | null>("auth_token");
            if (tokenCookie.value && !this.user) {
                this.token = tokenCookie.value;
                try {
                    await this.fetchMe();
                } catch {
                    this.logout();
                }
            }
        },

        logout() {
            this.user = null;
            this.token = null;
            this.role = null;
            const tokenCookie = useCookie("auth_token");
            tokenCookie.value = null;
            const refreshCookie = useCookie("refresh_token");
            refreshCookie.value = null;
            navigateTo("/login");
        },
    },
});
