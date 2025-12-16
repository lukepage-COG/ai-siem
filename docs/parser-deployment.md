# Parser Deployment Guide

This guide provides detailed instructions for deploying parsers from the AI-SIEM repository to the SentinelOne Singularity Platform.

## Table of Contents

1. [Overview](#overview)
2. [Parser Structure](#parser-structure)
3. [Deployment Methods](#deployment-methods)
4. [Dataset Agent Deployment](#dataset-agent-deployment)
5. [Console Import](#console-import)
6. [API Deployment](#api-deployment)
7. [Configuration Options](#configuration-options)
8. [Testing and Validation](#testing-and-validation)
9. [Troubleshooting](#troubleshooting)

## Overview

Parsers are the foundation of log ingestion in SentinelOne AI SIEM. They transform raw log data into structured fields that can be queried, visualized, and used for detection.

### Parser Categories

The repository contains two categories of parsers:

1. **Community Parsers** (`parsers/community/`): 148 parsers contributed by the community, covering a wide range of data sources including firewalls, cloud services, identity providers, and more.

2. **SentinelOne Parsers** (`parsers/sentinelone/`): 17 official marketplace parsers that are maintained by SentinelOne and optimized for specific integrations.

## Parser Structure

Each parser directory contains:

```
parser-name-latest/
├── parser-name.conf      # Parser configuration file
└── metadata.yaml         # Parser metadata and requirements
```

### Parser Configuration File (.conf)

The `.conf` file contains the parser logic in a JSON-like format:

```javascript
{
  patterns: {
    // Named regex patterns for reuse
    tsPattern: "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}",
    ipv4: "\\d+\\.\\d+\\.\\d+\\.\\d+"
  },
  
  formats: [
    {
      // Format definition with field extraction
      format: "^<$priority$> $timestamp=tsPattern$ $hostname$ $message$",
      attributes: {
        "dataSource.category": "security",
        "dataSource.name": "MyDataSource"
      }
    }
  ]
}
```

### Metadata File (metadata.yaml)

The `metadata.yaml` file describes the parser's requirements:

```yaml
metadata_details:
  purpose: "Description of what the parser does"
  datasource_vendor: "Vendor name (AWS, Microsoft, Cisco, etc.)"
  dataSource: "Value for dataSource.name field"
  format: "gron | json | xml | raw | syslog"
  ingestion_method: "streaming | syslog | HEC | Agent Ingest"
  sample_record: "Example log entry"
  dependency_summary: "Required dependencies"
  performance_impact: "Minimal | Low | Medium | High"
  tags: "parser, vendor, category"
  version: "latest"
```

## Deployment Methods

### Method 1: Dataset Agent Deployment

Best for: On-premise log sources, syslog ingestion, file-based logs

1. **Copy Parser to Agent Directory**
   ```bash
   # Copy the parser configuration
   sudo cp parsers/community/my-parser-latest/my-parser.conf \
     /etc/scalyr-agent-2/agent.d/parsers/
   ```

2. **Configure Agent to Use Parser**
   Edit `/etc/scalyr-agent-2/agent.json`:
   ```json
   {
     "logs": [
       {
         "path": "/var/log/my-application/*.log",
         "parser": "my-parser"
       }
     ]
   }
   ```

3. **Restart the Agent**
   ```bash
   sudo scalyr-agent-2 restart
   ```

4. **Verify Parser is Active**
   ```bash
   sudo scalyr-agent-2 status -v
   ```

### Method 2: Console Import

Best for: Quick deployment, testing, cloud-based sources

1. **Access the SentinelOne Console**
   - Navigate to your SentinelOne console URL
   - Log in with appropriate credentials

2. **Navigate to Parser Management**
   - Go to Settings > Data Management > Parsers
   - Click "Add Parser" or "Import"

3. **Upload Parser Configuration**
   - Select the `.conf` file from the repository
   - Review the parser preview
   - Configure any required settings

4. **Activate the Parser**
   - Enable the parser for your data sources
   - Set priority if multiple parsers may match

### Method 3: API Deployment

Best for: Automated deployment, CI/CD integration, bulk operations

1. **Obtain API Credentials**
   - Generate an API token from the SentinelOne console
   - Note your account ID and region

2. **Prepare Parser Payload**
   ```python
   import requests
   import json

   # Read parser configuration
   with open('parsers/community/my-parser-latest/my-parser.conf', 'r') as f:
       parser_config = f.read()

   # API endpoint
   api_url = "https://api.sentinelone.net/web/api/v2.1/parsers"
   
   headers = {
       "Authorization": f"ApiToken {api_token}",
       "Content-Type": "application/json"
   }

   payload = {
       "data": {
           "name": "my-parser",
           "config": parser_config,
           "enabled": True
       }
   }

   response = requests.post(api_url, headers=headers, json=payload)
   ```

## Dataset Agent Deployment

### Installation

1. **Download the Dataset Agent**
   ```bash
   wget https://app.scalyr.com/scalyr-repo/stable/latest/scalyr-agent-2.tar.gz
   tar -xzf scalyr-agent-2.tar.gz
   cd scalyr-agent-2
   ```

2. **Configure API Key**
   ```bash
   sudo scalyr-agent-2-config --set-key "YOUR_API_KEY"
   ```

3. **Start the Agent**
   ```bash
   sudo scalyr-agent-2 start
   ```

### Parser Directory Structure

```
/etc/scalyr-agent-2/
├── agent.json           # Main configuration
├── agent.d/
│   ├── parsers/         # Custom parser configurations
│   └── monitors/        # Monitor configurations
└── agent.log            # Agent logs
```

### Syslog Configuration

For syslog-based parsers:

```json
{
  "monitors": [
    {
      "module": "scalyr_agent.builtin_monitors.syslog_monitor",
      "protocols": "tcp:514, udp:514",
      "parser": "my-syslog-parser"
    }
  ]
}
```

## Configuration Options

### Parser Attributes

Common attributes to configure:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `dataSource.name` | Data source identifier | `"pfSense"` |
| `dataSource.category` | Data category | `"security"` |
| `dataSource.vendor` | Vendor name | `"Netgate"` |
| `event.type` | Event classification | `"Firewall"` |
| `event.category` | Event category | `"network"` |

### Pattern Definitions

Define reusable patterns:

```javascript
patterns: {
  // Timestamp patterns
  iso8601: "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}(\\.\\d+)?(Z|[+-]\\d{2}:\\d{2})?",
  syslog_ts: "\\w{3}\\s+\\d{1,2}\\s+\\d{2}:\\d{2}:\\d{2}",
  
  // Network patterns
  ipv4: "\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}",
  ipv6: "[a-fA-F0-9:]+",
  mac: "([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}",
  port: "\\d{1,5}",
  
  // Common patterns
  hostname: "[a-zA-Z0-9][a-zA-Z0-9.-]*",
  email: "[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}"
}
```

### Format Definitions

Define log format matching:

```javascript
formats: [
  {
    // Primary format
    format: "^$timestamp=iso8601$ $hostname$ $message$",
    attributes: {
      "dataSource.name": "MyApp"
    }
  },
  {
    // Alternative format
    format: "^$timestamp=syslog_ts$ $hostname$ $process$: $message$",
    attributes: {
      "dataSource.name": "MyApp"
    }
  }
]
```

### Rewrites

Transform extracted fields:

```javascript
rewrites: [
  {
    input: "src.ip.address",
    output: "event.externalLink",
    match: ".*",
    replace: "https://www.virustotal.com/gui/ip-address/$0"
  }
]
```

## Testing and Validation

### Local Testing

1. **Use Sample Logs**
   Test parsers against sample logs in `tests/fixtures/`:
   ```bash
   # View sample logs
   cat tests/fixtures/pfsense/firewall_logs.txt
   ```

2. **Run Parser Tests**
   ```bash
   # Run the test suite
   pytest tests/test_parsers.py -v
   ```

### Production Validation

1. **Check Parser Status**
   - Navigate to Settings > Data Management > Parsers
   - Verify parser is active and matching logs

2. **Query Parsed Data**
   ```sql
   dataSource.name='MyDataSource'
   | columns timestamp, src.ip.address, dst.ip.address, event.type
   | limit 100
   ```

3. **Verify Field Extraction**
   - Check that expected fields are populated
   - Verify data types are correct
   - Confirm timestamps are parsed correctly

## Troubleshooting

### Parser Not Matching Logs

**Symptoms**: Logs appear but fields are not extracted

**Solutions**:
1. Verify log format matches parser expectations
2. Check regex patterns for errors
3. Test patterns individually
4. Review parser priority settings

### Timestamp Parsing Issues

**Symptoms**: Timestamps show incorrect values or are missing

**Solutions**:
1. Verify timestamp format in logs
2. Check timezone configuration
3. Update timestamp pattern in parser

### Performance Issues

**Symptoms**: High CPU usage, slow log processing

**Solutions**:
1. Optimize regex patterns (avoid backtracking)
2. Reduce number of format alternatives
3. Use more specific patterns
4. Consider splitting into multiple parsers

### Field Mapping Errors

**Symptoms**: Fields appear with wrong names or values

**Solutions**:
1. Review field mapping in parser configuration
2. Check for conflicting parsers
3. Verify OCSF field mappings

## Best Practices

1. **Use Specific Patterns**: More specific patterns improve performance
2. **Test Thoroughly**: Always test with real log samples
3. **Document Changes**: Update metadata.yaml when modifying parsers
4. **Version Control**: Track parser changes in git
5. **Monitor Performance**: Watch for parsing delays or errors
6. **Follow Naming Conventions**: Use `vendor-usecase-vX.Y` format

## Related Documentation

- [Deployment Guide](deployment-guide.md)
- [Dashboard Import Guide](dashboard-import.md)
- [Detection Activation Guide](detection-activation.md)
