# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **कैफ़े लॉयल्टी के लिए Telegram बॉट — सेल्फ-होस्टेड.**
>
> कैफ़े लॉयल्टी प्रोग्राम के लिए Python Telegram बॉट। सर्वर, होस्टिंग और ग्राहक डेटा आपके नियंत्रण में रहते हैं; यह प्रोजेक्ट होस्टिंग सेवा नहीं देता।

## 🔵 विशेषताएँ
- ✅ सदस्यों, अंकों, पुरस्कारों, नोट्स, कार्ट और ऑर्डर के लिए SQLite
- ✅ गैर-root कंटेनर उपयोगकर्ता के साथ Docker Compose
- ✅ परीक्षण के लिए Android Termux इंस्टॉलर
- ✅ उत्पाद मेनू, शॉपिंग कार्ट और ऑर्डर रिकॉर्डिंग
- ✅ अंक, पुरस्कार, CRM और नियंत्रित प्रसारण के लिए व्यवस्थापक टूल
- ✅ ग्राहक भाषाएँ: फ़ारसी, अंग्रेज़ी, अरबी, रूसी, चीनी, स्पेनिश, फ़्रेंच, जर्मन, तुर्की और हिंदी

## 🟢 त्वरित शुरुआत (Docker)
1. Docker Engine और Compose इंस्टॉल करें।
2. रिपॉज़िटरी क्लोन करें और फ़ोल्डर में जाएँ।
3. `.env.example` को `.env` में कॉपी करें; `BOT_TOKEN` और संख्यात्मक `ADMIN_ID` सेट करें।
4. `bash install.sh` चलाएँ।
5. लॉग देखने के लिए `docker compose logs -f bot` चलाएँ।

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 आवश्यकताएँ
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ पर्यावरण चर
`BOT_TOKEN` @BotFather से लें। `ADMIN_ID` व्यवस्थापक की संख्यात्मक Telegram ID है। डिफ़ॉल्ट `DB_PATH=data/loyalty.db` और `DEFAULT_LANG=fa` हैं।

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 बॉट कमांड
ग्राहक: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`। व्यवस्थापक: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`।

## 🟢 डिप्लॉयमेंट विकल्प
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

लागत और उपलब्धता होस्ट तथा नेटवर्क पर निर्भर करती है। कोई भी मुफ़्त प्लान 24/7 प्रक्रिया की गारंटी नहीं देता।

### Termux (Android)
आधिकारिक स्रोत से Termux इंस्टॉल करें, रिपॉज़िटरी क्लोन करें और `bash install-termux.sh` चलाएँ। दूसरी बार चलाने से पहले `.env` संपादित करें। Android प्रक्रिया बंद कर सकता है; इसे परीक्षण के लिए उपयोग करें।

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / होम सर्वर
वही Docker चरण अपनाएँ। `./data` को स्थायी स्टोरेज पर रखें और अपडेट, फ़ायरवॉल तथा बैकअप स्वयं प्रबंधित करें।

### Cloudflare Workers और मुफ़्त क्लाउड प्लान
वर्तमान ऐप `python-telegram-bot` long polling (`run_polling`) का उपयोग करता है। यह Cloudflare Worker entrypoint नहीं है; Workers के लिए webhook adapter चाहिए। मुफ़्त प्लान बैकग्राउंड प्रक्रियाएँ रोक सकते हैं।

## 🔵 सेल्फ-होस्टेड क्यों?
डेटा आपके सर्वर पर रहता है और प्रदाता तथा बैकअप नीति आप चुनते हैं। माइग्रेशन के लिए बॉट रोककर `data` फ़ोल्डर स्थानांतरित करें।

## 🗄️ डेटाबेस संगतता
मौजूदा स्कीमा सुरक्षित है: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` और भाषा के लिए `user_settings`। पुराना डेटाबेस हटाया नहीं जाता।

## 🔴 सुरक्षा और बैकअप
`.env` को Git में कभी न जोड़ें और टोकन साझा न करें। कंटेनर non-root उपयोगकर्ता से चलता है। `bash scripts/backup.sh` से नियमित बैकअप लें और ग्राहक डेटा वाले बैकअप सुरक्षित रखें।

## 🟠 योगदान
योगदान का स्वागत है; CONTRIBUTING.md देखें।

## 📜 लाइसेंस
MIT लाइसेंस — LICENSE देखें।
