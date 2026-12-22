import requests
from bs4 import BeautifulSoup
import json
import logging
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ScanResult:
    """Standardized output structure for the scanner."""
    target_url: str
    timestamp: str
    status_code: int
    headers: Dict[str, str]
    vulnerabilities: List[Dict[str, Any]]
    summary: str


class SecurityScannerAgent:
    """
    Scans a web application for common missing security headers
    and passive HTML content-based hygiene risks.
    """

    RECOMMENDED_HEADERS = {
        "Content-Security-Policy": ("Medium", "Helps mitigate XSS and data injection attacks."),
        "Strict-Transport-Security": ("Medium", "Enforces HTTPS connections (HSTS)."),
        "X-Frame-Options": ("Low", "Protects against clickjacking."),
        "X-Content-Type-Options": ("Low", "Prevents MIME-type sniffing."),
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AccuKnox-Scanner/1.0 (Security Audit Bot)'
        })

    def analyze_headers(self, headers: Dict[str, str]) -> List[Dict[str, Any]]:
        """Checks for missing recommended HTTP security headers."""
        vulns = []
        lower_headers = {k.lower(): v for k, v in headers.items()}

        for header, (severity, description) in self.RECOMMENDED_HEADERS.items():
            if header.lower() not in lower_headers:
                vulns.append({
                    "type": f"Missing Security Header: {header}",
                    "severity": severity,
                    "detail": description
                })
        return vulns

    def analyze_content(self, html: str) -> List[Dict[str, Any]]:
        """Parses HTML to flag basic client-side hygiene risks."""
        vulns = []
        soup = BeautifulSoup(html, 'html.parser')

        # 1. Check for Forms using GET with multiple inputs
        forms = soup.find_all('form')
        for i, form in enumerate(forms):
            action = form.get('action', '')
            method = form.get('method', 'GET').upper()

            if method == 'GET' and len(form.find_all('input')) > 2:
                vulns.append({
                    "type": "Potential Parameter Pollution",
                    "severity": "Medium",
                    "detail": f"Form #{i+1} uses GET method with multiple inputs. Action: {action}"
                })

        # 2. Check for Hidden Inputs
        hidden_inputs = soup.find_all('input', type='hidden')
        if hidden_inputs:
            vulns.append({
                "type": "Exposed Hidden Fields",
                "severity": "Low",
                "detail": f"Found {len(hidden_inputs)} hidden input fields. Review for sensitive data leakage."
            })

        # 3. Check for external scripts without Subresource Integrity (SRI)
        scripts = soup.find_all('script', src=True)
        external_scripts = [
            s['src'] for s in scripts
            if s['src'].startswith(('http://', 'https://', '//')) and not s.get('integrity')
        ]
        if external_scripts:
            vulns.append({
                "type": "External Script Without SRI",
                "severity": "Info",
                "detail": f"Page loads {len(external_scripts)} external script(s) without integrity attributes."
            })

        return vulns

    def run_scan(self, target_url: str) -> ScanResult:
        """Orchestrates the full scan process with a single HTTP request."""
        logger.info(f"Starting scan on {target_url}...")

        status_code = 0
        headers: Dict[str, str] = {}
        vulns: List[Dict[str, Any]] = []

        try:
            response = self.session.get(target_url, timeout=10)
            status_code = response.status_code
            headers = dict(response.headers)

            vulns.extend(self.analyze_headers(headers))
            vulns.extend(self.analyze_content(response.text))
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {target_url}: {e}")

        high_count = sum(1 for v in vulns if v.get('severity') == 'High')
        medium_count = sum(1 for v in vulns if v.get('severity') == 'Medium')
        low_count = sum(1 for v in vulns if v.get('severity') == 'Low')
        info_count = sum(1 for v in vulns if v.get('severity') == 'Info')

        summary = (
            f"Scan Complete (HTTP {status_code}). "
            f"Found {high_count} High, {medium_count} Medium, {low_count} Low, {info_count} Info."
        )

        result = ScanResult(
            target_url=target_url,
            timestamp=datetime.now().isoformat(),
            status_code=status_code,
            headers=headers,
            vulnerabilities=vulns,
            summary=summary
        )

        logger.info(f"Scan finished: {summary}")
        return result

    def save_report(self, result: ScanResult, filename: str = "scan_report.json"):
        """Saves the scan results to a JSON file."""
        try:
            with open(filename, 'w') as f:
                json.dump(asdict(result), f, indent=4)
            logger.info(f"Report saved to {filename}")
        except IOError as e:
            logger.error(f"Failed to save report: {e}")


# --- Execution Block ---
if __name__ == "__main__":
    TARGET_URL = "https://example.com"

    agent = SecurityScannerAgent()

    try:
        result = agent.run_scan(TARGET_URL)

        print(f"\n{'='*50}")
        print(f"TARGET: {result.target_url}")
        print(f"TIME: {result.timestamp}")
        print(f"SUMMARY: {result.summary}")
        print(f"{'='*50}")

        if result.vulnerabilities:
            print("\nFINDINGS:")
            for v in result.vulnerabilities:
                print(f"- [{v['severity']}] {v['type']}: {v['detail']}")
        else:
            print("\nNo issues detected.")

        agent.save_report(result)

    except Exception as e:
        logger.critical(f"Fatal error during scan: {e}")