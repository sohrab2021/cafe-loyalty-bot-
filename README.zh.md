# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **咖啡馆会员积分 Telegram 机器人 — 自托管.**
>
> 用于咖啡馆会员计划的 Python Telegram 机器人。服务器、托管和客户数据由你自己管理；本项目不提供托管服务。

## 🔵 功能
- ✅ SQLite 保存会员、积分、奖励、客户备注、购物车和订单
- ✅ 使用 Docker Compose 部署，容器以非 root 用户运行
- ✅ 提供 Android Termux 安装脚本，适合测试
- ✅ 商品菜单、购物车和订单记录
- ✅ 管理员积分、奖励、CRM 和受控群发工具
- ✅ 客户语言：波斯语、英语、阿拉伯语、俄语、中文、西班牙语、法语、德语、土耳其语和印地语

## 🟢 快速开始（Docker）
1. 安装 Docker Engine 和 Compose 插件。
2. 克隆仓库并进入目录。
3. 将 `.env.example` 复制为 `.env`，设置 `BOT_TOKEN` 和数字格式的 `ADMIN_ID`。
4. 执行 `bash install.sh`。
5. 使用 `docker compose logs -f bot` 查看日志。

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 环境要求
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ 环境变量
从 @BotFather 获取 `BOT_TOKEN`。`ADMIN_ID` 是管理员的 Telegram 数字 ID。默认 `DB_PATH=data/loyalty.db`，`DEFAULT_LANG=fa`。

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 机器人命令
客户：`/start`、`/points`、`/rewards`、`/history`、`/myid`、`/help`、`/language`。管理员：`/crm`、`/addpoints`、`/members`、`/pending`、`/approve`、`/reject`、`/broadcast`、`/confirmbroadcast`、`/cancelbroadcast`。

## 🟢 部署选项
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

费用和在线时间取决于主机与网络；免费套餐不保证后台进程全天运行。

### Termux（Android）
从官方来源安装 Termux，克隆仓库并运行 `bash install-termux.sh`。第二次运行前编辑 `.env`。Android 电池管理可能终止进程，因此仅建议测试使用。

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / 家庭服务器
按照相同的 Docker 步骤部署。确保 `./data` 位于持久化存储中，并自行管理系统更新、防火墙和备份。

### Cloudflare Workers 和免费云套餐
当前程序使用 `python-telegram-bot` 的 long polling（`run_polling`），不是 Cloudflare Worker 入口，不能直接部署到 Workers；需要 webhook 适配器。免费套餐可能暂停后台进程。

## 🔵 为什么选择自托管？
数据保留在自己的服务器上，可自行选择服务商和备份策略。迁移时可移动 `data` 目录，但复制数据库前请先停止机器人。

## 🗄️ 数据库兼容性
保留现有表：`members`、`transactions`、`redemptions`、`customer_notes`、`cart_items`、`orders`、`order_items`，以及保存语言偏好的 `user_settings`。不会删除旧数据库。

## 🔴 安全与备份
不要将 `.env` 提交到 Git，也不要分享机器人 Token。容器以非 root 用户运行。定期执行 `bash scripts/backup.sh`，并保护包含客户数据的备份文件。

## 🟠 参与贡献
欢迎贡献，见 CONTRIBUTING.md。

## 📜 许可证
MIT 许可证，见 LICENSE。
