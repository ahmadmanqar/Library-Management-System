import { Router, type IRouter } from "express";
import { db, booksTable, categoriesTable, borrowsTable } from "@workspace/db";
import { eq, and, like, count, sql, desc } from "drizzle-orm";
import {
  ListBooksQueryParams,
  CreateBookBody,
  UpdateBookBody,
  GetBookParams,
  UpdateBookParams,
  DeleteBookParams,
} from "@workspace/api-zod";
import { requireAdmin } from "../lib/session";

const router: IRouter = Router();

router.get("/books", async (req, res): Promise<void> => {
  const parsed = ListBooksQueryParams.safeParse(req.query);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const { q, categoryId, available, page = 1, limit = 12 } = parsed.data;
  const offset = (page - 1) * limit;

  const conditions = [];
  if (q) {
    conditions.push(
      sql`(${booksTable.title} ILIKE ${`%${q}%`} OR ${booksTable.author} ILIKE ${`%${q}%`} OR ${booksTable.isbn} ILIKE ${`%${q}%`})`
    );
  }
  if (categoryId != null) {
    conditions.push(eq(booksTable.categoryId, categoryId));
  }
  if (available === true) {
    conditions.push(sql`${booksTable.availableCopies} > 0`);
  }

  const whereClause = conditions.length > 0 ? and(...conditions) : undefined;

  const books = await db
    .select({
      id: booksTable.id,
      title: booksTable.title,
      author: booksTable.author,
      isbn: booksTable.isbn,
      description: booksTable.description,
      coverUrl: booksTable.coverUrl,
      totalCopies: booksTable.totalCopies,
      availableCopies: booksTable.availableCopies,
      status: booksTable.status,
      categoryId: booksTable.categoryId,
      categoryName: categoriesTable.name,
      createdAt: booksTable.createdAt,
      borrowCount: count(borrowsTable.id),
    })
    .from(booksTable)
    .leftJoin(categoriesTable, eq(categoriesTable.id, booksTable.categoryId))
    .leftJoin(borrowsTable, eq(borrowsTable.bookId, booksTable.id))
    .where(whereClause)
    .groupBy(booksTable.id, categoriesTable.name)
    .orderBy(desc(booksTable.createdAt))
    .limit(limit)
    .offset(offset);

  const [{ total }] = await db
    .select({ total: count() })
    .from(booksTable)
    .where(whereClause);

  res.json({ data: books, total: total ?? 0, page, limit });
});

router.get("/books/:id", async (req, res): Promise<void> => {
  const params = GetBookParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const [book] = await db
    .select({
      id: booksTable.id,
      title: booksTable.title,
      author: booksTable.author,
      isbn: booksTable.isbn,
      description: booksTable.description,
      coverUrl: booksTable.coverUrl,
      totalCopies: booksTable.totalCopies,
      availableCopies: booksTable.availableCopies,
      status: booksTable.status,
      categoryId: booksTable.categoryId,
      categoryName: categoriesTable.name,
      createdAt: booksTable.createdAt,
      borrowCount: count(borrowsTable.id),
    })
    .from(booksTable)
    .leftJoin(categoriesTable, eq(categoriesTable.id, booksTable.categoryId))
    .leftJoin(borrowsTable, eq(borrowsTable.bookId, booksTable.id))
    .where(eq(booksTable.id, params.data.id))
    .groupBy(booksTable.id, categoriesTable.name);

  if (!book) {
    res.status(404).json({ error: "الكتاب غير موجود" });
    return;
  }

  res.json(book);
});

router.post("/books", requireAdmin, async (req, res): Promise<void> => {
  const parsed = CreateBookBody.safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const { title, author, isbn, description, coverUrl, totalCopies, categoryId } = parsed.data;

  const [book] = await db
    .insert(booksTable)
    .values({
      title,
      author,
      isbn: isbn ?? null,
      description: description ?? null,
      coverUrl: coverUrl ?? null,
      totalCopies: totalCopies ?? 1,
      availableCopies: totalCopies ?? 1,
      categoryId: categoryId ?? null,
    })
    .returning();

  let catName: string | null = null;
  if (book.categoryId) {
    const [cat] = await db.select().from(categoriesTable).where(eq(categoriesTable.id, book.categoryId)).limit(1);
    catName = cat?.name ?? null;
  }

  res.status(201).json({ ...book, categoryName: catName, borrowCount: 0 });
});

router.patch("/books/:id", requireAdmin, async (req, res): Promise<void> => {
  const params = UpdateBookParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const parsed = UpdateBookBody.safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const updates: Partial<typeof booksTable.$inferInsert> = {};
  if (parsed.data.title !== undefined) updates.title = parsed.data.title;
  if (parsed.data.author !== undefined) updates.author = parsed.data.author;
  if (parsed.data.isbn !== undefined) updates.isbn = parsed.data.isbn;
  if (parsed.data.description !== undefined) updates.description = parsed.data.description;
  if (parsed.data.coverUrl !== undefined) updates.coverUrl = parsed.data.coverUrl;
  if (parsed.data.categoryId !== undefined) updates.categoryId = parsed.data.categoryId;
  if (parsed.data.totalCopies !== undefined) {
    updates.totalCopies = parsed.data.totalCopies;
  }

  const [book] = await db
    .update(booksTable)
    .set(updates)
    .where(eq(booksTable.id, params.data.id))
    .returning();

  if (!book) {
    res.status(404).json({ error: "الكتاب غير موجود" });
    return;
  }

  let catName: string | null = null;
  if (book.categoryId) {
    const [cat] = await db.select().from(categoriesTable).where(eq(categoriesTable.id, book.categoryId)).limit(1);
    catName = cat?.name ?? null;
  }

  const [{ borrowCount }] = await db
    .select({ borrowCount: count(borrowsTable.id) })
    .from(borrowsTable)
    .where(eq(borrowsTable.bookId, book.id));

  res.json({ ...book, categoryName: catName, borrowCount: borrowCount ?? 0 });
});

router.delete("/books/:id", requireAdmin, async (req, res): Promise<void> => {
  const params = DeleteBookParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const [book] = await db.delete(booksTable).where(eq(booksTable.id, params.data.id)).returning();
  if (!book) {
    res.status(404).json({ error: "الكتاب غير موجود" });
    return;
  }

  res.json({ success: true, message: "تم حذف الكتاب" });
});

export default router;
