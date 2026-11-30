<!-- Shablon: Go servis yoki agent. Loyiha CLAUDE.md fayli uni import qiladi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: Go servis yoki agent

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Standart kutubxonadan tashqari har bir modul loyihaga faqat ruxsat bilan qo'shiladi.

## Stek

- Go: versiya `go.mod` dagi `go` direktivasidan. Yangi loyihada joriy barqaror versiya https://go.dev/dl/ dan tekshiriladi.
- Standart kutubxona ustun: `net/http`, `log/slog`, `crypto/ed25519`, `crypto/tls`, `encoding/json`, `context`.
- Lint: `gofmt`, `go vet`, `golangci-lint`. Config `.golangci.yml` rasmiy hujjat bo'yicha yoziladi: https://golangci-lint.run/.
- Natija: bitta statik binar (`CGO_ENABLED=0`), linux amd64 va arm64. Ishga tushirish systemd orqali.

## Papka tuzilmasi

```text
.
├── cmd/<nom>/main.go      # kirish nuqtasi: config, logger, signal, ishga tushirish
├── internal/
│   ├── config/            # env va config faylini o'qish, tekshirish
│   ├── <qism>/            # biznes mantiq, har paket bitta vazifa
│   └── imzo/              # agent bo'lsa: Ed25519 imzo tekshiruvi
├── deploy/systemd/        # <nom>.service
├── go.mod, go.sum
├── Makefile               # fmt, lint, test, build
├── .golangci.yml
└── .env.example
```

## Buyruqlar

- O'rnatish: `go mod download`
- Ishga tushirish: `go run ./cmd/<nom>`
- Format: `gofmt -w .`. Tekshiruv: `test -z "$(gofmt -l .)"`
- Lint: `go vet ./...`, `golangci-lint run`
- Testlar: `go test -race ./...` (`-race` uchun cgo va C kompilyator kerak; ular yo'q bo'lsa `go test ./...`)
- Build: `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags "-s -w -X main.version=<versiya>" -o dist/<nom>-linux-amd64 ./cmd/<nom>`, arm64 uchun `GOARCH=arm64`
- Zaifliklar (o'rnatilgan bo'lsa): `govulncheck ./...`
- Vositalar (`golangci-lint`, `govulncheck`) o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma: `go install ...@latest` ham yuklab olish. Versiyani loyihada qotirish kerak bo'lsa, Go 1.24+ `tool` direktivasi: `go get -tool golang.org/x/vuln/cmd/govulncheck@<versiya>`, ishga tushirish `go tool govulncheck ./...`. `golangci-lint` ning o'rnatish usuli uning rasmiy hujjatidan tekshiriladi.

## Qoidalar

- Har bir tashqi chaqiruv `context.Context` bilan va timeout bilan. `http.Client` da `Timeout` bor, `http.DefaultClient` ishlatilmaydi.
- Xatolar qaytariladi va o'raladi (`fmt.Errorf("...: %w", err)`), `panic` faqat dasturchi xatosi uchun. Goroutine'dagi panic ushlanadi va loglanadi.
- Log `log/slog` bilan, strukturali. Maxfiy qiymat logga tushmaydi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-16).
- SIGTERM va SIGINT'da to'xtash muloyim bo'ladi: yangi ish qabul qilinmaydi, joriy ish timeout bilan tugatiladi.
- Global holat yo'q: bog'liqliklar konstruktor orqali beriladi, shunda test qilish oson.
- Konfiguratsiya ishga tushishda bir marta o'qiladi va tekshiriladi. Noto'g'ri bo'lsa, dastur aniq xabar bilan to'xtaydi.

## Xavfsizlik

- Maxfiy qiymatlar `.env` yoki systemd `EnvironmentFile` dan o'qiladi, kodda va binarda yo'q.
- Ixtiyoriy shell yo'q: `sh -c` va foydalanuvchi bergan buyruq bajarilmaydi. Tashqi dastur faqat ro'yxatdagi mutlaq yo'l bilan va alohida argumentlar bilan chaqiriladi (`exec.CommandContext`).
- TLS tekshiruvi o'chirilmaydi: `InsecureSkipVerify: true` ishlatilmaydi.
- Kiruvchi ma'lumot (JSON, buyruq, config) qat'iy tekshiriladi: noma'lum maydon rad etiladi (`DisallowUnknownFields`), hajm cheklangan (`http.MaxBytesReader`).
- HTTP server `&http.Server{ReadHeaderTimeout: 5 * time.Second, ReadTimeout, WriteTimeout, IdleTimeout}` bilan ishga tushadi. `http.ListenAndServe` va timeout'siz `http.Server` ishlatilmaydi: sekin header yuboradigan ulanishlar serverni band qiladi (Slowloris). `.golangci.yml` da `gosec` yoqilgan (G112, G114).
- Foydalanuvchi bergan URL'ga so'rov: SSRF tekshiruvi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-23).
- Agent: amallar whitelist, buyruqlar va yangilanishlar imzolangan, aloqa uzilganda xavfsiz xulq. Batafsil: `~/.claude/skills/go-servis/agent-xavfsizlik.md`.

## Test va tayyor mezoni

- Table-driven testlar, `httptest` bilan HTTP, vaqt va tarmoq interfeys orqali soxtalashtiriladi. Haqiqiy tashqi xizmat chaqirilmaydi.
- Tayyor degani: `gofmt -l .` bo'sh, `go vet` va `golangci-lint` toza, `go test -race ./...` o'tadi (cgo yoki C kompilyator bo'lmasa `go test ./...`, bu hisobotda aytiladi), ikkala arxitektura uchun build bo'ladi.
- Hisobotda serverda qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Binar `dist/` dan serverga ko'chiriladi, `sha256sum` bilan tekshiriladi.
- systemd unit `deploy/systemd/<nom>.service`: alohida foydalanuvchi, cheklangan huquqlar, `Restart=on-failure`. Uni o'rnatish buyruqlarini foydalanuvchi o'zi bajaradi.
- Reliz, checksum va imzo: `/reliz`.
