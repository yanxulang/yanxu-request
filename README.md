# yanxu-request

[![CI](https://github.com/yanxulang/yanxu-request/actions/workflows/ci.yml/badge.svg)](https://github.com/yanxulang/yanxu-request/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Yanxu 1.2.1+](https://img.shields.io/badge/言序-1.2.1%2B-b33.svg)](https://github.com/yanxulang/yanxu)

`yanxu-request`（中文包名“言访”）是言序的现代 HTTP 客户端库。稳定版 `1.0.0` 提供有界请求构建、真实 HTTP/HTTPS 传输、JSON 与言据、认证、重试、中间件、脱敏日志、可注入传输以及确定性的录制回放。

## 主要能力

- 以链式构建器发送 GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS 或自定义方法；
- 安全编码查询、表单、Cookie、Basic/Bearer 认证、文字、字节、JSON、言据与 Multipart 正文；
- 默认 10 秒统一截止时间、4 MiB 响应上限，并对地址、首部、参数、正文和响应形状执行显式预算；
- 基于 `yanxu-retry` 对幂等请求的网络错误与 408/425/429/5xx 状态进行有界重试，并识别 `Retry-After`；
- 在受控传输上处理重定向循环、方法改写、跨来源凭据剥离和历史记录；
- 通过 Mock、自定义、录制和严格回放传输离线测试调用方；
- 提供五类可移除中间件钩子、同客户端递归保护和基于 `yanxu-log` 的首部脱敏日志；
- 将非 2xx 响应作为正常响应返回，由调用方显式调用 `确保成功`。

## 安装

使用官方包管理器[言包](https://github.com/yanxulang/yanbao)添加并锁定稳定版本：

```sh
yanbao add request --version '^1.0'
yanbao install
```

随后从依赖别名导入：

```yanxu
引「包:request」为 言访；
```

`言序.lock`会固定精确 Git 修订、依赖图与内容校验；不要手工改写锁文件。

## 五分钟示例

下面使用 Mock 传输，因此无需联网也可在测试和文档中稳定执行：

```yanxu
引「包:request」为 言访；
引「标准:字节」为 字节；

定 Mock 为 言访.Mock传输（）.排响应（{
    「状态」：201，
    「地址」：「https://api.example.com/users」，
    「首部」：{「content-type」：「application/json; charset=utf-8」}，
    「正文」：字节.从文字（「{\"id\":42,\"name\":\"子衿\"}」）
}）；

定 客户端 为 言访.客户端（）
    .基础地址（「https://api.example.com/」）
    .默认首部（{「Accept」：「application/json」}）
    .总超时（5000）
    .使用传输（Mock）；

定 响应 为 客户端.发文（「users」）
    .JSON正文（{「name」：「子衿」}）
    .请求编号（「create-user-42」）
    .发送（）
    .确保成功（）；

定 用户 为 响应.解析JSON（）；
言 用户【「name」】；
```

真实请求无需显式选择传输：`言访.客户端（）`默认使用标准网络传输。

## 权限

本包自身的清单不申请网络或文件权限。最终应用必须按实际用途声明最小能力，例如：

```toml
[权限]
网络 = ["api.example.com"]
文件 = ["downloads"]
```

只有访问真实网络时需要`网络`；Mock、录制数据解析和回放不需要。`上传文件`、`下载到`、`保存到`需要调用应用授予相应文件根。每次 HTTP 重定向和 DNS 解析后的真实 IP 都会重新接受运行时权限检查。

## 响应与错误

响应公开`状态`、`地址`、`首部`、`正文`、`耗时毫秒`、`重定向历史`、`请求编号`和`尝试次数`。可按媒体类型调用`解析JSON`或`解析言据`，也可读取文字、Cookie、`Retry-After`，以及有界分块消费或保存到文件。

库错误使用稳定的 `YANFANG_*` 代码，标准网络错误保留运行时的 `NET_*` 代码。不要解析展示文字；使用`言访.错误详情（所误）`读取`代码`、`消息`、运行时类别、位置和踪迹。错误族与恢复建议见 [docs/ERRORS.md](docs/ERRORS.md)。

## 兼容性与已知边界

- 最低言序为 `1.2.1`。该版本提供多文件具名导入与扁平重导出，并延续 1.1.11 起对非 2xx 响应正文可见、证书校验失败稳定分类为 `NET_TLS` 以及 Windows 锁定 Git 依赖 YXB 构建的支持；
- 标准网络传输由言序运行时负责 HTTP/HTTPS 和证书校验，固定最多自动跟随 5 次重定向。它不支持关闭自动重定向、自定义次数、逐跳历史、细分连接/读/写超时或重复响应首部；请求这些能力会明确失败；
- 完整的重定向控制、逐跳历史、重复首部与细分超时只在正确声明能力的自定义或 Mock 传输上可用；
- 网络响应会先在`最大响应字节`预算内完整缓冲，再执行`分块消费`或`下载到`；1.0 不提供套接字级流式下载；
- 不实现 HTTP 缓存、Cookie 罐、代理配置、连接池控制、HTTP/2/3 策略、客户端证书、WebSocket 或服务端能力；
- Multipart 编码有 16 MiB 和 128 项上限；录制最多 4096 项，内容可能含敏感正文，必须像凭据一样保护。

完整矩阵见 [COMPATIBILITY.md](COMPATIBILITY.md)，安全部署责任见 [docs/SECURITY_MODEL.md](docs/SECURITY_MODEL.md)。

## 文档

- [使用指南](docs/GUIDE.md)
- [公开 API](docs/API.md)
- [错误参考](docs/ERRORS.md)
- [架构](docs/ARCHITECTURE.md)
- [安全模型](docs/SECURITY_MODEL.md)
- [性能与资源预算](docs/PERFORMANCE.md)
- [1.0 发布说明](docs/RELEASE_NOTES_1.0.0.md)
- [贡献指南](CONTRIBUTING.md)

`examples/`包含入门和录制回放示例，`integration/`以本地 HTTP/HTTPS 服务验证真实网络边界，`benchmarks/`提供可执行的请求编码基准。

按 [MIT License](LICENSE) 发布。
