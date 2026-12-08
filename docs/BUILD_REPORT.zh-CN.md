# SAGA 投稿 Artifact 本地构建与验收报告

**符号验证及来源核对完成。目标仓库保持私有、空仓库，本轮未发布。** 本地 staging 从开发仓库 `g1020268262-a11y/saga` 的固定提交 `d9600cb7fe62d56b59d0d207e975cb5c9f867371` 构建。源仓库保持只读。英文稿仅用于核对研究范围。

## 目录和文件清单

当前 staging 共 **599** 个文件，其中 **314** 个为选入的源文件及历史形式化证据派生文件。直接迁移的 63 个文件中，57 个与固定来源字节一致，6 个在 staging 中做了可移植性或文档改造。另有 251 个经审查的历史形式化证据文件。原始形式化归档另存 305 个文件，私有旁档共 527 个文件。

| 目录 | 内容 |
| --- | --- |
| `upstream/proverif/` | 原始两个 ProVerif 模型、Nix 文件、来源和运行证据 |
| `reference/` | 31 个固定参考源码文件及来源清单 |
| `proofs/acp_tamarin/` | 模板、四组配置、运行器、测试、三个原始观察文件和两套形式化证据 |
| `proofs/consumer_validation/` | 共享夹具、依赖声明及历史 Phase 1 边界说明 |
| `proofs/otk_transfer/implementation/` | 统一模型、运行器、英文说明、正式归档派生证据与新运行 |
| `proofs/quota_validation/` | TLA+ 模型、10 组配置、可移植 TLC 运行器、扩展研究说明、历史并发实验摘要 |
| `proofs/shared/`、`tools/`、`docs/` | 独立策略求值、来源核验、形式化复核、摘要及论文映射 |

逐文件迁移来源及排除范围见[迁移清单](validation/migration-inventory.json)。当前 staging 的文件路径及哈希见[文件清单](file-inventory.tsv)。已排除旧 ProVerif 授权模型、Verifpal 模型、旧 Decision Bridge、早期失败运行、旧 E1/E2 模型、论文源文件和 PDF、原始 MongoDB 日志、本机运行环境二进制及无关分析。

## 固定来源与形式化结果

- **ACP** 使用 Tamarin 1.12.0 与 Maude 3.5.1。7 项 Python 单元测试通过。4 组、64 项查询取得终局结果，与历史原生结果逐项一致。四个生成模型逐字节匹配，16 条引理的名称、类型及公式保持不变。运行器使用本地固定 matcher 与观察快照，原始 Git 提交作为采集来源元数据保留。
- **OTK** 使用同一 Tamarin／Maude 工具链。8 组、121 项查询全部取得终局结果，与正式验收逐项一致。模型 SHA-256 为 `9ca6268e7e7f3e1f4c3af3036d09150057ae0f21a0ff417738c13bf8847ff9eb`。E1 的 69 项和 E2 的 79 项历史回归随正式归档保留。原正式归档独立保存，原 SHA256SUMS 的 120 项全部通过。
- **ACT** 使用 TLC 1.7.4 与 Java 21.0.12.1。10 组配置全部完成，模型与配置的字节及各组终局结果均与历史证据一致。论文并发配置仍出现 `ReceiverQuotaSafety` 反例，中断、计账、发送失败和可达性等配置标注为扩展研究。历史报告的 55 项哈希中，20 项与 Git 归档或本地日志一致，35 项与原工作区字节一致且 Git 保存版本仅存在换行差异。
- **参考源码** 按上游提交 `7372111bea150e32cee390a616849316d2780bfc` 核对了全部 31 个 Git blob ID 与 SHA-256。ACP matcher 的两个历史提交与固定快照共享同一 Git blob。历史 Windows 快照和 Git blob 的换行编码分别记录。
- **ProVerif** 的四个文件均与固定上游字节一致。ProVerif 2.05 的注册模型已完成。通信模型两次运行分别在 90 秒和 240 秒上限超时，原生部分输出和进程状态均已保留。

[31 个源文件清单](../reference/SOURCE_MANIFEST.json) · [独立形式化复核](validation/formal-audit.json) · [TLC 历史绑定检查](historical-evidence/tlc-report-bindings.json) · [上游文件清单](../upstream/proverif/SOURCE_MANIFEST.json)

## 实现实验与发布状态

历史摘要记录 Consumer Phase 1 的 A/A、D/D、D/A 三组结果，OTK 三组实现层结果，以及 ACT 的 18 次结果。ACT 历史并发后端调用计数分别为 51、53、57，串行控制均为 50，属于内存传输夹具的观测。本轮未重跑这些实现层试验。用于实测授权绕过或配额竞态的脚本及可操作运行轨迹未迁入。统一 OTK 实现层运行器、Consumer Phase 1 完整复验及 ACT 实现试验仍未完成。完整验收条件尚未达到，新仓库未创建首次提交。 [历史实现结果摘要](historical-evidence/implementation-summary.json)

## 隐私与完整性

经审查的历史证据文件与各自原始 SHA-256 绑定。需路径脱敏的证据使用独立派生目录。原始证据与原 manifest 分开保全。E2 原始 MongoDB 日志未复制，原工作区日志与历史 manifest 的哈希一致，staging 保留核对记录及审查摘要。新 TLC 运行在收集时归一化本机路径与主机名，临时状态存储另存。

当前文档的 29 个本地链接已验证。自动扫描未检出个人目录、非通用本机主机名、私钥标记、JWT 形态值或带凭据的 MongoDB URI。扫描还标记了 7 个可能包含网络地址的文件，涉及固定上游配置值、回环地址和版本号候选。固定上游配置保留原字节。

[隐私扫描](validation/privacy-scan.json) · [原始证据核对](validation/original-archives.json) · [分组校验记录](validation/checksum-audit.json) · [整包 SHA256SUMS](../SHA256SUMS)