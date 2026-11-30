# sqladmin (FastAPI yoki Starlette)

Rasmiy hujjat: https://smithyhq.github.io/sqladmin/. Repo `smithyhq/sqladmin` ga ko'chgan, eski `aminalaee.github.io` manzili ishlamaydi.

| Bo'lim | Sahifa |
| --- | --- |
| ModelView parametrlari | `/configurations/` |
| Kirish (auth) | `/authentication/` |

## Ulash

```python
# base_url standart qiymati "/admin" (sqladmin application.py): yo'l .env dagi ADMIN_PATH dan
admin = Admin(app, engine, base_url=settings.admin_path, authentication_backend=authentication_backend)

class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.name]

admin.add_view(UserAdmin)
```

## Ro'yxat va ruxsatlar

| Parametr | Ma'nosi |
| --- | --- |
| `column_list` | Ro'yxatdagi ustunlar |
| `column_searchable_list` | Qidiriladigan ustunlar |
| `column_sortable_list` | Saralanadigan ustunlar |
| `column_filters` | Filtrlar (`ColumnFilter` protokoli) |
| `can_create`, `can_edit`, `can_delete`, `can_view_details` | Amallarga ruxsat |
| `can_export` | Eksport. **Standart qiymati `True`**: hamma view'da `False` qilinadi. O'rnatilgan eksport formula injection himoyasi, eksport ruxsati va logidan o'tmaydi. Eksport kerak bo'lsa, u SKILL.md dagi eksport qadami bo'yicha alohida action bilan yoziladi |
| `export_types`, `export_max_rows` | Eksport turlari va qator chegarasi (`0` = cheksiz) |

- Hujjatda `export_types` ning standart qiymati `["csv", "json"]` deb yozilgan. Lekin shu sahifaning o'zida "hozircha faqat CSV" ham deyilgan. O'rnatilgan versiyada tekshiriladi.
- O'rnatilgan eksport yoqilsa ham (foydalanuvchi ruxsati bilan), `export_max_rows` aniq chegara bilan qo'yiladi.
- Har bir view uchun `is_accessible` (kirish) va `is_visible` (menyuda ko'rinish) metodlari bilan rol tekshiriladi.

## Kirish

- `AuthenticationBackend` sinfidan meros olinadi va uchta metod yoziladi:
  - `login(request)`: faqat login sahifasida, login va parolni tekshiradi;
  - `logout(request)`: sessiyani tozalaydi;
  - `authenticate(request)`: har bir so'rovda tekshiradi.
- Ulash: `AdminAuth(secret_key=...)`, so'ng `Admin(app=..., base_url=settings.admin_path, authentication_backend=...)`. `admin_path` config'da tekshiriladi: `/` bilan boshlanadi va `/admin` emas, bo'sh bo'lsa ilova ishga tushmaydi.
- Test: `/admin` 404, `ADMIN_PATH` dagi yo'l login sahifasini ochadi.
- `itsdangerous` paketi kerak (`sqladmin[auth]`). U ruxsat bilan qo'shiladi.
- `secret_key` `.env` dan olinadi. Parol tekshiruvi loyihadagi hash funksiyasi bilan bajariladi, ochiq taqqoslash ishlatilmaydi.
- Login'ga rate limit qo'yiladi.

## Statistika (tekshirilmagan)

sqladmin'da maxsus sahifa (dashboard) qo'shish usuli rasmiy hujjatdan o'qiladi. Agregatlar SQLAlchemy `func.count` va `func.sum` bilan bazada hisoblanadi.

## `.env.example`

```text
# sqladmin: sessiya imzosi uchun kalit va admin yo'li
ADMIN_SECRET_KEY=
ADMIN_PATH=
```
