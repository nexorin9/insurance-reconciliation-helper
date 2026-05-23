#!/usr/bin/env node

/**
 * Node.js CLI入口
 * 调用Python后端执行对账，解析输出并显示彩色结果
 */

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

// 获取项目根目录
const projectRoot = path.resolve(__dirname, '..');
const dataDir = path.join(projectRoot, 'data');
const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';

// 颜色定义
const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  magenta: '\x1b[35m',
  cyan: '\x1b[36m',
  bold: '\x1b[1m',
};

function log(msg, color = 'reset') {
  console.log(`${colors[color]}${msg}${colors.reset}`);
}

function logBanner() {
  console.log();
  log('='.repeat(60), 'cyan');
  log('  医保结算差异台账生成器', 'bold cyan');
  log('  Insurance Reconciliation Helper', 'cyan');
  log('='.repeat(60), 'cyan');
  console.log();
}

function logStep(step, desc) {
  log(`[Step ${step}] ${desc}`, 'yellow');
}

function logSuccess(msg) {
  log(`✓ ${msg}`, 'green');
}

function logError(msg) {
  log(`✗ ${msg}`, 'red');
}

function runPython(script, args = []) {
  return new Promise((resolve, reject) => {
    const pythonArgs = ['-m', 'src.' + script, ...args];
    log(`执行: python ${pythonArgs.join(' ')}`, 'dim');

    const proc = spawn(pythonCmd, pythonArgs, {
      cwd: projectRoot,
      env: { ...process.env, PYTHONPATH: projectRoot },
      stdio: 'pipe',
    });

    let stdout = '';
    let stderr = '';

    proc.stdout.on('data', (data) => {
      stdout += data.toString();
    });

    proc.stderr.on('data', (data) => {
      stderr += data.toString();
    });

    proc.on('close', (code) => {
      if (code !== 0 && stderr) {
        console.error(colors.red + stderr + colors.reset);
        reject(new Error(`Python进程退出码: ${code}`));
      } else {
        resolve(stdout);
      }
    });

    proc.on('error', (err) => {
      reject(err);
    });
  });
}

async function cmdGenerateData(args) {
  logBanner();
  logStep(1, '生成模拟数据');

  const pyArgs = ['--generate-data', '-r', args.records, '-d', args.depts, '-m', args.months];

  try {
    await runPython('main', pyArgs);
    logSuccess('数据生成完成');
  } catch (err) {
    logError('数据生成失败: ' + err.message);
    process.exit(1);
  }
}

async function cmdReconcile(args) {
  logBanner();
  logStep(1, '加载数据');
  logStep(2, '执行差异检测');

  try {
    // 先确保数据存在
    const hisFile = path.join(dataDir, 'his_settlements.csv');
    const insFile = path.join(dataDir, 'insurance_returns.csv');

    if (!fs.existsSync(hisFile) || !fs.existsSync(insFile)) {
      log('数据文件不存在，自动生成...', 'yellow');
      await runPython('main', ['--generate-data']);
    }

    // 执行对账
    const output = await runPython('main', ['--reconcile']);
    console.log(output);

    // 显示报告
    if (fs.existsSync(path.join(dataDir, 'diff_records.csv'))) {
      const diffContent = fs.readFileSync(path.join(dataDir, 'diff_records.csv'), 'utf-8');
      const diffLines = diffContent.trim().split('\n').slice(1);
      logSuccess(`差异检测完成: 发现 ${diffLines.length} 条差异`);
    } else {
      logSuccess('未发现差异');
    }
  } catch (err) {
    logError('对账执行失败: ' + err.message);
    process.exit(1);
  }
}

async function cmdDraft(args) {
  logBanner();
  logStep(1, '加载数据');
  logStep(2, '执行差异检测');
  logStep(3, '生成申诉材料');

  try {
    const output = await runPython('main', ['--draft']);
    console.log(output);
    logSuccess('申诉材料生成完成');
  } catch (err) {
    logError('申诉材料生成失败: ' + err.message);
    process.exit(1);
  }
}

async function cmdAll(args) {
  logBanner();

  logStep(1, '生成模拟数据');
  try {
    await runPython('main', ['--generate-data', '-r', args.records, '-d', args.depts, '-m', args.months]);
    logSuccess('数据生成完成');
  } catch (err) {
    logError('数据生成失败');
    process.exit(1);
  }

  console.log();
  logStep(2, '执行差异检测');
  try {
    const output = await runPython('main', ['--reconcile']);
    console.log(output);
    logSuccess('差异检测完成');
  } catch (err) {
    logError('差异检测失败');
    process.exit(1);
  }

  console.log();
  logStep(3, '生成差异台账');
  logSuccess('台账生成完成');

  console.log();
  logStep(4, '生成申诉材料');
  try {
    const output = await runPython('main', ['--draft']);
    console.log(output);
    logSuccess('申诉材料生成完成');
  } catch (err) {
    logError('申诉材料生成失败');
    process.exit(1);
  }

  console.log();
  log('='.repeat(60), 'cyan');
  log('全流程执行完成!', 'bold green');
  log('输出目录: ' + dataDir, 'dim');
  log('='.repeat(60), 'cyan');
}

function printHelp() {
  logBanner();
  log('使用方法:', 'bold');
  console.log('  node bin/cli.js generate [options]   生成模拟数据');
  console.log('  node bin/cli.js reconcile           执行对账');
  console.log('  node bin/cli.js draft               生成申诉材料');
  console.log('  node bin/cli.js all                 执行全流程');
  console.log();
  log('选项:', 'bold');
  console.log('  -r, --records <n>    生成的HIS结算记录数（默认100）');
  console.log('  -d, --depts <n>      涉及的科室数量（默认5）');
  console.log('  -m, --months <n>     时间跨度月数（默认3）');
  console.log();
  log('示例:', 'bold');
  console.log('  node bin/cli.js all                  执行全流程');
  console.log('  node bin/cli.js all -r 200 -d 8      自定义参数执行全流程');
  console.log('  node bin/cli.js generate -r 50       生成50条记录');
}

// 主入口
const command = process.argv[2];

const args = {
  records: parseInt(process.argv.find(a => a.startsWith('-r') || a === '--records')?.split('=')[1] || '100'),
  depts: parseInt(process.argv.find(a => a.startsWith('-d') || a === '--depts')?.split('=')[1] || '5'),
  months: parseInt(process.argv.find(a => a.startsWith('-m') || a === '--months')?.split('=')[1] || '3'),
};

// 解析简写参数
for (let i = 3; i < process.argv.length; i++) {
  const arg = process.argv[i];
  if (arg === '-r' && process.argv[i + 1]) args.records = parseInt(process.argv[++i]);
  if (arg === '-d' && process.argv[i + 1]) args.depts = parseInt(process.argv[++i]);
  if (arg === '-m' && process.argv[i + 1]) args.months = parseInt(process.argv[++i]);
}

switch (command) {
  case 'generate':
    cmdGenerateData(args);
    break;
  case 'reconcile':
    cmdReconcile(args);
    break;
  case 'draft':
    cmdDraft(args);
    break;
  case 'all':
    cmdAll(args);
    break;
  case 'help':
  case '--help':
  case '-h':
  default:
    printHelp();
}