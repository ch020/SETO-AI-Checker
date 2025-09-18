import React, { createContext, useContext, useEffect, useState } from 'react';
import { endpoints } from './api';

type User = { id: number; discord_id?: string; discord_username?: string; is_admin?: boolean; };
type AuthCtx = { user?: User; loading: boolean; refresh(): Promise<void> };

const Ctx = createContext<AuthCtx>({ loading: true, refresh: async () => {} });
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }: { children: React.ReactNode }) {
    const [user, setUser] = useState<User | undefined>();
    const [loading, setLoading] = useState(true);
    const refresh = async () => {
        try { setUser(await endpoints.me()); } catch { setUser(undefined); }
        setLoading(false);
    };
    useEffect(() => { refresh(); }, []);
    return <Ctx.Provider value={{ user, loading, refresh }}>{children}</Ctx.Provider>
}