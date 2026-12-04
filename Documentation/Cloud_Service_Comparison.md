# Cloud Service Comparison & Platform Recommendation

**Project:** Industrial CNC Predictive Maintenance & Digital Twin Telemetry Hub  
**Competition:** CLOUDNEX — Round 1 Architecture Design  

---

## 1. AWS vs. Microsoft Azure Service Comparison

| Architectural Layer | Service Purpose | AWS Equivalent | Azure Equivalent | Reason for Selection | Cost Considerations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Edge Runtime** | Local telemetry collection, store-and-forward buffering, MQTT | **AWS IoT Greengrass** | **Azure IoT Edge** | Native offline SQLite/disk buffering and seamless X.509 cert rotation | Free core software; runs on existing industrial gateway hardware |
| **Cloud Ingestion** | Managed MQTT broker, device auth, rules routing | **AWS IoT Core** | **Azure IoT Hub** | Pay-per-message & connection; zero idle server cost; native Rules Engine | ~\$1.00 per million messages; scales from 10 to 100,000+ machines |
| **Event Streaming** | High-velocity real-time telemetry buffering & fan-out | **Amazon Kinesis Data Streams (On-Demand)** | **Azure Event Hubs** | Automatic shard scaling without manual capacity planning | On-Demand eliminates over-provisioning during off-shift hours |
| **Stream Processing** | Schema validation, transformation, anomaly triggers | **AWS Lambda** | **Azure Functions** | Sub-second serverless execution; 1M free requests/month | Zero cost when CNC machines are idle; pay-per-100ms execution |
| **Time-Series Storage** | High-throughput vibration, temp, power telemetry | **Amazon Timestream** | **Azure Data Explorer (ADX)** | Built-in memory-to-magnetic tiering; SQL query support; serverless | ADX requires minimum cluster compute; Timestream is pay-per-write/query |
| **Metadata & State** | Machine registry, thresholds, work order state | **Amazon DynamoDB (On-Demand)** | **Azure Cosmos DB** | Single-digit ms latency; Global Tables for multi-region DR | On-Demand pricing avoids provisioned RCU/WCU waste |
| **Cold Archive & Backup** | Long-term historical telemetry & ML training datasets | **Amazon S3 (Intelligent-Tiering)** | **Azure Blob Storage** | 99.999999999% (11 9s) durability; automated lifecycle to Glacier | ~\$0.023/GB/mo Standard, dropping to \$0.0036/GB/mo in Glacier |
| **Predictive Maintenance** | Failure risk scoring, Remaining Useful Life (RUL) | **Amazon SageMaker Serverless Inference** | **Azure Machine Learning** | Pay-per-inference-second; no 24/7 GPU/CPU endpoint billing | Eliminates \$100+/mo always-on endpoint costs |
| **Digital Twin** | Virtual CNC representation, real-time health sync | **AWS IoT TwinMaker** | **Azure Digital Twins** | Native integration with Timestream & Grafana; pay-per-entity | Low per-entity monthly fee; no dedicated twin server required |
| **Alerting & Workflow** | Maintenance alerts & automatic CMMS work orders | **Amazon EventBridge + SNS + Step Functions** | **Azure Event Grid + Logic Apps** | Decoupled event-driven orchestration with built-in retries & DLQ | Negligible cost (pennies per million events) |
| **Monitoring Dashboard** | Real-time OEE, health scores, & alert visualization | **Amazon Managed Grafana** | **Azure Managed Grafana** | Native Timestream & TwinMaker plugins; role-based access | Pay-per-active-editor/viewer; no self-hosted Grafana VM |

---

## 2. Primary Cloud Platform Recommendation: **Amazon Web Services (AWS)**

We recommend **AWS** as the single primary cloud platform for this implementation (using `us-east-1` as Primary and `us-west-2` as Secondary DR). No Azure services are mixed into the deployed architecture.

### Key Justification:
1. **True Serverless Cost Efficiency:** Amazon Timestream, AWS Lambda, DynamoDB On-Demand, and SageMaker Serverless Inference scale to **zero** during factory downtime (nights/weekends), whereas Azure Data Explorer and several Azure ML configurations require baseline always-on compute.
2. **Native Industrial IoT & Digital Twin Integration:** AWS IoT Greengrass → AWS IoT Core → Kinesis → Timestream → AWS IoT TwinMaker → Managed Grafana forms a tightly integrated, low-latency pipeline with minimal glue code.
3. **Simplified Multi-Region DR:** DynamoDB Global Tables and S3 Cross-Region Replication (CRR) provide automated, low-RPO data replication out of the box.
