import { useParams, useLocation } from "wouter";
import { useGetBook, getGetBookQueryKey, useBorrowBook, getListBorrowsQueryKey } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { BookOpen, ArrowRight, Hash, Tag, Copy, TrendingUp } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/lib/auth-context";

export default function BookDetailPage() {
  const params = useParams<{ id: string }>();
  const id = parseInt(params.id ?? "0", 10);
  const [, setLocation] = useLocation();
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const { user } = useAuth();

  const { data: book, isLoading } = useGetBook(id, { query: { enabled: !!id, queryKey: getGetBookQueryKey(id) } });
  const borrowMutation = useBorrowBook();

  const handleBorrow = () => {
    borrowMutation.mutate({ data: { bookId: id } }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getGetBookQueryKey(id) });
        queryClient.invalidateQueries({ queryKey: getListBorrowsQueryKey() });
        toast({ title: "تمت الاستعارة بنجاح", description: `موعد الإعادة خلال 14 يوماً` });
      },
      onError: (err: unknown) => {
        const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error ?? "حدث خطأ";
        toast({ title: "خطأ", description: msg, variant: "destructive" });
      },
    });
  };

  if (isLoading) {
    return (
      <MainLayout>
        <div className="p-6 flex items-center justify-center min-h-96">
          <div className="animate-pulse text-muted-foreground">جاري التحميل...</div>
        </div>
      </MainLayout>
    );
  }

  if (!book) {
    return (
      <MainLayout>
        <div className="p-6 text-center">
          <h2 className="text-xl font-bold">الكتاب غير موجود</h2>
        </div>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <div className="p-6 max-w-4xl mx-auto">
        <Button variant="ghost" className="mb-6 gap-2" onClick={() => setLocation("/")} data-testid="button-back">
          <ArrowRight className="w-4 h-4" />
          العودة للمكتبة
        </Button>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <div className="rounded-xl overflow-hidden bg-gradient-to-br from-primary/10 to-secondary/10 aspect-[3/4] flex items-center justify-center shadow-md">
              {book.coverUrl ? (
                <img src={book.coverUrl} alt={book.title} className="w-full h-full object-cover" />
              ) : (
                <BookOpen className="w-16 h-16 text-primary/30" />
              )}
            </div>
          </div>

          <div className="md:col-span-2 space-y-6">
            <div>
              <div className="flex items-start gap-3 mb-3">
                <Badge className={book.availableCopies > 0 ? "bg-green-100 text-green-700 border-green-200" : "bg-red-100 text-red-700 border-red-200"} variant="outline">
                  {book.availableCopies > 0 ? "متاح للاستعارة" : "غير متاح حالياً"}
                </Badge>
                {book.categoryName && <Badge variant="secondary">{book.categoryName}</Badge>}
              </div>
              <h1 className="text-3xl font-bold text-foreground mb-2" data-testid="text-book-title">{book.title}</h1>
              <p className="text-xl text-muted-foreground mb-4">{book.author}</p>
              {book.description && (
                <p className="text-muted-foreground leading-relaxed">{book.description}</p>
              )}
            </div>

            <div className="grid grid-cols-2 gap-4">
              {book.isbn && (
                <Card>
                  <CardContent className="p-4 flex items-center gap-3">
                    <Hash className="w-5 h-5 text-primary flex-shrink-0" />
                    <div>
                      <p className="text-xs text-muted-foreground">ISBN</p>
                      <p className="text-sm font-medium" dir="ltr">{book.isbn}</p>
                    </div>
                  </CardContent>
                </Card>
              )}
              <Card>
                <CardContent className="p-4 flex items-center gap-3">
                  <Copy className="w-5 h-5 text-primary flex-shrink-0" />
                  <div>
                    <p className="text-xs text-muted-foreground">النسخ المتاحة</p>
                    <p className="text-sm font-medium">{book.availableCopies} / {book.totalCopies}</p>
                  </div>
                </CardContent>
              </Card>
              {book.borrowCount != null && (
                <Card>
                  <CardContent className="p-4 flex items-center gap-3">
                    <TrendingUp className="w-5 h-5 text-primary flex-shrink-0" />
                    <div>
                      <p className="text-xs text-muted-foreground">مرات الاستعارة</p>
                      <p className="text-sm font-medium">{book.borrowCount}</p>
                    </div>
                  </CardContent>
                </Card>
              )}
              {book.categoryName && (
                <Card>
                  <CardContent className="p-4 flex items-center gap-3">
                    <Tag className="w-5 h-5 text-primary flex-shrink-0" />
                    <div>
                      <p className="text-xs text-muted-foreground">التصنيف</p>
                      <p className="text-sm font-medium">{book.categoryName}</p>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>

            {user && (
              <Button
                size="lg"
                className="w-full h-12 text-base font-semibold"
                disabled={book.availableCopies <= 0 || borrowMutation.isPending}
                onClick={handleBorrow}
                data-testid="button-borrow"
              >
                {borrowMutation.isPending ? "جاري الاستعارة..." : book.availableCopies > 0 ? "استعارة الكتاب" : "غير متاح للاستعارة"}
              </Button>
            )}
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
