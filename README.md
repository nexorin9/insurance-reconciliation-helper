# 医保结算差异台账生成器

## 项目概述

医保结算差异台账生成器（Insurance Reconciliation Helper）是一款用于自动对比医院信息系统（HIS）结算数据与医保平台回传数据的工具，生成差异台账对照表，并可选生成科室级申诉材料草稿。

核心功能：
- 自动对比 HIS 结算数据与医保平台回传数据
- 识别口径差异（费用项目映射差、计费周期差、数量精度差）
- 生成分层差异台账（按科室、按费用项目类型、按差异类型）
- 可选生成科室级申诉材料草稿（对账说明语气，不用法庭隐喻）

## 技术栈

- **Python**：核心引擎（数据模拟、规则引擎、台账生成）
- **Node.js/TypeScript**：CLI 彩色报告输出
- **Rich**：Python 终端彩色输出
- **Chart.js**：Web 可视化

## 核心模块

### 1. 数据模拟层（src/data_simulator/）

- `departments.py`：科室基础数据（15个科室）
- `his_settlement.py`：HIS结算数据生成器
- `insurance_return.py`：医保回传数据生成器
- `generator.py`：主入口，整合输出 CSV

### 2. 规则引擎（src/rule_engine/）

- `rules.py`：口径差异规则定义
- `matcher.py`：差异匹配器
- `engine.py`：规则引擎主入口

### 3. 台账生成器（src/reconciliation/）

- `table_generator.py`：差异汇总表
- `dept_report.py`：科室级差异台账
- `main.py`：台账主入口

### 4. LLM辅助（src/llm_assistant/）

- `draft_generator.py`：申诉材料草稿生成
- `dept_appeal.py`：科室申诉汇总
- `main.py`：LLM主入口

### 5. CLI（src/cli/, bin/）

- `python_reporter.py`：Python彩色报告
- `reporter.js`：Node.js彩色报告
- `cli.js`：Node.js CLI入口

## 目录结构

```
insurance-reconciliation-helper/
├── .gitignore
├── README.md
├── buymeacoffee.png
├── requirements.txt
├── package.json
├── .env.example
├── bin/
│   └── cli.js              # Node.js CLI入口
├── src/
│   ├── main.py             # Python CLI入口
│   ├── cli/
│   │   └── python_reporter.py
│   ├── config/
│   │   └── loader.py
│   ├── data_simulator/
│   │   ├── departments.py
│   │   ├── his_settlement.py
│   │   ├── insurance_return.py
│   │   └── generator.py
│   ├── llm_assistant/
│   │   ├── draft_generator.py
│   │   ├── dept_appeal.py
│   │   └── main.py
│   ├── reconciliation/
│   │   ├── table_generator.py
│   │   ├── dept_report.py
│   │   └── main.py
│   ├── rule_engine/
│   │   ├── rules.py
│   │   ├── matcher.py
│   │   └── engine.py
│   └── utils/
│       └── logger.py
├── config/
│   └── rules_default.json
├── web/
│   ├── index.html
│   ├── dashboard.html
│   ├── diff_table.html
│   └── appeal_preview.html
├── tests/
│   ├── test_data_simulator.py
│   ├── test_rule_engine.py
│   ├── test_reconciliation.py
│   └── test_integration.py
└── data/                   # 输出目录
```

## 使用方法

### Python CLI

```bash
# 生成模拟数据
python src/main.py --generate-data

# 执行对账
python src/main.py --reconcile

# 生成申诉草稿
python src/main.py --draft

# 全流程
python src/main.py --all
```

### Node.js CLI

```bash
# 全流程
npm run all

# 生成数据
npm run generate

# 执行对账
npm run reconcile

# 生成申诉草稿
npm run draft
```

## 输出文件说明

- `data/his_settlements.csv`：HIS结算数据
- `data/insurance_returns.csv`：医保回传数据
- `data/diff_records.csv`：差异记录
- `data/reconciliation_summary.csv`：差异汇总表
- `data/dept_reports/`：科室级差异台账
- `data/dept_appeals/`：科室申诉材料草稿

## Web 可视化

打开 `web/index.html` 访问可视化界面。

## 环境变量

- `OPENAI_API_KEY`：OpenAI API密钥（可选，不提供时使用mock）

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |