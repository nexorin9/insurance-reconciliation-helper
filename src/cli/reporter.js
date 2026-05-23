/**
 * Node.js CLI彩色报告输出
 * 使用chalk库实现彩色终端输出
 */

const chalk = require('chalk');
const Table = require('cli-table3');

/**
 * 打印横幅
 */
function printBanner() {
  console.log();
  console.log(chalk.cyan('='.repeat(60)));
  console.log(chalk.bold.cyan('  医保结算差异台账生成器'));
  console.log(chalk.cyan('  Insurance Reconciliation Helper'));
  console.log(chalk.cyan('='.repeat(60)));
  console.log();
}

/**
 * 打印差异汇总
 */
function printDiffSummary(diffs) {
  if (!diffs || diffs.length === 0) {
    console.log(chalk.yellow('未发现差异'));
    return;
  }

  // 按科室统计
  const deptStats = {};
  for (const diff of diffs) {
    const key = diff.dept_code + '_' + diff.dept_name;
    if (!deptStats[key]) {
      deptStats[key] = { count: 0, amount: 0 };
    }
    deptStats[key].count++;
    deptStats[key].amount += diff.diff_amount;
  }

  // 按金额排序
  const sortedDepts = Object.entries(deptStats)
    .sort((a, b) => b[1].amount - a[1].amount);

  const totalAmount = diffs.reduce((sum, d) => sum + d.diff_amount, 0);

  console.log(chalk.bold.cyan('差异台账摘要'));
  console.log(chalk.dim('-'.repeat(50)));
  console.log('  差异总条数: ' + chalk.yellow(diffs.length));
  console.log('  涉及科室数: ' + chalk.yellow(Object.keys(deptStats).length));
  console.log('  差异总金额: ' + chalk.red(totalAmount.toFixed(2)) + ' 元');
  console.log();

  // 按差异类型统计
  const typeStats = {};
  for (const diff of diffs) {
    if (!typeStats[diff.diff_type]) {
      typeStats[diff.diff_type] = { count: 0, amount: 0 };
    }
    typeStats[diff.diff_type].count++;
    typeStats[diff.diff_type].amount += diff.diff_amount;
  }

  console.log(chalk.bold('差异类型分布'));
  const typeNames = {
    mapping: '费用项目映射差异',
    cycle: '计费周期差异',
    precision: '数量精度差异',
    amount: '金额差异',
  };

  for (const [type, stats] of Object.entries(typeStats)) {
    const typeName = typeNames[type] || type;
    console.log(`  ${typeName}: ${chalk.yellow(stats.count)} 条, ${chalk.red(stats.amount.toFixed(2))} 元`);
  }
  console.log();
}

/**
 * 打印科室差异排名
 */
function printDeptRanking(diffs, topN = 5) {
  if (!diffs || diffs.length === 0) {
    return;
  }

  // 按科室统计
  const deptStats = {};
  for (const diff of diffs) {
    const key = diff.dept_code + '_' + diff.dept_name;
    if (!deptStats[key]) {
      deptStats[key] = { code: diff.dept_code, name: diff.dept_name, count: 0, amount: 0 };
    }
    deptStats[key].count++;
    deptStats[key].amount += diff.diff_amount;
  }

  // 按金额排序
  const sortedDepts = Object.entries(deptStats)
    .sort((a, b) => b[1].amount - a[1].amount)
    .slice(0, topN);

  console.log(chalk.bold.cyan(`科室差异排名 TOP ${topN}`));
  console.log(chalk.dim('-'.repeat(50)));

  for (let i = 0; i < sortedDepts.length; i++) {
    const [key, stats] = sortedDepts[i];
    const medal = i === 0 ? ' ' + chalk.red('🔴') : i === 1 ? ' ' + chalk.yellow('🟡') : i === 2 ? ' ' + chalk.green('🟢') : '';

    console.log(`  ${i + 1}. ${stats.name}(${stats.code})${medal}`);
    console.log(`     差异条数: ${chalk.yellow(stats.count)} 条`);
    console.log(`     差异金额: ${chalk.red(stats.amount.toFixed(2))} 元`);
    console.log();
  }
}

/**
 * 打印差异类型分布表
 */
function printDiffTypeTable(diffs) {
  if (!diffs || diffs.length === 0) {
    return;
  }

  // 按差异类型统计
  const typeStats = {};
  for (const diff of diffs) {
    if (!typeStats[diff.diff_type]) {
      typeStats[diff.diff_type] = { count: 0, amount: 0 };
    }
    typeStats[diff.diff_type].count++;
    typeStats[diff.diff_type].amount += diff.diff_amount;
  }

  const typeNames = {
    mapping: '费用项目映射差异',
    cycle: '计费周期差异',
    precision: '数量精度差异',
    amount: '金额差异',
  };

  // 创建表格
  const table = new Table({
    head: [chalk.cyan('差异类型'), chalk.yellow('条数'), chalk.red('金额'), chalk.blue('占比')],
    colWidths: [20, 10, 15, 10],
  });

  const total = diffs.length;
  for (const [type, stats] of Object.entries(typeStats)) {
    const pct = (stats.count / total * 100).toFixed(1) + '%';
    table.push([
      typeNames[type] || type,
      stats.count.toString(),
      stats.amount.toFixed(2) + ' 元',
      pct,
    ]);
  }

  console.log(chalk.bold.cyan('差异类型分布'));
  console.log(table.toString());
  console.log();
}

/**
 * 打印完整报告
 */
function printReport(diffs) {
  printBanner();

  if (!diffs || diffs.length === 0) {
    console.log(chalk.yellow('未发现差异'));
    return;
  }

  printDiffTypeTable(diffs);
  printDeptRanking(diffs, 5);
  printDiffSummary(diffs);
}

module.exports = {
  printBanner,
  printDiffSummary,
  printDeptRanking,
  printDiffTypeTable,
  printReport,
};