import { useState } from "react";
import { useListBooks, useCreateBook, useUpdateBook, useDeleteBook, useListCategories, getListBooksQueryKey } from "@workspace/api-client-react";
import type { Book } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Search, Edit2, Trash2, BookOpen } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

const bookSchema = z.object({
  title: z.string().min(1, "العنوان مطلوب"),
  author: z.string().min(1, "المؤلف مطلوب"),
  isbn: z.string().optional(),
  description: z.string().optional(),
  coverUrl: z.string().url("رابط غير صالح").optional().or(z.literal("")),
  totalCopies: z.coerce.number().min(1, "عدد النسخ 1 على الأقل"),
  categoryId: z.coerce.number().optional(),
});

type BookForm = z.infer<typeof bookSchema>;

export default function AdminBooksPage() {
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editBook, setEditBook] = useState<Book | null>(null);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const { data: booksData, isLoading } = useListBooks(
    { q: query || undefined, page, limit: 15 },
    { query: { queryKey: getListBooksQueryKey({ q: query || undefined, page, limit: 15 }) } }
  );
  const { data: categories } = useListCategories();

  const createMutation = useCreateBook();
  const updateMutation = useUpdateBook();
  const deleteMutation = useDeleteBook();

  const form = useForm<BookForm>({
    resolver: zodResolver(bookSchema),
    defaultValues: { title: "", author: "", isbn: "", description: "", coverUrl: "", totalCopies: 1 },
  });

  const openCreate = () => {
    setEditBook(null);
    form.reset({ title: "", author: "", isbn: "", description: "", coverUrl: "", totalCopies: 1, categoryId: undefined });
    setDialogOpen(true);
  };

  const openEdit = (book: Book) => {
    setEditBook(book);
    form.reset({
      title: book.title,
      author: book.author,
      isbn: book.isbn ?? "",
      description: book.description ?? "",
      coverUrl: book.coverUrl ?? "",
      totalCopies: book.totalCopies,
      categoryId: book.categoryId ?? undefined,
    });
    setDialogOpen(true);
  };

  const onSubmit = (data: BookForm) => {
    const payload = {
      title: data.title,
      author: data.author,
      isbn: data.isbn || undefined,
      description: data.description || undefined,
      coverUrl: data.coverUrl || undefined,
      totalCopies: data.totalCopies,
      categoryId: data.categoryId || undefined,
    };

    if (editBook) {
      updateMutation.mutate({ id: editBook.id, data: payload }, {
        onSuccess: () => {
          queryClient.invalidateQueries({ queryKey: getListBooksQueryKey() });
          setDialogOpen(false);
          toast({ title: "تم التعديل", description: "تم تعديل الكتاب بنجاح" });
        },
        onError: () => toast({ title: "خطأ", description: "حدث خطأ في التعديل", variant: "destructive" }),
      });
    } else {
      createMutation.mutate({ data: payload }, {
        onSuccess: () => {
          queryClient.invalidateQueries({ queryKey: getListBooksQueryKey() });
          setDialogOpen(false);
          toast({ title: "تمت الإضافة", description: "تم إضافة الكتاب بنجاح" });
        },
        onError: () => toast({ title: "خطأ", description: "حدث خطأ في الإضافة", variant: "destructive" }),
      });
    }
  };

  const handleDelete = (id: number, title: string) => {
    if (!confirm(`هل أنت متأكد من حذف كتاب "${title}"؟`)) return;
    deleteMutation.mutate({ id }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListBooksQueryKey() });
        toast({ title: "تم الحذف", description: "تم حذف الكتاب بنجاح" });
      },
      onError: () => toast({ title: "خطأ", description: "حدث خطأ في الحذف", variant: "destructive" }),
    });
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-foreground mb-1">إدارة الكتب</h1>
            <p className="text-muted-foreground">إضافة وتعديل وحذف الكتب</p>
          </div>
          <Button onClick={openCreate} data-testid="button-add-book">
            <Plus className="w-4 h-4 ml-2" />
            إضافة كتاب
          </Button>
        </div>

        <div className="flex gap-3 mb-6">
          <div className="relative flex-1">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={e => setSearch(e.target.value)}
              onKeyDown={e => { if (e.key === "Enter") { setQuery(search); setPage(1); } }}
              placeholder="ابحث عن كتاب..."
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
            ) : booksData?.data.length === 0 ? (
              <div className="p-16 text-center">
                <BookOpen className="w-10 h-10 text-muted-foreground mx-auto mb-3" />
                <p className="text-muted-foreground">لا توجد كتب</p>
              </div>
            ) : (
              <div className="divide-y divide-border">
                <div className="px-6 py-3 grid grid-cols-12 gap-4 text-xs font-semibold text-muted-foreground uppercase tracking-wider bg-muted/40">
                  <div className="col-span-4">الكتاب</div>
                  <div className="col-span-2">المؤلف</div>
                  <div className="col-span-2">التصنيف</div>
                  <div className="col-span-2">النسخ</div>
                  <div className="col-span-1">الحالة</div>
                  <div className="col-span-1"></div>
                </div>
                {booksData?.data.map(book => (
                  <div key={book.id} className="px-6 py-4 grid grid-cols-12 gap-4 items-center hover:bg-muted/20 transition-colors" data-testid={`row-book-${book.id}`}>
                    <div className="col-span-4">
                      <p className="font-medium text-sm text-foreground truncate">{book.title}</p>
                      {book.isbn && <p className="text-xs text-muted-foreground" dir="ltr">{book.isbn}</p>}
                    </div>
                    <div className="col-span-2 text-sm text-muted-foreground truncate">{book.author}</div>
                    <div className="col-span-2">
                      {book.categoryName && <Badge variant="secondary" className="text-xs">{book.categoryName}</Badge>}
                    </div>
                    <div className="col-span-2 text-sm text-muted-foreground">{book.availableCopies} / {book.totalCopies}</div>
                    <div className="col-span-1">
                      <Badge variant="outline" className={book.availableCopies > 0 ? "bg-green-50 text-green-700 border-green-200 text-xs" : "bg-red-50 text-red-700 border-red-200 text-xs"}>
                        {book.availableCopies > 0 ? "متاح" : "محجوز"}
                      </Badge>
                    </div>
                    <div className="col-span-1 flex items-center gap-1 justify-end">
                      <Button variant="ghost" size="sm" onClick={() => openEdit(book)} className="h-8 w-8 p-0" data-testid={`button-edit-book-${book.id}`}>
                        <Edit2 className="w-3.5 h-3.5" />
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => handleDelete(book.id, book.title)} className="h-8 w-8 p-0 text-destructive hover:text-destructive" data-testid={`button-delete-book-${book.id}`}>
                        <Trash2 className="w-3.5 h-3.5" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {booksData && booksData.total > 15 && (
          <div className="flex items-center justify-center gap-3 mt-6">
            <Button variant="outline" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>السابق</Button>
            <span className="text-sm text-muted-foreground">صفحة {page} من {Math.ceil(booksData.total / 15)}</span>
            <Button variant="outline" onClick={() => setPage(p => p + 1)} disabled={page >= Math.ceil(booksData.total / 15)}>التالي</Button>
          </div>
        )}

        <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
          <DialogContent className="max-w-lg" dir="rtl">
            <DialogHeader>
              <DialogTitle>{editBook ? "تعديل الكتاب" : "إضافة كتاب جديد"}</DialogTitle>
            </DialogHeader>
            <Form {...form}>
              <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <FormField control={form.control} name="title" render={({ field }) => (
                    <FormItem className="col-span-2">
                      <FormLabel>العنوان *</FormLabel>
                      <FormControl><Input {...field} placeholder="عنوان الكتاب" data-testid="input-book-title" /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="author" render={({ field }) => (
                    <FormItem>
                      <FormLabel>المؤلف *</FormLabel>
                      <FormControl><Input {...field} placeholder="اسم المؤلف" /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="totalCopies" render={({ field }) => (
                    <FormItem>
                      <FormLabel>عدد النسخ *</FormLabel>
                      <FormControl><Input {...field} type="number" min={1} /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="categoryId" render={({ field }) => (
                    <FormItem>
                      <FormLabel>التصنيف</FormLabel>
                      <Select onValueChange={val => field.onChange(val ? parseInt(val) : undefined)} value={field.value?.toString() ?? ""}>
                        <FormControl><SelectTrigger><SelectValue placeholder="اختر تصنيفاً" /></SelectTrigger></FormControl>
                        <SelectContent>
                          {categories?.map(c => <SelectItem key={c.id} value={c.id.toString()}>{c.name}</SelectItem>)}
                        </SelectContent>
                      </Select>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="isbn" render={({ field }) => (
                    <FormItem>
                      <FormLabel>ISBN</FormLabel>
                      <FormControl><Input {...field} dir="ltr" placeholder="978-..." /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="coverUrl" render={({ field }) => (
                    <FormItem className="col-span-2">
                      <FormLabel>رابط الغلاف</FormLabel>
                      <FormControl><Input {...field} dir="ltr" placeholder="https://..." /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                  <FormField control={form.control} name="description" render={({ field }) => (
                    <FormItem className="col-span-2">
                      <FormLabel>الوصف</FormLabel>
                      <FormControl><Input {...field} placeholder="وصف مختصر للكتاب" /></FormControl>
                      <FormMessage />
                    </FormItem>
                  )} />
                </div>
                <div className="flex gap-2 justify-end pt-2">
                  <Button type="button" variant="outline" onClick={() => setDialogOpen(false)}>إلغاء</Button>
                  <Button type="submit" disabled={createMutation.isPending || updateMutation.isPending} data-testid="button-save-book">
                    {(createMutation.isPending || updateMutation.isPending) ? "جاري الحفظ..." : "حفظ"}
                  </Button>
                </div>
              </form>
            </Form>
          </DialogContent>
        </Dialog>
      </div>
    </MainLayout>
  );
}
