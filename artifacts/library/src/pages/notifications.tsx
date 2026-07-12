import { useListNotifications, getListNotificationsQueryKey, useMarkNotificationRead, useMarkAllNotificationsRead } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Bell, BellOff, Check, CheckCheck, AlertTriangle, BookOpen, RotateCcw } from "lucide-react";
import { format } from "date-fns";
import { arSA } from "date-fns/locale";
import { cn } from "@/lib/utils";

function notifIcon(type: string) {
  if (type === "due_soon") return <Bell className="w-4 h-4 text-amber-500" />;
  if (type === "overdue") return <AlertTriangle className="w-4 h-4 text-red-500" />;
  if (type === "returned") return <RotateCcw className="w-4 h-4 text-green-500" />;
  return <BookOpen className="w-4 h-4 text-primary" />;
}

export default function NotificationsPage() {
  const queryClient = useQueryClient();
  const { data: notifications, isLoading } = useListNotifications();
  const markReadMutation = useMarkNotificationRead();
  const markAllMutation = useMarkAllNotificationsRead();

  const unreadCount = notifications?.filter(n => !n.isRead).length ?? 0;

  const handleMarkRead = (id: number) => {
    markReadMutation.mutate({ id }, {
      onSuccess: () => queryClient.invalidateQueries({ queryKey: getListNotificationsQueryKey() }),
    });
  };

  const handleMarkAll = () => {
    markAllMutation.mutate(undefined, {
      onSuccess: () => queryClient.invalidateQueries({ queryKey: getListNotificationsQueryKey() }),
    });
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-3xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-foreground mb-1">الإشعارات</h1>
            <p className="text-muted-foreground">
              {unreadCount > 0 ? `${unreadCount} إشعار غير مقروء` : "جميع الإشعارات مقروءة"}
            </p>
          </div>
          {unreadCount > 0 && (
            <Button variant="outline" size="sm" onClick={handleMarkAll} disabled={markAllMutation.isPending} data-testid="button-mark-all-read">
              <CheckCheck className="w-4 h-4 ml-2" />
              تعليم الكل كمقروء
            </Button>
          )}
        </div>

        {isLoading ? (
          <div className="space-y-3">
            {Array.from({ length: 5 }).map((_, i) => (
              <Card key={i} className="animate-pulse h-20" />
            ))}
          </div>
        ) : !notifications || notifications.length === 0 ? (
          <div className="text-center py-16">
            <BellOff className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
            <h3 className="text-lg font-semibold text-foreground mb-1">لا توجد إشعارات</h3>
            <p className="text-muted-foreground">ستظهر هنا الإشعارات المتعلقة بالاستعارات</p>
          </div>
        ) : (
          <div className="space-y-2">
            {notifications.map(notif => (
              <Card
                key={notif.id}
                className={cn("transition-all duration-150", !notif.isRead && "border-primary/30 bg-primary/5")}
                data-testid={`card-notification-${notif.id}`}
              >
                <CardContent className="p-4 flex items-start gap-3">
                  <div className="mt-0.5 flex-shrink-0">
                    {notifIcon(notif.type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <p className={cn("text-sm leading-relaxed", !notif.isRead && "font-medium text-foreground")}>
                        {notif.message}
                      </p>
                      {!notif.isRead && (
                        <button
                          onClick={() => handleMarkRead(notif.id)}
                          className="flex-shrink-0 text-primary hover:text-primary/80 transition-colors"
                          data-testid={`button-mark-read-${notif.id}`}
                        >
                          <Check className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                    <div className="flex items-center gap-2 mt-1.5">
                      <p className="text-xs text-muted-foreground">
                        {format(new Date(notif.createdAt), "d MMM yyyy · HH:mm", { locale: arSA })}
                      </p>
                      {!notif.isRead && (
                        <Badge className="text-xs h-4 px-1.5 bg-primary/15 text-primary border-0">جديد</Badge>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </MainLayout>
  );
}
