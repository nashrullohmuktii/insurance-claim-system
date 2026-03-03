import { defineStore } from "pinia";
import type { Claim, ClaimCreateRequest, ClaimDecideRequest, ActivityLog, PaginatedResponse } from "~/types";
import type { AxiosError } from "axios";

interface ClaimState {
    claims: Claim[];
    totalClaims: number;
    currentPage: number;
    itemsPerPage: number;
    currentClaim: Claim | null;
    activityLogs: ActivityLog[];
    loading: boolean;
    // Tracks in-flight requests per claim ID to prevent duplicate submits
    submittingActions: Record<string, boolean>;
    error: string | null;
}

export const useClaimStore = defineStore("claims", {
    state: (): ClaimState => ({
        claims: [],
        totalClaims: 0,
        currentPage: 1,
        itemsPerPage: 5,
        currentClaim: null,
        activityLogs: [],
        loading: false,
        submittingActions: {},
        error: null,
    }),

    getters: {
        isSubmitting: (state) => (id: string) => !!state.submittingActions[id],
    },

    actions: {
        // Guard: returns true if we should proceed, false if already in-flight
        _startAction(key: string): boolean {
            if (this.submittingActions[key]) return false;
            this.submittingActions[key] = true;
            return true;
        },

        _endAction(key: string): void {
            delete this.submittingActions[key];
        },

        _handleError(err: unknown): void {
            const axiosErr = err as AxiosError<{ detail: string }>;
            this.error = axiosErr.response?.data?.detail ?? "An unexpected error occurred";
        },

        async fetchClaims(page: number = 1) {
            this.loading = true;
            this.error = null;
            try {
                this.currentPage = page;
                const skip = (page - 1) * this.itemsPerPage;
                const limit = this.itemsPerPage;
                const api = useApi();
                const response = await api.get<PaginatedResponse<Claim>>(`/claims?skip=${skip}&limit=${limit}`);
                this.claims = response.data.items;
                this.totalClaims = response.data.total;
            } catch (err) {
                this._handleError(err);
            } finally {
                this.loading = false;
            }
        },

        async fetchClaim(id: string) {
            this.loading = true;
            this.error = null;
            try {
                const api = useApi();
                const [claimRes, logsRes] = await Promise.all([
                    api.get<Claim>(`/claims/${id}`),
                    api.get<ActivityLog[]>(`/claims/${id}/logs`),
                ]);
                this.currentClaim = claimRes.data;
                this.activityLogs = logsRes.data;
            } catch (err) {
                this._handleError(err);
            } finally {
                this.loading = false;
            }
        },

        async createClaim(payload: ClaimCreateRequest): Promise<Claim | null> {
            const key = "create";
            if (!this._startAction(key)) return null;
            this.error = null;
            try {
                const api = useApi();
                const response = await api.post<Claim>("/claims", payload);
                this.claims.unshift(response.data);
                return response.data;
            } catch (err) {
                this._handleError(err);
                return null;
            } finally {
                this._endAction(key);
            }
        },

        async submitClaim(id: string): Promise<boolean> {
            const key = `submit-${id}`;
            if (!this._startAction(key)) return false;
            this.error = null;
            try {
                const api = useApi();
                const response = await api.patch<Claim>(`/claims/${id}/submit`);
                this._updateClaimInList(response.data);
                if (this.currentClaim?.id === id) this.currentClaim = response.data;
                return true;
            } catch (err) {
                this._handleError(err);
                return false;
            } finally {
                this._endAction(key);
            }
        },

        async reviewClaim(id: string, notes?: string): Promise<boolean> {
            const key = `review-${id}`;
            if (!this._startAction(key)) return false;
            this.error = null;
            try {
                const api = useApi();
                const response = await api.patch<Claim>(`/claims/${id}/review`, { notes });
                this._updateClaimInList(response.data);
                if (this.currentClaim?.id === id) this.currentClaim = response.data;
                return true;
            } catch (err) {
                this._handleError(err);
                return false;
            } finally {
                this._endAction(key);
            }
        },

        async decideClaim(id: string, payload: ClaimDecideRequest): Promise<boolean> {
            const key = `decide-${id}`;
            if (!this._startAction(key)) return false;
            this.error = null;
            try {
                const api = useApi();
                const response = await api.patch<Claim>(`/claims/${id}/decide`, payload);
                this._updateClaimInList(response.data);
                if (this.currentClaim?.id === id) this.currentClaim = response.data;
                return true;
            } catch (err) {
                this._handleError(err);
                return false;
            } finally {
                this._endAction(key);
            }
        },

        _updateClaimInList(updated: Claim) {
            const idx = this.claims.findIndex((c) => c.id === updated.id);
            if (idx !== -1) this.claims[idx] = updated;
        },
    },
});
