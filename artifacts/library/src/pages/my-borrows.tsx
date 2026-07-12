import { useListBorrows, getListBorrowsQueryKey, useReturnBook, useRenewBorrow } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { BookOpen, Calendar, RefreshCw, RotateCcw, AlertTriangle } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/lib/auth-context";
import { useState } from "react";
import { format } from "date-fns";
import { arSA } from "date-fns/locale";

function statusLabel(status: string) {
  if (status === "active") return { label: "نشطة", className: "bg-blue-100 text-blue-700 border-blue-200" };
  if (status === "returned") return { label: "مُعادة", className: "bg-green-100 text-green-700 border-green-200" };
  return { label: "متأخرة", className: "bg-red-100 text-red-700 border-red-200" };
}

export default function MyBorrowsPage() {
  const { user } = useAuth();
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<string | undefined>();

  const { data: borrowsData, isLoading } = useListBorrows(
    { userId: user?.id, status: statusFilter as "active" | "returned" | "overdue" | undefined, page: 1, limit: 50 },
    { query: { queryKey: getListBorrowsQueryKey({ userId: user?.id, status: statusFilter as "active" | "returned" | "overdue" | undefined }) } }
  );

  const returnMutation = useReturnBook();
  const renewMutation = useRenewBorrow();

  const handleReturn = (id: number) => {
    returnMutation.mutate({ id }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListBorrowsQueryKey() });
        toast({ title: "تمت الإعادة", description: "تم إعادة الكتاب بنجاح" });
      },
      onError: () => toast({ title: "خطأ", description: "حدث خطأ في إعادة الكتاب", variant: "destructive" }),
    });
  };

  const handleRenew = (id: number) => {
    renewMutation.mutate({ id }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListBorrowsQueryKey() });
        toast({ title: "تم التجديد", description: "تم تمديد مدة الاستعارة 14 يوماً إضافية" });
      },
      onError: (err: unknown) => {
        const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error ?? "لا يمكن التجديد";
        toast({ title: "خطأ", description: msg, variant: "destructive" });
      },
    });
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-4xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-foreground mb-1">استعاراتي</h1>
          <p className="text-muted-foreground">تتبع الكتب التي استعرتها ومواعيد إعادتها</p>
        </div>

        <div className="flex gap-2 mb-6">
          {[undefined, "active", "returned", "overdue"].map(s => (
            <Button
              key={s ?? "all"}
              variant={statusFilter === s ? "default" : "outline"}
              size="sm"
              onClick={() => setStatusFilter(s)}
              data-testid={`button-filter-${s ?? "all"}`}
            >
              {s === undefined ? "الكل" : s === "active" ? "نشطة" : s === "returned" ? "مُعادة" : "متأخرة"}
            </Button>
          ))}
        </div>

        {isLoading ? (
          <div className="space-y-4">
            {Array.from({ length: 3 }).map((_, i) => (
              <Card key={i} className="animate-pulse h-28" />
            ))}
          </div>
        ) : borrowsData?.data.length === 0 ? (
          <div className="text-center py-16">
            <BookOpen className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
            <h3 className="text-lg font-semibold text-foreground mb-1">لا توجد استعارات</h3>
            <p className="text-muted-foreground">لم تقم باستعارة أي كتب بعد</p>
          </div>
        ) : (
          <div className="space-y-3">
            {borrowsData?.data.map(borrow => {
              const st = statusLabel(borrow.status);
              const isOverdue = borrow.status === "overdue";
              return (
                <Card key={borrow.id} className={`${isOverdue ? "border-red-200 bg-red-50/30" : ""}`} data-testid={`card-borrow-${borrow.id}`}>
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge variant="outline" className={st.className}>{st.label}</Badge>
                          {isOverdue && <AlertTriangle className="w-4 h-4 text-red-500" />}
                        </div>
                        <h3 className="font-semibold text-foreground mb-1">{borrow.book?.title ?? "كتاب"}</h3>
                        <p className="text-sm text-muted-foreground mb-3">{borrow.book?.author}</p>
                        <div className="flex items-center gap-4 text-xs text-muted-foreground">
                          <div className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            <span>الاستعارة: {format(new Date(borrow.borrowDate), "d MMM yyyy", { locale: arSA })}</span>
                          </div>
                          <div className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            <span className={isOverdue ? "text-red-600 font-semibold" : ""}>
                              الإعادة: {format(new Date(borrow.dueDate), "d MMM yyyy", { locale: arSA })}
                            </span>
                          </div>
                          {(borrow.renewCount ?? 0) > 0 && (
                            <span>مجدَّدة {borrow.renewCount} {borrow.renewCount === 1 ? "مرة" : "مرات"}</span>
                          )}
                        </div>
                      </div>
                      {borrow.status === "active" && (
                        <div className="flex gap-2 flex-shrink-0">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleRenew(borrow.id)}
                            disabled={renewMutation.isPending || (borrow.renewCount ?? 0) >= 2}
                            data-testid={`button-renew-${borrow.id}`}
                          >
                            <RefreshCw className="w-3 h-3 ml-1" />
                            تجديد
                          </Button>
                          <Button
                            size="sm"
                            onClick={() => handleReturn(borrow.id)}
                            disabled={returnMutation.isPending}
                            data-testid={`button-return-${borrow.id}`}
                          >
                            <RotateCcw className="w-3 h-3 ml-1" />
                            إعادة
                          </Button>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </MainLayout>
  );
}
