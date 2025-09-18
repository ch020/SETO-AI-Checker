const API_BASE = import.meta.env.VITE_API_BASE as string;

export async function api<T=any>(path: string, init: RequestInit = {}): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
        credentials: 'include',
        headers: { 'Content-Type': 'application/json', ...(init.headers||{}) },
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
}

export const endpoints = {
    me: () => api('/auth/me'),
    logout: () => api('/auth/logout', { method: 'POST' }),
    balance: () => api('/stripe/balance'),
    documents: () => api('/documents'),
    document: (id: number) => api(`/documents/${id}`),
    analysesForDoc: (id: number) => api(`/analyses/by-doc/${id}`),
    analysis: (id: number) => api(`/analyses/${id}`),
    startAnalysis: (docId: number, q: URLSearchParams) => api(`/analyses/start/${docId}?${q.toString()}`, { method: 'POST' }),
};