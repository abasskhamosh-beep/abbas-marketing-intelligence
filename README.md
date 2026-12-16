# Abbas Marketing Intelligence

AI-powered SEO and Marketing Intelligence Platform.

## وضعیت واقعی پروژه

نسخه MVP در شاخه `feature/mvp-foundation` توسعه داده شده است. این نسخه شامل API پایه FastAPI، ثبت و فهرست پروژه‌ها با SQLite و کاتالوگ فقط‌خواندنی ۵۳ مهارت بازاریابی است.

> این مخزن هنوز محصول تجاری چندمستاجری یا آماده تولید نیست. احراز هویت، جداسازی tenantها، crawler، داده زنده کلمات کلیدی/رقبا، AI Gateway، داشبورد، اپلیکیشن‌ها، افزونه WordPress، billing و deployment تولیدی هنوز پیاده‌سازی نشده‌اند.

## فناوری فعلی MVP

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

API docs: `http://127.0.0.1:8000/docs`  
Health: `http://127.0.0.1:8000/health`

## اجرای تست‌ها

```bash
pytest
```

## API فعلی

| Method | Path | کاربرد |
|---|---|---|
| GET | `/health` | بررسی سلامت سرویس |
| POST | `/api/projects` | ثبت پروژه |
| GET | `/api/projects` | فهرست پروژه‌ها |
| GET | `/api/skills` | فهرست متادیتای ۵۳ مهارت |
| GET | `/api/skills?category=seo` | فیلتر دسته |
| GET | `/api/skills?q=analytics` | جست‌وجو |
| GET | `/api/skills/categories` | دسته‌ها |
| GET | `/api/skills/{slug}` | جزئیات مهارت |

**هشدار:** مسیرهای پروژه در MVP فعلی احراز هویت و tenant isolation ندارند؛ پیش از استفاده عمومی SaaS باید ایمن‌سازی شوند.

## مستندات پروژه

- [ممیزی وضعیت فعلی](docs/PROJECT_AUDIT.md)
- [نیازمندی‌های محصول](docs/PRODUCT_REQUIREMENTS.md)
- [معماری سیستم](docs/SYSTEM_ARCHITECTURE.md)
- [طراحی پایگاه داده](docs/DATABASE_DESIGN.md)
- [مشخصات API](docs/API_SPECIFICATION.md)
- [برنامه امنیت](docs/SECURITY_PLAN.md)
- [نقشه راه پیاده‌سازی](docs/IMPLEMENTATION_ROADMAP.md)
- [راهبرد تست](docs/TEST_STRATEGY.md)
- [راهنمای استقرار](docs/DEPLOYMENT_GUIDE.md)
- [محدوده اولیه MVP](docs/01-product-scope.md)
- [یکپارچه‌سازی Marketingskills](docs/02-marketingskills-integration.md)

## منبع مهارت‌ها و مجوز

کاتالوگ متادیتای ۵۳ مهارت از [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) تهیه شده است. مجوز MIT و اعلان حق‌نشر در `THIRD_PARTY_LICENSES/MARKETINGSKILLS-MIT.txt` نگهداری می‌شود. در وضعیت فعلی فقط شناسه‌ها، دسته‌بندی‌ها و مسیرهای منبع وارد runtime شده‌اند؛ متن کامل دستورالعمل‌ها اجرا نمی‌شود.

## مسیر توسعه

ترتیب پیشنهادی: پایه SaaS و tenant isolation، registry گردش‌کارها، crawler امن، رابط وب، اتصال منابع داده، محتوای AI اختیاری، approval و automation، billing و گزارش‌ها، WordPress Bridge، Android و Windows، سپس آماده‌سازی تولید.

برای جزئیات و release gateها به [نقشه راه](docs/IMPLEMENTATION_ROADMAP.md) مراجعه کنید.
