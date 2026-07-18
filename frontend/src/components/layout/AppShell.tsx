import {
  Blocks,
  BrainCircuit,
  Clock3,
  DatabaseZap,
  FolderKanban,
  LayoutDashboard,
  ListTodo,
  PackageCheck,
  Users,
  Waypoints,
} from "lucide-react";
import type { ComponentType } from "react";
import { NavLink, Outlet } from "react-router-dom";

import { RoleSwitcher } from "./RoleSwitcher";

interface NavigationItem {
  label: string;
  path: string;
  icon: ComponentType<{ size?: number; strokeWidth?: number }>;
}

const navigation: NavigationItem[] = [
  { label: "工作台", path: "/", icon: LayoutDashboard },
  { label: "项目", path: "/projects", icon: FolderKanban },
  { label: "任务", path: "/tasks", icon: ListTodo },
  { label: "人员", path: "/personnel", icon: Users },
  { label: "产出", path: "/artifacts", icon: PackageCheck },
  { label: "工时", path: "/work-logs", icon: Clock3 },
  { label: "推理中心", path: "/inference", icon: BrainCircuit },
  { label: "图谱追溯", path: "/trace", icon: Waypoints },
  { label: "本体与集成", path: "/system", icon: DatabaseZap },
];

const mobileNavigation = [
  navigation[0],
  navigation[2],
  navigation[5],
  navigation[4],
  { label: "更多", path: "/system", icon: Blocks },
];

function NavigationLink({ item }: { item: NavigationItem }) {
  const Icon = item.icon;
  return (
    <NavLink
      to={item.path}
      end={item.path === "/"}
      className={({ isActive }) => (isActive ? "nav-link is-active" : "nav-link")}
    >
      <Icon size={18} strokeWidth={1.8} aria-hidden="true" />
      <span>{item.label}</span>
    </NavLink>
  );
}

export function AppShell() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <NavLink to="/" className="brand" aria-label="研发运行中心首页">
          <span className="brand-rail" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          <span>
            <strong>RDM</strong>
            <small>ONTOLOGY OPS</small>
          </span>
        </NavLink>
        <nav className="desktop-navigation" aria-label="主要导航">
          {navigation.map((item) => (
            <NavigationLink key={item.path} item={item} />
          ))}
        </nav>
        <div className="ontology-source">
          <DatabaseZap size={16} aria-hidden="true" />
          <span>
            事实源
            <strong>Neo4j / OWL</strong>
          </span>
        </div>
      </aside>

      <header className="topbar">
        <div className="topbar-title">
          <span>研发管理域</span>
          <strong>本体驱动运行中心</strong>
        </div>
        <RoleSwitcher />
      </header>

      <main className="workspace">
        <Outlet />
      </main>

      <nav className="mobile-navigation" aria-label="移动端导航">
        {mobileNavigation.map((item) => (
          <NavigationLink key={item.label} item={item} />
        ))}
      </nav>
    </div>
  );
}
