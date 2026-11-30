# Django admin

Rasmiy hujjat:
- https://docs.djangoproject.com/en/stable/ref/contrib/admin/
- https://docs.djangoproject.com/en/stable/ref/contrib/admin/actions/
- https://docs.djangoproject.com/en/stable/howto/outputting-csv/

## Ro'yxat sahifasi

`ModelAdmin` parametrlari:

| Parametr | Nima uchun |
| --- | --- |
| `list_display` | Ro'yxatdagi ustunlar |
| `search_fields` | Qidiruv maydonlari. Bog'langan model maydoni `foydalanuvchi__telefon` ko'rinishida |
| `list_filter` | O'ng tomondagi filtrlar |
| `date_hierarchy` | `DateField` yoki `DateTimeField` bo'yicha sana navigatsiyasi |
| `readonly_fields` | O'zgartirib bo'lmaydigan maydonlar (to'lov summasi, provayder ID'si) |
| `list_select_related` | Ro'yxatdagi N+1 so'rovlarning oldini oladi |

## Rollar va ruxsatlar

- Rollar Django guruhlari bilan beriladi. Har bir guruhga model ruxsatlari (`view`, `add`, `change`, `delete`) va kerak bo'lsa maxsus ruxsatlar biriktiriladi.
- Model darajasida `has_view_permission`, `has_change_permission`, `has_delete_permission` qayta yoziladi. Masalan, to'lovlarni hech kim o'zgartira olmaydi.
- **Amal (action):**

  ```python
  @admin.action(description="...", permissions=["change"])
  def amal(modeladmin, request, queryset): ...
  ```

  `permissions` dagi har bir qiymat `has_<qiymat>_permission` metodiga mos keladi.
- **Diqqat:** admin amal bajarilganda tanlangan har bir obyekt uchun obyekt darajasidagi ruxsatni o'zi tekshirmaydi. Kerak bo'lsa, amal ichida tekshiriladi.

## Statistika

- Ro'yxat sahifasi tepasida jami ko'rsatkichlar: `changelist_view` ni kengaytirib, `extra_context` ga agregatlar (`Count`, `Sum`) qo'shiladi.
- Alohida sahifa: `ModelAdmin.get_urls()` ga yangi yo'l va shablon qo'shiladi. Sahifa ruxsat bilan himoyalanadi.
- Agregatlar bazada hisoblanadi, Python siklida emas.

## Admin yo'li

- Admin URLconf'ga `admin.site.urls` orqali ulanadi. Standart yo'l `/admin/`.
- Yo'l `.env` dagi qiymat bilan almashtiriladi (masalan, `DJANGO_ADMIN_PATH`).
- `admin.site.site_header` va `site_title` loyiha nomiga o'zgartiriladi.

## Eksport

- CSV: `HttpResponse(content_type="text/csv", headers={"Content-Disposition": 'attachment; filename="..."'})` va `csv.writer`.
- Katta hajm uchun `StreamingHttpResponse` ishlatiladi (rasmiy misolda `itertools.batched`, u Python 3.12+ talab qiladi).
- Eksport amal sifatida qo'shiladi va ruxsat bilan cheklanadi.
- Qoidalar: [eksport.md](eksport.md).
