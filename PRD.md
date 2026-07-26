# 📄 Product Requirements Document (PRD) — Aegis

## 1. Product Overview
* **Product Name:** Aegis — Air-Gapped Enterprise Service Desk & Emergency Dispatch Agent
* **Target Audience:** Enterprise IT, Facilities Management, and Corporate Security teams.
* **Core Value Proposition:** 100% air-gapped, zero-cloud-dependency automated incident triage and emergency dispatch powered by local NVIDIA GB10 hardware.

---

## 2. Key Objectives & Scope
1. **Zero Data Leakage:** Ensure 100% of LLM inference and tool execution runs strictly within the local Dell Pro Max hardware boundary.
2. **Intent & Urgency Classification:** Accurately classify incoming user queries into IT, Facilities, or Security categories and assign a priority level (`Low`, `Medium`, `High`, `CRITICAL`).
3. **Automated Action Execution:** Autonomously trigger tool calls to log structured ticket records in a local SQLite database (`aegis.db`).
4. **Emergency Dispatch:** Automatically flag on-call department technicians as `DISPATCHED` when a `High` or `CRITICAL` incident is detected.
5. **Real-Time Operational Visibility:** Provide a dual-pane Streamlit dashboard displaying conversational chat alongside live ticket feeds and on-call staff rosters.

---

## 3. Tool Specifications & Schemas

### Tool 1: `create_internal_ticket`
* **Description:** Logs an IT, Facilities, or Security support ticket in the local database.
* **Arguments:**
  * `caller_name` (string, optional, default: `"Employee"`): Name of the reporting employee.
  * `department` (string, required): Department affected (e.g., `Engineering`, `Finance`, `Operations`).
  * `issue_type` (string, required): Category (`IT`, `Facilities`, `Security`).
  * `location` (string, required): Physical location (e.g., `Server Room B`, `3rd Floor Breakroom`).
  * `priority` (string, required, enum: `["Low", "Medium", "High", "CRITICAL"]`): Urgency level.
  * `summary` (string, required): Short summary of the reported issue.

### Tool 2: `dispatch_on_call_staff`
* **Description:** Alerts and dispatches on-call staff for `High` or `CRITICAL` priority issues.
* **Arguments:**
  * `department` (string, required, enum: `["Facilities", "IT Helpdesk", "Security"]`): Department to dispatch.

---

## 4. Non-Functional Requirements
* **Latency:** End-to-end response time under 1.5 seconds per user query.
* **Availability:** 100% offline capability (operates without active internet access).
* **Hardware Target:** Dell Pro Max with GB10 (NVIDIA GB10 GPU, 128GB Unified Memory).
