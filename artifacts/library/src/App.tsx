import { Switch, Route, Router as WouterRouter, useLocation, Redirect } from "wouter";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { AuthProvider, useAuth } from "@/lib/auth-context";
import NotFound from "@/pages/not-found";
import LoginPage from "@/pages/login";
import RegisterPage from "@/pages/register";
import HomePage from "@/pages/home";
import BookDetailPage from "@/pages/book-detail";
import MyBorrowsPage from "@/pages/my-borrows";
import NotificationsPage from "@/pages/notifications";
import AdminDashboardPage from "@/pages/admin/dashboard";
import AdminBooksPage from "@/pages/admin/books";
import AdminCategoriesPage from "@/pages/admin/categories";
import AdminUsersPage from "@/pages/admin/users";
import AdminBorrowsPage from "@/pages/admin/borrows";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 30_000,
    },
  },
});

function ProtectedRoute({ component: Component, adminOnly = false }: { component: React.ComponentType; adminOnly?: boolean }) {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-muted-foreground text-sm">جاري التحميل...</p>
        </div>
      </div>
    );
  }

  if (!user) return <Redirect to="/login" />;
  if (adminOnly && user.role !== "admin") return <Redirect to="/" />;

  return <Component />;
}

function PublicRoute({ component: Component }: { component: React.ComponentType }) {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin mx-auto" />
      </div>
    );
  }

  if (user) return <Redirect to="/" />;
  return <Component />;
}

function Router() {
  return (
    <Switch>
      <Route path="/login" component={() => <PublicRoute component={LoginPage} />} />
      <Route path="/register" component={() => <PublicRoute component={RegisterPage} />} />
      <Route path="/" component={() => <ProtectedRoute component={HomePage} />} />
      <Route path="/books/:id" component={() => <ProtectedRoute component={BookDetailPage} />} />
      <Route path="/my-borrows" component={() => <ProtectedRoute component={MyBorrowsPage} />} />
      <Route path="/notifications" component={() => <ProtectedRoute component={NotificationsPage} />} />
      <Route path="/admin" component={() => <ProtectedRoute component={AdminDashboardPage} adminOnly />} />
      <Route path="/admin/books" component={() => <ProtectedRoute component={AdminBooksPage} adminOnly />} />
      <Route path="/admin/categories" component={() => <ProtectedRoute component={AdminCategoriesPage} adminOnly />} />
      <Route path="/admin/users" component={() => <ProtectedRoute component={AdminUsersPage} adminOnly />} />
      <Route path="/admin/borrows" component={() => <ProtectedRoute component={AdminBorrowsPage} adminOnly />} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <WouterRouter base={import.meta.env.BASE_URL.replace(/\/$/, "")}>
          <AuthProvider>
            <Router />
          </AuthProvider>
        </WouterRouter>
        <Toaster />
      </TooltipProvider>
    </QueryClientProvider>
  );
}

export default App;
