# 🚀 AegisVision Serverpod Cloud Deployment Guide

This document outlines the deployment and integration guide for **AegisVision's Serverpod Cloud backend**, complying with the EchoVerse 2026 hackathon mandate.

---

## 🏗️ Architecture & Privacy Guarantee
1. **100% Offline Edge-AI Core (`aegisvision/`)**:
   - Webcam frame capture, MediaPipe Face Mesh head-pose analysis, YOLOv8 phone detection, screen blur overlay, and local encrypted SQLite audit logging (`aegis_logs.db`) run entirely on-device.
   - **Zero video upload**: Raw video frames and camera snapshots are never sent to the cloud.
2. **Serverpod Cloud Companion Backend (`serverpod_backend/`)**:
   - Hosted live on Serverpod Cloud.
   - Ingests non-sensitive threat metadata (`POST /api/alerts`).
   - Hosts a real-time status dashboard (`GET /`) and health endpoint (`GET /health`).

---

## 📡 Live Serverpod Cloud Endpoints
- **Web Dashboard & Status**: `https://aegisvision.serverpod.space/`
- **Health Check API**: `https://aegisvision.serverpod.space/health`
- **Alerts Ingest API**: `https://aegisvision.serverpod.space/api/alerts` (`POST` & `GET`)
- **RPC API Host**: `https://aegisvision.api.serverpod.space/`

---

## 🛠️ Deployment Steps (Serverpod Cloud CLI)

1. **Prerequisites**:
   Ensure Dart & Serverpod CLI are installed:
   ```powershell
   dart --version
   serverpod --version
   ```

2. **Login to Serverpod Cloud**:
   ```powershell
   serverpod cloud auth login
   ```

3. **Deploy the Server**:
   Navigate to the server package and deploy:
   ```powershell
   cd serverpod_backend\serverpod_backend_server
   serverpod cloud deploy -p aegisvision
   ```

---

## 🔍 Verification & Smoke Test

1. **Verify Cloud Health**:
   Open browser or curl:
   ```powershell
   curl https://aegisvision.serverpod.space/health
   ```
   *Expected response*: `{"status":"healthy","service":"AegisVision Serverpod Cloud Companion",...}`

2. **Verify Local Python Sync**:
   Run the local privacy shield:
   ```powershell
   python main.py
   ```
   Or test cloud sync directly:
   ```powershell
   python main.py --test-cloud
   ```
   When a threat is detected (e.g. user away, bystander, or phone), metadata is automatically and asynchronously synced to Serverpod Cloud.

---

## 📋 Google Form Submission Checklist
- [x] Project built successfully with Serverpod Cloud backend.
- [x] Live Serverpod Cloud URL verified (`https://aegisvision.serverpod.space/`).
- [x] Edge-AI privacy model maintained 100% offline for video/webcam.
- [x] **Submit ONLY the Serverpod Cloud deployment URL in the Google Form.**
