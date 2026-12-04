"""
CloudNex Round 1 — Programmatic Architecture Diagram & Animation Generator
Project: Industrial CNC Predictive Maintenance & Digital Twin Telemetry Hub
Generates 1920x1080 static PNGs and multi-frame animated GIFs using Pillow (PIL).
"""

import math
import os
from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# Configuration & Theme
# ==============================================================================
WIDTH, HEIGHT = 1920, 1080
BASE_DIR = Path(__file__).resolve().parent
ANIM_DIR = BASE_DIR / "Animated_GIFs"
STATIC_DIR = BASE_DIR / "Static_Diagrams"

BG_DARK = (11, 17, 32)          # #0B1120 Deep Navy
CARD_BG = (22, 33, 56)          # #162138 Slate Card
TEXT_WHITE = (248, 250, 252)    # #F8FAFC
TEXT_MUTED = (148, 163, 184)    # #94A3B8

C_BLUE   = (59, 130, 246)
C_CYAN   = (6, 182, 212)
C_TEAL   = (20, 184, 166)
C_AMBER  = (245, 158, 11)
C_PURPLE = (139, 92, 246)
C_GREEN  = (34, 197, 94)
C_INDIGO = (99, 102, 241)
C_RED    = (239, 68, 68)
C_SLATE  = (100, 116, 139)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Load Segoe UI or fallback to default font."""
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_TITLE = load_font(34, bold=True)
FONT_SUB   = load_font(18, bold=False)
FONT_LAYER = load_font(18, bold=True)
FONT_NODE  = load_font(17, bold=True)
FONT_DESC  = load_font(14, bold=False)
FONT_LABEL = load_font(13, bold=True)
FONT_BANNER = load_font(20, bold=True)


# ==============================================================================
# Reusable Drawing Primitives
# ==============================================================================
def new_canvas(title: str, subtitle: str) -> Image.Image:
    """Create a 1920x1080 dark-navy canvas with header."""
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_DARK)
    draw = ImageDraw.Draw(img)
    draw.text((48, 26), title, font=FONT_TITLE, fill=TEXT_WHITE)
    draw.text((50, 70), subtitle, font=FONT_SUB, fill=TEXT_MUTED)
    draw.line([(48, 102), (WIDTH - 48, 102)], fill=(30, 41, 59), width=2)
    return img


def draw_boundary(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    label: str,
    color: Tuple[int, int, int],
    dashed: bool = False,
    fill_tint: Optional[Tuple[int, int, int]] = None,
) -> None:
    """Draw a labeled architectural boundary (VPC, Region, Subnet, Layer)."""
    if fill_tint:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=fill_tint)
    if dashed:
        # Draw dashed border
        dash_len, gap_len = 12, 8
        for px in range(x, x + w, dash_len + gap_len):
            draw.line([(px, y), (min(px + dash_len, x + w), y)], fill=color, width=2)
            draw.line([(px, y + h), (min(px + dash_len, x + w), y + h)], fill=color, width=2)
        for py in range(y, y + h, dash_len + gap_len):
            draw.line([(x, py), (x, min(py + dash_len, y + h))], fill=color, width=2)
            draw.line([(x + w, py), (x + w, min(py + dash_len, y + h))], fill=color, width=2)
    else:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=14, outline=color, width=2)
    draw.text((x + 16, y + 10), label, font=FONT_LAYER, fill=color)


def draw_component(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    subtitle: str,
    color: Tuple[int, int, int],
    icon_tag: str = "AWS",
    active: bool = False,
) -> None:
    """Draw a cloud service component card with vector badge and optional highlight."""
    outline_w = 4 if active else 2
    bg = (30, 46, 78) if active else CARD_BG
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=bg, outline=color, width=outline_w)

    # Left accent bar
    draw.rounded_rectangle([x + 2, y + 6, x + 9, y + h - 6], radius=3, fill=color)

    # Vector-style icon badge
    bx, by, bw, bh = x + 18, y + 14, 44, 24
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=color)
    draw.text((bx + 6, by + 4), icon_tag[:4], font=FONT_LABEL, fill=BG_DARK)

    # Title & subtitle
    draw.text((x + 70, y + 14), title, font=FONT_NODE, fill=TEXT_WHITE)
    if subtitle:
        draw.multiline_text((x + 18, y + 46), subtitle, font=FONT_DESC, fill=TEXT_MUTED, spacing=3)


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    color: Tuple[int, int, int],
    label: str = "",
    dashed: bool = False,
    active: bool = False,
) -> None:
    """Draw a directed arrow with optional label and active glow."""
    width = 4 if active else 2
    x1, y1 = p1
    x2, y2 = p2
    if dashed:
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / 16))
        for i in range(0, steps, 2):
            t1 = i / steps
            t2 = min((i + 1) / steps, 1.0)
            draw.line(
                [(x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1),
                 (x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2)],
                fill=color,
                width=width,
            )
    else:
        draw.line([p1, p2], fill=color, width=width)

    # Arrowhead
    angle = math.atan2(y2 - y1, x2 - x1)
    head_len = 12
    a1 = angle + math.pi * 0.82
    a2 = angle - math.pi * 0.82
    draw.polygon(
        [
            (x2, y2),
            (x2 + head_len * math.cos(a1), y2 + head_len * math.sin(a1)),
            (x2 + head_len * math.cos(a2), y2 + head_len * math.sin(a2)),
        ],
        fill=color,
    )

    if label:
        mx, my = (x1 + x2) // 2 - 28, (y1 + y2) // 2 - 20
        draw.text((mx, my), label, font=FONT_LABEL, fill=color)


def draw_packet(draw: ImageDraw.ImageDraw, pos: Tuple[float, float], color: Tuple[int, int, int]) -> None:
    """Draw a glowing animated data packet."""
    px, py = int(pos[0]), int(pos[1])
    draw.ellipse([px - 11, py - 11, px + 11, py + 11], fill=color, outline=TEXT_WHITE, width=2)


def draw_banner(draw: ImageDraw.ImageDraw, text: str, color: Tuple[int, int, int]) -> None:
    """Draw bottom status banner for animation steps."""
    draw.rounded_rectangle([48, HEIGHT - 68, WIDTH - 48, HEIGHT - 18], radius=10, fill=color)
    draw.text((70, HEIGHT - 55), text, font=FONT_BANNER, fill=TEXT_WHITE)


def lerp(p1: Tuple[int, int], p2: Tuple[int, int], t: float) -> Tuple[float, float]:
    return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)


def save_gif_and_png(frames: List[Image.Image], static_idx: int, name: str, duration_ms: int = 180) -> None:
    """Save static PNG and multi-frame looping GIF."""
    ANIM_DIR.mkdir(parents=True, exist_ok=True)
    STATIC_DIR.mkdir(parents=True, exist_ok=True)

    static_path = STATIC_DIR / f"{name}.png"
    gif_path = ANIM_DIR / f"{name}.gif"

    frames[static_idx].save(static_path, format="PNG")
    frames[0].save(
        gif_path,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=False,
    )


# ==============================================================================
# 1. Main System Architecture
# ==============================================================================
def generate_main_system_architecture() -> None:
    steps = [
        ("Step 1/10: CNC Machines & Sensors collect Vibration, Temperature & Power", 0, C_SLATE, (480, 225), (540, 225)),
        ("Step 2/10: Edge Gateway buffers & sends telemetry via MQTT (TLS 1.3)", 1, C_AMBER, (880, 225), (940, 225)),
        ("Step 3/10: AWS IoT Core authenticates devices & routes via Rules Engine", 2, C_TEAL, (1280, 225), (1340, 225)),
        ("Step 4/10: Amazon Kinesis Data Streams ingests high-velocity telemetry", 3, C_PURPLE, (1590, 320), (1590, 410)),
        ("Step 5/10: AWS Lambda validates schema, enriches & checks thresholds", 4, C_BLUE, (1340, 505), (1280, 505)),
        ("Step 6/10: Telemetry written to Timestream, DynamoDB & Amazon S3", 5, C_GREEN, (880, 505), (820, 505)),
        ("Step 7/10: Amazon SageMaker runs predictive failure-risk analytics", 6, C_INDIGO, (420, 610), (420, 710)),
        ("Step 8/10: Digital Twin (IoT TwinMaker) syncs real-time machine health", 7, C_CYAN, (720, 815), (780, 815)),
        ("Step 9/10: EventBridge & SNS generate Alerts & CMMS Work Orders", 8, C_RED, (1180, 815), (1240, 815)),
        ("Step 10/10: Managed Grafana Dashboard displays live CNC health & status", 9, C_BLUE, (1520, 815), (1520, 815)),
    ]

    frames: List[Image.Image] = []
    for idx, (banner, active_id, b_color, p_start, p_end) in enumerate(steps):
        for sub in range(3):
            t = sub / 2.0
            img = new_canvas(
                "Industrial CNC Predictive Maintenance & Digital Twin Telemetry Hub",
                "Main System Architecture — AWS Serverless & Event-Driven Blueprint",
            )
            d = ImageDraw.Draw(img)

            # Row 1: Physical -> Edge -> IoT Core -> Kinesis
            draw_boundary(d, 48, 125, 430, 200, "A. Physical Layer (Factory)", C_SLATE)
            draw_component(d, 68, 170, 185, 135, "CNC Machines", "Spindle, Axis\nCoolant", C_SLATE, "CNC", active_id == 0)
            draw_component(d, 270, 170, 190, 135, "CNC Sensors", "Vibration, Temp\nPower (CT)", C_SLATE, "SENS", active_id == 0)

            draw_boundary(d, 540, 125, 340, 200, "B. Edge Layer", C_AMBER)
            draw_component(d, 560, 170, 300, 135, "IoT Greengrass", "Local SQLite Buffer\nMQTT over TLS 1.3", C_AMBER, "EDGE", active_id == 1)

            draw_boundary(d, 940, 125, 340, 200, "C. Cloud Ingestion", C_TEAL)
            draw_component(d, 960, 170, 300, 135, "AWS IoT Core", "X.509 Device Auth\nIoT Rules Engine", C_TEAL, "IOT", active_id == 2)

            draw_boundary(d, 1340, 125, 532, 200, "D. Event Streaming", C_PURPLE)
            draw_component(d, 1360, 170, 492, 135, "Amazon Kinesis Data Streams", "On-Demand High-Velocity Stream\n24h-7d Replay Retention", C_PURPLE, "KIN", active_id == 3)

            # Row 2: Storage <- Lambda
            draw_boundary(d, 940, 410, 340, 200, "E. Processing Layer", C_BLUE)
            draw_component(d, 960, 455, 300, 135, "AWS Lambda", "Schema Validation\nEnrichment & Triggers", C_BLUE, "LMB", active_id == 4)

            draw_boundary(d, 48, 410, 772, 200, "F. Storage Layer", C_GREEN)
            draw_component(d, 68, 455, 225, 135, "Amazon Timestream", "Time-Series DB\nHot + Magnetic", C_GREEN, "TSDB", active_id == 5)
            draw_component(d, 310, 455, 235, 135, "Amazon DynamoDB", "Asset Metadata\n& Work Orders", C_GREEN, "DDB", active_id == 5)
            draw_component(d, 562, 455, 235, 135, "Amazon S3", "Historical Archive\n& Glacier Backup", C_GREEN, "S3", active_id == 5)

            # Row 3: SageMaker -> Digital Twin -> Alerts -> Dashboard
            draw_boundary(d, 48, 710, 672, 210, "G. Intelligence Layer (AI/ML)", C_INDIGO)
            draw_component(d, 68, 755, 632, 145, "Amazon SageMaker Serverless Inference", "Predictive Maintenance, Anomaly Scoring & Remaining Useful Life (RUL)", C_INDIGO, "ML", active_id == 6)

            draw_boundary(d, 780, 710, 400, 210, "H. Digital Twin Layer", C_CYAN)
            draw_component(d, 800, 755, 360, 145, "AWS IoT TwinMaker", "Virtual CNC Health Sync\n& Real-Time Status", C_CYAN, "TWIN", active_id == 7)

            draw_boundary(d, 1240, 710, 632, 210, "I. Application Layer", C_BLUE)
            draw_component(d, 1260, 755, 290, 145, "EventBridge + SNS", "Maintenance Alerts &\nAuto Work Orders", C_RED, "ALRT", active_id == 8)
            draw_component(d, 1565, 755, 287, 145, "Managed Grafana", "Live CNC Monitoring\n& OEE Dashboard", C_BLUE, "DASH", active_id == 9)

            # Arrows
            draw_arrow(d, (478, 225), (540, 225), C_AMBER, "MQTT", active=active_id == 0)
            draw_arrow(d, (880, 225), (940, 225), C_TEAL, "TLS", active=active_id == 1)
            draw_arrow(d, (1280, 225), (1340, 225), C_PURPLE, "Route", active=active_id == 2)
            draw_arrow(d, (1590, 325), (1590, 505), C_PURPLE, "", active=active_id == 3)
            draw_arrow(d, (1590, 505), (1280, 505), C_BLUE, "Batch", active=active_id == 4)
            draw_arrow(d, (940, 505), (820, 505), C_GREEN, "Write", active=active_id == 5)
            draw_arrow(d, (420, 610), (420, 710), C_INDIGO, "Query", active=active_id == 6)
            draw_arrow(d, (720, 815), (780, 815), C_CYAN, "Sync", active=active_id == 7)
            draw_arrow(d, (1180, 790), (1260, 790), C_RED, "Alert", active=active_id == 8)
            draw_arrow(d, (1180, 865), (1565, 865), C_BLUE, "View", dashed=True, active=active_id == 9)

            draw_packet(d, lerp(p_start, p_end, t), b_color)
            draw_banner(d, banner, b_color)
            frames.append(img)

    save_gif_and_png(frames, 0, "Main_System_Architecture", duration_ms=260)


# ==============================================================================
# 2. Workflow Diagram
# ==============================================================================
def generate_workflow_diagram() -> None:
    steps = [
        ("1. Telemetry Collection: CNC Sensors -> Greengrass -> IoT Core", 0, C_TEAL, (280, 200), (620, 200)),
        ("2. Data Validation: Lambda checks schema & sensor bounds", 1, C_BLUE, (960, 200), (1300, 200)),
        ("3. Invalid Data Path: Quarantine malformed payload to SQS DLQ", 2, C_RED, (1450, 275), (1450, 380)),
        ("4. Predictive Analysis: Timestream + SageMaker evaluate failure risk", 3, C_INDIGO, (1100, 520), (760, 520)),
        ("5. Normal Condition: Health = HEALTHY -> Update TwinMaker & Dashboard", 4, C_GREEN, (500, 590), (260, 740)),
        ("6. Abnormal Condition: Failure Risk -> Alert (SNS) -> Auto Work Order", 5, C_RED, (650, 590), (1120, 740)),
    ]

    frames: List[Image.Image] = []
    for banner, active_id, b_color, p_start, p_end in steps:
        for sub in range(3):
            t = sub / 2.0
            img = new_canvas(
                "End-to-End Telemetry, Predictive Maintenance & Failure Workflow",
                "Normal Operations, Anomaly Escalation, and Invalid-Data Dead-Letter Queue",
            )
            d = ImageDraw.Draw(img)

            draw_component(d, 60, 140, 260, 120, "1. Telemetry Collect", "CNC Sensors ->\nGreengrass Gateway", C_TEAL, "EDGE", active_id == 0)
            draw_component(d, 400, 140, 260, 120, "2. Cloud Ingestion", "AWS IoT Core ->\nKinesis Data Streams", C_TEAL, "IOT", active_id == 0)
            draw_component(d, 740, 140, 260, 120, "3. Data Processing", "AWS Lambda\nParse & Enrich", C_BLUE, "LMB", active_id == 1)
            draw_component(d, 1080, 140, 320, 120, "4. Data Validation", "Valid Schema & Range?\n(Decision Gate)", C_BLUE, "CHK", active_id == 1)

            draw_component(d, 1460, 360, 360, 120, "Invalid Data Handling", "Amazon SQS Dead-Letter Queue\n+ CloudWatch Alarm", C_RED, "DLQ", active_id == 2)

            draw_component(d, 1080, 460, 300, 120, "5. Storage Layer", "Timestream, DynamoDB\n& Amazon S3", C_GREEN, "DB", active_id == 3)
            draw_component(d, 640, 460, 340, 120, "6. Predictive Analysis", "Amazon SageMaker\nFailure-Risk & RUL", C_INDIGO, "ML", active_id == 3)

            draw_component(d, 60, 740, 440, 140, "7a. Normal Machine Condition", "Digital Twin: HEALTHY\nUpdate Grafana Dashboard", C_GREEN, "OK", active_id == 4)
            draw_component(d, 620, 740, 380, 140, "7b. Abnormal Condition", "Failure Risk Detected\nDigital Twin: CRITICAL", C_RED, "RISK", active_id == 5)
            draw_component(d, 1080, 740, 340, 140, "8. Maintenance Alert", "EventBridge + Amazon SNS\nNotify Engineers", C_AMBER, "SNS", active_id == 5)
            draw_component(d, 1480, 740, 380, 140, "9. Auto Work Order", "Step Functions -> CMMS\nAssign Technician", C_BLUE, "WO", active_id == 5)

            draw_arrow(d, (320, 200), (400, 200), C_TEAL)
            draw_arrow(d, (660, 200), (740, 200), C_BLUE)
            draw_arrow(d, (1000, 200), (1080, 200), C_BLUE)
            draw_arrow(d, (1400, 200), (1640, 360), C_RED, "Invalid", dashed=True)
            draw_arrow(d, (1240, 260), (1240, 460), C_GREEN, "Valid")
            draw_arrow(d, (1080, 520), (980, 520), C_INDIGO)
            draw_arrow(d, (640, 550), (280, 740), C_GREEN, "Normal")
            draw_arrow(d, (810, 580), (810, 740), C_RED, "Abnormal")
            draw_arrow(d, (1000, 810), (1080, 810), C_AMBER)
            draw_arrow(d, (1420, 810), (1480, 810), C_BLUE)

            draw_packet(d, lerp(p_start, p_end, t), b_color)
            draw_banner(d, banner, b_color)
            frames.append(img)

    save_gif_and_png(frames, 0, "Workflow_Diagram", duration_ms=300)


# ==============================================================================
# 3. Multi-Region Architecture
# ==============================================================================
def generate_multi_region_architecture() -> None:
    steps = [
        ("Normal Operation: Route 53 routes telemetry to Active Primary Region (us-east-1)", 0, C_BLUE, (820, 210), (460, 270)),
        ("Data Replication: DynamoDB Global Tables & S3 Cross-Region Replication sync to us-west-2", 1, C_GREEN, (780, 540), (1140, 540)),
        ("Backup & Health Monitoring: Route 53 health checks monitor primary endpoints continuously", 2, C_TEAL, (960, 165), (960, 165)),
        ("Region Failure Detected: Primary Region (us-east-1) becomes unavailable", 3, C_RED, (460, 270), (460, 270)),
        ("Failover & Recovery: Route 53 fails over to Pilot-Light Secondary Region (us-west-2)", 4, C_AMBER, (1100, 210), (1460, 270)),
    ]

    frames: List[Image.Image] = []
    for banner, active_id, b_color, p_start, p_end in steps:
        for sub in range(3):
            t = sub / 2.0
            img = new_canvas(
                "Multi-Region High Availability & Disaster Recovery Architecture",
                "Active Primary (us-east-1) + Pilot-Light DR (us-west-2) — Replication & Automated Failover",
            )
            d = ImageDraw.Draw(img)

            draw_component(d, 680, 120, 560, 95, "Amazon Route 53 (DNS Failover & Health Checks)", "Monitors Primary Region Health | Automatic DNS Failover", C_PURPLE, "DNS", active_id in (0, 2, 4))

            p_color = C_RED if active_id == 3 else C_BLUE
            draw_boundary(d, 48, 260, 840, 680, "Primary AWS Region: us-east-1 (ACTIVE)", p_color)
            draw_component(d, 80, 320, 360, 120, "AWS IoT Core + Kinesis", "Active Telemetry Ingestion", p_color, "IOT", active_id == 0)
            draw_component(d, 480, 320, 370, 120, "AWS Lambda + Timestream", "Real-Time Processing & TSDB", p_color, "LMB", active_id == 0)
            draw_component(d, 80, 480, 360, 120, "Amazon DynamoDB", "Global Tables (Primary)", C_GREEN, "DDB", active_id == 1)
            draw_component(d, 480, 480, 370, 120, "Amazon S3 (Primary)", "Cross-Region Replication Source", C_GREEN, "S3", active_id == 1)
            draw_component(d, 80, 640, 770, 120, "SageMaker + IoT TwinMaker + Managed Grafana", "Active Predictive Analytics, Digital Twin & Dashboard", p_color, "APP", active_id == 0)

            s_color = C_AMBER if active_id == 4 else C_SLATE
            draw_boundary(d, 1032, 260, 840, 680, "Secondary AWS Region: us-west-2 (PILOT-LIGHT DR)", s_color, dashed=True)
            draw_component(d, 1064, 320, 360, 120, "AWS IoT Core (Standby)", "Ready for Failover Connections", s_color, "IOT", active_id == 4)
            draw_component(d, 1464, 320, 370, 120, "Lambda + Timestream (IaC)", "Pre-provisioned Serverless", s_color, "LMB", active_id == 4)
            draw_component(d, 1064, 480, 360, 120, "Amazon DynamoDB", "Global Tables (Replica)", C_GREEN, "DDB", active_id == 1)
            draw_component(d, 1464, 480, 370, 120, "Amazon S3 (DR Backup)", "CRR Target & Automated Backups", C_GREEN, "S3", active_id == 1)
            draw_component(d, 1064, 640, 770, 120, "SageMaker + TwinMaker (Pilot-Light Standby)", "Activated Automatically Upon Failover", s_color, "DR", active_id == 4)

            draw_arrow(d, (820, 215), (460, 260), C_BLUE, "Primary")
            draw_arrow(d, (1100, 215), (1460, 260), C_AMBER, "Failover", dashed=True)
            draw_arrow(d, (850, 540), (1064, 540), C_GREEN, "Replication", dashed=True)

            draw_packet(d, lerp(p_start, p_end, t), b_color)
            draw_banner(d, banner, b_color)
            frames.append(img)

    save_gif_and_png(frames, 0, "Multi_Region_Architecture", duration_ms=350)


# ==============================================================================
# 4. VPC Security Architecture
# ==============================================================================
def generate_vpc_security_architecture() -> None:
    steps = [
        ("1. Device Auth & TLS: Greengrass authenticates to AWS IoT Core via X.509 & TLS 1.3", 0, C_AMBER, (300, 285), (300, 330)),
        ("2. IAM & Encryption: Least-privilege IAM roles & KMS encryption at rest protect data", 1, C_PURPLE, (300, 550), (300, 620)),
        ("3. VPC Boundary & Subnets: Public Subnet (ALB/NAT) isolated from Private Subnet", 2, C_BLUE, (900, 340), (900, 580)),
        ("4. PrivateLink & Security Groups: Private Subnet reaches AWS services over AWS Backbone", 3, C_INDIGO, (720, 660), (540, 660)),
        ("5. Monitoring & Auditing: CloudWatch metrics & CloudTrail audit logs track all activity", 4, C_TEAL, (1500, 700), (1500, 700)),
    ]

    frames: List[Image.Image] = []
    for banner, active_id, b_color, p_start, p_end in steps:
        for sub in range(3):
            t = sub / 2.0
            img = new_canvas(
                "VPC & Zero-Trust Security Architecture (AWS)",
                "AWS Cloud Boundary, VPC Subnets, Security Groups, PrivateLink, KMS, CloudWatch & CloudTrail",
            )
            d = ImageDraw.Draw(img)

            draw_boundary(d, 36, 115, 1848, 845, "AWS Cloud Boundary", C_SLATE, dashed=True)

            # Outside VPC (Managed Services)
            draw_boundary(d, 60, 155, 500, 780, "Outside VPC (Edge & AWS Managed)", C_TEAL)
            draw_component(d, 80, 200, 460, 105, "IoT Greengrass Gateway", "X.509 Device Certificate Auth\nTLS 1.3 Encrypted Transport", C_AMBER, "EDGE", active_id == 0)
            draw_component(d, 80, 335, 460, 105, "AWS IoT Core", "Mutual TLS & IoT Policies", C_TEAL, "IOT", active_id == 0)
            draw_component(d, 80, 470, 460, 115, "Kinesis + Lambda + Timestream", "IAM Least-Privilege Roles\nAWS KMS Encryption at Rest", C_PURPLE, "KMS", active_id == 1)
            draw_component(d, 80, 615, 460, 115, "DynamoDB + S3 + SageMaker", "Server-Side KMS Encryption", C_GREEN, "DATA", active_id == 1)
            draw_component(d, 80, 760, 460, 145, "CloudWatch & CloudTrail", "Real-Time Security Monitoring\n& Immutable API Auditing", C_TEAL, "AUD", active_id == 4)

            # Inside VPC
            draw_boundary(d, 600, 155, 1250, 780, "VPC Boundary (10.0.0.0/16)", C_BLUE, fill_tint=(15, 23, 42))
            draw_component(d, 630, 200, 320, 90, "Internet Gateway (IGW)", "Controlled Ingress / Egress", C_BLUE, "IGW", active_id == 2)

            draw_boundary(d, 630, 310, 1190, 210, "Public Subnet (10.0.1.0/24)", C_TEAL)
            draw_component(d, 660, 355, 520, 135, "Application Load Balancer (ALB)", "HTTPS 443 Only | AWS WAF Protected", C_TEAL, "ALB", active_id == 2)
            draw_component(d, 1230, 355, 560, 135, "NAT Gateway", "Controlled Outbound for CMMS Webhooks", C_TEAL, "NAT", active_id == 2)

            draw_boundary(d, 630, 550, 1190, 355, "Private Subnet (10.0.2.0/24) — No Public IPs", C_GREEN)
            draw_component(d, 660, 595, 520, 130, "VPC Interface Endpoints (PrivateLink)", "Private ENIs for Kinesis, SageMaker, TwinMaker", C_INDIGO, "PLNK", active_id == 3)
            draw_component(d, 1230, 595, 560, 130, "VPC Gateway Endpoints", "Private Routing to S3 & DynamoDB", C_GREEN, "GW", active_id == 3)
            draw_component(d, 660, 750, 1130, 130, "Private Compute & Security Groups", "Security Groups: Inbound 443 from VPC CIDR only | CloudWatch & CloudTrail Enabled", C_BLUE, "SG", active_id in (3, 4))

            draw_arrow(d, (300, 305), (300, 335), C_AMBER, "TLS 1.3")
            draw_arrow(d, (300, 440), (300, 470), C_PURPLE)
            draw_arrow(d, (660, 660), (540, 660), C_INDIGO, "PrivateLink", dashed=True)

            draw_packet(d, lerp(p_start, p_end, t), b_color)
            draw_banner(d, banner, b_color)
            frames.append(img)

    save_gif_and_png(frames, 0, "VPC_Security_Architecture", duration_ms=350)


# ==============================================================================
# Validation & Reporting
# ==============================================================================
def validate_outputs() -> None:
    """Verify all generated GIFs and PNGs and print a validation report."""
    names = [
        "Main_System_Architecture",
        "Workflow_Diagram",
        "Multi_Region_Architecture",
        "VPC_Security_Architecture",
    ]
    print("\n=== CloudNex Round 1 Diagram Validation Report ===")
    for name in names:
        gif_path = ANIM_DIR / f"{name}.gif"
        png_path = STATIC_DIR / f"{name}.png"
        assert gif_path.exists(), f"Missing GIF: {gif_path}"
        assert png_path.exists(), f"Missing PNG: {png_path}"

        with Image.open(gif_path) as im:
            frames = getattr(im, "n_frames", 1)
            loop = im.info.get("loop", None)
            assert frames > 1, f"{gif_path.name} has only {frames} frame(s)"
            assert im.size == (WIDTH, HEIGHT), f"{gif_path.name} size {im.size} != {(WIDTH, HEIGHT)}"
            assert loop == 0, f"{gif_path.name} loop={loop} (expected 0)"
            print(f"[PASS] {gif_path.name:32s} | frames={frames:2d} | size={im.size} | loop={loop} | bytes={gif_path.stat().st_size:,}")

        with Image.open(png_path) as pim:
            assert pim.size == (WIDTH, HEIGHT), f"{png_path.name} size {pim.size} != {(WIDTH, HEIGHT)}"
            print(f"[PASS] {png_path.name:32s} | frames= 1 | size={pim.size} | bytes={png_path.stat().st_size:,}")


if __name__ == "__main__":
    generate_main_system_architecture()
    generate_workflow_diagram()
    generate_multi_region_architecture()
    generate_vpc_security_architecture()
    validate_outputs()
