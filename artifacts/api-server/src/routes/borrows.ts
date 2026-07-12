import { Router, type IRouter } from "express";
import { db, borrowsTable, booksTable, usersTable, notificationsTable } from "@workspace/db";
import { eq, and, ne, count, desc } from "drizzle-orm";
import { ListBorrowsQueryParams, BorrowBookBody, ReturnBookParams, RenewBorrowParams } from "@workspace/api-zod";
import { requireAuth } from "../lib/session";

const router: IRouter = Router();

function addDays(date: Date, days: number): Date {
  const d = new Date(date);
  d.setDate(d.getDate() + days);
  return d;
}

async function buildBorrowResponse(borrow: typeof borrowsTable.$inferSelect) {
  const [book] = await db
    .select()
    .from(booksTable)
    .where(eq(booksTable.id, borrow.bookId))
    .limit(1);

  const [user] = await db
    .select({ id: usersTable.id, name: usersTable.name, email: usersTable.email, role: usersTable.role, status: usersTable.status, createdAt: usersTable.createdAt })
    .from(usersTable)
    .where(eq(usersTable.id, borrow.userId))
    .limit(1);

  const [{ borrowCount }] = await db
    .select({ borrowCount: count(borrowsTable.id) })
    .from(borrowsTable)
    .where(eq(borrowsTable.bookId, borrow.bookId));

  return {
    ...borrow,
    book: book ? { ...book, categoryName: null, borrowCount: borrowCount ?? 0 } : null,
    user: user ? { ...user, activeBorrowsCount: null } : null,
  };
}

router.get("/borrows", requireAuth, async (req, res): Promise<void> => {
  const parsed = ListBorrowsQueryParams.safeParse(req.query);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const { userId, status, page = 1, limit = 20 } = parsed.data;
  const offset = (page - 1) * limit;

  const isAdmin = req.session.userRole === "admin";
  const targetUserId = isAdmin ? userId : req.session.userId!;

  const conditions = [];
  if (!isAdmin || userId != null) {
    conditions.push(eq(borrowsTable.userId, targetUserId!));
  }
  if (status) {
    conditions.push(eq(borrowsTable.status, status as "active" | "returned" | "overdue"));
  }

  const whereClause = conditions.length > 0 ? and(...conditions) : undefined;

  const rawBorrows = await db
    .select()
    .from(borrowsTable)
    .where(whereClause)
    .orderBy(desc(borrowsTable.createdAt))
    .limit(limit)
    .offset(offset);

  const [{ total }] = await db
    .select({ total: count() })
    .from(borrowsTable)
    .where(whereClause);

  const borrowsWithDetails = await Promise.all(rawBorrows.map(buildBorrowResponse));

  res.json({ data: borrowsWithDetails, total: total ?? 0, page, limit });
});

router.post("/borrows", requireAuth, async (req, res): Promise<void> => {
  const parsed = BorrowBookBody.safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const { bookId } = parsed.data;
  const userId = req.session.userId!;

  const [book] = await db.select().from(booksTable).where(eq(booksTable.id, bookId)).limit(1);
  if (!book) {
    res.status(404).json({ error: "الكتاب غير موجود" });
    return;
  }

  if (book.availableCopies <= 0) {
    res.status(400).json({ error: "لا توجد نسخ متاحة من هذا الكتاب" });
    return;
  }

  const activeBorrow = await db
    .select()
    .from(borrowsTable)
    .where(and(eq(borrowsTable.userId, userId), eq(borrowsTable.bookId, bookId), ne(borrowsTable.status, "returned")))
    .limit(1);

  if (activeBorrow.length > 0) {
    res.status(400).json({ error: "لقد استعرت هذا الكتاب مسبقاً" });
    return;
  }

  const now = new Date();
  const dueDate = addDays(now, 14);

  const [borrow] = await db
    .insert(borrowsTable)
    .values({ userId, bookId, borrowDate: now, dueDate, status: "active", renewCount: 0 })
    .returning();

  await db
    .update(booksTable)
    .set({
      availableCopies: book.availableCopies - 1,
      status: book.availableCopies - 1 <= 0 ? "unavailable" : "available",
    })
    .where(eq(booksTable.id, bookId));

  await db.insert(notificationsTable).values({
    userId,
    message: `تم استعارة كتاب "${book.title}" بنجاح. موعد الإعادة: ${dueDate.toLocaleDateString("ar")}`,
    type: "system",
    isRead: false,
  });

  const result = await buildBorrowResponse(borrow);
  res.status(201).json(result);
});

router.post("/borrows/:id/return", requireAuth, async (req, res): Promise<void> => {
  const params = ReturnBookParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const [borrow] = await db.select().from(borrowsTable).where(eq(borrowsTable.id, params.data.id)).limit(1);
  if (!borrow) {
    res.status(404).json({ error: "الاستعارة غير موجودة" });
    return;
  }

  if (req.session.userRole !== "admin" && borrow.userId !== req.session.userId) {
    res.status(403).json({ error: "Forbidden" });
    return;
  }

  if (borrow.status === "returned") {
    res.status(400).json({ error: "تم إعادة الكتاب مسبقاً" });
    return;
  }

  const [updated] = await db
    .update(borrowsTable)
    .set({ status: "returned", returnDate: new Date() })
    .where(eq(borrowsTable.id, borrow.id))
    .returning();

  const [book] = await db.select().from(booksTable).where(eq(booksTable.id, borrow.bookId)).limit(1);
  if (book) {
    await db
      .update(booksTable)
      .set({
        availableCopies: book.availableCopies + 1,
        status: "available",
      })
      .where(eq(booksTable.id, book.id));

    await db.insert(notificationsTable).values({
      userId: borrow.userId,
      message: `تم إعادة كتاب "${book.title}" بنجاح. شكراً لك.`,
      type: "returned",
      isRead: false,
    });
  }

  const result = await buildBorrowResponse(updated);
  res.json(result);
});

router.post("/borrows/:id/renew", requireAuth, async (req, res): Promise<void> => {
  const params = RenewBorrowParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const [borrow] = await db.select().from(borrowsTable).where(eq(borrowsTable.id, params.data.id)).limit(1);
  if (!borrow) {
    res.status(404).json({ error: "الاستعارة غير موجودة" });
    return;
  }

  if (req.session.userRole !== "admin" && borrow.userId !== req.session.userId) {
    res.status(403).json({ error: "Forbidden" });
    return;
  }

  if (borrow.status !== "active") {
    res.status(400).json({ error: "لا يمكن تجديد هذه الاستعارة" });
    return;
  }

  if (borrow.renewCount >= 2) {
    res.status(400).json({ error: "تم بلوغ الحد الأقصى لعدد التجديدات (2)" });
    return;
  }

  const newDueDate = addDays(borrow.dueDate, 14);

  const [updated] = await db
    .update(borrowsTable)
    .set({ dueDate: newDueDate, renewCount: borrow.renewCount + 1 })
    .where(eq(borrowsTable.id, borrow.id))
    .returning();

  const result = await buildBorrowResponse(updated);
  res.json(result);
});

export default router;
