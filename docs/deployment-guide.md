# AI-SIEM Deployment Guide

This comprehensive guide covers deployment procedures for all content types in the AI-SIEM repository, including parsers, dashboards, detections, workflows, pipelines, and monitors.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Parser Deployment](#parser-deployment)
4. [Dashboard Deployment](#dashboard-deployment)
5. [Detection Deployment](#detection-deployment)
6. [Workflow Deployment](#workflow-deployment)
7. [Pipeline Deployment](#pipeline-deployment)
8. [Monitor Deployment](#monitor-deployment)
9. [Troubleshooting](#troubleshooting)

## Overview

The AI-SIEM repository contains production-ready configurations for the SentinelOne Singularity Platform. Each component type has specific deployment requirements and procedures.

### Component Summary

| Component Type | Count | Location | File Format |
|---------------|-------|----------|-------------|
| Parsers | 165 | `parsers/` | `.conf` + `metadata.yaml` |
| Dashboards | 79 | `dashboards/` | `.conf` + `metadata.yaml` |
| Detections | 8 | `detections/` | `.conf` + `metadata.yaml` |
| Workflows | 3 | `workflows/` | `.json` + `metadata.yaml` |
| Pipelines | 5 | `pipelines/` | `.json` + `metadata.yaml` |
| Monitors | 3 | `monitors/` | `.py` + `metadata.yaml` |

## Prerequisites

Before deploying any components, ensure you have:

1. **SentinelOne Singularity Platform Access**
   - Active SentinelOne AI SIEM subscription
   - Appropriate user permissions (Admin or Content Manager role)
   - API access credentials (for programmatic deployment)

2. **Required Products** (varies by component)
   - AI SIEM (required for all components)
   - Singularity Response (required for workflows)
   - HyperAutomation (required for advanced workflows)

3. **Network Requirements**
   - Access to SentinelOne console (https://console.sentinelone.net or regional endpoint)
   - For pipelines: Access to Observo platform
   - For monitors: Access to Dataset Agent installation

4. **Credentials**
   - SentinelOne HEC Token (for data ingestion)
   - API keys for third-party integrations (varies by component)

## Parser Deployment

Parsers transform raw log data into structured fields for analysis. See [Parser Deployment Guide](parser-deployment.md) for detailed instructions.

### Quick Start

1. Navigate to `parsers/community/` or `parsers/sentinelone/` directory
2. Select the parser matching your data source
3. Review the `metadata.yaml` for requirements and dependencies
4. Import the `.conf` file into your SentinelOne console

### Parser Categories

- **Community Parsers** (`parsers/community/`): 148 community-contributed parsers
- **SentinelOne Parsers** (`parsers/sentinelone/`): 17 official marketplace parsers

### Deployment Methods

1. **Console Import**: Upload `.conf` file through the SentinelOne web console
2. **API Deployment**: Use the SentinelOne API for programmatic deployment
3. **Dataset Agent**: Deploy parsers directly to the Dataset Agent for on-premise sources

## Dashboard Deployment

Dashboards provide visualizations for security data analysis. See [Dashboard Import Guide](dashboard-import.md) for detailed instructions.

### Quick Start

1. Navigate to `dashboards/community/` directory
2. Select the dashboard matching your use case
3. Review the `metadata.yaml` for data dependencies
4. Import the `.conf` file into your SentinelOne console

### Dashboard Categories

Dashboards are organized by data source and use case:

- **Cloud Security**: AWS CloudTrail, Azure AD, Okta
- **Network Security**: Firewall logs, VPN, DNS
- **Endpoint Security**: Windows events, EDR data
- **Operational**: Log volume, system metrics

### Dependency Management

Before importing a dashboard, ensure:

1. Required data sources are configured and ingesting data
2. Required parsers are deployed and active
3. Required fields are being extracted (check `metadata.yaml`)

## Detection Deployment

Detection rules identify security threats and anomalies. See [Detection Activation Guide](detection-activation.md) for detailed instructions.

### Quick Start

1. Navigate to `detections/community/` directory
2. Select the detection matching your security use case
3. Review the `metadata.yaml` for MITRE mappings and severity
4. Import the `.conf` file into your SentinelOne console
5. Configure alert destinations and thresholds

### Detection Types

- **PowerQuery**: SQL-like queries for complex detection logic
- **STAR Rules**: Correlation rules for multi-event detection
- **Watchlist Alerts**: List-based matching for known indicators

### Alert Configuration

Each detection includes configurable parameters:

- `gracePeriodMinutes`: Time before alert triggers
- `renotifyPeriodMinutes`: Interval between repeated alerts
- `evaluationFrequencyMinutes`: How often the rule runs

## Workflow Deployment

Workflows automate security response actions. These require Singularity Response or HyperAutomation.

### Quick Start

1. Navigate to `workflows/community/` directory
2. Select the workflow matching your automation needs
3. Review the `metadata.yaml` for integration dependencies
4. Import the `.json` file into your SentinelOne console
5. Configure integration connections and credentials

### Workflow Categories

- **Entra ID**: Azure AD/Entra ID enrichment and response
- **M365**: Microsoft 365 user management
- **Abnormal Security**: Email threat intelligence integration

### Human-in-the-Loop

Some workflows require manual approval for critical actions:

- Check `human_in_the_loop` field in `metadata.yaml`
- Configure approval workflows for sensitive operations
- Set up notification channels for pending approvals

## Pipeline Deployment

Pipelines orchestrate data collection from external sources via the Observo platform.

### Quick Start

1. Navigate to `pipelines/community/` directory
2. Select the pipeline matching your data source
3. Review the `metadata.yaml` for credential requirements
4. Import the `.json` file into your Observo instance
5. Configure authentication and destination settings

### Available Pipelines

1. **AWS S3 CloudTrail**: Ingest CloudTrail logs from S3
2. **Cisco Duo**: Collect authentication and admin logs
3. **Netskope**: Ingest security alerts
4. **Okta**: Collect identity and access logs
5. **ProofPoint**: Ingest email security logs

### Configuration Requirements

All pipelines require:

- **SentinelOne HEC Token**: For data ingestion
- **Endpoint URL**: Regional SentinelOne endpoint
- **Source Credentials**: API keys for the data source

## Monitor Deployment

Monitors are Python scripts for the Dataset Agent that provide specialized data collection.

### Quick Start

1. Copy monitor files to Dataset Agent directory:
   ```bash
   cp monitors/*.py /usr/share/scalyr-agent-2/py/scalyr_agent/builtin_monitors/
   ```

2. Configure the agent in `/etc/scalyr-agent-2/agent.log`

3. Restart the Dataset Agent:
   ```bash
   scalyr-agent-2 restart
   ```

### Available Monitors

- **log_gen.py**: Generate test logs for various vendor formats
- **maxmind.py**: MaxMind GeoIP enrichment for IP addresses
- **powerquerymonitor.py**: PowerQuery monitoring capabilities

## Troubleshooting

### Common Issues

#### Parser Not Matching Logs

1. Verify log format matches parser expectations
2. Check timestamp format configuration
3. Review regex patterns in parser configuration
4. Test with sample logs from `tests/fixtures/`

#### Dashboard Shows No Data

1. Verify data source is ingesting data
2. Check `dataSource.name` filter matches your data
3. Ensure required fields are being extracted
4. Verify time range includes data

#### Detection Not Triggering

1. Check evaluation frequency settings
2. Verify trigger conditions match your data
3. Review grace period configuration
4. Test query manually in PowerQuery console

#### Workflow Execution Fails

1. Verify integration connections are configured
2. Check API credentials are valid
3. Review workflow logs for error details
4. Ensure required products are licensed

### Getting Help

- Open an issue in the GitHub repository
- Review existing documentation in the README
- Check the SentinelOne documentation portal
- Contact SentinelOne support for platform issues

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-07 | Initial deployment guide |
