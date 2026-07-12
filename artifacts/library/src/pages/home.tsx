import { useState } from "react";
import { Link } from "wouter";
import { useListBooks, useListCategories, getListBooksQueryKey } from "@workspace/api-client-react";
import { MainLayout } from "@/components/layout/main-layout";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Search, BookOpen, Filter } from "lucide-react";
import { BookCard } from "@/components/book-card";

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [search, setSearch] = useState("");
  const [categoryId, setCategoryId] = useState<number | undefined>();
  const [page, setPage] = useState(1);

  const { data: booksData, isLoading } = useListBooks(
    { q: search || undefined, categoryId, page, limit: 12 },
    { query: { queryKey: getListBooksQueryKey({ q: search || undefined, categoryId, page, limit: 12 }) } }
  );

  const { data: categories } = useListCategories();

  const handleSearch = () => {
    setSearch(query);
    setPage(1);
  };

  return (
    <MainLayout>
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">مكتبة جامعة فلسطين</h1>
          <p className="text-muted-foreground">ابحث عن الكتب واستعرها بسهولة</p>
        </div>

        <div className="flex gap-3 mb-6">
          <div className="relative flex-1">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === "Enter" && handleSearch()}
              placeholder="ابحث بالعنوان أو المؤلف أو الرقم الدولي..."
              className="pr-10"
              data-testid="input-search"
            />
          </div>
          <Button onClick={handleSearch} data-testid="button-search">
            <Search className="w-4 h-4 ml-2" />
            بحث
          </Button>
        </div>

        <div className="flex items-center gap-2 mb-6 flex-wrap">
          <Filter className="w-4 h-4 text-muted-foreground flex-shrink-0" />
          <Button
            variant={categoryId === undefined ? "default" : "outline"}
            size="sm"
            onClick={() => { setCategoryId(undefined); setPage(1); }}
            data-testid="button-filter-all"
          >
            جميع التصنيفات
          </Button>
          {categories?.map(cat => (
            <Button
              key={cat.id}
              variant={categoryId === cat.id ? "default" : "outline"}
              size="sm"
              onClick={() => { setCategoryId(cat.id); setPage(1); }}
              data-testid={`button-filter-${cat.id}`}
            >
              {cat.name}
              <Badge variant="secondary" className="mr-2 text-xs">{cat.bookCount}</Badge>
            </Button>
          ))}
        </div>

        {isLoading ? (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <Card key={i} className="animate-pulse">
                <div className="h-48 bg-muted rounded-t-lg" />
                <CardContent className="p-4">
                  <div className="h-4 bg-muted rounded mb-2" />
                  <div className="h-3 bg-muted rounded w-2/3" />
                </CardContent>
              </Card>
            ))}
          </div>
        ) : booksData?.data.length === 0 ? (
          <div className="text-center py-16">
            <BookOpen className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
            <h3 className="text-lg font-semibold text-foreground mb-1">لا توجد كتب</h3>
            <p className="text-muted-foreground">لم يتم العثور على كتب تطابق بحثك</p>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {booksData?.data.map(book => (
                <BookCard key={book.id} book={book} />
              ))}
            </div>

            {booksData && booksData.total > 12 && (
              <div className="flex items-center justify-center gap-3 mt-8">
                <Button variant="outline" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>
                  السابق
                </Button>
                <span className="text-sm text-muted-foreground">
                  صفحة {page} من {Math.ceil(booksData.total / 12)}
                </span>
                <Button variant="outline" onClick={() => setPage(p => p + 1)} disabled={page >= Math.ceil(booksData.total / 12)}>
                  التالي
                </Button>
              </div>
            )}
          </>
        )}
      </div>
    </MainLayout>
  );
}
