"""
Official printable PDF e-challan with SHA-256 fingerprint and QR verification payload.
Uses reportlab when available; otherwise generates a structured HTML receipt fallback.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.security.config import PDF_FOLDER


class PdfChallanService:
    def __init__(self):
        PDF_FOLDER.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        challan: dict,
        verify_base_url: str = "http://127.0.0.1:8000/api/challans/verify",
    ) -> dict:
        challan_no = challan.get("challan_no", "UNKNOWN")
        payload = {
            "challan_no": challan_no,
            "plate": challan.get("plate_number", ""),
            "violation": challan.get("violation_type", ""),
            "fine": challan.get("fine_amount", 0),
            "timestamp": challan.get("timestamp", datetime.now().isoformat()),
            "code": challan.get("violation_code", ""),
        }
        fingerprint = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()
        verify_url = f"{verify_base_url}/{challan_no}"

        pdf_path = PDF_FOLDER / f"{challan_no}.pdf"
        html_path = PDF_FOLDER / f"{challan_no}.html"

        # Prefer reportlab PDF
        created_pdf = self._try_reportlab(pdf_path, challan, fingerprint, verify_url)
        self._write_html(html_path, challan, fingerprint, verify_url)

        return {
            "challan_no": challan_no,
            "pdf_path": str(pdf_path) if created_pdf else "",
            "html_path": str(html_path),
            "fingerprint": fingerprint,
            "verify_url": verify_url,
            "download_url": f"/api/challans/{challan_no}/pdf",
        }

    def _try_reportlab(self, path: Path, challan: dict, fingerprint: str, verify_url: str) -> bool:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            from reportlab.lib.units import mm
        except ImportError:
            return False

        c = canvas.Canvas(str(path), pagesize=A4)
        width, height = A4
        y = height - 30 * mm

        c.setFont("Helvetica-Bold", 16)
        c.drawString(25 * mm, y, "SAFE-TRAFFIC AI — ELECTRONIC CHALLAN")
        y -= 12 * mm
        c.setFont("Helvetica", 11)
        lines = [
            f"Challan No: {challan.get('challan_no')}",
            f"Violation: {challan.get('violation_type', '').replace('_', ' ').title()}",
            f"Legal Code: {challan.get('violation_code', '')}",
            f"Vehicle / Plate: {challan.get('plate_number', 'UNKNOWN')}",
            f"Vehicle Class: {challan.get('vehicle_type', '')}",
            f"Fine Amount: PKR {challan.get('fine_amount', 0)}",
            f"Status: {challan.get('status', 'ISSUED')}",
            f"Issued At: {challan.get('timestamp', '')}",
            f"Authority: {challan.get('authority', 'Traffic Police')}",
            f"Verify URL: {verify_url}",
            f"SHA-256 Fingerprint: {fingerprint[:40]}...",
        ]
        for line in lines:
            c.drawString(25 * mm, y, line)
            y -= 8 * mm

        c.setFont("Helvetica-Oblique", 8)
        c.drawString(
            25 * mm,
            20 * mm,
            "Educational FYP system — not a certified legal instrument without authority approval.",
        )
        c.save()
        return True

    def _write_html(self, path: Path, challan: dict, fingerprint: str, verify_url: str) -> None:
        html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>E-Challan {challan.get('challan_no')}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:32px}}
.card{{max-width:720px;margin:auto;background:#111827;border:1px solid #334155;border-radius:12px;padding:28px}}
h1{{color:#00f2fe;margin:0 0 8px}}
.meta{{color:#94a3b8;font-size:13px}}
.row{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #1e293b}}
.fine{{font-size:28px;color:#f87171;font-weight:700}}
.fp{{font-family:Consolas,monospace;font-size:11px;word-break:break-all;color:#38bdf8}}
</style></head><body><div class="card">
<h1>Electronic Challan</h1>
<p class="meta">SAFE-TRAFFIC AI Enforcement Suite</p>
<div class="row"><span>Challan No</span><strong>{challan.get('challan_no')}</strong></div>
<div class="row"><span>Violation</span><strong>{(challan.get('violation_type') or '').replace('_',' ').title()}</strong></div>
<div class="row"><span>Code</span><strong>{challan.get('violation_code','')}</strong></div>
<div class="row"><span>Plate</span><strong>{challan.get('plate_number','UNKNOWN')}</strong></div>
<div class="row"><span>Vehicle</span><strong>{challan.get('vehicle_type','')}</strong></div>
<div class="row"><span>Issued</span><strong>{challan.get('timestamp','')}</strong></div>
<div class="row"><span>Fine</span><span class="fine">PKR {challan.get('fine_amount',0)}</span></div>
<p>Verify: <a href="{verify_url}" style="color:#00f2fe">{verify_url}</a></p>
<p class="fp">SHA-256: {fingerprint}</p>
</div></body></html>"""
        path.write_text(html, encoding="utf-8")


pdf_challan_service = PdfChallanService()
