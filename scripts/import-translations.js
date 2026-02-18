#!/usr/bin/env node
/**
 * import-translations.js
 *
 * Parses a CSV translations file and generates/merges JSON locale files.
 *
 * Usage: node scripts/import-translations.js <path-to-csv>
 * Example: node scripts/import-translations.js translations/template-translations.csv
 *
 * Features:
 * - Validates CSV structure (headers and row keys)
 * - Supports nested keys via dot notation (e.g., app.title -> { app: { title: "..." } })
 * - Creates backups of existing locale files before overwriting
 * - Generates a summary report of missing translations per language
 */

const fs = require('fs');
const path = require('path');

// Configuration
const LOCALES_DIR = path.join(__dirname, '..', 'locales');
const REQUIRED_COLUMNS = ['key', 'english'];

/**
 * Parse CSV content into array of objects
 * Handles quoted fields and commas within quotes
 */
function parseCSV(content) {
    const lines = content.split(/\r?\n/).filter(line => line.trim());
    if (lines.length === 0) {
        throw new Error('CSV file is empty');
    }

    const headers = parseCSVLine(lines[0]);
    const rows = [];

    for (let i = 1; i < lines.length; i++) {
        const values = parseCSVLine(lines[i]);
        if (values.length === 0 || (values.length === 1 && !values[0])) {
            continue; // Skip empty lines
        }

        const row = {};
        headers.forEach((header, index) => {
            row[header.toLowerCase().trim()] = values[index] || '';
        });
        row._lineNumber = i + 1;
        rows.push(row);
    }

    return { headers: headers.map(h => h.toLowerCase().trim()), rows };
}

/**
 * Parse a single CSV line, handling quoted fields
 */
function parseCSVLine(line) {
    const result = [];
    let current = '';
    let inQuotes = false;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        const nextChar = line[i + 1];

        if (char === '"' && !inQuotes) {
            inQuotes = true;
        } else if (char === '"' && inQuotes) {
            if (nextChar === '"') {
                // Escaped quote
                current += '"';
                i++;
            } else {
                inQuotes = false;
            }
        } else if (char === ',' && !inQuotes) {
            result.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }
    result.push(current.trim());

    return result;
}

/**
 * Validate CSV headers
 */
function validateHeaders(headers) {
    const errors = [];

    for (const required of REQUIRED_COLUMNS) {
        if (!headers.includes(required)) {
            errors.push(`Missing required column: "${required}"`);
        }
    }

    if (headers.filter(h => h === 'key').length > 1) {
        errors.push('Duplicate "key" column found');
    }

    return errors;
}

/**
 * Validate rows and collect malformed entries
 */
function validateRows(rows) {
    const errors = [];
    const seenKeys = new Set();

    for (const row of rows) {
        const key = row.key;

        if (!key) {
            errors.push(`Line ${row._lineNumber}: Empty key`);
            continue;
        }

        if (!/^[\w.]+$/.test(key)) {
            errors.push(`Line ${row._lineNumber}: Invalid key format "${key}" (use only alphanumeric, underscore, and dots)`);
        }

        if (seenKeys.has(key)) {
            errors.push(`Line ${row._lineNumber}: Duplicate key "${key}"`);
        }
        seenKeys.add(key);
    }

    return errors;
}

/**
 * Set a nested value in an object using dot notation
 * e.g., setNestedValue(obj, 'app.title', 'Hello') -> { app: { title: 'Hello' } }
 */
function setNestedValue(obj, keyPath, value) {
    const keys = keyPath.split('.');
    let current = obj;

    for (let i = 0; i < keys.length - 1; i++) {
        const key = keys[i];
        if (!(key in current) || typeof current[key] !== 'object') {
            current[key] = {};
        }
        current = current[key];
    }

    current[keys[keys.length - 1]] = value;
}

/**
 * Get nested value from object using dot notation
 */
function getNestedValue(obj, keyPath) {
    const keys = keyPath.split('.');
    let current = obj;

    for (const key of keys) {
        if (current === undefined || current === null) {
            return undefined;
        }
        current = current[key];
    }

    return current;
}

/**
 * Deep merge two objects
 */
function deepMerge(target, source) {
    const result = { ...target };

    for (const key in source) {
        if (source.hasOwnProperty(key)) {
            if (typeof source[key] === 'object' && source[key] !== null && !Array.isArray(source[key])) {
                result[key] = deepMerge(result[key] || {}, source[key]);
            } else {
                result[key] = source[key];
            }
        }
    }

    return result;
}

/**
 * Create backup of existing locale file
 */
function createBackup(filePath) {
    if (fs.existsSync(filePath)) {
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
        const backupPath = `${filePath}.bak.${timestamp}`;
        fs.copyFileSync(filePath, backupPath);
        return backupPath;
    }
    return null;
}

/**
 * Get language columns from headers (excluding 'key')
 */
function getLanguageColumns(headers) {
    return headers.filter(h => h !== 'key' && h !== '_linenumber');
}

/**
 * Map CSV column name to locale file name
 */
function columnToLocale(column) {
    const mapping = {
        'english': 'en',
        'bemba': 'bem',
        'nyanja': 'ny',
        'tonga': 'to',
        'lozi': 'lo',
        'lunda': 'lun',
        'luvale': 'luv',
        'kaonde': 'kao'
    };
    return mapping[column.toLowerCase()] || column.toLowerCase();
}

/**
 * Main import function
 */
function importTranslations(csvPath) {
    console.log('\n========================================');
    console.log('  Translation Import Script');
    console.log('========================================\n');

    // Check if CSV file exists
    if (!fs.existsSync(csvPath)) {
        console.error(`❌ Error: CSV file not found: ${csvPath}`);
        process.exit(1);
    }

    // Read and parse CSV
    console.log(`📄 Reading: ${csvPath}`);
    const content = fs.readFileSync(csvPath, 'utf-8');

    let parsed;
    try {
        parsed = parseCSV(content);
    } catch (e) {
        console.error(`❌ Error parsing CSV: ${e.message}`);
        process.exit(1);
    }

    const { headers, rows } = parsed;
    console.log(`   Found ${rows.length} translation rows`);
    console.log(`   Columns: ${headers.join(', ')}\n`);

    // Validate headers
    console.log('🔍 Validating headers...');
    const headerErrors = validateHeaders(headers);
    if (headerErrors.length > 0) {
        console.error('❌ Header validation failed:');
        headerErrors.forEach(err => console.error(`   - ${err}`));
        process.exit(1);
    }
    console.log('   ✅ Headers valid\n');

    // Validate rows
    console.log('🔍 Validating rows...');
    const rowErrors = validateRows(rows);
    if (rowErrors.length > 0) {
        console.warn('⚠️  Row validation warnings:');
        rowErrors.forEach(err => console.warn(`   - ${err}`));
        console.log('');
    } else {
        console.log('   ✅ All rows valid\n');
    }

    // Create locales directory if it doesn't exist
    if (!fs.existsSync(LOCALES_DIR)) {
        fs.mkdirSync(LOCALES_DIR, { recursive: true });
        console.log(`📁 Created locales directory: ${LOCALES_DIR}\n`);
    }

    // Get language columns
    const languageColumns = getLanguageColumns(headers);
    console.log(`🌐 Processing ${languageColumns.length} languages: ${languageColumns.join(', ')}\n`);

    // Track statistics
    const stats = {
        languages: {},
        backups: [],
        created: [],
        updated: []
    };

    // Process each language
    for (const langColumn of languageColumns) {
        const localeCode = columnToLocale(langColumn);
        const localePath = path.join(LOCALES_DIR, `${localeCode}.json`);

        console.log(`\n📝 Processing: ${langColumn} -> ${localeCode}.json`);

        // Load existing locale file if it exists
        let existingData = {};
        if (fs.existsSync(localePath)) {
            try {
                existingData = JSON.parse(fs.readFileSync(localePath, 'utf-8'));
                console.log(`   Found existing file with ${Object.keys(existingData).length} top-level keys`);

                // Create backup
                const backupPath = createBackup(localePath);
                if (backupPath) {
                    console.log(`   📦 Backup created: ${path.basename(backupPath)}`);
                    stats.backups.push(backupPath);
                }
                stats.updated.push(localePath);
            } catch (e) {
                console.warn(`   ⚠️  Could not parse existing file, will overwrite`);
            }
        } else {
            stats.created.push(localePath);
        }

        // Build new translations object
        const newData = {};
        let translated = 0;
        let missing = 0;
        const missingKeys = [];

        for (const row of rows) {
            const key = row.key;
            const value = row[langColumn];

            if (value && value.trim()) {
                setNestedValue(newData, key, value.trim());
                translated++;
            } else {
                missing++;
                missingKeys.push(key);
            }
        }

        // Merge with existing data (new data takes precedence)
        const mergedData = deepMerge(existingData, newData);

        // Write locale file
        fs.writeFileSync(localePath, JSON.stringify(mergedData, null, 2), 'utf-8');
        console.log(`   ✅ Written: ${localePath}`);

        // Store stats
        stats.languages[langColumn] = {
            code: localeCode,
            translated,
            missing,
            missingKeys
        };
    }

    // Print summary report
    console.log('\n========================================');
    console.log('  📊 SUMMARY REPORT');
    console.log('========================================\n');

    console.log('📁 Files:');
    if (stats.created.length > 0) {
        console.log(`   Created: ${stats.created.length}`);
        stats.created.forEach(f => console.log(`     - ${path.basename(f)}`));
    }
    if (stats.updated.length > 0) {
        console.log(`   Updated: ${stats.updated.length}`);
        stats.updated.forEach(f => console.log(`     - ${path.basename(f)}`));
    }
    if (stats.backups.length > 0) {
        console.log(`   Backups: ${stats.backups.length}`);
        stats.backups.forEach(f => console.log(`     - ${path.basename(f)}`));
    }

    console.log('\n🌐 Translation Coverage:');
    console.log('   ' + '-'.repeat(50));
    console.log(`   ${'Language'.padEnd(15)} ${'Translated'.padEnd(12)} ${'Missing'.padEnd(10)}`);
    console.log('   ' + '-'.repeat(50));

    let hasWarnings = false;
    for (const [lang, info] of Object.entries(stats.languages)) {
        const status = info.missing > 0 ? '⚠️ ' : '✅';
        console.log(`   ${status} ${lang.padEnd(13)} ${String(info.translated).padEnd(12)} ${String(info.missing).padEnd(10)}`);
        if (info.missing > 0) hasWarnings = true;
    }
    console.log('   ' + '-'.repeat(50));

    // Show missing translations details
    if (hasWarnings) {
        console.log('\n⚠️  Missing Translations:');
        for (const [lang, info] of Object.entries(stats.languages)) {
            if (info.missing > 0) {
                console.log(`\n   ${lang} (${info.missing} missing):`);
                info.missingKeys.slice(0, 5).forEach(key => {
                    console.log(`     - ${key}`);
                });
                if (info.missingKeys.length > 5) {
                    console.log(`     ... and ${info.missingKeys.length - 5} more`);
                }
            }
        }
    }

    // Malformed rows summary
    if (rowErrors.length > 0) {
        console.log('\n⚠️  Malformed Rows:');
        rowErrors.forEach(err => console.log(`   - ${err}`));
    }

    console.log('\n========================================');
    console.log('  ✅ Import Complete!');
    console.log('========================================\n');

    console.log('📂 Locale files are in: ./locales/');
    console.log('🔄 To revert, restore from .bak files in ./locales/\n');

    return rowErrors.length > 0 ? 1 : 0;
}

// CLI entry point
const args = process.argv.slice(2);

if (args.length === 0 || args.includes('--help') || args.includes('-h')) {
    console.log(`
Usage: node scripts/import-translations.js <csv-file>

Arguments:
  csv-file    Path to the CSV translations file

Options:
  -h, --help  Show this help message

Example:
  node scripts/import-translations.js translations/template-translations.csv
`);
    process.exit(0);
}

const csvPath = path.resolve(args[0]);
const exitCode = importTranslations(csvPath);
process.exit(exitCode);

