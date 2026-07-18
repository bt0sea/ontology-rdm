import {
  createContext,
  type PropsWithChildren,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

export type RoleState =
  | { mode: "manager"; personnelId: null }
  | { mode: "developer"; personnelId: string | null };

interface RoleContextValue {
  role: RoleState;
  setMode: (mode: RoleState["mode"]) => void;
  setPersonnelId: (personnelId: string | null) => void;
}

const STORAGE_KEY = "rdm-role";
const DEFAULT_ROLE: RoleState = { mode: "manager", personnelId: null };
const RoleContext = createContext<RoleContextValue | null>(null);

function restoredRole(): RoleState {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return DEFAULT_ROLE;
  }
  try {
    const parsed = JSON.parse(raw) as Partial<RoleState>;
    if (parsed.mode === "developer") {
      return {
        mode: "developer",
        personnelId: typeof parsed.personnelId === "string" ? parsed.personnelId : null,
      };
    }
    if (parsed.mode === "manager") {
      return DEFAULT_ROLE;
    }
  } catch {
    localStorage.removeItem(STORAGE_KEY);
  }
  return DEFAULT_ROLE;
}

export function RoleProvider({ children }: PropsWithChildren) {
  const [role, setRole] = useState<RoleState>(restoredRole);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(role));
  }, [role]);

  const value = useMemo<RoleContextValue>(
    () => ({
      role,
      setMode: (mode) =>
        setRole((current) =>
          mode === "manager"
            ? DEFAULT_ROLE
            : {
                mode: "developer",
                personnelId: current.mode === "developer" ? current.personnelId : null,
              },
        ),
      setPersonnelId: (personnelId) =>
        setRole({ mode: "developer", personnelId: personnelId || null }),
    }),
    [role],
  );

  return <RoleContext.Provider value={value}>{children}</RoleContext.Provider>;
}

export function useRole(): RoleContextValue {
  const value = useContext(RoleContext);
  if (!value) {
    throw new Error("useRole must be used within RoleProvider");
  }
  return value;
}
