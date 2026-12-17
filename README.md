# Abbas Marketing Intelligence

پلتفرم هوشمند تحلیل SEO و بازاریابی.

## وضعیت فعلی

این مخزن در حال توسعه است. شاخه `feature/saas-foundation-task1-lifecycle` پایه بک‌اند چندمستاجری را پیاده‌سازی می‌کند: تنظیمات محیطی، FastAPI lifespan، PostgreSQL، SQLAlchemy، Alembic، حساب کاربری، نشست امن، عضویت tenant و API پروژه‌های tenant-scoped.

شاخه `feature/skill-workflow-registry` مرحله بعدی را اضافه می‌کند: یک registry معتبر و فقط‌خواندنی برای هفت گردش‌کار اولیه. همه این گردش‌کارها فعلاً planned و غیرقابل اجرا هستند. هیچ دستورالعمل upstream به‌صورت خودکار اجرا نمی‌شود.

این پروژه هنوز محصول تجاری یا آماده استفاده عمومی در محیط production نیست. رابط کاربری SaaS، crawler امن، داده زنده کلمات کلیدی و رقبا، AI Gateway، اتصال سرویس‌های خارجی، billing، rate limiting، تأیید ایمیل، بازیابی رمز عبور، MFA، پایش و فرایند استقرار تولیدی در مراحل بعد قرار دارند.

## فناوری‌ها

- Python 3.11+
- FastAPI و Pydantic Settings
- SQLAlchemy 2.x و Alembic
- PostgreSQL و Psycopg 3
- Argon2id برای هش رمز عبور
- نشست‌های سمت سرور با کوکی HttpOnly
- Pytest، Ruff و GitHub Actions

## راه‌اندازی توسعه

یک محیط مجازی Python بسازید و وابستگی‌ها را نصب کنید:

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
```

یک پایگاه داده PostgreSQL بسازید و متغیر اتصال را تنظیم کنید:

```bash
export AMI_DATABASE_URL="postgresql+psycopg://USER:PASSWORD@localhost:5432/ami"
```

در PowerShell ویندوز:

```powershell
$env:AMI_DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/ami"
```

سپس migrationها را اجرا و API را راه‌اندازی کنید:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

مستندات API: `http://127.0.0.1:8000/docs`  
سلامت سرویس: `http://127.0.0.1:8000/health`

در محیط production باید `AMI_APP_ENV=production` و یک `AMI_SECRET_KEY` تصادفی با حداقل ۳۲ کاراکتر تنظیم شود. کلید محرمانه را در مخزن Git قرار ندهید.

## اجرای بررسی‌ها

برای اجرای بررسی‌های مشابه CI، PostgreSQL را در دسترس قرار دهید و سپس اجرا کنید:

```bash
ruff check .
pytest
```

GitHub Actions از PostgreSQL 16 به‌عنوان سرویس تست استفاده می‌کند. Ruff با نسخه ثابت‌شده در وابستگی‌های توسعه اجرا می‌شود.

## APIهای پیاده‌سازی‌شده

| Method | Path | کاربرد |
|---|---|---|
| GET | `/health` | سلامت سرویس |
| GET | `/api/skills` | فهرست فقط‌خواندنی مهارت‌ها |
| GET | `/api/skills/categories` | دسته‌های مهارت |
| GET | `/api/skills/{slug}` | جزئیات مهارت |
| GET | `/api/v1/auth/csrf` | دریافت CSRF اولیه |
| POST | `/api/v1/auth/signup` | ثبت‌نام و ساخت workspace |
| POST | `/api/v1/auth/login` | ورود |
| GET | `/api/v1/auth/me` | حساب جاری |
| POST | `/api/v1/auth/logout` | خروج |
| GET | `/api/v1/auth/sessions` | نشست‌های حساب |
| GET/POST | `/api/v1/tenants` | فهرست و ایجاد workspace |
| GET/POST | `/api/v1/projects` | فهرست و ایجاد پروژه در tenant جاری |
| GET/PATCH/DELETE | `/api/v1/projects/{id}` | مشاهده، ویرایش و حذف پروژه |
| GET | `/api/v1/workflows` | فهرست گردش‌کارهای ثبت‌شده (فقط‌خواندنی) |
| GET | `/api/v1/workflows/{slug}` | جزئیات یک گردش‌کار |

گردش‌کارهای registry هنوز اجرا نمی‌شوند و هیچ endpoint برای اجرای workflow وجود ندارد.

مسیرهای قدیمی `/api/projects` موقتاً برای سازگاری باقی مانده‌اند، اما عمومی نیستند و همان احراز هویت، CSRF و tenant scope را اعمال می‌کنند. برای توسعه جدید از `/api/v1/projects` استفاده کنید.

## نکات امنیتی و مهاجرت داده

- tenant از عضویت معتبر کاربر تعیین می‌شود؛ ارسال شناسه tenant به‌تنهایی مجوز دسترسی نیست.
- شناسه پروژه خارج از tenant جاری با پاسخ 404 پنهان می‌شود.
- توکن خام نشست در پایگاه داده ذخیره نمی‌شود؛ فقط hash آن نگهداری می‌شود.
- Migration پروژه‌های قدیمی SQLite/legacy را خودکار به tenant نسبت نمی‌دهد. پیش از مهاجرت داده‌های قدیمی باید نگاشت مالک و tenant به‌صورت صریح تعریف شود.
- downgrade در صورت وجود پروژه‌های tenant-scoped متوقف می‌شود تا داده‌ها حذف یا بازنویسی نشوند.
- محتوای مهارت‌ها، صفحات crawl شده و پاسخ providerها داده غیرقابل اعتماد هستند؛ هیچ‌کدام مجوز اجرای عملیات خارجی ایجاد نمی‌کنند.

## مستندات

- [نیازمندی‌های محصول](docs/PRODUCT_REQUIREMENTS.md)
- [معماری سیستم](docs/SYSTEM_ARCHITECTURE.md)
- [طراحی پایگاه داده](docs/DATABASE_DESIGN.md)
- [مشخصات API](docs/API_SPECIFICATION.md)
- [برنامه امنیت](docs/SECURITY_PLAN.md)
- [نقشه راه پیاده‌سازی](docs/IMPLEMENTATION_ROADMAP.md)
- [راهبرد تست](docs/TEST_STRATEGY.md)
- [راهنمای استقرار](docs/DEPLOYMENT_GUIDE.md)
- [ممیزی پروژه](docs/PROJECT_AUDIT.md)

## منبع مهارت‌ها و مجوز

کاتالوگ متادیتای ۵۳ مهارت از [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) تهیه شده است. مجوز MIT و اعلان حق‌نشر در `THIRD_PARTY_LICENSES/MARKETINGSKILLS-MIT.txt` نگهداری می‌شود. متن کامل دستورالعمل‌ها به‌صورت خودکار اجرا نمی‌شود.
