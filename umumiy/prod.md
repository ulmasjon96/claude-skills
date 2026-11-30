# Production: diagnostika, buyruqlar va maxfiylik

Skill'lar shu qoidalarga tayanadi: `/log`, `/monitoring`, `/hodisa`. Server turlari, portlar, DNS va SSL: `~/.claude/skills/deploy/server.md`. Backup va restore: [postgres.md](postgres.md).

## 1. Asosiy qoida: serverga ulanilmaydi

- `ssh`, `scp`, `rsync`, `docker context`, masofaviy baza va boshqa ulanishlar ishlatilmaydi.
- Buyruqlar raqamlangan ro'yxat bo'lib tayyorlanadi. Ularni foydalanuvchi serverda o'zi bajaradi va natijasini chatga joylaydi.
- **Avval faqat o'qiydigan buyruqlar** beriladi. Holatni o'zgartiradigan buyruqlar alohida, ⚠️ belgisi bilan ko'rsatiladi:
  - qayta ishga tushirish, rollback, restore, `migrate`, konfiguratsiyani almashtirish;
  - ular foydalanuvchi tasdiqlaganidan keyin beriladi. Ma'lumotni o'zgartiradigan buyruqdan oldin backup qilinadi.
- **Umumiy server (FirstByte):** `server.md`, 1-bo'lim. Boshqa loyihalarning konteyner, nginx fayllari va bazasiga tegilmaydi. Global `docker system prune` ishlatilmaydi. Buyruqlar loyihaning compose nomi bilan yoziladi.

## 2. Diagnostika: faqat o'qiydigan buyruqlar

`<...>` o'rniga loyiha ma'lumotlari `docs/DEPLOY.md` va `docker-compose.prod.yml` dan qo'yiladi:

```bash
cd /opt/<loyiha>
docker compose -f docker-compose.prod.yml ps                              # konteynerlar holati
docker compose -f docker-compose.prod.yml logs --since 30m --tail 200 <servis>
curl -fsS -o /dev/null -w '%{http_code} %{time_total}s\n' https://<domen>/<health yo'li>
df -h / && free -m && uptime                                              # disk, xotira, yuklama
docker stats --no-stream                                                  # konteynerlar resursi
sudo nginx -t                                                             # nginx config'i to'g'rimi
sudo certbot certificates                                                 # SSL muddati
git log --oneline -3                                                      # serverdagi versiya
```

- Natijani tahlil qilganda boshlanish vaqti, oxirgi deploy va oxirgi o'zgarish solishtiriladi.
- Natijada IP manzil, token yoki parol bo'lsa, javobda u `***` bilan almashtiriladi.

## 3. Maxfiylik: log va buyruq natijasi

- Javobga va faylga maxfiy qiymat ko'chirilmaydi. Uning o'rniga faqat turi va `***` yoziladi: `Authorization: Bearer ***`.
- Maxfiy ma'lumot turlari va naqshlari `~/.claude/hooks/maxfiy-tekshir.py` dagi `NAQSHLAR` da. Log fayl sifatida berilgan bo'lsa, `python3 ~/.claude/hooks/maxfiy-tekshir.py <fayl>` bilan nomzodlar topiladi. Chiqish kodi 2 bo'lsa (2 MB dan katta, ikkilik yoki topilmadi), fayl tekshirilmagan, "toza" emas: katta log bo'laklarga bo'linadi (`split -C 2M <fayl> <scratchpad>/bolak-`) va har bo'lak alohida tekshiriladi.
- Shaxsiy ma'lumot qisman yashiriladi:
  - telefon: `+998 90 *** ** 67` ([ozbekiston.md](ozbekiston.md) dagi format);
  - karta: `8600 **** **** 1234`;
  - email: `a***@mail.uz`;
  - ism faqat kerak bo'lsa.
- `docs/HODISALAR.md` va `docs/MONITORING.md` ga ham shu qoidalar bilan yoziladi. Yozilgandan keyin fayl `maxfiy-tekshir.py` bilan tekshiriladi.
