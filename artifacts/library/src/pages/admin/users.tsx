import { useState } from "react";
import { useListUsers, useUpdateUserStatus, getListUsersQueryKey } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Search, Users, ShieldCheck, UserX, UserCheck } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { format } from "date-fns";
import { arSA } from "date-fns/locale";

export default function AdminUsersPage() {
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const { data: usersData, isLoading } = useListUsers(
    { q: query || undefined, page, limit: 20 },
    { query: { queryKey: getListUsersQueryKey({ q: query || undefined, page, limit: 20 }) } }
  );

  const statusMutation = useUpdateUserStatus();

  const toggleStatus = (id: number, currentStatus: string, name: string) => {
    const newStatus = currentStatus === "active" ? "inactive" : "active";
    if (!confirm(`هل تريد ${newStatus === "active" ? "تفعيل" : "تعطيل"} حساب "${name}"؟`)) return;
    statusMutation.mutate({ id, data: { status: newStatus as "active" | "inactive" } }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListUsersQueryKey() });
        toast({ title: `تم ${newStatus === "active" ? "التفعيل" : "التعطيل"}` });
      },
      onError: () => toast({ title: "خطأ", variant: "destructive" }),
    });
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-foreground mb-1">إدارة المستخدمين</h1>
          <p className="text-muted-foreground">عرض وإدارة حسابات المستخدمين</p>
        </div>

        <div className="flex gap-3 mb-6">
          <div className="relative flex-1">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={e => setSearch(e.target.value)}
              onKeyDown={e => { if (e.key === "Enter") { setQuery(search); setPage(1); } }}
              placeholder="ابحث بالاسم..."
              className="pr-10"
              data-testid="input-search"
            />
          </div>
          <Button variant="outline" onClick={() => { setQuery(search); setPage(1); }}>بحث</Button>
        </div>

        <Card>
          <CardContent className="p-0">
            {isLoading ? (
              <div className="p-8 text-center text-muted-foreground">جاري التحميل...</div>
            ) : usersData?.data.length === 0 ? (
              <div className="p-16 text-center">
                <Users className="w-10 h-10 text-muted-foreground mx-auto mb-3" />
                <p className="text-muted-foreground">لا يوجد مستخدمون</p>
              </div>
            ) : (
              <div className="divide-y divide-border">
                <div className="px-6 py-3 grid grid-cols-12 gap-4 text-xs font-semibold text-muted-foreground uppercase tracking-wider bg-muted/40">
                  <div className="col-span-3">المستخدم</div>
                  <div className="col-span-3">البريد الإلكتروني</div>
                  <div className="col-span-2">الدور</div>
                  <div className="col-span-2">الاستعارات</div>
                  <div className="col-span-1">الحالة</div>
                  <div className="col-span-1"></div>
                </div>
                {usersData?.data.map(user => (
                  <div key={user.id} className="px-6 py-4 grid grid-cols-12 gap-4 items-center hover:bg-muted/20 transition-colors" data-testid={`row-user-${user.id}`}>
                    <div className="col-span-3">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                          <span className="text-primary text-sm font-bold">{user.name?.[0]}</span>
                        </div>
                        <div>
                          <p className="font-medium text-sm text-foreground">{user.name}</p>
                          <p className="text-xs text-muted-foreground">{format(new Date(user.createdAt), "d MMM yyyy", { locale: arSA })}</p>
                        </div>
                      </div>
                    </div>
                    <div className="col-span-3 text-sm text-muted-foreground truncate" dir="ltr">{user.email}</div>
                    <div className="col-span-2">
                      <Badge variant="outline" className={user.role === "admin" ? "bg-purple-50 text-purple-700 border-purple-200 text-xs" : "text-xs"}>
                        {user.role === "admin" ? <><ShieldCheck className="w-3 h-3 ml-1" />مدير</> : "مستخدم"}
                      </Badge>
                    </div>
                    <div className="col-span-2 text-sm text-muted-foreground">
                      {user.activeBorrowsCount != null ? `${user.activeBorrowsCount} نشطة` : "-"}
                    </div>
                    <div className="col-span-1">
                      <Badge variant="outline" className={user.status === "active" ? "bg-green-50 text-green-700 border-green-200 text-xs" : "bg-gray-50 text-gray-600 border-gray-200 text-xs"}>
                        {user.status === "active" ? "نشط" : "معطّل"}
                      </Badge>
                    </div>
                    <div className="col-span-1 flex justify-end">
                      {user.role !== "admin" && (
                        <Button
                          variant="ghost"
                          size="sm"
                          className={`h-8 w-8 p-0 ${user.status === "active" ? "text-red-500 hover:text-red-600" : "text-green-600 hover:text-green-700"}`}
                          onClick={() => toggleStatus(user.id, user.status, user.name)}
                          disabled={statusMutation.isPending}
                          data-testid={`button-toggle-user-${user.id}`}
                        >
                          {user.status === "active" ? <UserX className="w-4 h-4" /> : <UserCheck className="w-4 h-4" />}
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {usersData && usersData.total > 20 && (
          <div className="flex items-center justify-center gap-3 mt-6">
            <Button variant="outline" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>السابق</Button>
            <span className="text-sm text-muted-foreground">صفحة {page} من {Math.ceil(usersData.total / 20)}</span>
            <Button variant="outline" onClick={() => setPage(p => p + 1)} disabled={page >= Math.ceil(usersData.total / 20)}>التالي</Button>
          </div>
        )}
      </div>
    </MainLayout>
  );
}
