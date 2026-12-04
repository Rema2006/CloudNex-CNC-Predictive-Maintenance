# Cost Optimization & Disaster Recovery Strategy

**Project:** Industrial CNC Predictive Maintenance & Digital Twin Telemetry Hub  
**Competition:** CLOUDNEX — Round 1 Architecture Design  

---

## 1. Cost Optimization Under Strict Budget Constraints

To keep operational costs minimal while maintaining industrial-grade reliability, the architecture eliminates always-on infrastructure in favor of **consumption-based serverless services**:

1. **Serverless Compute & Ingestion:**
   - **AWS Lambda** and **AWS IoT Core** bill strictly per event/message. During non-working shifts, weekends, or factory holidays, compute cost drops to **\$0**.
   - **Amazon Kinesis Data Streams (On-Demand)** automatically scales shards up during peak production and down during idle periods, avoiding over-provisioned shard charges.
2. **Right-Sized Storage & Lifecycle Policies:**
   - **Amazon Timestream:** Hot memory store retention is capped at **24 hours** (for real-time dashboards), automatically tiering to low-cost magnetic storage for **90 days**.
   - **Amazon S3 Lifecycle Policy:** Raw telemetry older than **90 days** transitions from S3 Standard to **S3 Glacier Instant Retrieval**, and after **1 year** to **S3 Glacier Deep Archive** (\$0.00099/GB/month).
3. **On-Demand Database & ML Inference:**
   - **Amazon DynamoDB (On-Demand)** avoids paying for idle Read/Write Capacity Units (RCUs/WCUs).
   - **Amazon SageMaker Serverless Inference** replaces 24/7 GPU/CPU instances, billing only for milliseconds of actual inference execution.
4. **Cost-Effective Disaster Recovery:**
   - Instead of an expensive Active-Active multi-region deployment (which doubles compute and database costs), we use a **Pilot Light** strategy in `us-west-2`.

---

## 2. Multi-Region Disaster Recovery (DR) Architecture

- **Primary Region:** `us-east-1` (N. Virginia) — Handles 100% of normal production traffic.
- **Secondary DR Region:** `us-west-2` (Oregon) — Maintains replicated data and pre-provisioned serverless/IaC definitions.

### Data Replication & Backup Strategy
- **Amazon DynamoDB Global Tables:** Asynchronous, multi-region replication of machine metadata, health thresholds, and work order state (RPO < 1 second).
- **Amazon S3 Cross-Region Replication (CRR):** Automatically replicates raw telemetry archives, ML model artifacts, and TwinMaker scene configs to `us-west-2` (RPO < 5 minutes).
- **Infrastructure as Code (IaC):** AWS CloudFormation / Terraform templates keep `us-west-2` Lambda, Kinesis, and Timestream definitions ready for instant activation.

### Failover & Recovery Procedure
- **Target Metrics:** **RPO < 5 minutes** | **RTO < 15 minutes**.
- **Detection:** **Amazon Route 53** health checks continuously monitor primary region API/ingestion endpoints.
- **Failover:** Upon primary region outage, Route 53 automatically updates DNS to point edge gateways and dashboards to `us-west-2`. Edge gateways (Greengrass) reconnect using their X.509 certificates and flush locally buffered telemetry.
- **Failback:** Once `us-east-1` recovers, S3/DynamoDB data is synchronized back, and Route 53 restores primary routing.
