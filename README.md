# egern-rules

自用 Egern 分流规则集仓库，规则文件统一放在 `rules/` 下，后续新规则
继续往这里加。由 Nyx 维护：发现域名走错出口时先看 Egern 日志确认，
再补精确域名或后缀，不预先堆规则。

## 规则列表

| 文件 | 覆盖 | 说明 |
| --- | --- | --- |
| `rules/Instagram-Muse.yaml` | Instagram + Muse + WhatsApp | 替代 Repcz Facebook.yaml + VPSDance meta-ai.yaml 两条现成规则 |
| `rules/OpenAI.yaml` | ChatGPT / OpenAI / Sora | 精简版:不整域劫持 auth0/stripe/sentry/intercom,补 WorkOS 登录域名 |
| `rules/Lan.yaml` | 局域网 / 私有地址 | 与 anywhere-rules 的 Lan 对齐,含华硕路由器域名 asus.com / asusrouter.com,指向 DIRECT |
| `rules/Talkatone.yaml` | Talkatone | 与 anywhere-rules 的 Talkatone 对齐,剔除夹带的广告/统计域名,指向 SJC |
| `rules/GoogleVoice.yaml` | Google Voice | 与 anywhere-rules 的 GoogleVoice 对齐,只收 Voice 专属域名与媒体 IP 段,指向 SJC |
| `rules/Tencent.yaml` | 微信 / 企业微信 / QQ | 腾讯系直连,含 qpic.cn / qlogo.cn 与微信长连接 IP 段,指向 DIRECT,放在 Reject 之后 |
| `rules/Douyin.yaml` | 抖音 | 抖音核心域名与字节系 CDN 直连,指向 DIRECT,放在 Reject 之后 |
| `rules/AppleDirect.yaml` | Apple 中国区 | Apple 国内直连,指向 DIRECT,放在 AppleProxy 之前,与 anywhere-rules 对齐 |
| `rules/AppleProxy.yaml` | Apple 代理 | Apple 其余流量,指向 US,放在 AppleDirect 之后,与 anywhere-rules 对齐 |
| `rules/Telegram.yaml` | Telegram | Telegram 域名与 IP 段,指向 US |
| `rules/Spotify.yaml` | Spotify | Spotify 域名,指向对应地区策略组 |
| `rules/YouTube.yaml` | YouTube | YouTube 域名,指向对应地区策略组 |
| `rules/Twitter.yaml` | Twitter / X | Twitter / X 域名与 IP 段,指向 US |

## Instagram-Muse.yaml

一条规则集同时覆盖 Instagram、Muse 与 WhatsApp。两条现成规则的问题：
Facebook.yaml 没有 Muse 域名、IP 段不全且无 IPv6/ASN；meta-ai.yaml 缺
Muse 边缘域名（ecto1usercontent.com、ecto1.ai、museai.com、
meta-agents-apps.workers.dev）。

设计原则：

- 以 `domain_suffix` 为主：新子域名自动命中，比堆几百条精确域名更完整
- 只收实际使用的服务：不含 Threads / Oculus / Messenger
- 不用 `domain_keyword`，避免误伤
- 不收 Stripe、Google Fonts 等全网通用服务域名
- IP/ASN 只做兜底（App 直连 IP 时），域名规则优先命中

使用：在 Egern 配置的 `rules:` 中引用，指向 SJC 策略组（默认代理走 FRA
时，本规则保证 ins、Muse 与 WhatsApp 统一走 SJC 出口）：

```yaml
rules:
  - rule_set:
      match: "https://raw.githubusercontent.com/bsghr/egern-rules/main/rules/Instagram-Muse.yaml"
      policy: SJC
      update_interval: 86400
```

## 维护

- 上游参考：Repcz/Tool（Egern Facebook.yaml）、VPSDance/ai-proxy-rules
  （meta-ai.yaml）、MetaCubeX/meta-rules-dat（geosite:meta）
- 每次推送前本地校验格式、重复条目与 CIDR 合法性
