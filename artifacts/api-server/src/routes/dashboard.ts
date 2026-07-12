import { Router, type IRouter } from "express";
import { db, booksTable, usersTable, borrowsTable } from "@workspace/db";
import { eq, count, sql, desc, ne, and } from "drizzle-orm";
import { requireAdmin } from "../lib/session";

const router: IRouter = Router();

router.get("/dashboard/stats", requireAdmin, async (_req, res): Promise<void> => {
  const [bookStats] = await db
    .select({
      totalBooks: count(),
      availableBooks: sql<number>`SUM(CASE WHEN ${booksTable.status} = 'available' THEN 1 ELSE 0 END)`,
      borrowedBooks: sql<number>`SUM(CASE WHEN ${booksTable.status} = 'unavailable' THEN 1 ELSE 0 END)`,
    })
    .from(booksTable);

  const [userStats] = await db
    .select({
      totalUsers: count(),
      activeUsers: sql<number>`SUM(CASE WHEN ${usersTable.status} = 'active' THEN 1 ELSE 0 END)`,
    })
    .from(usersTable);

  const [borrowStats] = await db
    .select({
      activeBorrows: sql<number>`SUM(CASE WHEN ${borrowsTable.status} = 'active' THEN 1 ELSE 0 END)`,
      overdueCount: sql<number>`SUM(CASE WHEN ${borrowsTable.status} = 'overdue' THEN 1 ELSE 0 END)`,
    })
    .from(borrowsTable);

  const now = new Date();
  const firstOfMonth = new Date(now.getFullYear(), now.getMonth(), 1);
  const [returnedStats] = await db
    .select({ returnedThisMonth: count() })
    .from(borrowsTable)
    .where(
      and(
        eq(borrowsTable.status, "returned"),
        sql`${borrowsTable.returnDate} >= ${firstOfMonth}`
      )
    );

  res.json({
    totalBooks: Number(bookStats?.totalBooks ?? 0),
    availableBooks: Number(bookStats?.availableBooks ?? 0),
    borrowedBooks: Number(bookStats?.borrowedBooks ?? 0),
    totalUsers: Number(userStats?.totalUsers ?? 0),
    activeUsers: Number(userStats?.activeUsers ?? 0),
    activeBorrows: Number(borrowStats?.activeBorrows ?? 0),
    overdueCount: Number(borrowStats?.overdueCount ?? 0),
    returnedThisMonth: Number(returnedStats?.returnedThisMonth ?? 0),
  });
});

router.get("/dashboard/recent-borrows", requireAdmin, async (_req, res): Promise<void> => {
  const recent = await db
    .select({
      id: borrowsTable.id,
      userName: usersTable.name,
      bookTitle: booksTable.title,
      action: borrowsTable.status,
      date: borrowsTable.createdAt,
    })
    .from(borrowsTable)
    .leftJoin(usersTable, eq(usersTable.id, borrowsTable.userId))
    .leftJoin(booksTable, eq(booksTable.id, borrowsTable.bookId))
    .orderBy(desc(borrowsTable.createdAt))
    .limit(20);

  res.json(
    recent.map((r) => ({
      id: r.id,
      userName: r.userName ?? "",
      bookTitle: r.bookTitle ?? "",
      action: r.action === "returned" ? "returned" : r.action === "overdue" ? "overdue" : "borrowed",
      date: r.date,
    }))
  );
});

router.get("/dashboard/top-books", requireAdmin, async (_req, res): Promise<void> => {
  const topBooks = await db
    .select({
      bookId: booksTable.id,
      title: booksTable.title,
      author: booksTable.author,
      coverUrl: booksTable.coverUrl,
      borrowCount: count(borrowsTable.id),
    })
    .from(booksTable)
    .leftJoin(borrowsTable, eq(borrowsTable.bookId, booksTable.id))
    .groupBy(booksTable.id)
    .orderBy(desc(count(borrowsTable.id)))
    .limit(10);

  res.json(topBooks);
});

router.get("/dashboard/overdue-users", requireAdmin, async (_req, res): Promise<void> => {
  const overdueUsers = await db
    .select({
      userId: usersTable.id,
      name: usersTable.name,
      email: usersTable.email,
      overdueCount: count(borrowsTable.id),
      oldestDueDate: sql<Date>`MIN(${borrowsTable.dueDate})`,
    })
    .from(borrowsTable)
    .leftJoin(usersTable, eq(usersTable.id, borrowsTable.userId))
    .where(eq(borrowsTable.status, "overdue"))
    .groupBy(usersTable.id)
    .orderBy(desc(count(borrowsTable.id)))
    .limit(20);

  res.json(overdueUsers);
});

export default router;
