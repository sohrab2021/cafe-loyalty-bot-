# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Bot de fidelidad para cafeterías en Telegram — autohospedado.**
>
> Bot de Python para programas de fidelidad de cafeterías. Tú controlas el servidor, el alojamiento y los datos; este proyecto no ofrece hosting.

## 🔵 Características
- ✅ SQLite para miembros, puntos, canjes, notas, carritos y pedidos
- ✅ Despliegue con Docker Compose y usuario de contenedor sin privilegios
- ✅ Instalador Termux para Android para pruebas
- ✅ Menú, carrito y registro de pedidos
- ✅ Herramientas de administración, CRM y difusión controlada
- ✅ Idiomas: persa, inglés, árabe, ruso, chino, español, francés, alemán, turco e hindi

## 🟢 Inicio rápido (Docker)
1. Instala Docker Engine y Compose.
2. Clona el repositorio y entra en la carpeta.
3. Copia `.env.example` a `.env` y configura `BOT_TOKEN` y `ADMIN_ID` numérico.
4. Ejecuta `bash install.sh`.
5. Consulta los registros con `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Requisitos
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Variables de entorno
Obtén `BOT_TOKEN` de @BotFather. `ADMIN_ID` es el ID numérico del administrador. Los valores predeterminados son `DB_PATH=data/loyalty.db` y `DEFAULT_LANG=fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Comandos del bot
Cliente: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Administrador: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Opciones de despliegue
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

El coste y la disponibilidad dependen del proveedor y la red. Ningún plan gratuito garantiza procesos activos 24/7.

### Termux (Android)
Instala Termux desde su fuente oficial, clona el repositorio y ejecuta `bash install-termux.sh`. Edita `.env` antes de repetirlo. Android puede detener el proceso; úsalo para pruebas, no para disponibilidad garantizada.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / servidor doméstico
Sigue los mismos pasos de Docker. Mantén `./data` en almacenamiento persistente y administra actualizaciones, firewall y copias de seguridad.

### Cloudflare Workers y planes gratuitos
La aplicación actual usa long polling de `python-telegram-bot` (`run_polling`). No es una entrada de Cloudflare Worker y no se puede desplegar directamente allí; necesita un adaptador webhook. Los planes gratuitos pueden suspender procesos en segundo plano.

## 🔵 ¿Por qué autohospedado?
Tus datos permanecen en tu servidor y eliges proveedor y política de copias. Para migrar, mueve `data` después de detener el bot.

## 🗄️ Compatibilidad de la base de datos
Se conserva el esquema existente: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` y `user_settings` para el idioma. La base anterior no se elimina.

## 🔴 Seguridad y copias
No subas `.env` a Git ni compartas el token. El contenedor usa un usuario sin privilegios. Ejecuta `bash scripts/backup.sh` con regularidad y protege los archivos de respaldo.

## 🟠 Contribuir
Se aceptan contribuciones; consulta CONTRIBUTING.md.

## 📜 Licencia
Licencia MIT — consulta LICENSE.
