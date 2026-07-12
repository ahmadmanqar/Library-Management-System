# نظام إدارة المكتبة الجامعية (OLMS)

نظام متكامل لإدارة مكتبة جامعة فلسطين — يتيح للطلاب تصفح واستعارة الكتب، وللمسؤولين إدارة المجموعة والمستخدمين والتقارير.

## Run & Operate

- `pnpm --filter @workspace/api-server run dev` — تشغيل الـ API (port 8080)
- `pnpm --filter @workspace/library run dev` — تشغيل الـ Frontend (port 20252)
- `pnpm run typecheck` — فحص TypeScript لكل الـ packages
- `pnpm run build` — بناء كل الـ packages
- `pnpm --filter @workspace/api-spec run codegen` — إعادة توليد hooks و Zod schemas
- `pnpm --filter @workspace/db run push` — تطبيق تغييرات الـ schema على DB

## Required Environment Variables

- `DATABASE_URL` — Postgres connection string (متوفر تلقائياً)
- `SESSION_SECRET` — مفتاح التشفير للجلسات

## Stack

- **Monorepo**: pnpm workspaces, Node.js 24, TypeScript 5.9
- **Frontend**: React + Vite + Tailwind CSS v4 + shadcn/ui (Arabic RTL, Noto Sans Arabic)
- **Backend**: Express 5 + express-session + bcryptjs
- **DB**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (v4) + drizzle-zod
- **API Codegen**: Orval (OpenAPI → React Query hooks)
- **Build**: esbuild (CJS bundle)

## Where Things Live

| ما | أين |
|---|---|
| DB Schema | `lib/db/src/schema/index.ts` |
| OpenAPI Spec | `lib/api-spec/openapi.yaml` |
| Generated Hooks | `lib/api-client-react/src/generated/api.ts` |
| Zod Schemas | `lib/api-zod/src/generated/api.schemas.ts` |
| API Routes | `artifacts/api-server/src/routes/` |
| Frontend Pages | `artifacts/library/src/pages/` |
| Theme/CSS | `artifacts/library/src/index.css` |
| Auth Middleware | `artifacts/api-server/src/lib/session.ts` |

## Architecture Decisions

- **Contract-first**: OpenAPI spec → Orval codegen → typed hooks in frontend
- **Session auth**: express-session (not JWT) لأن الجلسة محدودة وآمنة لبيئة الجامعة
- **RTL by default**: `direction: rtl` على `body` و `html` في CSS، لا حاجة لـ wrapper لكل component
- **Arabic UI**: Noto Sans Arabic font، ألوان جامعية (Navy #1e3a5f + Gold #e6a817)

## Test Accounts (Seed Data)

| الحساب | البريد | كلمة المرور |
|---|---|---|
| مدير النظام | `admin@library.ps` | `admin123` |
| مستخدم عادي | `user@library.ps` | `user123` |

## Product Features

**للمستخدمين:**
- تصفح الكتب والبحث بالعنوان/المؤلف/ISBN
- تصفية حسب التصنيف
- استعارة الكتب مع تحديد موعد إعادة تلقائي (14 يوماً)
- تجديد الاستعارة (حتى مرتين)
- إعادة الكتب
- تتبع الاستعارات النشطة والمتأخرة والمعادة
- الإشعارات (موعد الإعادة، التأخير، التجديد)

**للمسؤولين (إضافة لكل ما سبق):**
- لوحة تحكم بإحصاءات شاملة
- إدارة الكتب (CRUD) + تعيين التصنيفات والنسخ
- إدارة التصنيفات
- إدارة المستخدمين (تفعيل/تعطيل الحسابات)
- عرض وإدارة جميع الاستعارات بالفلتر حسب الحالة

## Gotchas

- لا تستخدم `pnpm dev` من root — شغّل workflows كل artifact على حدة
- عند تعديل OpenAPI spec، نفّذ `codegen` ثم أعد تشغيل frontend
- `SESSION_SECRET` مطلوب لتشغيل الـ API server — موجود في env secrets
- `available_copies` يُحسب تلقائياً عند الاستعارة/الإعادة في DB

## User Preferences

_لم تُسجَّل تفضيلات بعد._
