import { Link } from "wouter";
import { Button } from "@/components/ui/button";
import { BookOpen } from "lucide-react";

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-background" dir="rtl">
      <div className="text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary/10 mb-6">
          <BookOpen className="w-8 h-8 text-primary" />
        </div>
        <h1 className="text-4xl font-bold text-foreground mb-2">404</h1>
        <h2 className="text-xl font-semibold text-foreground mb-2">الصفحة غير موجودة</h2>
        <p className="text-muted-foreground mb-6">الصفحة التي تبحث عنها غير موجودة أو تم نقلها</p>
        <Link href="/">
          <Button>العودة للرئيسية</Button>
        </Link>
      </div>
    </div>
  );
}
