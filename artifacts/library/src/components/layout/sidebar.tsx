import { Link, useLocation } from "wouter";
import { useAuth } from "@/lib/auth-context";
import {
  BookOpen, LayoutDashboard, Users, BookMarked,
  Bell, LogOut, Library, FolderOpen, ClipboardList
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useListNotifications } from "@workspace/api-client-react";
import { cn } from "@/lib/utils";

interface NavItem {
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  adminOnly?: boolean;
}

const navItems: NavItem[] = [
  { label: "تصفح الكتب", href: "/", icon: BookOpen },
  { label: "استعاراتي", href: "/my-borrows", icon: BookMarked },
  { label: "الإشعارات", href: "/notifications", icon: Bell },
  { label: "لوحة التحكم", href: "/admin", icon: LayoutDashboard, adminOnly: true },
  { label: "إدارة الكتب", href: "/admin/books", icon: Library, adminOnly: true },
  { label: "التصنيفات", href: "/admin/categories", icon: FolderOpen, adminOnly: true },
  { label: "إدارة المستخدمين", href: "/admin/users", icon: Users, adminOnly: true },
  { label: "الاستعارات", href: "/admin/borrows", icon: ClipboardList, adminOnly: true },
];

export function Sidebar() {
  const { user, logout } = useAuth();
  const [location] = useLocation();
  const { data: notifications } = useListNotifications();
  const unreadCount = notifications?.filter(n => !n.isRead).length ?? 0;

  const visibleItems = navItems.filter(item => !item.adminOnly || user?.role === "admin");

  return (
    <aside className="fixed top-0 right-0 h-full w-64 bg-sidebar flex flex-col z-40 shadow-xl">
      <div className="p-6 border-b border-sidebar-border">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-sidebar-primary flex items-center justify-center flex-shrink-0">
            <BookOpen className="w-5 h-5 text-sidebar-primary-foreground" />
          </div>
          <div>
            <h1 className="text-sidebar-foreground font-bold text-sm leading-tight">نظام المكتبة</h1>
            <p className="text-sidebar-foreground/50 text-xs">جامعة فلسطين</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 p-3 overflow-y-auto">
        {user?.role === "admin" && (
          <p className="text-sidebar-foreground/40 text-xs font-medium px-3 mb-2 mt-1 uppercase tracking-wider">عام</p>
        )}

        {visibleItems.filter(i => !i.adminOnly).map(item => {
          const Icon = item.icon;
          const isActive = location === item.href || (item.href !== "/" && location.startsWith(item.href));
          return (
            <Link key={item.href} href={item.href}>
              <div className={cn(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg cursor-pointer transition-all duration-150 mb-0.5 relative",
                isActive
                  ? "bg-sidebar-primary text-sidebar-primary-foreground font-semibold"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
              )}>
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span className="text-sm">{item.label}</span>
                {item.href === "/notifications" && unreadCount > 0 && (
                  <Badge className="mr-auto text-xs h-5 min-w-5 flex items-center justify-center bg-destructive text-destructive-foreground border-0">
                    {unreadCount}
                  </Badge>
                )}
              </div>
            </Link>
          );
        })}

        {user?.role === "admin" && (
          <>
            <p className="text-sidebar-foreground/40 text-xs font-medium px-3 mb-2 mt-4 uppercase tracking-wider">الإدارة</p>
            {visibleItems.filter(i => i.adminOnly).map(item => {
              const Icon = item.icon;
              const isActive = location === item.href || (item.href !== "/" && location.startsWith(item.href));
              return (
                <Link key={item.href} href={item.href}>
                  <div className={cn(
                    "flex items-center gap-3 px-3 py-2.5 rounded-lg cursor-pointer transition-all duration-150 mb-0.5",
                    isActive
                      ? "bg-sidebar-primary text-sidebar-primary-foreground font-semibold"
                      : "text-sidebar-foreground/70 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                  )}>
                    <Icon className="w-4 h-4 flex-shrink-0" />
                    <span className="text-sm">{item.label}</span>
                  </div>
                </Link>
              );
            })}
          </>
        )}
      </nav>

      <div className="p-4 border-t border-sidebar-border">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-sidebar-primary/20 flex items-center justify-center flex-shrink-0">
            <span className="text-sidebar-primary text-sm font-bold">{user?.name?.[0] ?? "م"}</span>
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sidebar-foreground text-sm font-medium truncate">{user?.name}</p>
            <p className="text-sidebar-foreground/50 text-xs truncate">{user?.role === "admin" ? "مدير النظام" : "مستخدم"}</p>
          </div>
        </div>
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-start text-sidebar-foreground/60 hover:text-destructive hover:bg-destructive/10 gap-2"
          onClick={logout}
          data-testid="button-logout"
        >
          <LogOut className="w-4 h-4" />
          تسجيل الخروج
        </Button>
      </div>
    </aside>
  );
}
