# LCEDA / EasyEDA Pro Agent Skills Suite

一套面向**嘉立创 EDA 专业版（EasyEDA Pro / `lceda-pro`）**的工程级 AI Agent Skill 合集，将原本分散且功能重叠的多个硬件/EDA Skill 整合收敛为 **「1 驱动 + 3 专精」共 4 个互不越界的主力 Skill**，覆盖从 CLI 底层驱动、原理图版面与电气审查到 PCB 布局布线、仿真、实板排查与制造交付的全链路。

## 技能架构与职责边界（零重叠）

| 分层 | Skill | 核心职责 | 不越界边界 |
|---|---|---|---|
| **① 驱动层** | [`skills/easyeda-cli`](skills/easyeda-cli/SKILL.md) | 桌面内置 `lceda-pro` / `easyeda-pro` CLI 跨平台探测、无头会话管理、Source API、渐进式 `doc` 查询与脚本调用 | 只负责命令行驱动，不管画图/审查规范 |
| **② 原理图版面层** | [`skills/lceda-sch-rules`](skills/lceda-sch-rules/SKILL.md) | 原理图绘图视觉与版面规范（A4 分区框、标题、正交走线、电源红粗线、网标朝向、属性隐藏、同料号 BOM 合并）与 `.esch2` 自动体检脚本 | 只管视觉版面与排版体检，不管芯片电气核对 |
| **③ 电气与固件层** | [`skills/hw-review`](skills/hw-review/SKILL.md) | 芯片原厂 `%PDF-` 数据手册管理、`.eprj3`/`.epro2` WAL 折叠解析、逐引脚电气连接验证、被动件参数验算与软硬件（DTS/Kconfig/驱动）对齐 | 只管电路电气正确性与固件对齐，不管 PCB 物理布线 |
| **④ PCB 工程与交付层** | [`skills/lceda-layout-skill`](skills/lceda-layout-skill/SKILL.md) | 全品类 PCB 布局布线（开关电源/电机与 BMS/高速/射频/模拟/工业）、Phase 0–4 门禁、P0/P1/P2 独立审板、嘉立创工艺防加价、FreeRouting SES 增量回导、原生 NGspice 仿真页、实板反馈排查、严格 DRC 与 Gerber DFM 闭环 | 专攻 PCB 物理实现、仿真、实板排查与制造验收 |

## 一键安装

将 4 个 Skill 同步到本机 `~/.agents/skills/`（并在存在 `~/.claude/skills/` 时自动建立软链/Junction）：

**Windows (PowerShell)**
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

**macOS / Linux**
```bash
bash ./install.sh
```

## 自动化测试

运行内置单元测试（覆盖原理图体检、PCB 解析评分、HotRod 钢网分窗与 Gerber DFM 闸门）：

```bash
pytest skills/lceda-layout-skill/tests -q
```

## 上游致谢与许可

本合集基于并整合迭代自以下优秀开源项目（各自保留原目录内的 `LICENSE`）：

- **easyeda-cli**：基于官方 [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill)
- **lceda-layout-skill & lceda-sch-rules**：基于 [staystrongluo-eng/lceda-layout-skill](https://github.com/staystrongluo-eng/lceda-layout-skill) 二次增强（补充 4.1.x 实测陷阱、HotRod 分窗钢网、FreeRouting SES 增量合并、原生 NGspice 仿真页、实板反馈排查等模块）
- **hw-review**：基于 [ericshang98/hw-review](https://github.com/ericshang98/hw-review) 二次增强（升级 `.eprj3`/WAL 解析器与高发硬件设计反例库）
