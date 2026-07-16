# 贡献指南

## 改动原则

- 保持请求、响应、重试与重定向具有显式预算和确定性；
- 新增失败分支时提供稳定`YANFANG_*`代码以及树解释器和 VM 回归；
- 不绕过言序运行时的网络、DNS、重定向、TLS 或文件权限检查；
- 传输必须如实声明能力，不以静默降级伪装细分超时、重定向历史或重复首部；
- 默认不重试非幂等方法，不跨来源转发认证和 Cookie；
- 公开 API 使用自然中文命名，并同步 README、API、指南、兼容性和更新记录；
- 每个独立可验证改动使用一个自然、专业的提交。

## 本地门禁

从包含本仓库和言序源码的总工作区根目录运行：

```sh
yanxu-language-new/target/debug/yanxu 查 yanxu-libraries-workspace/repos/yanxu-request/src/言访.yx
yanxu-language-new/target/debug/yanxu 试 yanxu-libraries-workspace/repos/yanxu-request/tests --json
yanxu-language-new/target/debug/yanxu 兼容 yanxu-libraries-workspace/repos/yanxu-request/tests --json
yanxu-language-new/target/debug/yanxu 编 yanxu-libraries-workspace/repos/yanxu-request -o /tmp/yanxu-request.yxb --release
```

逐个静态检查并以树解释器和`字节`VM执行`tests/`、`examples/`与`benchmarks/`。真实网络集成使用本地临时端口和自签名证书：

```sh
python3 -B yanxu-libraries-workspace/repos/yanxu-request/integration/本地服务.py \
  --yanxu yanxu-language-new/target/debug/yanxu \
  --backend tree
```

把`--backend`改为`vm`后再执行一次。发布改动还必须用最低言序 1.1.11 重复门禁，并让最低工具链最后生成`言序.lock`。

## 测试要求

请求或响应特性至少覆盖正常值、边界值、无效类型、预算耗尽和稳定错误代码。网络特性必须由回环 HTTP/HTTPS 集成验证状态、正文、首部、重定向、超时、断连与证书拒绝，不能依赖公网服务。重试、中间件和回放必须使用可控传输验证精确次数与顺序。

性能改动应运行`benchmarks/请求编码.yx`，记录相同工具链和硬件上的前后结果。基准必须断言结果非空，不能只输出耗时。

## Pull Request

说明兼容性、权限变化、传输能力变化、测试命令和迁移方式。不得提交凭据、真实用户流量、私钥、生成证书、构建二进制或临时测试输出。合并前要求格式、静态检查、规格、真实网络、文档、包锁、权限和发布构建全部通过。
