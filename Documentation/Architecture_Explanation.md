# System Architecture Explanation

**Project:** Industrial CNC Predictive Maintenance & Digital Twin Telemetry Hub  
**Competition:** CLOUDNEX — Round 1 Architecture Design  
**Primary Cloud Platform:** Amazon Web Services (AWS)

---

## 1. End-to-End Architecture Layers

### A. Physical Layer (Factory Floor)
- **CNC Machines:** Multi-axis milling/turning centers generating mechanical and electrical operational signals.
- **Sensors:**
  - **Vibration Sensors (Accelerometers):** High-frequency sampling (e.g., 1–10 kHz) on spindle bearings and linear axes to detect imbalance, misalignment, or bearing wear.
  - **Temperature Sensors (RTD / Thermocouples):** Monitoring spindle housing, coolant, and motor windings for thermal drift.
  - **Power Monitoring Sensors (CT / Wattmeters):** Tracking 3-phase current, voltage, and power factor to detect tool wear or motor overload.

### B. Edge Layer (On-Premises)
- **AWS IoT Greengrass Edge Gateway:** Industrial PC/gateway aggregating sensor data via OPC-UA / Modbus TCP.
- **Local Buffering:** Embedded SQLite/disk store-and-forward queue retains telemetry during WAN/internet outages and replays it chronologically upon reconnection.
- **Secure Transmission:** Publishes compressed JSON/Protobuf payloads over **MQTT (TLS 1.3)** using mutual X.509 certificate authentication.

### C. Cloud Ingestion Layer
- **AWS IoT Core:** Managed MQTT message broker authenticating each gateway via X.509 certificates and least-privilege IoT Policies.
- **IoT Rules Engine:** Filters and routes valid telemetry topics (`cnc/+/telemetry`) directly into Amazon Kinesis Data Streams.

### D. Event Streaming Layer
- **Amazon Kinesis Data Streams (On-Demand):** High-velocity, partitioned event stream capable of ingesting thousands of events per second with 24-hour to 7-day replay retention.

### E. Processing Layer
- **AWS Lambda:** Stateless, event-driven functions triggered by Kinesis batches to:
  1. **Validate** JSON schema, timestamp bounds, and sensor ranges.
  2. **Transform & Enrich** payloads with machine metadata from DynamoDB.
  3. **Trigger** immediate threshold-based anomaly alerts or route invalid payloads to an **Amazon SQS Dead-Letter Queue (DLQ)**.

### F. Storage Layer
- **Amazon Timestream:** Purpose-built time-series database storing vibration, temperature, and power metrics with automatic memory-to-magnetic tiering.
- **Amazon DynamoDB:** NoSQL metadata store for CNC asset registry, maintenance thresholds, and work order state.
- **Amazon S3:** Durable object storage for raw historical telemetry, ML training datasets, and cross-region backups.

### G. Intelligence Layer
- **Amazon SageMaker (Serverless Inference):** Evaluates rolling time-window features (FFT vibration peaks, temperature gradients, power spikes) to compute **Machine Health Scores (0–100)** and **Failure Risk / Remaining Useful Life (RUL)**.

### H. Digital Twin Layer
- **AWS IoT TwinMaker:** Maintains a live virtual representation of each CNC machine, synchronizing real-time health scores, operating status (`Healthy`, `Warning`, `Critical`), and 3D/hierarchical component state.

### I. Application Layer
- **Amazon Managed Grafana:** Unified operational dashboard displaying live telemetry, Digital Twin status, and fleet-wide health.
- **Amazon EventBridge & SNS:** Routes critical health-score drops to maintenance teams via email/SMS/Slack.
- **Automatic Work Order Generation:** EventBridge triggers an **AWS Step Functions** workflow that creates a structured work order in DynamoDB and dispatches it via webhook/API to the factory's CMMS.

---

## 2. VPC & Security Architecture

- **Outside VPC (AWS Managed Services):** AWS IoT Core, Kinesis Data Streams, AWS Lambda, Timestream, DynamoDB, S3, SageMaker, and TwinMaker operate on AWS-managed endpoints secured by **IAM least-privilege roles**, **TLS 1.3 in transit**, and **AWS KMS encryption at rest**.
- **Inside VPC (`10.0.0.0/16`):**
  - **Public Subnet (`10.0.1.0/24`):** Application Load Balancer (ALB) and NAT Gateway (for controlled outbound CMMS integration).
  - **Private Subnet (`10.0.2.0/24`):** Private integration connectors and internal services, protected by **Security Groups** (inbound HTTPS 443 only from VPC CIDR).
  - **Private Communication:** **VPC Interface Endpoints (AWS PrivateLink)** for Kinesis, SageMaker, TwinMaker, and SNS, plus **VPC Gateway Endpoints** for S3 and DynamoDB ensure internal traffic never traverses the public internet.

---

## 3. Fault Tolerance & Reliability

| Failure Scenario | Mitigation & Recovery Mechanism |
| :--- | :--- |
| **Sensor Disconnection** | Edge gateway detects missing heartbeats, flags `Sensor_Offline` status, and alerts operators without crashing the pipeline. |
| **Network Interruption** | AWS IoT Greengrass buffers telemetry locally on disk (store-and-forward) and automatically replays queued messages upon reconnect. |
| **Cloud Service Failure** | Kinesis Data Streams retains unconsumed records for up to 7 days; Lambda retries with exponential backoff. |
| **Processing Failure** | Malformed or poison-pill messages are routed to **Amazon SQS DLQ** after 3 retries, triggering a CloudWatch Alarm for inspection. |
| **Database Unavailability** | Timestream and DynamoDB are multi-AZ by default; transient write failures are retried by Lambda/Kinesis checkpoints. |
| **Regional Outage** | Route 53 health checks detect primary region failure and fail over to the secondary DR region (`us-west-2`). |
| **Message Loss Prevention** | End-to-end QoS 1 MQTT delivery + Greengrass local disk persistence + Kinesis shard checkpoints + SQS DLQ guarantee zero silent data loss. |
