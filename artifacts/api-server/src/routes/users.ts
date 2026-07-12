import { Router, type IRouter } from "express";
import { db, usersTable, borrowsTable } from "@workspace/db";
import { eq, like, count, sql, and, ne, desc } from "drizzle-orm";
import { ListUsersQueryParams, GetUserParams, UpdateUserStatusParams, UpdateUserStatusBody } from "@workspace/api-zod";
import { requireAdmin } from "../lib/session";

const router: IRouter = Router();

router.get("/users", requireAdmin, async (req, res): Promise<void> => {
  const parsed = ListUsersQueryParams.safeParse(req.query);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const { q, page = 1, limit = 20 } = parsed.data;
  const offset = (page - 1) * limit;

  const whereClause = q ? like(usersTable.name, `%${q}%`) : undefined;

  const users = await db
    .select({
      id: usersTable.id,
      name: usersTable.name,
      email: usersTable.email,
      role: usersTable.role,
      status: usersTable.status,
      createdAt: usersTable.createdAt,
      activeBorrowsCount: sql<number>`COUNT(CASE WHEN ${borrowsTable.status} != 'returned' THEN 1 END)`,
    })
    .from(usersTable)
    .leftJoin(borrowsTable, eq(borrowsTable.userId, usersTable.id))
    .where(whereClause)
    .groupBy(usersTable.id)
    .orderBy(desc(usersTable.createdAt))
    .limit(limit)
    .offset(offset);

  const [{ total }] = await db
    .select({ total: count() })
    .from(usersTable)
    .where(whereClause);

  res.json({ data: users, total: total ?? 0, page, limit });
});

router.get("/users/:id", requireAdmin, async (req, res): Promise<void> => {
  const params = GetUserParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const [user] = await db
    .select({
      id: usersTable.id,
      name: usersTable.name,
      email: usersTable.email,
      role: usersTable.role,
      status: usersTable.status,
      createdAt: usersTable.createdAt,
      activeBorrowsCount: sql<number>`COUNT(CASE WHEN ${borrowsTable.status} != 'returned' THEN 1 END)`,
    })
    .from(usersTable)
    .leftJoin(borrowsTable, eq(borrowsTable.userId, usersTable.id))
    .where(eq(usersTable.id, params.data.id))
    .groupBy(usersTable.id);

  if (!user) {
    res.status(404).json({ error: "المستخدم غير موجود" });
    return;
  }

  res.json(user);
});

router.patch("/users/:id/status", requireAdmin, async (req, res): Promise<void> => {
  const params = UpdateUserStatusParams.safeParse(req.params);
  if (!params.success) {
    res.status(400).json({ error: params.error.message });
    return;
  }

  const parsed = UpdateUserStatusBody.safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.message });
    return;
  }

  const [user] = await db
    .update(usersTable)
    .set({ status: parsed.data.status as "active" | "inactive" })
    .where(eq(usersTable.id, params.data.id))
    .returning();

  if (!user) {
    res.status(404).json({ error: "المستخدم غير موجود" });
    return;
  }

  res.json({
    id: user.id,
    name: user.name,
    email: user.email,
    role: user.role,
    status: user.status,
    createdAt: user.createdAt,
    activeBorrowsCount: null,
  });
});

export default router;
