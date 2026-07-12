import { Link } from "wouter";
import type { Book } from "@workspace/api-client-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { BookOpen } from "lucide-react";

interface BookCardProps {
  book: Book;
}

export function BookCard({ book }: BookCardProps) {
  return (
    <Link href={`/books/${book.id}`}>
      <Card className="group cursor-pointer hover:shadow-lg transition-all duration-200 hover:-translate-y-1 overflow-hidden h-full" data-testid={`card-book-${book.id}`}>
        <div className="relative h-48 bg-gradient-to-br from-primary/10 to-secondary/10 overflow-hidden">
          {book.coverUrl ? (
            <img src={book.coverUrl} alt={book.title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <BookOpen className="w-12 h-12 text-primary/30" />
            </div>
          )}
          <div className="absolute top-2 left-2">
            <Badge
              className={`text-xs font-medium ${book.availableCopies > 0 ? "bg-green-100 text-green-700 border-green-200" : "bg-red-100 text-red-700 border-red-200"}`}
              variant="outline"
            >
              {book.availableCopies > 0 ? `متاح (${book.availableCopies})` : "غير متاح"}
            </Badge>
          </div>
        </div>
        <CardContent className="p-4">
          <h3 className="font-semibold text-sm text-foreground mb-1 line-clamp-2 leading-snug" data-testid={`text-book-title-${book.id}`}>
            {book.title}
          </h3>
          <p className="text-xs text-muted-foreground mb-2 truncate">{book.author}</p>
          {book.categoryName && (
            <Badge variant="secondary" className="text-xs">{book.categoryName}</Badge>
          )}
        </CardContent>
      </Card>
    </Link>
  );
}
