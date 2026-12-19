import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";

import * as authApi from "../api/auth";
import type { SignupInput, User } from "../api/auth";
import { ApiError, setUnauthorizedHandler } from "../api/client";

type AuthState =
  { status: "loading" } | { status: "anonymous" } | { status: "authenticated"; user: User };

type AuthContextValue = {
  state: AuthState;
  signIn: (email: string, password: string) => Promise<User>;
  signUp: (input: SignupInput) => Promise<User>;
  signOut: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    authApi
      .fetchCurrentUser(controller.signal)
      .then((user) => {
        setState(user === null ? { status: "anonymous" } : { status: "authenticated", user });
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setState({ status: "anonymous" });
        }
      });
    setUnauthorizedHandler(() => {
      setState({ status: "anonymous" });
    });
    return () => {
      controller.abort();
      setUnauthorizedHandler(null);
    };
  }, []);

  const signIn = useCallback(async (email: string, password: string) => {
    const user = await authApi.login(email, password);
    setState({ status: "authenticated", user });
    return user;
  }, []);

  const signUp = useCallback((input: SignupInput) => authApi.signup(input), []);

  const signOut = useCallback(async () => {
    // Only claim to be signed out once the server has really ended the session. A 401 means it
    // was already over. Any other failure is rethrown so the user knows they may still be
    // signed in (important on a shared computer).
    try {
      await authApi.logout();
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 401)) {
        throw error;
      }
    }
    setState({ status: "anonymous" });
  }, []);

  const value = useMemo(
    () => ({ state, signIn, signUp, signOut }),
    [state, signIn, signUp, signOut],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (context === null) {
    throw new Error("useAuth must be used inside <AuthProvider>.");
  }
  return context;
}
