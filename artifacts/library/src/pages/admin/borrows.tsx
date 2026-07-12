import { useState } from "react";
import { useListBorrows, useReturnBook, getListBorrowsQueryKey } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { RotateCcw, ClipboardList, AlertTriangle } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { format } from "date-fns";
import { arSA } from "date-fns/locale";

export default function AdminBorrowsPage() {
  const [statusFilter, setStatusFilter] = useState<"active" | "returned" | "overdue" | undefined>();
  const [page, setPage] = useState(1);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const { data: borrowsData, isLoading } = useListBorrows(
    { status: statusFilter, page, limit: 20 },
    { query: { queryKey: getListBorrowsQueryKey({ status: statusFilter, page, limit: 20 }) } }
  );

  const returnMutation = useReturnBook();

  const handleReturn = (id: number) => {
    returnMutation.mutate({ id }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListBorrowsQueryKey() });
        toast({ title: "تمت الإعادة", description: "تم تسجيل إعادة الكتاب" });
      },
      onError: () => toast({ title: "خطأ", variant: "destructive" }),
    });
  };

  const filters: { label: string; value: "active" | "returned" | "overdue" | undefined }[] = [
    { label: "الكل", value: undefined },
    { label: "نشطة", value: "active" },
    { label: "مُعادة", value: "returned" },
    { label: "متأخرة", value: "overdue" },
  ];

  return (
    <MainLayout>
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-foreground mb-1">إدارة الاستعارات</h1>
          <p className="text-muted-foreground">عرض وإدارة جميع استعارات الكتب</p>
        </div>

        <div className="flex gap-2 mb-6">
          {filters.map(f => (
            <Button
              key={f.label}
              variant={statusFilter === f.value ? "default" : "outline"}
              size="sm"
              onClick={() => { setStatusFilter(f.value); setPage(1); }}
              data-testid={`button-filter-${f.label}`}
            >
              {f.label}
            </Button>
          ))}
        </div>

        <Card>
          <CardContent className="p-0">
            {isLoading ? (
              <div className="p-8 text-center text-muted-foreground">جاري التحميل...</div>
            ) : borrowsData?.data.length === 0 ? (
              <div className="p-16 text-center">
                <ClipboardList className="w-10 h-10 text-muted-foreground mx-auto mb-3" />
                <p className="text-muted-foreground">لا توجد استعارات</p>
              </div>
            ) : (
              <div className="divide-y divide-border">
                <div className="px-6 py-3 grid grid-cols-12 gap-4 text-xs font-semibold text-muted-foreground uppercase tracking-wider bg-muted/40">
                  <div className="col-span-3">الكتاب</div>
                  <div className="col-span-3">المستخدم</div>
                  <div className="col-span-2">تاريخ الاستعارة</div>
                  <div className="col-span-2">موعد الإعادة</div>
                  <div className="col-span-1">الحالة</div>
                  <div className="col-span-1"></div>
                </div>
                {borrowsData?.data.map(borrow => {
                  const isOverdue = borrow.status === "overdue";
                  return (
                    <div key={borrow.id} className={`px-6 py-4 grid grid-cols-12 gap-4 items-center hover:bg-muted/20 transition-colors ${isOverdue ? "bg-red-50/30" : ""}`} data-testid={`row-borrow-${borrow.id}`}>
                      <div className="col-span-3">
                        <p className="font-medium text-sm text-foreground truncate">{borrow.book?.title}</p>
                        <p className="text-xs text-muted-foreground">{borrow.book?.author}</p>
                      </div>
                      <div className="col-span-3">
                        <p className="text-sm text-foreground">{borrow.user?.name}</p>
                        <p className="text-xs text-muted-foreground">{borrow.user?.email}</p>
                      </div>
                      <div className="col-span-2 text-sm text-muted-foreground">
                        {format(new Date(borrow.borrowDate), "d MMM yyyy", { locale: arSA })}
                      </div>
                      <div className={`col-span-2 text-sm ${isOverdue ? "text-red-600 font-semibold" : "text-muted-foreground"}`}>
                        <div className="flex items-center gap-1">
                          {isOverdue && <AlertTriangle className="w-3 h-3" />}
                          {format(new Date(borrow.dueDate), "d MMM yyyy", { locale: arSA })}
                        </div>
                      </div>
                      <div className="col-span-1">
                        <Badge variant="outline" className={
                          borrow.status === "active" ? "bg-blue-50 text-blue-700 border-blue-200 text-xs" :
                          borrow.status === "returned" ? "bg-green-50 text-green-700 border-green-200 text-xs" :
                          "bg-red-50 text-red-700 border-red-200 text-xs"
                        }>
                          {borrow.status === "active" ? "نشطة" : borrow.status === "returned" ? "مُعادة" : "متأخرة"}
                        </Badge>
                      </div>
                      <div className="col-span-1 flex justify-end">
                        {borrow.status !== "returned" && (
                          <Button
                            variant="outline"
                            size="sm"
                            className="h-8 text-xs"
                            onClick={() => handleReturn(borrow.id)}
                            disabled={returnMutation.isPending}
                            data-testid={`button-return-${borrow.id}`}
                          >
                            <RotateCcw className="w-3 h-3 ml-1" />
                            إعادة
                          </Button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </CardContent>
        </Card>

        {borrowsData && borrowsData.total > 20 && (
          <div className="flex items-center justify-center gap-3 mt-6">
            <Button variant="outline" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>السابق</Button>
            <span className="text-sm text-muted-foreground">صفحة {page} من {Math.ceil(borrowsData.total / 20)}</span>
            <Button variant="outline" onClick={() => setPage(p => p + 1)} disabled={page >= Math.ceil(borrowsData.total / 20)}>التالي</Button>
          </div>
        )}
      </div>
    </MainLayout>
  );
}
