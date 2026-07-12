import { useGetDashboardStats, useGetRecentBorrows, useGetTopBooks, useGetOverdueUsers } from "@workspace/api-client-react";
import { MainLayout } from "@/components/layout/main-layout";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { BookOpen, Users, BookMarked, AlertTriangle, TrendingUp, Activity, RotateCcw } from "lucide-react";
import { format } from "date-fns";
import { arSA } from "date-fns/locale";

function StatCard({ title, value, icon: Icon, color }: { title: string; value: number; icon: React.ComponentType<{ className?: string }>; color: string }) {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-muted-foreground mb-1">{title}</p>
            <p className="text-3xl font-bold text-foreground">{value.toLocaleString("ar")}</p>
          </div>
          <div className={`w-12 h-12 rounded-xl ${color} flex items-center justify-center flex-shrink-0`}>
            <Icon className="w-6 h-6 text-white" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export default function AdminDashboardPage() {
  const { data: stats, isLoading: statsLoading } = useGetDashboardStats();
  const { data: recentBorrows } = useGetRecentBorrows();
  const { data: topBooks } = useGetTopBooks();
  const { data: overdueUsers } = useGetOverdueUsers();

  return (
    <MainLayout>
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-foreground mb-1">لوحة التحكم</h1>
          <p className="text-muted-foreground">نظرة عامة على نشاط المكتبة</p>
        </div>

        {statsLoading ? (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            {Array.from({ length: 8 }).map((_, i) => (
              <Card key={i} className="animate-pulse h-28" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <StatCard title="إجمالي الكتب" value={stats?.totalBooks ?? 0} icon={BookOpen} color="bg-primary" />
            <StatCard title="كتب متاحة" value={stats?.availableBooks ?? 0} icon={BookOpen} color="bg-green-500" />
            <StatCard title="استعارات نشطة" value={stats?.activeBorrows ?? 0} icon={BookMarked} color="bg-blue-500" />
            <StatCard title="متأخرات" value={stats?.overdueCount ?? 0} icon={AlertTriangle} color="bg-red-500" />
            <StatCard title="إجمالي المستخدمين" value={stats?.totalUsers ?? 0} icon={Users} color="bg-purple-500" />
            <StatCard title="مستخدمون نشطون" value={stats?.activeUsers ?? 0} icon={Users} color="bg-indigo-500" />
            <StatCard title="مُعادة هذا الشهر" value={stats?.returnedThisMonth ?? 0} icon={RotateCcw} color="bg-teal-500" />
            <StatCard title="كتب مستعارة" value={stats?.borrowedBooks ?? 0} icon={TrendingUp} color="bg-amber-500" />
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Activity className="w-4 h-4 text-primary" />
                آخر النشاطات
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <div className="divide-y divide-border">
                {recentBorrows?.slice(0, 8).map(item => (
                  <div key={item.id} className="px-6 py-3 flex items-center justify-between gap-3" data-testid={`row-activity-${item.id}`}>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-foreground truncate">{item.bookTitle}</p>
                      <p className="text-xs text-muted-foreground">{item.userName}</p>
                    </div>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      <Badge variant="outline" className={
                        item.action === "borrowed" ? "bg-blue-50 text-blue-700 border-blue-200" :
                        item.action === "returned" ? "bg-green-50 text-green-700 border-green-200" :
                        item.action === "overdue" ? "bg-red-50 text-red-700 border-red-200" :
                        "bg-amber-50 text-amber-700 border-amber-200"
                      }>
                        {item.action === "borrowed" ? "استعارة" : item.action === "returned" ? "إعادة" : item.action === "overdue" ? "متأخر" : "تجديد"}
                      </Badge>
                      <span className="text-xs text-muted-foreground">{format(new Date(item.date), "d MMM", { locale: arSA })}</span>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="space-y-6">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base flex items-center gap-2">
                  <TrendingUp className="w-4 h-4 text-primary" />
                  الكتب الأكثر استعارة
                </CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <div className="divide-y divide-border">
                  {topBooks?.slice(0, 5).map((book, idx) => (
                    <div key={book.bookId} className="px-6 py-3 flex items-center gap-3" data-testid={`row-top-book-${book.bookId}`}>
                      <span className="text-lg font-bold text-muted-foreground/40 w-6 text-center">{idx + 1}</span>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-foreground truncate">{book.title}</p>
                        <p className="text-xs text-muted-foreground">{book.author}</p>
                      </div>
                      <Badge variant="secondary" className="flex-shrink-0">{book.borrowCount} مرة</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {overdueUsers && overdueUsers.length > 0 && (
              <Card className="border-red-200">
                <CardHeader className="pb-3">
                  <CardTitle className="text-base flex items-center gap-2 text-red-600">
                    <AlertTriangle className="w-4 h-4" />
                    مستخدمون لديهم تأخيرات
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="divide-y divide-red-100">
                    {overdueUsers.slice(0, 5).map(u => (
                      <div key={u.userId} className="px-6 py-3 flex items-center justify-between gap-3 bg-red-50/30" data-testid={`row-overdue-user-${u.userId}`}>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-foreground">{u.name}</p>
                          <p className="text-xs text-muted-foreground">{u.email}</p>
                        </div>
                        <Badge variant="destructive" className="flex-shrink-0">{u.overdueCount} كتاب</Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
