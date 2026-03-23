from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from practical_api.autonomous_driving import ROUTES as DRIVING_ROUTES
from practical_api.cybersecurity_soc import ROUTES as CYBERSECURITY_ROUTES
from practical_api.ecommerce_ads import ROUTES as ECOMMERCE_ROUTES
from practical_api.education_adaptive import ROUTES as EDUCATION_ROUTES
from practical_api.fintech_payments import ROUTES as FINTECH_ROUTES
from practical_api.game_ai_npc import ROUTES as GAME_EXTRA_ROUTES
from practical_api.healthcare import ROUTES as HEALTHCARE_ROUTES
from practical_api.manufacturing_supply_chain import ROUTES as MANUFACTURING_ROUTES
from practical_api.operations_and_strategy import ROUTES as OPERATIONS_ROUTES
from practical_api.robotics import ROUTES as ROBOTICS_ROUTES
from practical_api.security import ROUTES as SECURITY_ROUTES
from practical_api.software_application import ROUTES as SOFTWARE_ROUTES
from practical_api.ui_support import example_payload, route_kind

ALL_ROUTES = (
    ROBOTICS_ROUTES
    + DRIVING_ROUTES
    + SOFTWARE_ROUTES
    + OPERATIONS_ROUTES
    + SECURITY_ROUTES
    + FINTECH_ROUTES
    + HEALTHCARE_ROUTES
    + MANUFACTURING_ROUTES
    + CYBERSECURITY_ROUTES
    + EDUCATION_ROUTES
    + ECOMMERCE_ROUTES
    + GAME_EXTRA_ROUTES
)
ROUTE_MAP = {(route["method"], route["path"]): route for route in ALL_ROUTES}
WEB_DIR = Path(__file__).resolve().parent / "web"


def list_routes() -> list[dict]:
    return [
        {
            "method": route["method"],
            "path": route["path"],
            "description": route["description"],
            "methods_used": route["methods_used"],
            "route_kind": route_kind(route["path"], route["method"]),
            "example_payload": example_payload(route["path"], route["method"]),
        }
        for route in ALL_ROUTES
    ]


def method_coverage() -> dict:
    coverage = {}
    for route in ALL_ROUTES:
        for method in route["methods_used"]:
            coverage.setdefault(method, []).append(route["path"])
    return coverage


def category_name(path: str) -> str:
    pieces = [piece for piece in path.split("/") if piece]
    if len(pieces) < 2:
        return "system"
    return pieces[1]


def ui_catalog() -> dict:
    routes = list_routes()
    categories = {}
    for route in routes:
        category = category_name(route["path"])
        categories.setdefault(category, []).append(route)
    return {
        "app_name": "Practical AI API Explorer",
        "route_count": len(routes),
        "method_count": len(method_coverage()),
        "categories": [
            {
                "key": key,
                "label": key.replace("-", " ").replace("_", " ").title(),
                "count": len(value),
            }
            for key, value in sorted(categories.items())
        ],
        "routes": routes,
        "method_coverage": method_coverage(),
    }


def read_asset(name: str) -> bytes:
    return (WEB_DIR / name).read_bytes()


def dispatch(method: str, path: str, payload: dict | None = None) -> dict:
    if (method, path) == ("GET", "/api/routes"):
        return {"routes": list_routes()}
    if (method, path) == ("GET", "/api/method-coverage"):
        return {"coverage": method_coverage()}
    if (method, path) == ("GET", "/api/ui/catalog"):
        return ui_catalog()
    route = ROUTE_MAP.get((method, path))
    if route is None:
        return {"error": "not_found", "method": method, "path": path}
    return route["handler"](payload or {})


class Handler(BaseHTTPRequestHandler):
    def _send_headers(self, status: int, content_type: str, length: int) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.end_headers()

    def _send(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self._send_headers(status, "application/json", len(body))
        self.wfile.write(body)

    def _send_asset(self, name: str, content_type: str) -> None:
        body = read_asset(name)
        self._send_headers(200, content_type, len(body))
        self.wfile.write(body)

    def _handle_asset_request(self, path: str, head_only: bool = False) -> bool:
        if path in {"/", "/index.html"}:
            body = read_asset("index.html")
            self._send_headers(200, "text/html; charset=utf-8", len(body))
            if not head_only:
                self.wfile.write(body)
            return True
        if path == "/app.js":
            body = read_asset("app.js")
            self._send_headers(200, "application/javascript; charset=utf-8", len(body))
            if not head_only:
                self.wfile.write(body)
            return True
        if path == "/styles.css":
            body = read_asset("styles.css")
            self._send_headers(200, "text/css; charset=utf-8", len(body))
            if not head_only:
                self.wfile.write(body)
            return True
        return False

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if self._handle_asset_request(path):
            return
        result = dispatch("GET", path, {})
        self._send(200 if "error" not in result else 404, result)

    def do_HEAD(self) -> None:
        path = urlparse(self.path).path
        if self._handle_asset_request(path, head_only=True):
            return
        result = dispatch("GET", path, {})
        body = json.dumps(result, indent=2).encode("utf-8")
        self._send_headers(200 if "error" not in result else 404, "application/json", len(body))

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            payload = json.loads(raw or "{}")
        except json.JSONDecodeError as exc:
            self._send(400, {"error": "invalid_json", "details": str(exc)})
            return
        result = dispatch("POST", path, payload)
        self._send(200 if "error" not in result else 404, result)

    def log_message(self, format: str, *args) -> None:
        return


def run_self_test() -> int:
    samples = [
        ("GET", "/api/routes", {}),
        ("GET", "/", {}),
        ("GET", "/api/ui/catalog", {}),
        ("POST", "/api/robotics/localize", {}),
        ("POST", "/api/robotics/warehouse-stack", {}),
        ("POST", "/api/robotics/fleet-assign", {}),
        ("POST", "/api/driving/collision-risk", {}),
        ("POST", "/api/driving/autonomous-stack", {}),
        ("POST", "/api/driving/parking-plan", {}),
        ("POST", "/api/software/recommend/slate", {}),
        ("POST", "/api/software/graphics/adaptive-stack", {}),
        ("POST", "/api/software/fraud/screen", {}),
        ("POST", "/api/operations/factory/monitor", {}),
        ("POST", "/api/operations/game/rts-stack", {}),
        ("POST", "/api/operations/workforce/plan", {}),
        ("GET", "/api/security/red-team-checklist", {}),
        ("POST", "/api/security/model-release/gate", {}),
        ("POST", "/api/fintech/credit-score", {}),
        ("POST", "/api/healthcare/triage-score", {}),
        ("POST", "/api/manufacturing/defect-cluster", {}),
        ("POST", "/api/cybersecurity/phishing-triage", {}),
        ("POST", "/api/education/student-mastery", {}),
        ("POST", "/api/ecommerce/product-rank", {}),
        ("POST", "/api/game/npc-behavior", {}),
    ]
    for method, path, payload in samples:
        print(f"{method} {path}")
        if path == "/":
            print("ui_asset_served_via_http_handler")
            continue
        result = dispatch(method, path, payload)
        print(json.dumps(result, indent=2))
    return 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return run_self_test()
    port = 8080
    if len(argv) > 1 and argv[1].isdigit():
        port = int(argv[1])
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Practical AI API server listening on http://127.0.0.1:{port}")
    print(f"Browser UI: http://127.0.0.1:{port}/")
    print("Useful endpoints:")
    print("  GET  /")
    print("  GET  /api/routes")
    print("  GET  /api/ui/catalog")
    print("  GET  /api/method-coverage")
    print("  POST /api/robotics/localize")
    print("  POST /api/robotics/warehouse-stack")
    print("  POST /api/robotics/fleet-assign")
    print("  POST /api/driving/collision-risk")
    print("  POST /api/driving/autonomous-stack")
    print("  POST /api/driving/parking-plan")
    print("  POST /api/software/recommend/slate")
    print("  POST /api/software/graphics/adaptive-stack")
    print("  POST /api/software/fraud/screen")
    print("  POST /api/operations/factory/monitor")
    print("  POST /api/operations/game/rts-stack")
    print("  POST /api/operations/workforce/plan")
    print("  GET  /api/security/red-team-checklist")
    print("  POST /api/security/model-release/gate")
    print("  POST /api/fintech/credit-score")
    print("  POST /api/healthcare/triage-score")
    print("  POST /api/manufacturing/defect-cluster")
    print("  POST /api/cybersecurity/phishing-triage")
    print("  POST /api/education/student-mastery")
    print("  POST /api/ecommerce/product-rank")
    print("  POST /api/game/npc-behavior")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
