# Abbas Marketing Intelligence

AI-powered SEO and Marketing Intelligence Platform.

## وضعیت پروژه

نسخه MVP از صفر در شاخه `feature/mvp-foundation` آغاز شده است. این شاخه شامل اسکلت اجرایی API، ذخیره‌سازی SQLite، تست‌های اولیه و سند محدوده محصول است.

## فناوری‌های مرحله اول

- Python 3.11+
- FastAPI
- SQLite
- Pytest

## راه‌اندازی محلی

```bash
python -m venv .venv
# فعال‌سازی محیط مجازی در ویندوز:
.venv\\Scripts\\activate
# در macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
uvicorn app.main:app --reload
```

سپس مستندات API در نشانی `http://127.0.0.1:8000/docs` و وضعیت سرویس در `http://127.0.0.1:8000/health` در دسترس است.

## اجرای تست‌ها

```bash
pytest
```

## مسیرهای API فعلی

| Method | Path | کاربرد |
|---|---|---|
| GET | `/health` | بررسی سلامت سرویس |
| POST | `/api/projects` | ثبت پروژه |
| GET | `/api/projects` | فهرست پروژه‌ها |

## مستندات

- [محدوده محصول MVP](docs/01-product-scope.md)

## نقشه راه نزدیک

1. تثبیت نیازمندی‌ها و تکمیل اسناد معماری
2. افزودن لایه سرویس و مدیریت خطا
3. طراحی ماژول ممیزی فنی و سئوی وب‌سایت
4. افزودن رابط کاربری
5. اتصال امن به منابع داده و سرویس‌های تحلیلی

> توجه: اتصال به سرویس‌های خارجی، خزیدن وب‌سایت و تحلیل هوش مصنوعی هنوز پیاده‌سازی نشده‌اند.
