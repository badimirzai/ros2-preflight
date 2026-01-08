import argparse
import json
from dataclasses import dataclass
from enum import Enum
import xml.etree.ElementTree as ET

import yaml


class Severity(str, Enum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"


@dataclass
class Finding:
    id: str
    severity: Severity
    message: str
    path: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "severity": self.severity.value,
            "message": self.message,
            "path": self.path,
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="preflight")
    parser.add_argument("--urdf", required=True, help="Path to .urdf (XML).")
    parser.add_argument("--controllers", help="Path to controllers.yaml")
    parser.add_argument("--output", choices=["text", "json"], default="text")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors.")
    return parser.parse_args()


def check_urdf(xml_text: str, strict: bool) -> list[Finding]:
    findings: list[Finding] = []

    try:
        root = ET.fromstring(xml_text)
    except Exception as exc:
        findings.append(Finding("URDF_PARSE", Severity.ERROR, f"Failed to parse URDF XML: {exc}", "urdf"))
        return findings

    if root.tag != "robot":
        findings.append(Finding("URDF_ROOT", Severity.ERROR, "URDF root must be <robot>", "urdf"))
        return findings

    for joint in root.findall("joint"):
        jtype = joint.get("type", "")
        name = joint.get("name", "<unnamed>")
        if jtype != "fixed" and joint.find("limit") is None:
            findings.append(
                Finding(
                    "JOINT_LIMIT_MISSING",
                    Severity.ERROR,
                    f"Joint '{name}' missing <limit>",
                    f"urdf.joint[{name}]",
                )
            )

    for link in root.findall("link"):
        lname = link.get("name", "<unnamed>")
        has_visual = link.find("visual") is not None
        has_collision = link.find("collision") is not None
        has_inertial = link.find("inertial") is not None
        if (has_visual or has_collision) and not has_inertial:
            severity = Severity.ERROR if strict else Severity.WARN
            findings.append(
                Finding(
                    "LINK_INERTIAL_MISSING",
                    severity,
                    f"Link '{lname}' has visual/collision but no <inertial>",
                    f"urdf.link[{lname}]",
                )
            )

    return findings


def check_controllers(path: str) -> list[Finding]:
    findings: list[Finding] = []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except FileNotFoundError:
        findings.append(
            Finding("CTRL_FILE_MISSING", Severity.ERROR, f"controllers file not found: {path}", "controllers")
        )
        return findings
    except Exception as exc:
        findings.append(Finding("CTRL_YAML_INVALID", Severity.ERROR, f"invalid YAML: {exc}", "controllers"))
        return findings

    if not isinstance(data, dict):
        findings.append(
            Finding("CTRL_TOPLEVEL", Severity.ERROR, "controllers YAML top-level must be a mapping/dict", "controllers")
        )
    else:
        findings.append(Finding("CTRL_OK", Severity.INFO, "controllers YAML parsed OK", "controllers"))

    return findings


def emit_text(findings: list[Finding]) -> None:
    for finding in findings:
        print(f"{finding.severity.value} {finding.id} {finding.path}: {finding.message}")


def emit_json(findings: list[Finding], errors: int, warnings: int, infos: int, exit_code: int) -> None:
    payload = {
        "summary": {"errors": errors, "warnings": warnings, "infos": infos, "exit_code": exit_code},
        "findings": [finding.to_dict() for finding in findings],
    }
    print(json.dumps(payload, indent=2))


def main() -> None:
    args = parse_args()
    findings: list[Finding] = []

    try:
        with open(args.urdf, "r", encoding="utf-8") as handle:
            xml_text = handle.read()
    except FileNotFoundError:
        findings.append(Finding("URDF_FILE_MISSING", Severity.ERROR, f"URDF file not found: {args.urdf}", "urdf"))
        xml_text = ""

    if xml_text:
        findings.extend(check_urdf(xml_text, args.strict))

    if args.controllers:
        findings.extend(check_controllers(args.controllers))

    errors = sum(1 for finding in findings if finding.severity == Severity.ERROR)
    warnings = sum(1 for finding in findings if finding.severity == Severity.WARN)
    infos = sum(1 for finding in findings if finding.severity == Severity.INFO)
    exit_code = 2 if errors > 0 or (args.strict and warnings > 0) else 0

    if args.output == "text":
        emit_text(findings)
    else:
        emit_json(findings, errors, warnings, infos, exit_code)

    raise SystemExit(exit_code)
