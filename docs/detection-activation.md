# Detection Activation Guide

This guide provides detailed instructions for activating and configuring detection rules from the AI-SIEM repository in the SentinelOne Singularity Platform.

## Table of Contents

1. [Overview](#overview)
2. [Detection Structure](#detection-structure)
3. [Detection Types](#detection-types)
4. [Activation Procedures](#activation-procedures)
5. [Configuration Options](#configuration-options)
6. [Alert Tuning](#alert-tuning)
7. [Testing Detections](#testing-detections)
8. [Troubleshooting](#troubleshooting)

## Overview

Detection rules identify security threats, anomalies, and policy violations in your security data. The AI-SIEM repository contains 8 pre-built detection rules covering identity, collaboration, network, and infrastructure security.

### Available Detections

| Detection | Category | Data Source | Severity |
|-----------|----------|-------------|----------|
| AzureAD-Entra-alerts | Identity | Azure Event Hub | Medium |
| O365-alerts | Collaboration | Office 365 | Medium |
| fortinet_fortigate_firewall | Network | FortiGate | High |
| hello-world-elevated-error-rate | Infrastructure | Generic | Low |
| sql-security | Infrastructure | SQL Server | High |
| volume_alerts_marketplace | Operational | Multiple | Information |
| xsoar_trigger | Integration | XSOAR | Medium |
| zscaler_http_access | Network | Zscaler | Medium |

## Detection Structure

Each detection directory contains:

```
detection-name-latest/
├── detection-name.conf   # Detection configuration (JSON)
└── metadata.yaml         # Detection metadata and MITRE mappings
```

### Detection Configuration File (.conf)

The `.conf` file contains the detection rules in JSON format:

```json
{
  "alertAddress": "security-alerts@example.com",
  "alerts": [
    {
      "description": "Detection description",
      "gracePeriodMinutes": 0,
      "renotifyPeriodMinutes": 60,
      "resolutionDelayMinutes": 0,
      "trigger": "count:1 days(event.type = 'suspicious') > 0"
    }
  ]
}
```

### Metadata File (metadata.yaml)

The `metadata.yaml` file describes detection requirements:

```yaml
metadata_details:
  purpose: "Detect suspicious activities"
  mitre_tactic_technique: "T1078 - Valid Accounts"
  datasource: "Azure Event Hub"
  search_type: "powerquery"
  usecase_plus: "Combines multiple detection patterns"
  severity: "Medium"
  expected_alert_scenario: "Alerts on suspicious login patterns"
  performance_impact: "Minimal"
  tags: ["detection", "identity", "azure-ad"]
  version: "latest"
```

## Detection Types

### PowerQuery Detections

SQL-like queries for complex detection logic:

```json
{
  "trigger": "count:1 hours(dataSource.name='Azure Event Hub' event.type='SignInLogs' response.error_message contains 'blocked') > 5"
}
```

**Characteristics**:
- Flexible query syntax
- Support for aggregations and filters
- Real-time and scheduled evaluation
- Complex correlation capabilities

### STAR Rules

Correlation rules for multi-event detection:

```json
{
  "type": "STAR",
  "trigger": "sequence within 5m (event.type='login_failed' count > 3) then (event.type='login_success')"
}
```

**Characteristics**:
- Event sequence detection
- Time-based correlation
- Multi-stage attack detection
- Behavioral analysis

### Watchlist Alerts

List-based matching for known indicators:

```json
{
  "type": "WATCHLIST",
  "trigger": "src.ip.address in watchlist('malicious_ips')"
}
```

**Characteristics**:
- IOC matching
- Threat intelligence integration
- Fast lookup performance
- Easy list management

## Activation Procedures

### Step 1: Review Detection Requirements

Before activating a detection:

1. **Check Data Source Availability**
   ```sql
   dataSource.name='Azure Event Hub'
   | group count() by dataSource.name
   | limit 10
   ```

2. **Verify Required Fields**
   ```sql
   dataSource.name='Azure Event Hub'
   | columns user.email_addr, src.ip.address, response.error_message
   | limit 10
   ```

3. **Review MITRE Mapping**
   - Check `mitre_tactic_technique` in metadata
   - Understand the attack patterns being detected

### Step 2: Import Detection

#### Console Import

1. **Access Detection Management**
   - Navigate to Settings > Detections > Alert Rules
   - Click "Create Rule" or "Import"

2. **Upload Configuration**
   - Select the `.conf` file from the repository
   - Review the detection preview

3. **Configure Settings**
   - Set alert destinations
   - Configure notification channels
   - Set severity levels

4. **Activate Detection**
   - Enable the detection rule
   - Set evaluation schedule

#### API Import

```python
import requests
import json

# Read detection configuration
with open('detections/community/AzureAD-Entra-alerts-latest/AzureAD-Entra-alerts.conf', 'r') as f:
    detection_config = json.load(f)

# API endpoint
api_url = "https://api.sentinelone.net/web/api/v2.1/alerts/rules"

headers = {
    "Authorization": f"ApiToken {api_token}",
    "Content-Type": "application/json"
}

payload = {
    "data": {
        "name": "AzureAD-Entra-alerts",
        "config": detection_config,
        "enabled": True
    }
}

response = requests.post(api_url, headers=headers, json=payload)
```

### Step 3: Configure Alert Destinations

Set up where alerts should be sent:

1. **Email Notifications**
   - Configure `alertAddress` in detection config
   - Set up email distribution lists

2. **SIEM Integration**
   - Forward alerts to external SIEM
   - Configure webhook destinations

3. **Ticketing Systems**
   - Integrate with ServiceNow, Jira, etc.
   - Configure automatic ticket creation

4. **Workflow Triggers**
   - Connect to Singularity Response workflows
   - Enable automated response actions

## Configuration Options

### Alert Timing Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `gracePeriodMinutes` | Time before alert triggers | 0 |
| `renotifyPeriodMinutes` | Interval between repeated alerts | 60 |
| `resolutionDelayMinutes` | Time before alert auto-resolves | 0 |
| `evaluationFrequencyMinutes` | How often the rule runs | 5 |

### Alert Types

```json
{
  "type": "GROUPED",  // Group alerts by field
  "trigger": "1 days(event.type='failed_login' | group total=count() by user.email_addr | filter total > 5)"
}
```

**Available Types**:
- `STANDARD`: Individual alerts per match
- `GROUPED`: Aggregate alerts by field
- `THRESHOLD`: Alert when threshold exceeded

### Severity Levels

Configure alert severity:

```json
{
  "severity": "HIGH",
  "description": "Critical security event detected"
}
```

**Levels**: `INFORMATION`, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`

## Alert Tuning

### Reducing False Positives

1. **Add Exclusions**
   ```json
   {
     "trigger": "count:1 hours(event.type='failed_login' !(user.email_addr contains 'service-account')) > 5"
   }
   ```

2. **Adjust Thresholds**
   ```json
   {
     "trigger": "count:1 hours(event.type='failed_login') > 10"  // Increased from 5
   }
   ```

3. **Narrow Scope**
   ```json
   {
     "trigger": "count:1 hours(event.type='failed_login' src.ip.address != '10.0.0.0/8') > 5"
   }
   ```

### Improving Detection Coverage

1. **Expand Data Sources**
   ```json
   {
     "trigger": "count:1 hours(dataSource.name in ('Azure Event Hub', 'Okta') event.type='failed_login') > 5"
   }
   ```

2. **Add Related Events**
   ```json
   {
     "trigger": "count:1 hours(event.type in ('failed_login', 'password_reset', 'mfa_disabled')) > 3"
   }
   ```

3. **Lower Thresholds**
   ```json
   {
     "trigger": "count:1 hours(event.type='privilege_escalation') > 0"  // Any occurrence
   }
   ```

### Performance Optimization

1. **Use Efficient Queries**
   - Add specific filters early in the query
   - Use indexed fields for filtering
   - Limit time ranges appropriately

2. **Adjust Evaluation Frequency**
   ```json
   {
     "evaluationFrequencyMinutes": 15  // Less frequent for non-critical detections
   }
   ```

3. **Optimize Aggregations**
   - Use `estimate_distinct()` instead of `count(distinct)`
   - Limit group by cardinality

## Testing Detections

### Pre-Deployment Testing

1. **Test Query Manually**
   ```sql
   -- Run the detection query in PowerQuery console
   dataSource.name='Azure Event Hub' 
   event.type='SignInLogs' 
   response.error_message contains 'blocked'
   | group total=count() by user.email_addr
   | filter total > 5
   ```

2. **Verify Data Availability**
   ```sql
   -- Check data exists for the detection
   dataSource.name='Azure Event Hub'
   | group count() by event.type
   | sort -count
   | limit 20
   ```

3. **Test with Sample Data**
   - Use test fixtures from `tests/fixtures/`
   - Generate synthetic events if needed

### Post-Deployment Validation

1. **Monitor Alert Generation**
   - Check alert dashboard for new alerts
   - Verify alert details are correct

2. **Validate Alert Routing**
   - Confirm emails are received
   - Check webhook deliveries
   - Verify ticket creation

3. **Review Alert Quality**
   - Analyze true positive rate
   - Identify false positives
   - Adjust thresholds as needed

### Simulation Testing

Create test events to trigger detections:

```python
# Generate test event
test_event = {
    "timestamp": "2024-07-15T10:00:00Z",
    "dataSource.name": "Azure Event Hub",
    "event.type": "SignInLogs",
    "user.email_addr": "test.user@example.com",
    "response.error_message": "Account is blocked"
}

# Send to test endpoint
# (Use appropriate API for your environment)
```

## Troubleshooting

### Detection Not Triggering

**Symptoms**: Expected alerts are not generated

**Solutions**:

1. **Verify Data Exists**
   ```sql
   dataSource.name='Azure Event Hub'
   | count
   ```

2. **Check Query Syntax**
   - Run trigger query manually
   - Verify field names match data

3. **Review Time Settings**
   - Check evaluation frequency
   - Verify time range in trigger

4. **Check Detection Status**
   - Ensure detection is enabled
   - Verify no errors in detection logs

### Too Many Alerts

**Symptoms**: Alert fatigue from excessive notifications

**Solutions**:

1. **Increase Thresholds**
   - Raise count thresholds
   - Extend time windows

2. **Add Exclusions**
   - Exclude known good sources
   - Filter out service accounts

3. **Use Grouping**
   - Group alerts by user or source
   - Reduce notification frequency

4. **Adjust Renotify Period**
   - Increase `renotifyPeriodMinutes`
   - Prevent duplicate alerts

### Alert Delays

**Symptoms**: Alerts arrive later than expected

**Solutions**:

1. **Check Evaluation Frequency**
   - Reduce `evaluationFrequencyMinutes`
   - Balance with performance impact

2. **Optimize Query**
   - Simplify complex queries
   - Add efficient filters

3. **Review Data Ingestion**
   - Check for ingestion delays
   - Verify parser performance

### Query Errors

**Symptoms**: Detection shows error status

**Solutions**:

1. **Validate Syntax**
   - Check PowerQuery syntax
   - Verify function names

2. **Check Field Names**
   - Confirm fields exist in data
   - Check for typos

3. **Review Permissions**
   - Verify access to data sources
   - Check API permissions

## Best Practices

1. **Start Conservative**: Begin with higher thresholds and tune down
2. **Document Changes**: Track all modifications to detections
3. **Regular Review**: Periodically review alert effectiveness
4. **Test Thoroughly**: Always test in non-production first
5. **Monitor Performance**: Watch for query performance issues
6. **Maintain Context**: Keep MITRE mappings and descriptions current
7. **Version Control**: Track detection changes in git

## Related Documentation

- [Deployment Guide](deployment-guide.md)
- [Parser Deployment Guide](parser-deployment.md)
- [Dashboard Import Guide](dashboard-import.md)
