# Kirish nuqtalarini topish

Qidiruv `git grep -nE` bilan bajariladi. `node_modules`, `vendor`, `.venv`, `dist`, `build` va test fayllari o'tkazib yuboriladi. Ro'yxat ikki tomondan tuziladi:
- dekorator va naqshlar bo'yicha;
- router'larni ulash joylari bo'yicha (`include_router`, `urls.py`, `dp.include_router`).

Ikkala ro'yxat solishtiriladi: biri bor-u, ikkinchisida yo'q nuqta alohida tekshiriladi.

## 1. Naqshlar

Naqshlar kod blokida: jadvalda `|` qochiriladi (`\|`), bash'ga ko'chirilganda u ERE'da oddiy belgi bo'lib qoladi va hech narsa topilmaydi. Har buyruq oxiriga testlarni chiqaradigan pathspec qo'shiladi: `-- . ':(exclude,glob)**/tests/**' ':(exclude,glob)**/test_*.py' ':(exclude,glob)**/*_test.go' ':(exclude,glob)**/*.test.*' ':(exclude,glob)**/*.spec.*'`. `glob` siz pathspec'da `*` `/` ni ham qamraydi: `':!*test_*'` `latest_orders.py` va `contest_bot/` ni, `':!*tests/*'` `contests/` ni ham chiqarib tashlaydi.

```bash
# FastAPI: endpoint, WebSocket, prefiks (\w: router_v1 kabi nomlar ham)
git grep -nE '@\w+\.(get|post|put|patch|delete|api_route|websocket)\(|APIRouter\(.*prefix=|include_router\('
# Django, DRF: view, viewset
git grep -nE 'path\(|re_path\(|router\.register\(|@api_view|@action\(|class \w+\((.*View|.*ViewSet)'
# Django admin
git grep -nE '@admin\.register|admin\.site\.register|ModelAdmin'
# aiogram: handler va FSM qadami
git grep -nE '@\w+\.(message|callback_query|inline_query|edited_message|chat_member|my_chat_member|pre_checkout_query)\(|F\.web_app_data|\.register\('
git grep -nE 'StatesGroup|StateFilter\(|state='
# Express, Fastify
git grep -nE '(app|router|fastify)\.(get|post|put|patch|delete|all|route)\('
# Go (chi, gin, echo)
git grep -nE 'HandleFunc\(|\.Handle\(|\.(GET|POST|PUT|PATCH|DELETE)\('
# Channels: WebSocket
git grep -nE 'WebsocketConsumer|websocket_urlpatterns'
# Fon vazifa: task, cron
git grep -nE '@shared_task|@app\.task|add_job\(|BaseCommand|scheduler'
# Fayl va eksport: berish
git grep -nE 'FileResponse|StreamingResponse|X-Accel-Redirect|generate_presigned_url|csv\.writer|openpyxl'
# Webhook (kiruvchi): yo'lda webhook, callback, notify yoki provayder nomi
git grep -niE 'webhook|callback|notify'
```

## 2. Tenant qayerdan olinadi

Har kirish nuqtasi uchun kontekst manbasi aniqlanadi. Ilovaning dependency, middleware va bazaviy view klasslari o'qiladi.

| Yaxshi belgi | Xavfli belgi (MT-01) |
| --- | --- |
| `Depends(get_current_user)` → `user.tenant_id`, `request.user`, middleware'dagi `request.state.tenant` | Sxema, `Query`, `Path` yoki tanadagi `tenant_id`, `organization_id`, `owner_id` |
| aiogram middleware: `from_user.id` → bazadagi a'zolik | `callback_data` yoki matndan olingan tenant yoki foydalanuvchi ID'si |
| Multibot: update kelgan bot → bot egasi | `X-Tenant-Id` kabi header'ga tekshiruvsiz ishonish |

## 3. Egasi tekshiruvi: qizil bayroqlar

| Naqsh | Nega xavfli | MT |
| --- | --- | --- |
| `session.get(Model, id)`, `select(Model).where(Model.id == id)` tenant shartisiz | Har qanday ID bo'yicha obyekt qaytadi | MT-02 |
| `Model.objects.get(pk=...)`, `get_object_or_404(Model, pk=...)` egasi yoki tenant filtrisiz | Xuddi shunday | MT-02 |
| DRF'da `queryset = Model.objects.all()`, `get_queryset` qayta yozilmagan | Ro'yxat va detail barcha tenantlar uchun | MT-02 |
| `Model.objects.create(**request.data)`, sxemada `tenant_id` maydoni | Yozuv boshqa tenant nomidan yaratiladi | MT-03 |
| `product_id`, `category_id` kabi bog'langan ID egasi tekshirilmasdan saqlanadi | Boshqa tenant obyektiga bog'lanish | MT-03 |
| Vazifa `tenant_id` siz ishlaydi yoki `.all()` bo'yicha aylanadi | Hamma tenantlar aralashadi | MT-04 |
| Kesh kaliti `f"...:{id}"` tenant'siz, fayl yo'li `media/<nom>` | Kesh yoki fayl boshqa tenant'ga beriladi | MT-08 |

Repository yoki manager darajasida majburiy filtr bo'lsa (`multi-tenant.md`, 3-bo'lim), uning o'zi bir marta to'liq o'qiladi va uni chetlab o'tadigan joylar qidiriladi: to'g'ridan-to'g'ri `session.execute`, `raw(`, `text(`, `objects.all()`.
