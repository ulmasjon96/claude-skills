# Go servis: tuzilma, build va testlar

Stek va buyruqlar: `~/.claude/shablonlar/go.md`. Bu faylda qurish tartibi.

## 1. Modul va papkalar

- `go mod init <modul yo'li>`. Modul yo'li foydalanuvchi bilan kelishiladi (masalan, `github.com/<foydalanuvchi>/<nom>`).
- `cmd/<nom>/main.go` faqat yig'adi: config → logger → bog'liqliklar → ishga tushirish → signal kutish. Mantiq `internal/` da.
- `internal/<qism>` paketlari bitta vazifali. Paketlar orasida aylana bog'liqlik bo'lmaydi.
- `go.sum` commit qilinadi. `vendor/` faqat foydalanuvchi so'rasa.

## 2. Konfiguratsiya, log va to'xtash

- **Config:** env o'zgaruvchilari va kerak bo'lsa `/etc/<nom>/config.*` fayli. Ishga tushishda bir marta o'qiladi va tekshiriladi: majburiy qiymat yo'q bo'lsa, aniq xabar bilan exit 1. Maxfiy qiymatlar faqat env'dan (`EnvironmentFile`).
- **Log:** `slog.New(slog.NewJSONHandler(os.Stdout, ...))`. systemd stdout'ni journald'ga yozadi. Maxfiy maydonlar uchun `ReplaceAttr` bilan maskalash (X-16).
- **To'xtash:** `signal.NotifyContext(ctx, os.Interrupt, syscall.SIGTERM)`. HTTP server `Shutdown(ctx)` bilan, ishchilar context bekor bo'lganda chiqadi. To'xtash timeout'i systemd'dagi `TimeoutStopSec` dan qisqa.
- **Versiya:** `var version = "dev"`, build paytida `-ldflags "-X main.version=..."`. `--version` bayrog'i versiyani ko'rsatadi. HTTP servisda `/health` javobi ham. Agentda port ochilmaydi: versiya markaziy serverga holat xabarida yuboriladi.

## 3. Build

`Makefile` (yoki loyiha uslubidagi skript):

```make
VERSION ?= $(shell git describe --tags --always --dirty)
LDFLAGS := -s -w -X main.version=$(VERSION)

fmt:   ; gofmt -w .
lint:  ; test -z "$$(gofmt -l .)" && go vet ./... && golangci-lint run
test:  ; go test -race ./...
build:
	CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags "$(LDFLAGS)" -o dist/<nom>-linux-amd64 ./cmd/<nom>
	CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -ldflags "$(LDFLAGS)" -o dist/<nom>-linux-arm64 ./cmd/<nom>
	cd dist && sha256sum <nom>-linux-* > SHA256SUMS
```

- `dist/` `.gitignore` da.
- `CGO_ENABLED=0`: binar statik, serverda libc versiyasiga bog'liq emas.
- `SHA256SUMS` imzosi va reliz: `/reliz`.
- `golangci-lint` o'rnatilmagan bo'lsa, o'rnatish usuli rasmiy hujjatdan taklif qilinadi, o'zi yuklab olinmaydi.

## 4. Testlar

- Table-driven: `tests := []struct{ nom string; ... }{...}` va `t.Run(tt.nom, ...)`.
- HTTP: `httptest.NewServer` va `httptest.NewRecorder`. Tashqi xizmat chaqirilmaydi.
- Vaqt: `now func() time.Time` bog'liqlik sifatida beriladi. Tarmoq va fayl tizimi interfeys orqali soxtalashtiriladi.
- `go test -race ./...` cgo va C kompilyator talab qiladi. Ular bo'lmasa, `go test ./...` ishga tushiriladi va bu hisobotda aytiladi.
- Testlar repo ichiga fayl yozmaydi: `t.TempDir()`.

## 5. Bog'liqliklar

- Standart kutubxona ustun. Tashqi modul faqat ruxsat bilan: nomi, nega kerakligi va standart kutubxonadagi muqobili aytiladi.
- Kriptografiya standart kutubxonadan (`crypto/ed25519`, `crypto/sha256`, `crypto/tls`). O'zimiz o'ylab topgan sxema yo'q.
- Zaifliklar: `govulncheck ./...`, faqat o'rnatilgan bo'lsa (`~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim).
