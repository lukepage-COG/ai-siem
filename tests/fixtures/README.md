# Test Fixtures

This directory contains sample log files used for testing parser validation.

## Directory Structure

```
fixtures/
├── pfsense/           # pfSense firewall log samples
├── azure_ad/          # Azure AD / Entra ID log samples
├── cloudtrail/        # AWS CloudTrail log samples
├── cisco/             # Cisco device log samples
└── generic/           # Generic log format samples
```

## Usage

These fixtures are used by the test framework to validate that parsers correctly process sample logs. Each fixture file should contain representative log entries that exercise the parser's pattern matching capabilities.

## Adding New Fixtures

When adding new sample logs:

1. Create a subdirectory matching the parser name or vendor
2. Add sample log files with realistic data (sanitized of any real credentials or PII)
3. Include both valid and edge-case log entries
4. Document the expected parsed fields in comments or a companion file

## Sample Log Format Guidelines

- Use realistic timestamps and IP addresses (use RFC 5737 test ranges: 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24)
- Replace real hostnames with example.com, example.org, or example.net domains
- Remove or replace any real credentials, API keys, or tokens
- Include a variety of log entry types to test different parser patterns
