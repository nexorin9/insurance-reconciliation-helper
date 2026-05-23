# Insurance Reconciliation Helper

## Project Overview

The Insurance Reconciliation Helper is a tool for automatically comparing Hospital Information System (HIS) settlement data with insurance platform return data, generating discrepancy reconciliation reports, and optionally producing department-level appeal material drafts.

Core Features:
- Automatic comparison of HIS settlement data with insurance platform return data
- Identify caliber discrepancies (fee item mapping differences, billing cycle differences, quantity precision differences)
- Generate layered discrepancy reports (by department, by fee item type, by discrepancy type)
- Optional generation of department-level appeal material drafts (reconciliation explanation tone, no court metaphors)

## Technical Stack

- **Python**: Core engine (data simulation, rule engine, reconciliation generation)
- **Node.js/TypeScript**: CLI color report output
- **Rich**: Python terminal color output
- **Chart.js**: Web visualization

## Core Modules

### 1. Data Simulation Layer (src/data_simulator/)

- `departments.py`: Department basic data (15 departments)
- `his_settlement.py`: HIS settlement data generator
- `insurance_return.py`: Insurance return data generator
- `generator.py`: Main entry, integrated CSV output

### 2. Rule Engine (src/rule_engine/)

- `rules.py`: Caliber discrepancy rule definitions
- `matcher.py`: Discrepancy matcher
- `engine.py`: Rule engine main entry

### 3. Reconciliation Generator (src/reconciliation/)

- `table_generator.py`: Discrepancy summary table
- `dept_report.py`: Department-level discrepancy report
- `main.py`: Reconciliation main entry

### 4. LLM Assistant (src/llm_assistant/)

- `draft_generator.py`: Appeal material draft generation
- `dept_appeal.py`: Department appeal summary
- `main.py`: LLM main entry

### 5. CLI (src/cli/, bin/)

- `python_reporter.py`: Python color report
- `reporter.js`: Node.js color report
- `cli.js`: Node.js CLI entry

## Directory Structure

```
insurance-reconciliation-helper/
├── .gitignore
├── README.md
├── README_EN.md
├── buymeacoffee.png
├── requirements.txt
├── package.json
├── .env.example
├── bin/
│   └── cli.js              # Node.js CLI entry
├── src/
│   ├── main.py             # Python CLI entry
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
└── data/                   # Output directory
```

## Usage

### Python CLI

```bash
# Generate simulated data
python src/main.py --generate-data

# Execute reconciliation
python src/main.py --reconcile

# Generate appeal drafts
python src/main.py --draft

# Full pipeline
python src/main.py --all
```

### Node.js CLI

```bash
# Full pipeline
npm run all

# Generate data
npm run generate

# Execute reconciliation
npm run reconcile

# Generate appeal drafts
npm run draft
```

## Output Files

- `data/his_settlements.csv`: HIS settlement data
- `data/insurance_returns.csv`: Insurance return data
- `data/diff_records.csv`: Discrepancy records
- `data/reconciliation_summary.csv`: Discrepancy summary table
- `data/dept_reports/`: Department-level discrepancy reports
- `data/dept_appeals/`: Department appeal material drafts

## Web Visualization

Open `web/index.html` to access the visualization interface.

## Environment Variables

- `OPENAI_API_KEY`: OpenAI API key (optional, uses mock when not provided)

---

## License

MIT License

## Support the Author

If you find this project helpful, your support is appreciated!
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Currency | Address |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |