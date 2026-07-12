import { useState } from "react";
import { useListCategories, useCreateCategory, useUpdateCategory, useDeleteCategory, getListCategoriesQueryKey } from "@workspace/api-client-react";
import type { Category } from "@workspace/api-client-react";
import { useQueryClient } from "@tanstack/react-query";
import { MainLayout } from "@/components/layout/main-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Edit2, Trash2, FolderOpen } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { Badge } from "@/components/ui/badge";

const schema = z.object({ name: z.string().min(1, "الاسم مطلوب") });
type FormData = z.infer<typeof schema>;

export default function AdminCategoriesPage() {
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editCat, setEditCat] = useState<Category | null>(null);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const { data: categories, isLoading } = useListCategories();
  const createMutation = useCreateCategory();
  const updateMutation = useUpdateCategory();
  const deleteMutation = useDeleteCategory();

  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { name: "" },
  });

  const openCreate = () => {
    setEditCat(null);
    form.reset({ name: "" });
    setDialogOpen(true);
  };

  const openEdit = (cat: Category) => {
    setEditCat(cat);
    form.reset({ name: cat.name });
    setDialogOpen(true);
  };

  const onSubmit = (data: FormData) => {
    if (editCat) {
      updateMutation.mutate({ id: editCat.id, data: { name: data.name } }, {
        onSuccess: () => {
          queryClient.invalidateQueries({ queryKey: getListCategoriesQueryKey() });
          setDialogOpen(false);
          toast({ title: "تم التعديل" });
        },
        onError: () => toast({ title: "خطأ", variant: "destructive" }),
      });
    } else {
      createMutation.mutate({ data: { name: data.name } }, {
        onSuccess: () => {
          queryClient.invalidateQueries({ queryKey: getListCategoriesQueryKey() });
          setDialogOpen(false);
          toast({ title: "تمت الإضافة" });
        },
        onError: () => toast({ title: "خطأ", variant: "destructive" }),
      });
    }
  };

  const handleDelete = (id: number, name: string) => {
    if (!confirm(`هل أنت متأكد من حذف تصنيف "${name}"؟`)) return;
    deleteMutation.mutate({ id }, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: getListCategoriesQueryKey() });
        toast({ title: "تم الحذف" });
      },
      onError: () => toast({ title: "خطأ", variant: "destructive" }),
    });
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-3xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-foreground mb-1">التصنيفات</h1>
            <p className="text-muted-foreground">إدارة تصنيفات الكتب</p>
          </div>
          <Button onClick={openCreate} data-testid="button-add-category">
            <Plus className="w-4 h-4 ml-2" />
            إضافة تصنيف
          </Button>
        </div>

        <Card>
          <CardContent className="p-0">
            {isLoading ? (
              <div className="p-8 text-center text-muted-foreground">جاري التحميل...</div>
            ) : !categories || categories.length === 0 ? (
              <div className="p-16 text-center">
                <FolderOpen className="w-10 h-10 text-muted-foreground mx-auto mb-3" />
                <p className="text-muted-foreground">لا توجد تصنيفات</p>
              </div>
            ) : (
              <div className="divide-y divide-border">
                {categories.map(cat => (
                  <div key={cat.id} className="px-6 py-4 flex items-center justify-between gap-4" data-testid={`row-category-${cat.id}`}>
                    <div className="flex items-center gap-3">
                      <FolderOpen className="w-4 h-4 text-primary flex-shrink-0" />
                      <div>
                        <p className="font-medium text-sm text-foreground">{cat.name}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <Badge variant="secondary" className="text-xs">{cat.bookCount} كتاب</Badge>
                      <Button variant="ghost" size="sm" onClick={() => openEdit(cat)} className="h-8 w-8 p-0" data-testid={`button-edit-category-${cat.id}`}>
                        <Edit2 className="w-3.5 h-3.5" />
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => handleDelete(cat.id, cat.name)} className="h-8 w-8 p-0 text-destructive hover:text-destructive" data-testid={`button-delete-category-${cat.id}`}>
                        <Trash2 className="w-3.5 h-3.5" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
          <DialogContent dir="rtl">
            <DialogHeader>
              <DialogTitle>{editCat ? "تعديل التصنيف" : "إضافة تصنيف جديد"}</DialogTitle>
            </DialogHeader>
            <Form {...form}>
              <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
                <FormField control={form.control} name="name" render={({ field }) => (
                  <FormItem>
                    <FormLabel>اسم التصنيف</FormLabel>
                    <FormControl><Input {...field} placeholder="مثال: الأدب العربي" data-testid="input-category-name" /></FormControl>
                    <FormMessage />
                  </FormItem>
                )} />
                <div className="flex gap-2 justify-end">
                  <Button type="button" variant="outline" onClick={() => setDialogOpen(false)}>إلغاء</Button>
                  <Button type="submit" disabled={createMutation.isPending || updateMutation.isPending} data-testid="button-save-category">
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
