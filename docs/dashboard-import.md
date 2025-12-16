# Dashboard Import Guide

This guide provides detailed instructions for importing dashboards from the AI-SIEM repository into the SentinelOne Singularity Platform, including dependency management and best practices.

## Table of Contents

1. [Overview](#overview)
2. [Dashboard Structure](#dashboard-structure)
3. [Pre-Import Checklist](#pre-import-checklist)
4. [Import Procedures](#import-procedures)
5. [Dependency Management](#dependency-management)
6. [Customization](#customization)
7. [Troubleshooting](#troubleshooting)

## Overview

Dashboards provide visual representations of security data, enabling analysts to monitor, investigate, and respond to security events effectively. The AI-SIEM repository contains 79 pre-built dashboards covering various security use cases.

### Dashboard Categories

Dashboards are organized by data source and use case:

| Category | Examples | Use Cases |
|----------|----------|-----------|
| Cloud Security | AWS CloudTrail, Azure AD, Okta | Cloud activity monitoring, identity analytics |
| Network Security | Firewall, VPN, DNS | Network traffic analysis, threat detection |
| Endpoint Security | Windows Events, EDR | Endpoint monitoring, incident investigation |
| Operational | Log Volume, System Metrics | Capacity planning, health monitoring |

## Dashboard Structure

Each dashboard directory contains:

```
dashboard-name-latest/
├── dashboard-name.conf   # Dashboard configuration (JSON)
└── metadata.yaml         # Dashboard metadata and dependencies
```

### Dashboard Configuration File (.conf)

The `.conf` file contains the dashboard definition in JSON format:

```json
{
  "graphs": [
    {
      "graphStyle": "line",
      "query": "dataSource.name='CloudTrail' | group count() by timestamp=timebucket()",
      "title": "Event Volume Over Time",
      "layout": {
        "h": 10,
        "w": 30,
        "x": 0,
        "y": 0
      }
    }
  ],
  "description": "Dashboard description"
}
```

### Metadata File (metadata.yaml)

The `metadata.yaml` file describes dashboard requirements:

```yaml
metadata_details:
  data_dependencies: "dataSource.name='CloudTrail' dataSource.category='security'"
  required_fields: "api.service.name, cloud.region, activity_name"
  description: "Provides analysis of AWS CloudTrail events"
  usecase_type: "Security"
  usecase_action: "Dashboard"
  tags: "aws, cloudtrail, cloud-security"
  version: "latest"
```

## Pre-Import Checklist

Before importing a dashboard, verify the following:

### 1. Data Source Availability

Check that required data sources are configured and ingesting data:

```sql
-- Verify data source exists
dataSource.name='CloudTrail'
| group count() by dataSource.name
| limit 10
```

### 2. Required Fields

Verify that required fields are being extracted:

```sql
-- Check for required fields
dataSource.name='CloudTrail'
| columns api.service.name, cloud.region, activity_name
| limit 10
```

### 3. Parser Configuration

Ensure the appropriate parser is deployed and active:

1. Navigate to Settings > Data Management > Parsers
2. Verify the parser for your data source is enabled
3. Check parser is matching incoming logs

### 4. Time Range

Confirm data exists within the dashboard's default time range:

```sql
-- Check data availability
dataSource.name='CloudTrail'
| group count() by timestamp=timebucket('1h')
| sort timestamp
| limit 24
```

## Import Procedures

### Method 1: Console Import (Recommended)

1. **Access the SentinelOne Console**
   - Navigate to your SentinelOne console URL
   - Log in with appropriate credentials

2. **Navigate to Dashboard Management**
   - Go to Dashboards section
   - Click "Create Dashboard" or "Import"

3. **Upload Dashboard Configuration**
   - Select the `.conf` file from the repository
   - Review the dashboard preview
   - Verify all graphs render correctly

4. **Configure Dashboard Settings**
   - Set dashboard name and description
   - Configure access permissions
   - Set default time range

5. **Save and Activate**
   - Click "Save" to create the dashboard
   - Add to favorites for quick access

### Method 2: API Import

For automated or bulk imports:

```python
import requests
import json

# Read dashboard configuration
with open('dashboards/community/aws-cloud-trail-01/aws-cloudTrail-trends.conf', 'r') as f:
    dashboard_config = json.load(f)

# API endpoint
api_url = "https://api.sentinelone.net/web/api/v2.1/dashboards"

headers = {
    "Authorization": f"ApiToken {api_token}",
    "Content-Type": "application/json"
}

payload = {
    "data": {
        "name": "AWS CloudTrail Trends",
        "config": dashboard_config,
        "description": "AWS CloudTrail analysis dashboard"
    }
}

response = requests.post(api_url, headers=headers, json=payload)
print(response.json())
```

### Method 3: Copy and Paste

For quick testing:

1. Open the `.conf` file in a text editor
2. Copy the JSON content
3. In the SentinelOne console, create a new dashboard
4. Use the JSON editor to paste the configuration
5. Save the dashboard

## Dependency Management

### Understanding Dependencies

Dashboards depend on:

1. **Data Sources**: The `dataSource.name` values used in queries
2. **Fields**: Specific fields referenced in queries and visualizations
3. **Parsers**: Parser configurations that extract required fields
4. **Time Functions**: PowerQuery functions used in queries

### Dependency Resolution

#### Step 1: Identify Dependencies

Review the `metadata.yaml` file:

```yaml
metadata_details:
  data_dependencies: "dataSource.name='CloudTrail' dataSource.category='security'"
  required_fields: "api.service.name, cloud.region, activity_name, unmapped.requestParameters.roleName"
```

#### Step 2: Verify Data Sources

Check each data source is available:

```sql
-- List available data sources
| group count() by dataSource.name
| sort -count
| limit 50
```

#### Step 3: Deploy Missing Parsers

If required data sources are missing:

1. Identify the appropriate parser from `parsers/` directory
2. Follow the [Parser Deployment Guide](parser-deployment.md)
3. Verify data is being ingested correctly

#### Step 4: Verify Field Extraction

Confirm all required fields are populated:

```sql
dataSource.name='CloudTrail'
| columns api.service.name, cloud.region, activity_name
| filter api.service.name != null
| limit 10
```

### Cross-Dashboard Dependencies

Some dashboards reference other dashboards via links:

```json
{
  "linkConfig": {
    "template": "/dashboards/AWS-CloudTrail-Services?filter=api.service.name='{{COLUMN_NAME}}'"
  }
}
```

Ensure linked dashboards are also imported.

## Customization

### Modifying Queries

Update queries to match your environment:

```json
{
  "query": "dataSource.name='CloudTrail' cloud.region='us-east-1' | group count() by api.service.name"
}
```

### Adjusting Layouts

Modify graph positions and sizes:

```json
{
  "layout": {
    "h": 15,    // Height in grid units
    "w": 40,    // Width in grid units
    "x": 0,     // X position
    "y": 0      // Y position
  }
}
```

### Adding Filters

Add default filters to dashboards:

```json
{
  "filters": [
    {
      "field": "cloud.region",
      "values": ["us-east-1", "us-west-2"]
    }
  ]
}
```

### Customizing Time Ranges

Set default time ranges:

```json
{
  "defaultTimeRange": "24h",
  "allowedTimeRanges": ["1h", "4h", "24h", "7d", "30d"]
}
```

## Troubleshooting

### Dashboard Shows No Data

**Symptoms**: Graphs display "No data" or are empty

**Solutions**:

1. **Verify Data Source**
   ```sql
   dataSource.name='CloudTrail' | count
   ```

2. **Check Time Range**
   - Expand the time range
   - Verify data exists in the selected period

3. **Validate Query Syntax**
   - Copy the query to PowerQuery console
   - Test and debug individually

4. **Check Field Names**
   - Verify field names match your data
   - Check for case sensitivity issues

### Query Errors

**Symptoms**: Error messages in graph panels

**Solutions**:

1. **Syntax Errors**
   - Review PowerQuery syntax
   - Check for missing pipes or operators

2. **Function Errors**
   - Verify function names are correct
   - Check function parameters

3. **Field Not Found**
   - Verify field exists in your data
   - Check parser configuration

### Performance Issues

**Symptoms**: Dashboard loads slowly or times out

**Solutions**:

1. **Optimize Queries**
   - Add filters to reduce data volume
   - Use appropriate time ranges
   - Limit result sets

2. **Reduce Graph Count**
   - Remove unnecessary visualizations
   - Consolidate similar graphs

3. **Use Efficient Functions**
   - Prefer `estimate_distinct()` over `count(distinct)`
   - Use `timebucket()` for time-series data

### Layout Issues

**Symptoms**: Graphs overlap or display incorrectly

**Solutions**:

1. **Check Layout Values**
   - Verify x, y, w, h values don't overlap
   - Ensure values are within grid bounds

2. **Reset Layout**
   - Use the dashboard editor to rearrange
   - Save the corrected layout

## Best Practices

1. **Test Before Production**: Import to a test environment first
2. **Document Customizations**: Track changes made to imported dashboards
3. **Version Control**: Keep dashboard configurations in git
4. **Regular Updates**: Check for updated versions in the repository
5. **Access Control**: Set appropriate permissions for sensitive dashboards
6. **Naming Conventions**: Use consistent naming for easy discovery

## Related Documentation

- [Deployment Guide](deployment-guide.md)
- [Parser Deployment Guide](parser-deployment.md)
- [Detection Activation Guide](detection-activation.md)
