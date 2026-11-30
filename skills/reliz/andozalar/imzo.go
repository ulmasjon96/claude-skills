// /reliz andozasi: loyihada cmd/imzo/main.go
// Ed25519 kalit juftligini yaratish, faylni imzolash va imzoni tekshirish. Faqat standart kutubxona.
//
//	go run ./cmd/imzo keygen -key <maxfiy kalit fayli> -pub <ochiq kalit fayli>
//	go run ./cmd/imzo sign -key <maxfiy kalit fayli> <fayl> > <fayl>.sig
//	go run ./cmd/imzo verify -pub <ochiq kalit fayli> <fayl> <fayl>.sig
//
// Format (~/.claude/skills/reliz/imzo.md, 2-bo'lim): kalit va imzo standart base64 bitta qatorda,
// imzo faylning xom baytlari ustida. Agent tekshiruvi (internal/imzo) xuddi shu formatni o'qiydi.
package main

import (
	"crypto/ed25519"
	"crypto/rand"
	"encoding/base64"
	"errors"
	"flag"
	"fmt"
	"os"
	"strings"
)

func main() {
	if len(os.Args) < 2 {
		foydalanish()
	}
	var err error
	switch os.Args[1] {
	case "keygen":
		err = keygen(os.Args[2:])
	case "sign":
		err = sign(os.Args[2:])
	case "verify":
		err = verify(os.Args[2:])
	default:
		foydalanish()
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "xato:", err)
		os.Exit(1)
	}
}

func foydalanish() {
	fmt.Fprintln(os.Stderr, "ishlatish: imzo keygen|sign|verify (batafsil: fayl boshidagi izoh)")
	os.Exit(2)
}

// oqiB64 fayldan base64 qiymatni o'qiydi va uzunligini tekshiradi.
func oqiB64(yol string, uzunlik int) ([]byte, error) {
	b, err := os.ReadFile(yol)
	if err != nil {
		return nil, err
	}
	v, err := base64.StdEncoding.DecodeString(strings.TrimSpace(string(b)))
	if err != nil {
		return nil, fmt.Errorf("%s: base64 emas: %w", yol, err)
	}
	if len(v) != uzunlik {
		return nil, fmt.Errorf("%s: uzunlik %d bayt, kutilgan %d", yol, len(v), uzunlik)
	}
	return v, nil
}

func keygen(args []string) error {
	fs := flag.NewFlagSet("keygen", flag.ExitOnError)
	key := fs.String("key", "", "maxfiy kalit fayli: yangi yaratiladi, ruxsati 0600")
	pub := fs.String("pub", "", "ochiq kalit fayli")
	_ = fs.Parse(args)
	if *key == "" || *pub == "" {
		return errors.New("-key va -pub kerak")
	}
	ochiq, maxfiy, err := ed25519.GenerateKey(rand.Reader)
	if err != nil {
		return err
	}
	// O_EXCL: mavjud kalit ustidan hech qachon yozilmaydi.
	f, err := os.OpenFile(*key, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
	if err != nil {
		return err
	}
	if _, err := fmt.Fprintln(f, base64.StdEncoding.EncodeToString(maxfiy.Seed())); err != nil {
		_ = f.Close()
		return err
	}
	if err := f.Close(); err != nil {
		return err
	}
	return os.WriteFile(*pub, []byte(base64.StdEncoding.EncodeToString(ochiq)+"\n"), 0o644)
}

func sign(args []string) error {
	fs := flag.NewFlagSet("sign", flag.ExitOnError)
	key := fs.String("key", "", "maxfiy kalit fayli")
	_ = fs.Parse(args)
	if *key == "" || fs.NArg() != 1 {
		return errors.New("ishlatish: sign -key <maxfiy kalit> <fayl>")
	}
	seed, err := oqiB64(*key, ed25519.SeedSize)
	if err != nil {
		return err
	}
	data, err := os.ReadFile(fs.Arg(0))
	if err != nil {
		return err
	}
	fmt.Println(base64.StdEncoding.EncodeToString(ed25519.Sign(ed25519.NewKeyFromSeed(seed), data)))
	return nil
}

func verify(args []string) error {
	fs := flag.NewFlagSet("verify", flag.ExitOnError)
	pub := fs.String("pub", "", "ochiq kalit fayli")
	_ = fs.Parse(args)
	if *pub == "" || fs.NArg() != 2 {
		return errors.New("ishlatish: verify -pub <ochiq kalit> <fayl> <imzo fayli>")
	}
	ochiq, err := oqiB64(*pub, ed25519.PublicKeySize)
	if err != nil {
		return err
	}
	data, err := os.ReadFile(fs.Arg(0))
	if err != nil {
		return err
	}
	imzo, err := oqiB64(fs.Arg(1), ed25519.SignatureSize)
	if err != nil {
		return err
	}
	if !ed25519.Verify(ed25519.PublicKey(ochiq), data, imzo) {
		return errors.New("imzo noto'g'ri")
	}
	fmt.Println("imzo to'g'ri")
	return nil
}
