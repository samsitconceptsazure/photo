export function apiOrigin(): string;
export function appProfile(): string;
export function readInternal<T = unknown>(path: string, signedToken?: string | null): Promise<T | null>;
export function releaseInfo(): {version:string; git_commit:string; build_number:string; profile:string};
