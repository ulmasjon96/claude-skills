# Saqlash, berish va tozalash

## 1. Disk

- **Papka:** `MEDIA_ROOT` kod, statik fayllar va `public/` dan tashqarida turadi. Docker'da u host papkaga bind mount qilinadi: compose'da `volumes: ["/opt/<loyiha>/media:/app/media"]` (deploy standarti `/opt/<loyiha>`, `/deploy`). Nomlangan volume yaramaydi: u `/var/lib/docker/volumes/<nom>/_data` da turadi, host nginx'dagi `alias` (3-bo'lim) va `backup.sh` dagi `MEDIA_DIR=/opt/<loyiha>/media` uni ko'rmaydi. Papka bir marta yaratiladi: `sudo install -d -o 1000 -g www-data -m 750 /opt/<loyiha>/media /opt/<loyiha>/media/public /opt/<loyiha>/media/private` (konteynerdagi `app` foydalanuvchisi UID 1000 yozadi, nginx guruh orqali o'qiydi).
- **Huquqlar:** ilova foydalanuvchisi yozadi, nginx o'qiydi. Yuklangan faylda bajarish huquqi bo'lmaydi.
- **Backup:** media papka baza dump'iga kirmaydi. Uni `/backup` baza bilan birga shifrlab saqlaydi (`~/.claude/umumiy/backup.md`, 1-bo'lim). `/topshir` dagi `docs/BACKUP.md` uni mijozga tushuntiradi.

## 2. S3 yoki S3-mos xizmat

- **Kutubxona:** `boto3` faqat ruxsat bilan qo'shiladi. Django'da `django-storages` ham ruxsat bilan.
- **Hujjatlar:**
  - presigned URL: https://docs.aws.amazon.com/boto3/latest/guide/s3-presigned-urls.html;
  - S3-mos provayderning o'z hujjati: endpoint va region.
- **Bucket private.** Fayl `generate_presigned_url('get_object', Params={'Bucket': ..., 'Key': ...}, ExpiresIn=...)` bilan qisqa muddatli havola orqali beriladi. Muddat sozlamada turadi.
- **`.env.example`:** `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_REGION`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`. Kalitlar faqat `.env` da. Ruxsatlar minimal: faqat shu bucket'ga.
- **Katta fayllar** to'g'ridan-to'g'ri S3'ga yuklanadi (presigned yuklash). Bunda server faqat tekshiradi: yuklash tugagach tur va hajm qayta tekshiriladi. Usul hujjatdan olinadi.
- **MinIO.** Uning community repo'si (https://github.com/minio/minio) arxivlangan va README'da "no longer maintained" deb yozilgan. Tayyor binar fayllar yangilanmaydi. Yangi loyihada o'z serverida S3 kerak bo'lsa, bu foydalanuvchiga aytiladi va variantlar birga tanlanadi. Mavjud MinIO o'rnatilgan bo'lsa, u o'z holicha ishlatiladi.

## 3. nginx orqali berish

Rasmiy hujjat: https://nginx.org/en/docs/http/ngx_http_core_module.html. `internal` belgilangan location'ga tashqaridan kirib bo'lmaydi (`404`), unga faqat ichki yo'naltirish, jumladan upstream'ning `X-Accel-Redirect` header'i orqali kiriladi.

Loyihadagi host nginx fayliga qo'shimcha (u `/deploy` andozasidan yaratilgan: `~/.claude/skills/deploy/andozalar/nginx-host.conf`):

- **Yuklash hajmi:** host faylidagi mavjud `client_max_body_size 10m;` qatori ilova limitidan biroz katta qiymatga almashtiriladi (masalan, `12m`). Ikkinchi qator qo'shilmaydi: `nginx -t` "directive is duplicate" xatosini beradi.
- **Header'lar:** location ichida `add_header` yozilmaydi. Server darajasidagi header'lar (`X-Content-Type-Options nosniff`, `Referrer-Policy`, `X-Frame-Options`) shunda `/media/` javoblariga ham o'tadi. Location ichidagi bitta `add_header` ularning hammasini o'chiradi. Location'ga header kerak bo'lsa, server darajasidagi uchala header ham shu yerda `always` bilan takrorlanadi.

```nginx
location /media/public/ {            # ommaviy fayllar (mahsulot rasmlari)
    alias /opt/<loyiha>/media/public/;
    expires 30d;
}

location /media/private/ {           # shaxsiy fayllar: faqat ilova ruxsati bilan
    internal;
    alias /opt/<loyiha>/media/private/;
}
```

- **Ilova tomoni:** egasini tekshiradi va javobga `X-Accel-Redirect: /media/private/<yo'l>` hamda `Content-Disposition` header'larini qo'yadi. Faylni ilova o'zi o'qib bermaydi.
- **Hujjatlar** (PDF, Office) `attachment` bilan beriladi, brauzerda bajarilmaydi.
- Konteynerdagi yo'l (`/app/media`), bind mount (1-bo'lim) va `alias` dagi host yo'l (`/opt/<loyiha>/media`) `docker-compose.prod.yml` va `MEDIA_DIR` bilan mos bo'lishi kerak. O'zgarishni `/deploy` tayyorlaydi, serverda foydalanuvchi bajaradi (`~/.claude/umumiy/prod.md`).

## 4. Tozalash

- **Nima tozalanadi:**
  - bazada yozuvi yo'q fayllar (yetim fayllar);
  - yakunlanmagan vaqtinchalik yuklashlar;
  - o'chirilgan yozuvlarning fayllari (saqlash muddati tugagach).
- **Yozuv o'chirilganda** fayl tranzaksiya muvaffaqiyatli tugagandan keyin o'chiriladi (Django'da `transaction.on_commit`). Aks holda tranzaksiya qaytarilsa, fayl yo'qolib qoladi.
- **Rejali vazifa** `/cron` orqali qo'shiladi. Birinchi ishga tushishi faqat `--dry-run` bilan: nechta fayl va qancha hajm o'chirilishini ko'rsatadi. Haqiqiy o'chirish foydalanuvchi tasdig'idan keyin yoqiladi.
- Har ishga tushish loglanadi: fayllar soni, hajm, xatolar.

## 5. Testlar

- **Saqlash qatlami:** disk uchun vaqtinchalik papka, S3 uchun mock. Tarmoqqa chiqilmaydi.
- **X-Accel-Redirect:** endpoint egasiga to'g'ri header qaytaradi, boshqa foydalanuvchiga `403` yoki `404`.
- **Tozalash:** `--dry-run` hech narsa o'chirmaydi; yetim fayl o'chiriladi; bazadagi fayl o'chirilmaydi.
