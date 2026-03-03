// Shared TypeScript interfaces for the Insurance Claim System

export type UserRole = "user" | "verifier" | "approver";

export type ClaimStatus = "draft" | "submitted" | "reviewed" | "approved" | "rejected";

export type ActivityAction =
    | "claim_created"
    | "claim_submitted"
    | "claim_reviewed"
    | "claim_approved"
    | "claim_rejected";

export interface User {
    id: string;
    email: string;
    full_name: string;
    role: UserRole;
    is_active: boolean;
    created_at: string;
}

export interface TokenResponse {
    access_token: string;
    refresh_token: string;
    token_type: string;
    user_id: string;
    role: UserRole;
}

export interface Claim {
    id: string;
    title: string;
    description: string;
    claimant_amount: number;
    status: ClaimStatus;
    version: number;
    owner_id: string;
    owner_name: string;
    owner_email: string;
    notes: string | null;
    created_at: string;
    updated_at: string;
}

export interface ActivityLog {
    id: string;
    claim_id: string;
    action: ActivityAction;
    performed_by_id: string;
    performed_by_name: string;
    performed_by_role: string;
    from_status: string | null;
    to_status: string | null;
    notes: string | null;
    timestamp: string;
}

export interface ClaimCreateRequest {
    title: string;
    description: string;
    claimant_amount: number;
}

export interface ClaimDecideRequest {
    decision: "approved" | "rejected";
    notes?: string;
}

export interface PaginatedResponse<T> {
    items: T[];
    total: number;
    skip: number;
    limit: number;
}

export interface ApiError {
    detail: string;
}
