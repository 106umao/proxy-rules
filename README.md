# proxy-rules — Personal Proxy Rules SSOT (Clash / Mihomo + Sing-box)

个人自定义代理分流补充规则仓库，配合权威基础规则集（MetaCubeX / SagerNet `geosite-cn`、`geosite-gfw`、`geosite-noncn`、`geosite-binance`）使用，专门维护**白名单模式下的冷门直连、冷门海外代理、币安域名、Cursor 域名与拦截补充**。

> **安全红线**：本仓库用于公开拉取（免 Token 直连 `raw.githubusercontent.com`），**严禁写入**任何服务器公网 IP、代理密码/UUID/私钥、公司内网域名或私密订阅 URL（由 `scripts/build.py --check` 强制拦截）。

## 使用方式（日常只需改 `src/*.txt`）

只需编辑 `src/` 下的纯文本规则（一行一条，支持 `#` 注释），推送后 **GitHub Actions** 会自动编译生成 `clash/*.list` 和 `sing-box/*.json`：

| 源文件（编辑这里） | 用途 | Clash / Mihomo 产物 | Sing-box 产物 (`format: source`) |
| :--- | :--- | :--- | :--- |
| `src/direct.txt` | 冷门国内直连补充（银行/政务/国内 App） | `clash/direct.list` | `sing-box/direct.json` |
| `src/proxy.txt` | 冷门海外代理补充（白名单漏网海外站） | `clash/proxy.list` | `sing-box/proxy.json` |
| `src/binance.txt` | Binance 域名补充（路由至非美日首尔节点） | `clash/binance.list` | `sing-box/binance.json` |
| `src/cursor.txt` | Cursor IDE 域名 | `clash/cursor.list` | `sing-box/cursor.json` |
| `src/reject.txt` | 广告 / 遥测 / 屏蔽补充 | `clash/reject.list` | `sing-box/reject.json` |

### 支持的规则写法（`src/*.txt`）

```text
# 域名后缀（也可省略前缀直接写裸域名 example.com）
DOMAIN-SUFFIX,example.com
example.org

# 精确域名
DOMAIN,api.example.com

# 域名关键词
DOMAIN-KEYWORD,example-kw

# IP 段（IPv4 / IPv6）
IP-CIDR,1.2.3.0/24
IP-CIDR6,2001:db8::/32
```

## 本地手动编译与校验

```bash
python3 scripts/build.py --check
```

## 远程订阅引用地址（需仓库设为 Public）

- **Clash / Mihomo** (`behavior: classical`, `format: text`):
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/clash/direct.list`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/clash/proxy.list`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/clash/binance.list`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/clash/cursor.list`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/clash/reject.list`
- **Sing-box** (`type: remote`, `format: source`):
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/sing-box/direct.json`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/sing-box/proxy.json`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/sing-box/binance.json`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/sing-box/cursor.json`
  - `https://raw.githubusercontent.com/106umao/proxy-rules/main/sing-box/reject.json`
