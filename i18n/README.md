# i18n Translation Workflow

This document describes how to add, edit, and import translations for the Kakumbi Agri AI application.

## Overview

The translation workflow uses a simple CSV-based approach:
1. Edit translations in a CSV spreadsheet
2. Run the import script to generate JSON locale files
3. The application loads translations from `./locales/*.json`

## Directory Structure

```
kakumbi-agri-ai/
├── translations/
│   └── template-translations.csv   # Edit this file with translations
├── scripts/
│   └── import-translations.js      # Import script
├── locales/                        # Generated JSON files
│   ├── en.json
│   ├── bem.json
│   ├── ny.json
│   ├── to.json
│   ├── lo.json
│   ├── lun.json
│   ├── luv.json
│   └── kao.json
└── i18n/
    └── README.md                   # This file
```

## Supported Languages

| CSV Column | Locale Code | Language |
|------------|-------------|----------|
| english    | en          | English  |
| bemba      | bem         | Bemba (iciBemba) |
| nyanja     | ny          | Nyanja/Chichewa |
| tonga      | to          | Tonga |
| lozi       | lo          | Lozi |
| lunda      | lun         | Lunda |
| luvale     | luv         | Luvale |
| kaonde     | kao         | Kaonde |

## Quick Start

### 1. Edit the CSV Template

Open `translations/template-translations.csv` in your preferred spreadsheet editor (Excel, Google Sheets, LibreOffice Calc, or any text editor).

The CSV has the following structure:
```csv
key,english,bemba,nyanja,tonga,lozi,lunda,luvale,kaonde
app.header,🇿🇲 Kakumbi Agri AI,🇿🇲 Kakumbi Agri AI,...
app.subheader,Your AI-powered assistant...,Icitumbulusha ca Ukulima...,...
```

**Column Descriptions:**
- `key`: The translation key (use dot notation for nesting, e.g., `app.title`)
- `english`, `bemba`, etc.: Translation values for each language

### 2. Add/Edit Translations

#### Adding New Translations
Add a new row with a unique key:
```csv
app.welcomeMessage,Welcome to Kakumbi!,Mwaiseni ku Kakumbi!,...
```

#### Using Nested Keys
Use dot notation for organizing translations:
```csv
tabs.expertDiagnosis,👩‍⚕️ Expert Diagnosis,...
tabs.marketPrices,📈 Market Prices,...
errors.connection,Connection error,...
errors.timeout,Request timed out,...
```

This generates nested JSON:
```json
{
  "tabs": {
    "expertDiagnosis": "👩‍⚕️ Expert Diagnosis",
    "marketPrices": "📈 Market Prices"
  },
  "errors": {
    "connection": "Connection error",
    "timeout": "Request timed out"
  }
}
```

### 3. Run the Import Script

```bash
# From the project root directory
node scripts/import-translations.js translations/template-translations.csv
```

**Output:**
- Creates/updates JSON files in `./locales/`
- Creates backups of existing files (e.g., `en.json.bak.2026-02-18T12-00-00-000Z`)
- Prints a summary report with missing translations

### 4. Verify the Output

Check the generated files in `./locales/`:
```bash
# View the English locale
cat locales/en.json

# List all generated files
ls -la locales/
```

## Working with Spreadsheets

### Google Sheets
1. Create a new Google Sheet
2. Paste your CSV content or import the file
3. Edit translations in the cells
4. Download as CSV: File → Download → Comma-separated values (.csv)
5. Replace `translations/template-translations.csv` with the downloaded file
6. Run the import script

### Microsoft Excel
1. Open the CSV file in Excel
2. Edit translations
3. Save As → CSV (Comma delimited) (*.csv)
4. Run the import script

### Tips for Translators
- Leave cells empty for missing translations (they will be reported)
- Use double quotes for values containing commas: `"Hello, world!"`
- Avoid special characters that might break CSV parsing
- Keep emoji and special formatting consistent across languages

## Reverting Changes

If something goes wrong, restore from backups:

### On Windows (PowerShell)
```powershell
# List all backup files
Get-ChildItem locales/*.bak.*

# Restore a specific backup
Copy-Item "locales/en.json.bak.2026-02-18T12-00-00-000Z" "locales/en.json"

# Restore all backups (interactive)
Get-ChildItem locales/*.bak.* | ForEach-Object {
    $original = $_.Name -replace '\.bak\.\d{4}-\d{2}-\d{2}.*$', ''
    Write-Host "Restore $($_.Name) to $original? (y/n)"
    if ((Read-Host) -eq 'y') {
        Copy-Item $_.FullName "locales/$original"
    }
}
```

### On macOS/Linux (Bash)
```bash
# List all backup files
ls -la locales/*.bak.*

# Restore a specific backup
cp locales/en.json.bak.2026-02-18T12-00-00-000Z locales/en.json

# Restore the latest backup for all languages
for bak in locales/*.bak.*; do
    original=$(echo "$bak" | sed 's/\.bak\..*$//')
    cp "$bak" "$original"
done
```

## Validation & Error Handling

The import script validates:

1. **Required columns**: `key` and `english` must be present
2. **Valid keys**: Only alphanumeric characters, underscores, and dots allowed
3. **Duplicate keys**: Each key must be unique
4. **Empty rows**: Automatically skipped

### Example Error Messages

```
❌ Header validation failed:
   - Missing required column: "key"

⚠️ Row validation warnings:
   - Line 5: Invalid key format "app/title" (use only alphanumeric, underscore, and dots)
   - Line 8: Duplicate key "app.header"
```

## Summary Report

After running the import, you'll see a summary:

```
📊 SUMMARY REPORT

📁 Files:
   Created: 3
     - lun.json
     - luv.json
     - kao.json
   Updated: 5
     - en.json
     - bem.json
     - ny.json
     - to.json
     - lo.json

🌐 Translation Coverage:
   --------------------------------------------------
   Language        Translated   Missing   
   --------------------------------------------------
   ✅ english       6            0         
   ✅ bemba         6            0         
   ⚠️  lunda        0            6         
   ⚠️  luvale       0            6         
   ⚠️  kaonde       0            6         
   --------------------------------------------------

⚠️ Missing Translations:

   lunda (6 missing):
     - app.header
     - app.subheader
     - app.chooseLanguage
     ...
```

## Best Practices

1. **Consistent Keys**: Use a consistent naming convention (e.g., `section.subsection.key`)
2. **English First**: Always provide English translations as the fallback
3. **Version Control**: Commit the CSV file and generated JSONs together
4. **Review Changes**: Check the summary report for missing translations
5. **Backup Before Deploy**: Keep backups before deploying to production

## Troubleshooting

### Import Script Not Found
```bash
# Make sure you're in the project root
cd /path/to/kakumbi-agri-ai
node scripts/import-translations.js translations/template-translations.csv
```

### CSV Parsing Issues
- Ensure the file is saved with UTF-8 encoding
- Check for unescaped quotes or special characters
- Validate CSV format with an online CSV validator

### JSON Syntax Errors
The import script generates valid JSON. If you see JSON errors:
1. Check the locale file for corruption
2. Restore from backup
3. Re-run the import

## Contributing Translations

1. Fork the repository
2. Create a branch: `git checkout -b translations/add-lunda`
3. Edit `translations/template-translations.csv`
4. Run the import script
5. Commit both CSV and generated JSON files
6. Open a Pull Request

---

**Questions?** Open an issue on GitHub or contact the maintainers.

