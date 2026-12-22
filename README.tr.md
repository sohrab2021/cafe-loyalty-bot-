# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Kafeler için Telegram sadakat botu — kendi sunucunda barındır.**
>
> Kafe sadakat programları için Python Telegram botu. Sunucu, barındırma ve müşteri verileri senin kontrolündedir; proje barındırma hizmeti sunmaz.

## 🔵 Özellikler
- ✅ Üyeler, puanlar, ödüller, notlar, sepetler ve siparişler için SQLite
- ✅ Root olmayan kullanıcıyla Docker Compose dağıtımı
- ✅ Test için Android Termux kurulum betiği
- ✅ Ürün menüsü, alışveriş sepeti ve sipariş kaydı
- ✅ Puan, ödül, CRM ve kontrollü toplu mesaj yönetimi
- ✅ Müşteri dilleri: Farsça, İngilizce, Arapça, Rusça, Çince, İspanyolca, Fransızca, Almanca, Türkçe ve Hintçe

## 🟢 Hızlı başlangıç (Docker)
1. Docker Engine ve Compose eklentisini kur.
2. Depoyu klonla ve dizine gir.
3. `.env.example` dosyasını `.env` olarak kopyala; `BOT_TOKEN` ve sayısal `ADMIN_ID` değerlerini ayarla.
4. `bash install.sh` komutunu çalıştır.
5. Günlükleri `docker compose logs -f bot` ile izle.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Gereksinimler
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Ortam değişkenleri
`BOT_TOKEN` değerini @BotFather'dan al. `ADMIN_ID` yöneticinin sayısal Telegram kimliğidir. Varsayılanlar: `DB_PATH=data/loyalty.db`, `DEFAULT_LANG=fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Bot komutları
Müşteri: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Yönetici: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Dağıtım seçenekleri
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Maliyet ve çalışma süresi sunucuya ve ağa bağlıdır. Ücretsiz planlar 7/24 süreç garantisi vermez.

### Termux (Android)
Termux'u resmi kaynaktan kur, depoyu klonla ve `bash install-termux.sh` çalıştır. İkinci çalıştırmadan önce `.env` dosyasını düzenle. Android süreci durdurabilir; bu yöntem test içindir.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / ev sunucusu
Aynı Docker adımlarını uygula. `./data` klasörünü kalıcı depolamada tut; güncellemeleri, güvenlik duvarını ve yedekleri yönet.

### Cloudflare Workers ve ücretsiz planlar
Mevcut uygulama `python-telegram-bot` long polling (`run_polling`) kullanır. Cloudflare Worker giriş noktası değildir; Workers için webhook adaptörü gerekir. Ücretsiz planlar arka plan süreçlerini durdurabilir.

## 🔵 Neden kendi sunucunda?
Veriler kendi sunucunda kalır; sağlayıcıyı ve yedekleme politikasını sen seçersin. Taşımak için botu durdurduktan sonra `data` klasörünü aktar.

## 🗄️ Veritabanı uyumluluğu
Mevcut şema korunur: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` ve dil için `user_settings`. Eski veritabanı silinmez.

## 🔴 Güvenlik ve yedekleme
`.env` dosyasını Git'e ekleme ve bot token'ını paylaşma. Konteyner root olmayan kullanıcıyla çalışır. `bash scripts/backup.sh` ile düzenli yedek al ve müşteri verisi içeren yedekleri koru.

## 🟠 Katkıda bulun
Katkılar memnuniyetle karşılanır; CONTRIBUTING.md dosyasına bak.

## 📜 Lisans
MIT lisansı — LICENSE dosyasına bak.
