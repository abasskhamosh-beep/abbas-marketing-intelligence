# Abbas Marketing Intelligence

AI-powered SEO and Marketing Intelligence Platform.

## وضعیت پروژه

نسخه MVP در شاخه `feature/mvp-foundation` در حال توسعه است. زیرساخت API، ثبت پروژه‌ها و کاتالوگ قابل جست‌وجوی ۵۳ مهارت بازاریابی به آن اضافه شده‌اند.

## فناوری‌های مرحله اول

- Python 3.11+
- FastAPI
- SQLite
- Pytest
- GitHub Actions

## راه‌اندازی محلی

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
uvicorn app.main:app --reload
```

مستندات تعاملی API: `http://127.0.0.1:8000/docs`

سلامت سرویس: `http://127.0.0.1:8000/health`

## اجرای تست‌ها

```bash
pytest
```

## API

| Method | Path | کاربرد |
|---|---|---|
| GET | `/health` | بررسی سلامت سرویس |
| POST | `/api/projects` | ثبت پروژه |
| GET | `/api/projects` | فهرست پروژه‌ها |
| GET | `/api/skills` | فهرست ۵۳ مهارت |
| GET | `/api/skills?category=seo` | فیلتر بر اساس دسته |
| GET | `/api/skills?q=analytics` | جست‌وجوی مهارت |
| GET | `/api/skills/categories` | دسته‌ها و تعداد مهارت‌ها |
| GET | `/api/skills/{slug}` | جزئیات یک مهارت |

## مستندات پروژه

- [محدوده محصول MVP](docs/01-product-scope.md)
- [یکپارچه‌سازی Marketingskills](docs/02-marketingskills-integration.md)

## منبع مهارت‌ها و مجوز

کاتالوگ متادیتای ۵۳ مهارت از پروژه [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) تهیه شده است. مجوز MIT و اعلان حق‌نشر در مسیر `THIRD_PARTY_LICENSES/MARKETINGSKILLS-MIT.txt` نگهداری می‌شود. در این مرحله فقط شناسه‌ها، دسته‌بندی‌ها و مسیر منبع مهارت‌ها وارد شده‌اند؛ متن کامل دستورالعمل‌ها اجرا یا در موتور محصول بارگذاری نمی‌شود.

## نقشه راه

1. اعتبارسنجی اسناد معماری و نیازمندی‌های محصول
2. تعریف قرارداد ورودی/خروجی برای گردش‌کارهای تحلیل
3. پیاده‌سازی نخستین گردش‌کار SEO Audit به‌صورت read-only
4. افزودن رابط کاربری پروژه‌ها و مهارت‌ها
5. اتصال کنترل‌شده به منابع داده و سرویس‌های تحلیلی

> خزیدن خودکار وب‌سایت، اتصال Google Search Console/Analytics، تحلیل رقبا با داده زنده و اجرای خودکار کمپین‌ها هنوز پیاده‌سازی نشده‌اند.
