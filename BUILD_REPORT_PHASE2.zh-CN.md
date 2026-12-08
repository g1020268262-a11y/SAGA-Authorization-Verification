# SAGA 投稿仓库第二轮本地验收报告

**未达到完整实现层复现验收条件。本轮完成了备份、历史证据核验和本地交付。** 没有创建 Git 提交或推送目标仓库。源仓库以 `d9600cb7fe62d56b59d0d207e975cb5c9f867371` 只读访问。

## 基线保护

原 staging 的 599 个文件已冷备份并逐字节核对，原 SHA256SUMS 的 598 项与原 inventory 的 597 行均通过校验。旧清单位于备份和本轮基线目录。本轮只替换根目录 `SHA256SUMS` 以覆盖新增文件，其余原有文件保持原字节。ACP、OTK、ACT 的模型及正式形式化证据均在受保护范围内。 [基线记录](docs/phase2/BASELINE_RECORD.json) · [保存的基线校验清单](docs/phase2/BASELINE_SHA256SUMS) · [第二轮变更记录](docs/phase2/CHANGELOG.zh-CN.md)

## 历史实现证据

| 归档 | 原归档 manifest 项 | 哈希核对 | 历史用例记录 | 本轮独立执行 |
| --- | ---: | --- | ---: | ---: |
| Consumer Phase 1 | 16 | 16 项与固定提交逐字节一致 | 3 | 0 |
| OTK 实现层 | 115 | 114 项与固定提交逐字节一致，1 项原始 MongoDB 日志的本地哈希一致 | 3 | 0 |
| ACT 并发实现层 | 112 | 112 项与固定提交逐字节一致 | 18 | 0 |

固定源归档中找到了用户要求的输入、结果、事件及原始 stdout／stderr 文件。逐文件清单记录了原始仓库相对路径、Git blob、原始 SHA-256、历史 manifest 值和核验状态。staging 交付 24 份逐用例派生记录，每份均明确原始及派生哈希、保留字段和处理原因。这些记录只保留历史观测及完整性核验结果。 [原始文件核验表](docs/phase2/historical-artifact-hashes.tsv) · [逐用例记录](docs/phase2/cases/) · [来源和派生规则](EVIDENCE_PROVENANCE.json)

ACT 后端计数从原事件记录重新汇总，并与每次试验结果和原 summary 核对。各配置均有三次重复。

| 连接数 | 并发后端调用 | 串行后端调用 |
| ---: | --- | --- |
| 2 | 51、51、51 | 50、50、50 |
| 4 | 53、53、53 | 50、50、50 |
| 8 | 57、57、57 | 50、50、50 |

ACT 的旧 `output/analysis/qmax-20261020/results.json` 仅作为历史上下文。历史 manifest 的哈希与原工作区 CRLF 字节一致，固定提交为 LF，规范化内容一致。本轮只记录来源和两种哈希，没有将该文件引入 staging 或加入运行依赖。

## 本轮执行与未完成事项

本轮对已有证据执行只读核验。现有 staging 共享策略求值器的 5 个相关函数与源 Decision Bridge 的函数抽象语法树一致。实际实现中用于复现授权绕过及配额竞态的脚本和执行过程未迁入。Consumer Phase 1 完整测试和三组场景、OTK 三组实现层、ACT 十八次实现层实验均未在 staging 重新运行，三个套件仍缺完整可执行入口。本轮历史证据核对不能作为新实验结果。 [独立复现状态](REPRODUCIBILITY_REPORT.md)

ACT 并发配置 `concurrent_race.cfg` 的 `ReceiverQuotaSafety` 仍为预期反例，归档保留 `expected_kind = violation`、`expected_invariant = ReceiverQuotaSafety`、`expected_outcome_observed = true`。十组历史 TLC 原生证据均保留。本轮没有修改模型、配置或验证器，也没有重复符号验证。

ProVerif 的原始模型和 Nix 文件保持既有来源及字节。注册模型已完成，通信模型的两次运行均为 **TIMEOUT / NOT COMPLETED**。本轮未重试。 [注册及首次通信运行](upstream/proverif/evidence/staging-native-20261208/process.json) · [通信重试记录](upstream/proverif/evidence/staging-agent-retry-20261208/process.json)

## 隐私与最终校验

原始文件只做本地模式筛查。筛查类别包括个人路径、本机标识、凭据形态、私钥和证书标记、JWT、MongoDB 连接凭据及运行时元数据。筛查命中是待审候选，测试证书标记不等于生产证书。E2 原始 MongoDB 日志只读核对哈希，未复制。派生记录使用明确的字段保留清单，无原始事件流、凭据或本机环境值。 [原档案筛查结果](docs/phase2/PRIVACY_SCAN.json) · [新增输出复查](docs/phase2/REVIEWED_OUTPUT_SCAN.json)

[本轮文件清单](FILE_INVENTORY_PHASE2.tsv) · [当前 SHA256SUMS](SHA256SUMS)