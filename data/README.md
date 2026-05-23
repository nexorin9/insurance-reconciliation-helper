# 数据文件说明

本目录包含医保结算差异台账生成器的模拟数据。

## 文件列表

- `departments.csv` - 科室基础数据（15个科室）
- `his_settlements.csv` - HIS结算数据（20条记录）
- `insurance_returns.csv` - 医保平台回传数据（20条记录）

## 数据格式

### departments.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| dept_code | 字符串 | 科室代码，如 D001 |
| dept_name | 字符串 | 科室名称 |
| dept_type | 字符串 | 科室类型（内科/外科/妇产科等）|

### his_settlements.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| admission_id | 字符串 | 住院号 |
| dept_code | 字符串 | 科室代码 |
| dept_name | 字符串 | 科室名称 |
| fee_item_code | 字符串 | 费用项目代码 |
| fee_item_name | 字符串 | 费用项目名称 |
| quantity | 整数 | 数量 |
| unit_price | 浮点数 | 单价 |
| total_amount | 浮点数 | 总金额 |
| billing_date | 字符串 | 计费时间 |
| operator_id | 字符串 | 操作员ID |
| record_id | 字符串 | 记录ID |

### insurance_returns.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| admission_id | 字符串 | 住院号 |
| dept_code | 字符串 | 科室代码 |
| dept_name | 字符串 | 科室名称 |
| his_fee_item_code | 字符串 | HIS费用项目代码 |
| insurance_fee_item_code | 字符串 | 医保费用项目代码 |
| his_fee_item_name | 字符串 | HIS费用项目名称 |
| insurance_fee_item_name | 字符串 | 医保费用项目名称 |
| his_quantity | 整数 | HIS数量 |
| insurance_quantity | 浮点数 | 医保数量 |
| unit_price | 浮点数 | 单价 |
| his_total_amount | 浮点数 | HIS总金额 |
| insurance_total_amount | 浮点数 | 医保总金额 |
| his_billing_date | 字符串 | HIS计费时间 |
| insurance_billing_date | 字符串 | 医保计费时间 |
| record_id | 字符串 | 医保记录ID |

## 差异说明

本数据已植入三种口径差异用于测试：

1. **费用项目映射差异（20%）**：HIS费用项目与医保费用项目映射不一致
2. **计费周期差异（15%）**：计费日期存在1-3天偏移
3. **数量精度差异（10%）**：数量从整数变为带小数

生成时间：2026-05-24 06:59:02
