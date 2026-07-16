# 错误参考

捕获错误后使用`言访.错误详情（所误）`，不要解析展示消息：

```yanxu
试 则
    客户端.取（地址）.发送（）；
救 所误 则
    定 详情 为 言访.错误详情（所误）；
    言 详情【「代码」】；
终
```

## 网络错误

标准传输保留运行时`NET_*`代码。常见代码包括`NET_DNS`、`NET_CONNECT`、`NET_TIMEOUT`、`NET_TLS`、`NET_READ`、`NET_WRITE`、`NET_LIMIT`、`NET_PERMISSION`与`NET_STATUS`。言序 1.1.11 下 4xx/5xx 是正常响应，不应产生`NET_STATUS`；`NET_STATUS`仅可能来自不符合最低版本契约的运行时或自定义传输。

默认重试只包括 DNS、超时、连接、读取和写入失败，不包括 TLS、权限、响应超限或请求格式错误。

## 错误族

| 前缀/代码 | 含义 | 建议 |
| --- | --- | --- |
| `YANFANG_URL_*`、`BASE_URL` | URL、主机、连接或长度无效 | 拒绝输入，不重试 |
| `YANFANG_METHOD` | HTTP 方法不是合法 token | 修正调用代码 |
| `YANFANG_PARAM_*` | 查询/表单键值或数量无效 | 缩小并规范输入 |
| `YANFANG_HEADER_*` | 首部类型、注入、重复、保留项或预算错误 | 不把原始错误输入发往网络 |
| `YANFANG_COOKIE_*` | 请求或响应 Cookie 无效/超限 | 修正 Cookie 或忽略不可信响应 |
| `YANFANG_AUTH_*` | Basic、Bearer 或自定义认证无效 | 修正认证法；不要记录秘密 |
| `YANFANG_BODY_*`、`JSON_ENCODE`、`YANJU_ENCODE` | 正文冲突、超限或序列化失败 | 选择一种编码并缩小正文 |
| `YANFANG_MULTIPART_*`、`FILE_READ` | Multipart 元数据/预算或文件读取失败 | 检查文件权限和内容大小 |
| `YANFANG_TIMEOUT_*` | 超时值无效、总截止时间耗尽或传输不支持 | 缩短操作、选择正确传输；超时是否重试由业务决定 |
| `YANFANG_RESPONSE_*` | 响应形状、状态、首部、地址或正文无效 | 视为传输/远端协议错误 |
| `YANFANG_MEDIA_TYPE`、`BODY_UTF8`、`JSON_PARSE`、`YANJU_*` | 媒体类型、编码或解析错误 | 保留原始响应用于诊断，不盲目重试 |
| `YANFANG_HTTP_STATUS` | `确保成功`遇到非 2xx | 按状态处理；响应对象本身仍可读取 |
| `YANFANG_RETRY_*` | 重试配置无效或内部状态信号 | 修正策略；内部`RETRY_STATUS`通常不会逸出 |
| `YANFANG_REDIRECT_*` | 不支持、超限、循环或 Location 无效 | 检查传输能力和服务端重定向 |
| `YANFANG_TRANSPORT_*` | 传输能力、请求或响应契约无效 | 修复自定义传输，不重试 |
| `YANFANG_MOCK_*` | Mock 队列、规则或预算错误 | 修复测试夹具 |
| `YANFANG_RECORD_*`、`REPLAY_*` | 录制/回放格式、耗尽或不匹配 | 固定请求编号和配置，更新夹具 |
| `YANFANG_MIDDLEWARE_*` | 钩子、顺序、返回值、数量或递归错误 | 修复受信任扩展代码 |
| `YANFANG_LOGGER` | 日志器写入失败 | 修复日志后端；避免吞掉业务结果 |

## HTTP 状态不是传输错误

`发送`对 100–599 状态返回`响应`。调用方可读取正文和首部后决定是否调用`确保成功`：

```yanxu
定 响应 为 客户端.取（地址）.发送（）；
若 （响应.状态 等于 404） 则
    归 空；
终
响应.确保成功（）；
```

重试配置中的状态会在策略尝试间作为内部信号；策略用尽后仍返回最后一个真实响应。
