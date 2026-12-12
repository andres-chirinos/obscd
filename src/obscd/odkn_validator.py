"""ODKN v0.3/v0.4 + OKF v0.3 conformance validator for OBSCD knowledge bundles and DataPackages."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import posixpath
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml
from yaml.composer import Composer
from yaml.constructor import SafeConstructor
from yaml.parser import Parser
from yaml.reader import Reader
from yaml.resolver import BaseResolver
from yaml.scanner import Scanner

# ---------------------------------------------------------------------------
# Constants & Patterns (OKF v0.3 + ODKN v0.3/v0.4)
# ---------------------------------------------------------------------------

ODKN_PROFILE = "0.3/0.4"
CONTROL_PLANE_MAX_BYTES = 4 << 20
CONTRACT_MAX_BYTES = 4 << 20
CONTRACT_MAX_YAML_DEPTH = 64
CONTRACT_MAX_YAML_NODES = 10_000

BOM = "\ufeff"

SHA256_HEX_RE = re.compile(r"^[a-fA-F0-9]{64}$")
DP_SHA256_RE = re.compile(r"^sha256:[a-fA-F0-9]{64}$")
OCI_DIGEST_RE = re.compile(r"^sha256:[a-f0-9]{64}$")

DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_DURATION_RE = re.compile(
    r"^P(?:[0-9]+Y)?(?:[0-9]+M)?(?:[0-9]+W)?(?:[0-9]+D)?(?:T(?:[0-9]+H)?(?:[0-9]+M)?(?:[0-9]+S)?)?$"
)
ACTOR_RE = re.compile(r"^([^\s/:]+/\S+|[A-Za-z][A-Za-z0-9+.-]*:\S+)$")
SPDX_RE = re.compile(r"^[A-Za-z0-9.+-]+( (AND|OR|WITH) [A-Za-z0-9.+-]+)*$")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
HTTP_IRI_RE = re.compile(r"^https?://[^\s/?#]+(/[^\s?#]*)?(\?[^\s#]*)?(#[^\s]*)?$")
HTTPS_IRI_RE = re.compile(r"^https://[^\s/?#]+(/[^\s?#]*)?(\?[^\s#]*)?(#[^\s]*)?$")
PREFIX_BASE_URI_RE = re.compile(r"^https?://[^\s/?#]+(/[^\s?#]*)?(#)?$")
PREFIX_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
CURIE_RE = re.compile(r"^[a-z][a-z0-9_-]*:[^\s\x00-\x1f\x7f]+$")
DID_RE = re.compile(r"^did:[a-z0-9]+:[A-Za-z0-9._:%-]+$")
STANDARD_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*/[a-zA-Z0-9._-]+$")
CONCEPT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9/_-]*$")
RESOURCE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
CONNECTOR_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
LOCAL_LOCATOR_REF_RE = re.compile(
    r"^(?:[A-Za-z0-9._-]|%[0-9A-Fa-f]{2})+(?:/(?:[A-Za-z0-9._-]|%[0-9A-Fa-f]{2})+)*$"
)
ODRL_POLICY_PATH_RE = re.compile(r"^\.odkn/policy/[a-z0-9][a-z0-9/_-]*\.odrl\.jsonld$")
ODKN_REL_PATH_RE = re.compile(r"^\.odkn/[^\s\x00-\x1f\x7f]+$")
FORBIDDEN_CLI_SHELL_RE = re.compile(r"^(sh|bash|zsh|cmd|powershell)(\.exe)?$")

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FOOTNOTE_RE = re.compile(r"\[\^([^\]\s]+)\]")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")

DISALLOWED_CURIE_SCHEMES = frozenset(
    {"http", "https", "urn", "mailto", "file", "data", "javascript", "ftp"}
)
VALID_CATEGORIES = frozenset({"generic", "data", "service", "metric", "computation"})
VALID_STATUSES = frozenset({"draft", "stable", "deprecated"})
VALID_TRUST_POLICIES = frozenset({"gradual", "signed-required"})
VALID_ACCESS_TIERS = frozenset({"L0", "L1", "L2", "L3"})
VALID_AUTH_SCHEMES = frozenset({"none", "bearer", "oidc", "dpop-rfc9449", "edc-dsp-2025-1"})
FORBIDDEN_CLI_KEYS = frozenset({"env_allowlist", "secret_ref", "env", "binary_sha256"})

BUNDLE_ONLY_XODKN_KEYS = frozenset(
    {"base_uri", "prefixes", "type_map", "did", "trust_policy", "tlp_ceiling"}
)
CONCEPT_ONLY_XODKN_KEYS = frozenset(
    {
        "class",
        "metadata",
        "contracts",
        "lineage",
        "relations",
        "drift",
        "labels",
        "in_series",
        "distributions",
        "coverage",
    }
)

TLP_RANK: dict[str, int] = {
    "TLP:CLEAR": 1,
    "TLP:GREEN": 2,
    "TLP:AMBER": 3,
    "TLP:AMBER+STRICT": 4,
    "TLP:RED": 5,
}

DEFAULT_TYPE_CATEGORY: dict[str, str] = {
    "concept": "generic",
    "reference": "generic",
    "policy": "generic",
    "glossary term": "generic",
    "taxonomy": "generic",
    "playbook": "generic",
    "variable": "generic",
    "rule": "generic",
    "dataset": "data",
    "data": "data",
    "table": "data",
    "bigquery table": "data",
    "bigquery dataset": "data",
    "data product": "data",
    "distribution": "data",
    "file": "data",
    "service": "service",
    "api": "service",
    "api endpoint": "service",
    "stream": "service",
    "topic": "service",
    "metric": "metric",
    "indicator": "metric",
    "attested computation": "computation",
    "pipeline": "computation",
    "transformation": "computation",
    "job": "computation",
}

DATA_CONTRACT_PREFIXES = (
    "odcs/",
    "tableschema/",
    "jsonschema/",
    "avro/",
    "parquet/",
    "iceberg-rest/",
    "dcat/",
    "ogc-wfs/",
    "ogc-wms/",
    "ogc-api/",
    "ckan/",
    "stac/",
    "openapi/",
)
SERVICE_CONTRACT_PREFIXES = (
    "openapi/",
    "asyncapi/",
    "graphql/",
    "protobuf/",
    "ogc-wfs/",
    "ogc-wms/",
    "ogc-api/",
    "ckan/",
    "stac/",
)

RECOMMENDED_SKOS = frozenset(
    {
        "skos:broader",
        "skos:narrower",
        "skos:related",
        "skos:exactMatch",
        "skos:closeMatch",
        "skos:broadMatch",
        "skos:narrowMatch",
        "skos:relatedMatch",
        "dct:spatial",
        "dct:conformsTo",
        "dcat:theme",
    }
)
RECOMMENDED_PROV = frozenset({"prov:wasDerivedFrom", "prov:wasGeneratedBy", "prov:used"})

REQUIRED_CROSSWALK_COLUMNS = ("source_code", "target_code", "valid_from", "valid_to", "cardinality")
VALID_CROSSWALK_CARDINALITIES = frozenset({"1:1", "1:N", "N:1", "N:M", "1:0", "0:1"})

YAML11_DIVERGENT_BOOL_KEYS = frozenset(
    {
        "y",
        "Y",
        "yes",
        "Yes",
        "YES",
        "n",
        "N",
        "no",
        "No",
        "NO",
        "on",
        "On",
        "ON",
        "off",
        "Off",
        "OFF",
    }
)

_CORE_NULL_RE = re.compile(r"^(?:~|null|Null|NULL|)$")
_CORE_BOOL_RE = re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$")
_CORE_INT_RE = re.compile(r"^(?:[-+]?(?:0|[1-9][0-9]*)|0o[0-7]+|0x[0-9a-fA-F]+)$")
_CORE_FLOAT_RE = re.compile(
    r"^(?:[-+]?(?:(?:\.[0-9]+|(?:0|[1-9][0-9]*)\.[0-9]*)(?:[eE][-+]?[0-9]+)?"
    r"|(?:0|[1-9][0-9]*)[eE][-+]?[0-9]+)|[-+]?(?:\.inf|\.Inf|\.INF)|(?:\.nan|\.NaN|\.NAN))$"
)


# ---------------------------------------------------------------------------
# Hardened YAML 1.2 Core Schema Loader
# ---------------------------------------------------------------------------


class _DuplicateYAMLKeyError(ValueError):
    """Raised when a YAML mapping contains duplicate keys."""


class _HardenedYAMLLoader(Reader, Scanner, Parser, Composer, SafeConstructor, BaseResolver):
    """YAML 1.2 Core Schema loader blocking aliases, duplicate keys, and YAML 1.1 coercions."""

    yaml_implicit_resolvers: dict[Any, list[tuple[str, re.Pattern[str]]]] = {}

    def __init__(self, stream: Any) -> None:
        Reader.__init__(self, stream)
        Scanner.__init__(self)
        Parser.__init__(self)
        Composer.__init__(self)
        SafeConstructor.__init__(self)
        BaseResolver.__init__(self)
        self._node_count = 0
        self._depth = 0
        self.ambiguous_yaml11_keys: list[str] = []

    def compose_node(self, parent: yaml.Node | None, index: Any) -> yaml.Node:
        if self.check_event(yaml.AliasEvent):
            raise ValueError("YAML aliases are forbidden")
        self._node_count += 1
        if self._node_count > CONTRACT_MAX_YAML_NODES:
            raise ValueError(
                f"YAML document exceeds maximum node count ({CONTRACT_MAX_YAML_NODES})"
            )
        self._depth += 1
        if self._depth > CONTRACT_MAX_YAML_DEPTH:
            raise ValueError(
                f"YAML document exceeds maximum nesting depth ({CONTRACT_MAX_YAML_DEPTH})"
            )
        try:
            return Composer.compose_node(self, parent, index)
        finally:
            self._depth -= 1


def _construct_core_null(loader: _HardenedYAMLLoader, node: yaml.ScalarNode) -> None:
    loader.construct_scalar(node)
    return None


def _construct_core_bool(loader: _HardenedYAMLLoader, node: yaml.ScalarNode) -> bool:
    return str(loader.construct_scalar(node)).lower() == "true"


def _construct_core_int(loader: _HardenedYAMLLoader, node: yaml.ScalarNode) -> int:
    val = str(loader.construct_scalar(node))
    if val.startswith(("0o", "0O")):
        return int(val[2:], 8)
    if val.startswith(("0x", "0X")):
        return int(val[2:], 16)
    return int(val, 10)


def _construct_core_float(loader: _HardenedYAMLLoader, node: yaml.ScalarNode) -> float:
    val = str(loader.construct_scalar(node)).lower()
    if val in (".inf", "+.inf"):
        return math.inf
    if val == "-.inf":
        return -math.inf
    if val == ".nan":
        return math.nan
    return float(val)


def _construct_strict_mapping(
    loader: _HardenedYAMLLoader, node: yaml.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        if (
            isinstance(key_node, yaml.ScalarNode)
            and not key_node.style
            and key_node.value in YAML11_DIVERGENT_BOOL_KEYS
        ):
            msg = f"ambiguous unquoted YAML 1.1 key {key_node.value!r}"
            if msg not in loader.ambiguous_yaml11_keys:
                loader.ambiguous_yaml11_keys.append(msg)
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise _DuplicateYAMLKeyError(f"duplicate YAML mapping key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


for _tag, _regex, _first in (
    ("tag:yaml.org,2002:null", _CORE_NULL_RE, list("~nN") + [""]),
    ("tag:yaml.org,2002:bool", _CORE_BOOL_RE, list("tTfF")),
    ("tag:yaml.org,2002:int", _CORE_INT_RE, list("-+0123456789")),
    ("tag:yaml.org,2002:float", _CORE_FLOAT_RE, list("-+.0123456789")),
):
    _HardenedYAMLLoader.add_implicit_resolver(_tag, _regex, _first)

_HardenedYAMLLoader.add_constructor("tag:yaml.org,2002:null", _construct_core_null)
_HardenedYAMLLoader.add_constructor("tag:yaml.org,2002:bool", _construct_core_bool)
_HardenedYAMLLoader.add_constructor("tag:yaml.org,2002:int", _construct_core_int)
_HardenedYAMLLoader.add_constructor("tag:yaml.org,2002:float", _construct_core_float)
_HardenedYAMLLoader.add_constructor(BaseResolver.DEFAULT_MAPPING_TAG, _construct_strict_mapping)


def _load_yaml_core(text: str) -> tuple[Any, list[str]]:
    loader = _HardenedYAMLLoader(text)
    try:
        data = loader.get_single_data()
        return data, list(loader.ambiguous_yaml11_keys)
    finally:
        loader.dispose()


# ---------------------------------------------------------------------------
# Internal Data Structures & Utilities
# ---------------------------------------------------------------------------


@dataclass
class _ParsedDoc:
    frontmatter: dict[str, Any]
    body: str
    has_frontmatter: bool
    ambiguous_yaml11_keys: list[str] = field(default_factory=list)


@dataclass
class _ConceptRecord:
    concept_id: str
    rel_path: str
    abs_path: Path
    raw_text: str
    doc: _ParsedDoc


@dataclass(frozen=True)
class _ContractField:
    contract_path: str
    resource: str
    field: str


class _Collector:
    """Collects ODKN/OKF validation errors and warnings."""

    def __init__(self) -> None:
        self.errors: list[dict[str, Any]] = []
        self.warnings: list[dict[str, Any]] = []

    def error(self, rule: str, path: str, message: str) -> None:
        self.errors.append({"rule": rule, "path": path, "message": message})

    def warn(self, rule: str, path: str, message: str) -> None:
        self.warnings.append({"rule": rule, "path": path, "message": message})


def sha256_file(path: Path) -> str:
    """Compute lowercase SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _blank(value: Any) -> bool:
    return value is None or value == "" or value == []


def _as_dict_list(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def _starts_with_frontmatter(text: str) -> bool:
    lines = text.splitlines()
    return bool(lines) and lines[0].rstrip("\r") == "---"


def _parse_markdown(text: str) -> _ParsedDoc:
    """Parse Markdown frontmatter under hardened YAML 1.2 Core Schema rules."""
    if not _starts_with_frontmatter(text):
        return _ParsedDoc(frontmatter={}, body=text, has_frontmatter=False)

    lines = text.splitlines(keepends=True)
    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        raise ValueError("unterminated YAML frontmatter: missing closing '---'")

    fm_text = "".join(lines[1:end_idx])
    body = "".join(lines[end_idx + 1 :])
    try:
        data, ambiguous = _load_yaml_core(fm_text)
    except _DuplicateYAMLKeyError:
        raise
    except yaml.YAMLError as exc:
        first_line = str(exc).splitlines()[0]
        raise ValueError(f"invalid YAML frontmatter: {first_line}") from exc

    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter must be a mapping")
    return _ParsedDoc(
        frontmatter=data,
        body=body,
        has_frontmatter=True,
        ambiguous_yaml11_keys=ambiguous,
    )


def _scan_ipi(text: str) -> str:
    """Scan UTF-8 text for HTML comments, invisible tags, BiDi overrides, or zero-width chars."""
    for ch in text:
        cp = ord(ch)
        if 0xE0000 <= cp <= 0xE007F:
            return f"IPI detected: invisible Unicode tag U+{cp:04X}"
        if (0x202A <= cp <= 0x202E) or (0x2066 <= cp <= 0x2069):
            return f"IPI detected: bidirectional control character U+{cp:04X}"
        if cp in (0x200B, 0x200C, 0x200D, 0xFEFF):
            return f"IPI detected: zero-width character U+{cp:04X}"
    if HTML_COMMENT_RE.search(text):
        return "IPI detected: hidden HTML comment ('<!-- ... -->') forbidden in ODKN markdown"
    return ""


def _parse_rfc3339(value: Any, *, require_datetime: bool = False) -> datetime | None:
    """Parse RFC 3339 date-time with offset (and optionally YYYY-MM-DD date)."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return None
        return value.astimezone(timezone.utc)
    if isinstance(value, date) and not require_datetime:
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    if not isinstance(value, str):
        return None
    s = value.strip()
    if not s:
        return None
    if DATE_RE.match(s):
        if require_datetime:
            return None
        try:
            d = date.fromisoformat(s)
            return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        except ValueError:
            return None
    if not DATETIME_RE.match(s):
        return None
    try:
        norm = s[:-1] + "+00:00" if s[-1] in ("Z", "z") else s
        return datetime.fromisoformat(norm).astimezone(timezone.utc)
    except ValueError:
        return None


def _is_valid_iso_duration(value: Any) -> bool:
    if not isinstance(value, str) or not value:
        return False
    if value in ("P", "PT") or value.endswith("T"):
        return False
    return bool(ISO_DURATION_RE.match(value))


def _is_valid_wgs84_bbox(bbox: Sequence[Any]) -> bool:
    if len(bbox) != 4 or not all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in bbox
    ):
        return False
    west, south, east, north = bbox
    return bool(
        -180 <= west <= 180
        and -180 <= east <= 180
        and -90 <= south <= 90
        and -90 <= north <= 90
        and south <= north
    )


def _is_inside(bundle_root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(bundle_root.resolve())
    except ValueError:
        return False
    return True


def _resolve_bundle_rel(concept_rel_path: str, raw_ref: str) -> str:
    """Resolve a bundle-local path relative to concept_rel_path without escaping bundle root."""
    if not isinstance(raw_ref, str) or not raw_ref:
        raise ValueError("empty local path")
    if any(ch in raw_ref for ch in " \t\r\n\\"):
        raise ValueError("whitespace or backslash not allowed in bundle path")
    clean = unquote(raw_ref.split("#", 1)[0].split("?", 1)[0])
    if not clean:
        raise ValueError("empty target path before fragment/query")
    raw_parts = clean.lstrip("/").split("/")
    if ".." in raw_parts:
        raise ValueError("path traversal segment '..' is forbidden")
    if clean.startswith("/"):
        joined = posixpath.normpath(clean.lstrip("/"))
    else:
        base_dir = posixpath.dirname(concept_rel_path)
        joined = posixpath.normpath(posixpath.join(base_dir, clean))
    if joined in ("", ".", "..") or joined.startswith("../"):
        raise ValueError("path escapes bundle root")
    return joined


def _validate_curie_or_uri(ref: str, prefixes: Mapping[str, str]) -> str:
    if ref.startswith(("https://", "http://")):
        if not HTTP_IRI_RE.match(ref):
            return f"invalid HTTP(S) IRI {ref!r}"
        return ""
    if ":" not in ref:
        return "must be http(s):// URI or declared CURIE"
    if not CURIE_RE.match(ref):
        return f"invalid CURIE syntax {ref!r}"
    if re.search(r"(:|/)\.\.($|/)", ref):
        return "path traversal '..' forbidden in CURIE"
    prefix = ref.split(":", 1)[0]
    if prefix in DISALLOWED_CURIE_SCHEMES:
        return f"disallowed URI scheme {prefix!r}"
    if prefix not in prefixes:
        return f"undeclared CURIE prefix {prefix!r}"
    return ""


def _prose_lines(body: str) -> list[tuple[int, str]]:
    """Return (offset, line) for body lines outside fenced and indented code blocks."""
    out: list[tuple[int, str]] = []
    fence: str | None = None
    for offset, line in enumerate(body.splitlines()):
        stripped = line.lstrip()
        if fence is None and stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            continue
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        if line.startswith(("    ", "\t")):
            continue
        out.append((offset, INLINE_CODE_RE.sub("", line)))
    return out


def _count_computation_fences(body: str) -> int:
    """Count fenced code blocks under a '# Computation' heading (OKF §10.3)."""
    level: int | None = None
    count = 0
    fence: str | None = None
    for line in body.splitlines():
        stripped = line.lstrip()
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        if stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            if level is not None:
                count += 1
            continue
        match = HEADING_RE.match(line)
        if match:
            depth = len(match.group(1))
            if level is not None and depth <= level:
                break
            if level is None and match.group(2).strip().lower() == "computation":
                level = depth
    return count


def _resolve_category(
    fm: Mapping[str, Any],
    xodkn: Mapping[str, Any] | None,
    type_map: Mapping[str, str],
) -> str:
    if isinstance(xodkn, Mapping):
        cls = xodkn.get("class")
        if isinstance(cls, str) and cls:
            return cls
    typ = fm.get("type")
    if isinstance(typ, str) and typ:
        low = typ.strip().lower()
        if low in type_map:
            return type_map[low]
        if low in DEFAULT_TYPE_CATEGORY:
            return DEFAULT_TYPE_CATEGORY[low]
    return "generic"


def _extract_tlp_tags(fm: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    tags = fm.get("tags")
    items: list[str] = []
    if isinstance(tags, str) and tags:
        items.append(tags)
    elif isinstance(tags, list):
        items.extend(elem for elem in tags if isinstance(elem, str) and elem)
    valid: list[str] = []
    invalid: list[str] = []
    for tag in items:
        if not tag.strip().lower().startswith("tlp:"):
            continue
        if tag in TLP_RANK:
            valid.append(tag)
        else:
            invalid.append(tag)
    return valid, invalid


# ---------------------------------------------------------------------------
# Contract Extraction & Variable Fragment Resolution
# ---------------------------------------------------------------------------


def _unescape_json_pointer(token: str) -> str:
    return unquote(token).replace("~1", "/").replace("~0", "~")


def _standalone_schema_res_name(contract_rel: str) -> str:
    base = posixpath.basename(contract_rel)
    if base.lower().endswith(".schema.json"):
        return base[: -len(".schema.json")]
    return Path(base).stem


def _parse_contract_file(abs_path: Path, rel_path: str) -> Any:
    raw = abs_path.read_bytes()
    if len(raw) > CONTRACT_MAX_BYTES:
        raise ValueError(f"contract {rel_path!r} exceeds maximum size ({CONTRACT_MAX_BYTES} bytes)")
    text = raw.decode("utf-8")
    if rel_path.lower().endswith(".json"):
        return json.loads(text)
    parsed, _ = _load_yaml_core(text)
    return parsed


def _extract_frictionless_fields(
    bundle_root: Path, contract_rel: str, parsed: Mapping[str, Any]
) -> list[_ContractField]:
    fields: list[_ContractField] = []

    def _collect(res_name: str, flist: Any) -> None:
        if not isinstance(flist, list):
            return
        for item in flist:
            if isinstance(item, dict):
                fname = item.get("name")
                if isinstance(fname, str) and fname:
                    fields.append(_ContractField(contract_rel, res_name, fname))

    if isinstance(parsed.get("resources"), list):
        for res in parsed["resources"]:
            if not isinstance(res, dict):
                continue
            res_name = str(res.get("name") or "")
            schema = res.get("schema")
            if isinstance(schema, dict):
                _collect(res_name, schema.get("fields"))
            elif isinstance(schema, str) and not schema.startswith(("http://", "https://")):
                schema_rel = _resolve_bundle_rel(contract_rel, schema)
                schema_abs = bundle_root / schema_rel
                if schema_abs.is_file() and _is_inside(bundle_root, schema_abs):
                    ext = _parse_contract_file(schema_abs, schema_rel)
                    if isinstance(ext, dict):
                        target_res = res_name or _standalone_schema_res_name(schema_rel)
                        _collect(target_res, ext.get("fields"))
    elif isinstance(parsed.get("fields"), list):
        _collect(_standalone_schema_res_name(contract_rel), parsed.get("fields"))
    return fields


def _extract_odcs_fields(contract_rel: str, parsed: Mapping[str, Any]) -> list[_ContractField]:
    fields: list[_ContractField] = []
    if isinstance(parsed.get("schema"), list):
        for tbl in parsed["schema"]:
            if not isinstance(tbl, dict):
                continue
            res_name = str(tbl.get("name") or "")
            for prop in tbl.get("properties") or []:
                if isinstance(prop, dict):
                    fname = prop.get("name")
                    if isinstance(fname, str) and fname:
                        fields.append(_ContractField(contract_rel, res_name, fname))
    elif isinstance(parsed.get("dataset"), list):
        for tbl in parsed["dataset"]:
            if not isinstance(tbl, dict):
                continue
            res_name = str(tbl.get("table") or tbl.get("name") or "")
            for col in tbl.get("columns") or []:
                if isinstance(col, dict):
                    fname = col.get("column") or col.get("name")
                    if isinstance(fname, str) and fname:
                        fields.append(_ContractField(contract_rel, res_name, fname))
    return fields


def _extract_openapi_fields(contract_rel: str, parsed: Mapping[str, Any]) -> list[_ContractField]:
    fields: list[_ContractField] = []
    comps = parsed.get("components")
    if not isinstance(comps, dict):
        return fields
    schemas = comps.get("schemas")
    if not isinstance(schemas, dict):
        return fields
    for model_name, schema_obj in schemas.items():
        if not isinstance(schema_obj, dict):
            continue
        props = schema_obj.get("properties")
        if not isinstance(props, dict):
            continue
        for prop_name in props:
            if isinstance(prop_name, str) and prop_name:
                fields.append(_ContractField(contract_rel, str(model_name), prop_name))
    return fields


def _extract_contract_fields(
    bundle_root: Path, contract_rel: str, parsed: Any
) -> tuple[str, list[_ContractField]]:
    """Detect contract kind and extract (kind, fields) from a parsed contract object."""
    if not isinstance(parsed, dict):
        return "", []
    if isinstance(parsed.get("resources"), list) or (
        isinstance(parsed.get("fields"), list) and "openapi" not in parsed
    ):
        return "frictionless", _extract_frictionless_fields(bundle_root, contract_rel, parsed)
    if (
        "apiVersion" in parsed
        and parsed.get("kind") == "DataContract"
        and isinstance(parsed.get("schema"), list)
    ) or ("apiVersion" in parsed and isinstance(parsed.get("dataset"), list)):
        return "odcs", _extract_odcs_fields(contract_rel, parsed)
    oas = parsed.get("openapi")
    if isinstance(oas, str) and oas.startswith("3.") and isinstance(parsed.get("components"), dict):
        return "openapi", _extract_openapi_fields(contract_rel, parsed)
    return "", []


def _resolve_contract_fragment(
    kind: str, fragment: str, fields: Sequence[_ContractField]
) -> _ContractField | None:
    frag = fragment.lstrip("#").strip()
    if not frag:
        return None
    if kind == "frictionless":
        if frag.startswith("/fields/"):
            target = _unescape_json_pointer(frag[len("/fields/") :])
            return next((f for f in fields if f.field == target), None)
        if "/" in frag and not frag.startswith("/"):
            res_part, field_part = frag.split("/", 1)
            r_dec, f_dec = unquote(res_part), unquote(field_part)
            return next((f for f in fields if f.resource == r_dec and f.field == f_dec), None)
        target = unquote(frag.lstrip("/"))
        matches = [f for f in fields if f.field == target]
        return matches[0] if len(matches) == 1 else None

    if kind == "odcs":
        if frag.startswith("/"):
            parts = [_unescape_json_pointer(p) for p in frag.lstrip("/").split("/")]
            if len(parts) == 4 and (
                (parts[0] == "schema" and parts[2] == "properties")
                or (parts[0] == "dataset" and parts[2] == "columns")
            ):
                return next(
                    (f for f in fields if f.resource == parts[1] and f.field == parts[3]), None
                )
            return None
        if "/" in frag:
            res_part, field_part = frag.split("/", 1)
            r_dec, f_dec = unquote(res_part), unquote(field_part)
            return next((f for f in fields if f.resource == r_dec and f.field == f_dec), None)
        return None

    if kind == "openapi":
        if frag.startswith("/"):
            parts = [_unescape_json_pointer(p) for p in frag.lstrip("/").split("/")]
            if (
                len(parts) == 5
                and parts[0] == "components"
                and parts[1] == "schemas"
                and parts[3] == "properties"
            ):
                return next(
                    (f for f in fields if f.resource == parts[2] and f.field == parts[4]), None
                )
            return None
        if "/" in frag:
            res_part, field_part = frag.split("/", 1)
            r_dec, f_dec = unquote(res_part), unquote(field_part)
            return next((f for f in fields if f.resource == r_dec and f.field == f_dec), None)
        return None

    return None


# ---------------------------------------------------------------------------
# Root index.md, .gitattributes, and Reserved Navigation Validation
# ---------------------------------------------------------------------------


def _validate_root_index(
    bundle_root: Path,
    collector: _Collector,
) -> tuple[str | None, dict[str, str], dict[str, str], str]:
    """Validate root index.md and return (okf_version, prefixes, type_map, tlp_ceiling)."""
    root_index = bundle_root / "index.md"
    prefixes: dict[str, str] = {}
    type_map: dict[str, str] = {}
    tlp_ceiling = ""
    okf_version: str | None = None

    if not root_index.is_file():
        collector.error("ODKN-E001", "index.md", "Bundle root 'index.md' is missing")
        return okf_version, prefixes, type_map, tlp_ceiling

    raw_text = root_index.read_text(encoding="utf-8")
    if ipi_msg := _scan_ipi(raw_text):
        collector.warn("ODKN-W006", "index.md", ipi_msg)

    try:
        doc = _parse_markdown(raw_text.lstrip(BOM))
    except _DuplicateYAMLKeyError as exc:
        collector.error("E007", "index.md", str(exc))
        return okf_version, prefixes, type_map, tlp_ceiling
    except ValueError as exc:
        collector.error("ODKN-E001", "index.md", str(exc))
        return okf_version, prefixes, type_map, tlp_ceiling

    if not doc.has_frontmatter:
        collector.error("ODKN-E001", "index.md", "Root index.md must declare YAML frontmatter")
        return okf_version, prefixes, type_map, tlp_ceiling

    for amb in doc.ambiguous_yaml11_keys:
        collector.warn("ODKN-W007", "index.md", amb)

    fm = doc.frontmatter
    raw_ver = fm.get("okf_version")
    if isinstance(raw_ver, str):
        okf_version = raw_ver
    if raw_ver != "0.3":
        collector.error(
            "ODKN-E002",
            "index.md",
            f'Root index.md must declare okf_version: "0.3" (string); found {raw_ver!r}',
        )

    lic = fm.get("license")
    if isinstance(lic, str) and lic:
        if not SPDX_RE.match(lic):
            try:
                lic_rel = _resolve_bundle_rel("index.md", lic)
                lic_exists = (bundle_root / lic_rel).exists()
            except ValueError:
                lic_exists = False
            if not lic_exists:
                collector.warn(
                    "W116",
                    "index.md",
                    f"license {lic!r} is neither a valid SPDX expression nor a bundle file",
                )

    raw_x = fm.get("x-odkn")
    if raw_x is None:
        return okf_version, prefixes, type_map, tlp_ceiling
    if not isinstance(raw_x, dict):
        collector.error("ODKN-E001", "index.md", "x-odkn must be a YAML mapping")
        return okf_version, prefixes, type_map, tlp_ceiling

    forbidden_keys = sorted(k for k in raw_x if k in CONCEPT_ONLY_XODKN_KEYS)
    if forbidden_keys:
        collector.error(
            "ODKN-E002",
            "index.md",
            f"Root index.md x-odkn contains concept-only keys: {', '.join(forbidden_keys)}",
        )

    base_uri = raw_x.get("base_uri")
    if base_uri is not None:
        if not isinstance(base_uri, str) or not PREFIX_BASE_URI_RE.match(base_uri):
            collector.error(
                "ODKN-E002",
                "index.md",
                f"x-odkn.base_uri must be a valid http(s):// URI; found {base_uri!r}",
            )

    raw_prefixes = raw_x.get("prefixes")
    if raw_prefixes is not None:
        if not isinstance(raw_prefixes, dict):
            collector.error("ODKN-E002", "index.md", "x-odkn.prefixes must be a mapping")
        else:
            for k, v in raw_prefixes.items():
                if not isinstance(k, str) or not PREFIX_NAME_RE.match(k):
                    collector.error(
                        "ODKN-E002",
                        "index.md",
                        f"Invalid x-odkn.prefixes key {k!r}",
                    )
                    continue
                if k in DISALLOWED_CURIE_SCHEMES:
                    collector.error(
                        "ODKN-E002",
                        "index.md",
                        f"Reserved URI scheme {k!r} is forbidden in x-odkn.prefixes",
                    )
                    continue
                if not isinstance(v, str) or not PREFIX_BASE_URI_RE.match(v):
                    collector.error(
                        "ODKN-E002",
                        "index.md",
                        f"x-odkn.prefixes.{k} must be a valid http(s):// base URI; found {v!r}",
                    )
                    continue
                prefixes[k] = v

    raw_type_map = raw_x.get("type_map")
    if raw_type_map is not None:
        if not isinstance(raw_type_map, dict):
            collector.error("ODKN-E002", "index.md", "x-odkn.type_map must be a mapping")
        else:
            for k, v in raw_type_map.items():
                if not isinstance(k, str) or not isinstance(v, str) or v not in VALID_CATEGORIES:
                    collector.error(
                        "ODKN-E002",
                        "index.md",
                        f"x-odkn.type_map[{k!r}] must map to one of "
                        f"{sorted(VALID_CATEGORIES)}; found {v!r}",
                    )
                else:
                    type_map[k.lower()] = v

    did = raw_x.get("did")
    if did is not None and (not isinstance(did, str) or not DID_RE.match(did)):
        collector.error("ODKN-E002", "index.md", f"Invalid x-odkn.did {did!r}")

    trust_policy = raw_x.get("trust_policy")
    if trust_policy is not None and trust_policy not in VALID_TRUST_POLICIES:
        collector.error(
            "ODKN-E002",
            "index.md",
            f"x-odkn.trust_policy must be one of {sorted(VALID_TRUST_POLICIES)}; "
            f"found {trust_policy!r}",
        )

    raw_ceiling = raw_x.get("tlp_ceiling")
    if raw_ceiling is not None:
        if raw_ceiling == "TLP:RED":
            collector.error(
                "ODKN-E011",
                "index.md",
                "TLP:RED MUST NOT be published in an ODKN Git repository (x-odkn.tlp_ceiling)",
            )
        elif not isinstance(raw_ceiling, str) or raw_ceiling not in TLP_RANK:
            collector.error(
                "ODKN-E011",
                "index.md",
                f"Invalid x-odkn.tlp_ceiling {raw_ceiling!r}",
            )
        else:
            tlp_ceiling = raw_ceiling

    return okf_version, prefixes, type_map, tlp_ceiling


def _validate_gitattributes(bundle_root: Path, collector: _Collector) -> None:
    ga = bundle_root / ".gitattributes"
    if not ga.is_file():
        collector.error(
            "ODKN-E003",
            ".gitattributes",
            "Bundle root '.gitattributes' is required to enforce LF line endings (eol=lf)",
        )
        return
    content = ga.read_text(encoding="utf-8", errors="replace")
    if "eol=lf" not in content:
        collector.error(
            "ODKN-E002",
            ".gitattributes",
            "'.gitattributes' must declare 'eol=lf' to preserve canonical LF bytes",
        )


def _validate_log_file(rel_path: str, text: str, collector: _Collector) -> None:
    if ipi_msg := _scan_ipi(text):
        collector.warn("ODKN-W006", rel_path, ipi_msg)
    clean = text.lstrip(BOM)
    if _starts_with_frontmatter(clean):
        collector.error("E006", rel_path, "log.md must not have YAML frontmatter (OKF §9)")
    dates: list[str] = []
    for line in clean.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if DATE_RE.match(heading):
                dates.append(heading)
            else:
                collector.error(
                    "E005",
                    rel_path,
                    f"log.md date heading must use '## YYYY-MM-DD'; found {heading!r}",
                )
    for newer, older in zip(dates, dates[1:], strict=False):
        if older > newer:
            collector.warn(
                "W118",
                rel_path,
                f"log.md must order headings newest-first; {older} follows {newer}",
            )


def _validate_subdir_index(rel_path: str, text: str, collector: _Collector) -> None:
    if ipi_msg := _scan_ipi(text):
        collector.warn("ODKN-W006", rel_path, ipi_msg)
    if _starts_with_frontmatter(text.lstrip(BOM)):
        collector.error(
            "E004",
            rel_path,
            "Subdirectory index.md must not have YAML frontmatter (OKF §8)",
        )


# ---------------------------------------------------------------------------
# Concept Validation
# ---------------------------------------------------------------------------


def _check_local_path_field(
    bundle_root: Path,
    concept_rel: str,
    field_name: str,
    value: str,
    collector: _Collector,
) -> str | None:
    """Validate path confinement and existence for a local frontmatter path field."""
    if SCHEME_RE.match(value) or value.startswith("//"):
        return None
    clean_no_frag = unquote(value.split("#", 1)[0].split("?", 1)[0])
    if not clean_no_frag:
        return None
    if any(ch in value for ch in " \t\r\n\\"):
        collector.error(
            "ODKN-E003",
            concept_rel,
            f"{field_name} {value!r} contains disallowed whitespace or backslash",
        )
        return None
    if ".." in clean_no_frag.lstrip("/").split("/"):
        collector.error(
            "ODKN-E003",
            concept_rel,
            f"{field_name} {value!r} contains forbidden traversal segment '..'",
        )
        return None

    try:
        resolved_rel = _resolve_bundle_rel(concept_rel, clean_no_frag)
    except ValueError as exc:
        collector.error("ODKN-E003", concept_rel, f"{field_name} {value!r}: {exc}")
        return None

    target_abs = bundle_root / resolved_rel
    if target_abs.exists():
        if not _is_inside(bundle_root, target_abs):
            collector.error(
                "ODKN-E003",
                concept_rel,
                f"{field_name} {value!r} resolves outside bundle root via symlink",
            )
            return None
        return resolved_rel

    # Check if a bare path only existed as v0.2 bundle-root fallback
    if not clean_no_frag.startswith(("/", "./")):
        alt_rel = posixpath.normpath(clean_no_frag)
        alt_abs = bundle_root / alt_rel
        if alt_abs.exists() and _is_inside(bundle_root, alt_abs):
            collector.warn(
                "W119",
                concept_rel,
                f"{field_name} {value!r} resolves only from bundle root; use leading '/{alt_rel}'",
            )
            return alt_rel

    collector.error(
        "ODKN-E003",
        concept_rel,
        f"{field_name} {value!r} does not exist inside bundle root",
    )
    return None


def _validate_xodkn_concept(
    bundle_root: Path,
    concept: _ConceptRecord,
    xodkn: dict[str, Any],
    prefixes: Mapping[str, str],
    type_map: Mapping[str, str],
    collector: _Collector,
) -> None:
    fm = concept.doc.frontmatter
    rel = concept.rel_path

    forbidden = sorted(k for k in xodkn if k in BUNDLE_ONLY_XODKN_KEYS)
    if forbidden:
        collector.error(
            "ODKN-E002",
            rel,
            f"Concept x-odkn contains bundle-only keys: {', '.join(forbidden)}",
        )

    if xodkn.get("drift") is not None:
        collector.warn(
            "ODKN-W007",
            rel,
            "Inline x-odkn.drift is deprecated; move drift state to .odkn/drift/",
        )

    cls = xodkn.get("class")
    if cls is not None and (not isinstance(cls, str) or cls not in VALID_CATEGORIES):
        collector.error(
            "ODKN-E002",
            rel,
            f"x-odkn.class must be one of {sorted(VALID_CATEGORIES)}; found {cls!r}",
        )

    category = _resolve_category(fm, xodkn, type_map)
    is_deprecated = fm.get("status") == "deprecated"

    # Coverage checks (DCAT-3 temporal + RFC 7946 WGS84 spatial_bbox)
    coverage = xodkn.get("coverage")
    if coverage is not None:
        if not isinstance(coverage, dict):
            collector.error("ODKN-E002", rel, "x-odkn.coverage must be a mapping")
        else:
            temporal = coverage.get("temporal")
            bbox = coverage.get("spatial_bbox")
            if temporal is None and bbox is None:
                collector.error(
                    "ODKN-E002",
                    rel,
                    "x-odkn.coverage must declare 'temporal' and/or 'spatial_bbox'",
                )
            if bbox is not None and not _is_valid_wgs84_bbox(
                bbox if isinstance(bbox, list) else []
            ):
                collector.error(
                    "ODKN-E002",
                    rel,
                    f"Invalid WGS84 spatial_bbox {bbox!r} (expected [W, S, E, N], S <= N)",
                )
            if temporal is not None:
                if not isinstance(temporal, dict) or _blank(temporal.get("start")):
                    collector.error(
                        "ODKN-E002",
                        rel,
                        "x-odkn.coverage.temporal must be a mapping with 'start'",
                    )
                else:
                    t_start = _parse_rfc3339(temporal.get("start"), require_datetime=False)
                    if t_start is None:
                        collector.error(
                            "ODKN-E002",
                            rel,
                            f"Invalid coverage.temporal.start {temporal.get('start')!r}",
                        )
                    if not _blank(temporal.get("end")):
                        t_end = _parse_rfc3339(temporal.get("end"), require_datetime=False)
                        if t_end is None:
                            collector.error(
                                "ODKN-E002",
                                rel,
                                f"Invalid coverage.temporal.end {temporal.get('end')!r}",
                            )
                        elif t_start is not None and t_start > t_end:
                            collector.error(
                                "ODKN-E002",
                                rel,
                                f"coverage.temporal.start {temporal.get('start')!r} "
                                f"is after end {temporal.get('end')!r}",
                            )
                    ap = temporal.get("accrual_periodicity")
                    if ap is not None and not _is_valid_iso_duration(ap):
                        collector.error(
                            "ODKN-E002",
                            rel,
                            f"Invalid ISO 8601 duration in accrual_periodicity: {ap!r}",
                        )

    # Contracts eligibility & standard checks
    contracts = _as_dict_list(xodkn.get("contracts"))
    if contracts and category in ("generic", "metric", "computation"):
        collector.warn(
            "ODKN-W001",
            rel,
            f"x-odkn.contracts is only eligible on 'data' or 'service' (found {category!r})",
        )
    for ctr in contracts:
        std = ctr.get("standard")
        if not isinstance(std, str) or not STANDARD_RE.match(std):
            collector.error(
                "ODKN-E002",
                rel,
                f"x-odkn.contracts entry requires valid 'standard' (<name>/<ver>); found {std!r}",
            )
        else:
            if category == "data" and not std.startswith(DATA_CONTRACT_PREFIXES):
                collector.warn(
                    "ODKN-W003",
                    rel,
                    f"Contract standard {std!r} is incompatible with category 'data'",
                )
            if category == "service" and not std.startswith(SERVICE_CONTRACT_PREFIXES):
                collector.warn(
                    "ODKN-W003",
                    rel,
                    f"Contract standard {std!r} is incompatible with category 'service'",
                )

    # Metadata entries
    metadata_entries = _as_dict_list(xodkn.get("metadata"))
    for entry in metadata_entries:
        std = entry.get("standard")
        if not isinstance(std, str) or not STANDARD_RE.match(std):
            collector.error(
                "ODKN-E002",
                rel,
                f"x-odkn.metadata entry requires valid 'standard'; found {std!r}",
            )

    # Lineage eligibility & PROV relation checks
    lineage = _as_dict_list(xodkn.get("lineage"))
    if lineage and category == "generic":
        collector.warn(
            "ODKN-W002",
            rel,
            "x-odkn.lineage is not eligible on category 'generic'",
        )
    for lin in lineage:
        rel_pred = lin.get("relation")
        std = lin.get("standard")
        if _blank(rel_pred) and _blank(std):
            collector.error(
                "ODKN-E002",
                rel,
                "x-odkn.lineage entry requires 'relation' and/or 'standard'",
            )
        if isinstance(rel_pred, str) and rel_pred and rel_pred not in RECOMMENDED_PROV:
            collector.warn("ODKN-W004", rel, f"Non-standard PROV relation {rel_pred!r}")

    # Relations SKOS predicate checks
    relations = _as_dict_list(xodkn.get("relations"))
    for rel_item in relations:
        pred = rel_item.get("predicate")
        if not isinstance(pred, str) or not pred.strip():
            collector.error("ODKN-E002", rel, "x-odkn.relations entry requires 'predicate'")
        elif pred not in RECOMMENDED_SKOS:
            collector.warn("ODKN-W004", rel, f"Non-standard SKOS predicate {pred!r}")

    # Dual-pointer locator validation (path, ref, sha256)
    def _check_locators(
        section: str,
        entries: list[dict[str, Any]],
        *,
        deprecated_require_local: bool,
    ) -> None:
        for entry in entries:
            p_val = str(entry.get("path") or "").strip()
            r_val = str(entry.get("ref") or "").strip()
            h_val = str(entry.get("sha256") or "").strip()

            if not p_val and not r_val:
                collector.error(
                    "ODKN-E002",
                    rel,
                    f"x-odkn.{section} entry must specify 'path' and/or 'ref'",
                )
                continue

            if r_val:
                ref_err = _validate_curie_or_uri(r_val, prefixes)
                if ref_err:
                    collector.error("ODKN-E004", rel, f"x-odkn.{section} ref {r_val!r}: {ref_err}")

            if h_val and not SHA256_HEX_RE.match(h_val):
                collector.error(
                    "ODKN-E005",
                    rel,
                    f"x-odkn.{section} sha256 {h_val!r} must be a 64-character hex digest",
                )

            if p_val and r_val and not h_val:
                collector.error(
                    "ODKN-E005",
                    rel,
                    f"x-odkn.{section} entry with both 'path' and 'ref' requires 'sha256'",
                )

            if is_deprecated and deprecated_require_local and r_val and (not p_val or not h_val):
                collector.error(
                    "ODKN-E006",
                    rel,
                    f"Deprecated concept x-odkn.{section} entry with 'ref' requires "
                    "local 'path' and 'sha256'",
                )

            if p_val:
                resolved = _check_local_path_field(
                    bundle_root, rel, f"x-odkn.{section}.path", p_val, collector
                )
                if resolved and h_val and SHA256_HEX_RE.match(h_val):
                    target_abs = bundle_root / resolved
                    if target_abs.is_file():
                        actual = sha256_file(target_abs)
                        if actual.lower() != h_val.lower():
                            collector.error(
                                "ODKN-E005",
                                resolved,
                                f"sha256 mismatch for {resolved}: expected {h_val}, got {actual}",
                            )

    _check_locators("metadata", metadata_entries, deprecated_require_local=True)
    _check_locators("contracts", contracts, deprecated_require_local=True)
    _check_locators("lineage", lineage, deprecated_require_local=False)
    _check_locators("relations", relations, deprecated_require_local=False)
    _check_locators(
        "distributions", _as_dict_list(xodkn.get("distributions")), deprecated_require_local=False
    )
    _check_locators(
        "in_series", _as_dict_list(xodkn.get("in_series")), deprecated_require_local=False
    )


def _validate_attested_computation(
    bundle_root: Path, concept: _ConceptRecord, collector: _Collector
) -> None:
    fm = concept.doc.frontmatter
    rel = concept.rel_path

    if _blank(fm.get("runtime")) or not isinstance(fm.get("runtime"), str):
        collector.error(
            "ODKN-E002",
            rel,
            "Attested Computation requires a non-empty string 'runtime' (OKF §10.2)",
        )

    params = fm.get("parameters")
    if not isinstance(params, list) or len(params) == 0:
        collector.error(
            "ODKN-E002",
            rel,
            "Attested Computation requires a non-empty 'parameters' list (OKF §10.2)",
        )
    else:
        for idx, entry in enumerate(params):
            if (
                not isinstance(entry, dict)
                or _blank(entry.get("name"))
                or _blank(entry.get("type"))
            ):
                collector.error(
                    "ODKN-E002",
                    rel,
                    f"parameters[{idx}] requires 'name' and 'type' (OKF §10.2)",
                )

    fences = _count_computation_fences(concept.doc.body)
    comp_path = fm.get("computation")
    if not _blank(comp_path):
        if isinstance(comp_path, str):
            _check_local_path_field(bundle_root, rel, "computation", comp_path, collector)
        if fences > 0:
            collector.error(
                "ODKN-E002",
                rel,
                "Attested Computation with 'computation' path must not also include fenced "
                "code blocks under '# Computation' (OKF §10.3)",
            )
    elif fences != 1:
        collector.error(
            "ODKN-E002",
            rel,
            "Attested Computation without 'computation' path must contain exactly 1 fenced "
            f"code block under '# Computation' (found {fences})",
        )


def _validate_variable_binding(
    bundle_root: Path,
    concept: _ConceptRecord,
    contract_cache: dict[str, tuple[str, list[_ContractField]]],
    collector: _Collector,
) -> None:
    res_val = concept.doc.frontmatter.get("resource")
    if not isinstance(res_val, str) or not res_val.strip():
        return
    raw_res = res_val.strip()
    if raw_res.startswith(("http://", "https://")):
        return
    if "#" not in raw_res:
        collector.error(
            "ODKN-E013",
            concept.rel_path,
            "Variable local resource must include '#<resource>/<field>' fragment pointer",
        )
        return

    contract_part, fragment = raw_res.split("#", 1)
    try:
        contract_rel = _resolve_bundle_rel(concept.rel_path, contract_part)
    except ValueError as exc:
        collector.error(
            "ODKN-E013",
            concept.rel_path,
            f"Variable contract path {contract_part!r}: {exc}",
        )
        return

    contract_abs = bundle_root / contract_rel
    if not contract_abs.is_file() or not _is_inside(bundle_root, contract_abs):
        collector.error(
            "ODKN-E013",
            concept.rel_path,
            f"Variable contract {contract_part!r} not found inside bundle",
        )
        return

    if contract_rel in contract_cache:
        kind, fields = contract_cache[contract_rel]
    else:
        try:
            parsed = _parse_contract_file(contract_abs, contract_rel)
            kind, fields = _extract_contract_fields(bundle_root, contract_rel, parsed)
        except Exception as exc:
            collector.error(
                "ODKN-E013",
                contract_rel,
                f"Failed to parse Variable contract {contract_rel!r}: {exc}",
            )
            return
        contract_cache[contract_rel] = (kind, fields)

    if not kind or _resolve_contract_fragment(kind, fragment, fields) is None:
        collector.error(
            "ODKN-E013",
            concept.rel_path,
            f"Variable fragment '#{fragment}' does not resolve to a field in {contract_rel!r}",
        )


def _validate_crosswalk_csvs(
    bundle_root: Path, concept: _ConceptRecord, collector: _Collector
) -> None:
    xodkn = concept.doc.frontmatter.get("x-odkn")
    if not isinstance(xodkn, dict):
        return
    for dist in _as_dict_list(xodkn.get("distributions")):
        p_val = str(dist.get("path") or "").strip()
        if not p_val:
            continue
        media = str(dist.get("media_type") or "").lower()
        fmt = str(dist.get("format") or "").lower()
        if not (p_val.lower().endswith(".csv") or media == "text/csv" or fmt == "csv"):
            continue
        try:
            csv_rel = _resolve_bundle_rel(concept.rel_path, p_val)
        except ValueError:
            continue
        csv_abs = bundle_root / csv_rel
        if not csv_abs.is_file() or not _is_inside(bundle_root, csv_abs):
            continue

        try:
            text = csv_abs.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            collector.error("ODKN-E013", csv_rel, "Crosswalk CSV is not valid UTF-8")
            continue

        reader = csv.DictReader(io.StringIO(text, newline=""))
        fieldnames = reader.fieldnames or []
        missing = [c for c in REQUIRED_CROSSWALK_COLUMNS if c not in fieldnames]
        if missing:
            collector.error(
                "ODKN-E013",
                csv_rel,
                f"Crosswalk CSV missing required columns: {', '.join(missing)}",
            )
            continue

        has_weight = "weight" in fieldnames
        has_rule_ref = "rule_ref" in fieldnames
        for row_num, row in enumerate(reader, start=2):
            if None in row or any(row.get(c) is None for c in REQUIRED_CROSSWALK_COLUMNS):
                collector.error("ODKN-E013", csv_rel, f"Row {row_num} has mismatched column count")
                continue
            card = (row.get("cardinality") or "").strip()
            if card not in VALID_CROSSWALK_CARDINALITIES:
                collector.error("ODKN-E013", csv_rel, f"Row {row_num} has invalid cardinality")
            vf = (row.get("valid_from") or "").strip()
            vt = (row.get("valid_to") or "").strip()
            t_from = _parse_rfc3339(vf, require_datetime=False)
            t_to = _parse_rfc3339(vt, require_datetime=False) if vt else None
            if t_from is None:
                collector.error("ODKN-E013", csv_rel, f"Row {row_num} has invalid valid_from")
            if vt and t_to is None:
                collector.error("ODKN-E013", csv_rel, f"Row {row_num} has invalid valid_to")
            if t_from is not None and t_to is not None and t_from >= t_to:
                collector.error("ODKN-E013", csv_rel, f"Row {row_num} has valid_from >= valid_to")
            if has_weight:
                w_raw = (row.get("weight") or "").strip()
                if w_raw:
                    try:
                        w_dec = Decimal(w_raw)
                        if not w_dec.is_finite() or w_dec <= 0 or w_dec > 1:
                            raise InvalidOperation
                    except InvalidOperation:
                        collector.error(
                            "ODKN-E013",
                            csv_rel,
                            f"Row {row_num} weight must be finite decimal in (0, 1]",
                        )
            if has_rule_ref:
                rr = (row.get("rule_ref") or "").strip()
                if rr:
                    try:
                        rr_rel = _resolve_bundle_rel(concept.rel_path, rr)
                    except ValueError:
                        rr_rel = ""
                    if (
                        not rr_rel
                        or not rr_rel.endswith(".md")
                        or not (bundle_root / rr_rel).is_file()
                    ):
                        collector.error(
                            "ODKN-E013",
                            csv_rel,
                            f"Row {row_num} rule_ref {rr!r} must resolve to a bundle .md file",
                        )


def _validate_concept(
    bundle_root: Path,
    concept: _ConceptRecord,
    prefixes: Mapping[str, str],
    type_map: Mapping[str, str],
    contract_cache: dict[str, tuple[str, list[_ContractField]]],
    collector: _Collector,
) -> None:
    fm = concept.doc.frontmatter
    rel = concept.rel_path

    if ipi_msg := _scan_ipi(concept.raw_text):
        collector.warn("ODKN-W006", rel, ipi_msg)

    for amb in concept.doc.ambiguous_yaml11_keys:
        collector.warn("ODKN-W007", rel, amb)

    # Required core concept metadata: type, title, description, tags, generated
    ctype = fm.get("type")
    if not isinstance(ctype, str) or not ctype.strip():
        collector.error("ODKN-E001", rel, "Concept frontmatter requires a non-empty string 'type'")
        return

    for req_key in ("title", "description"):
        val = fm.get(req_key)
        if not isinstance(val, str) or not val.strip():
            collector.error(
                "ODKN-E002",
                rel,
                f"Concept frontmatter requires a non-empty string '{req_key}'",
            )

    tags = fm.get("tags")
    if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() for t in tags):
        collector.error(
            "ODKN-E002",
            rel,
            "Concept frontmatter requires 'tags' as a YAML list of non-empty strings",
        )

    # generated: {by, at}
    gen = fm.get("generated")
    if not isinstance(gen, dict) or _blank(gen.get("by")) or _blank(gen.get("at")):
        collector.error(
            "ODKN-E002",
            rel,
            "Concept frontmatter requires 'generated: {by, at}'",
        )
    else:
        gen_by = gen.get("by")
        if not isinstance(gen_by, str) or not ACTOR_RE.match(gen_by):
            collector.error(
                "ODKN-E002",
                rel,
                f"generated.by {gen_by!r} does not match OKF actor format "
                "(<producer>/<version> or <scheme>:<id>)",
            )
        gen_at = gen.get("at")
        if _parse_rfc3339(gen_at, require_datetime=True) is None:
            collector.error(
                "ODKN-E002",
                rel,
                f"generated.at {gen_at!r} must be an RFC 3339 timestamp with timezone offset",
            )

    # verified[] (optional)
    for idx, ver in enumerate(_as_dict_list(fm.get("verified"))):
        if _blank(ver.get("by")) or _blank(ver.get("at")):
            collector.warn("W104", rel, f"verified[{idx}] requires 'by' and 'at'")
            continue
        if not isinstance(ver.get("by"), str) or not ACTOR_RE.match(ver["by"]):
            collector.warn(
                "W103", rel, f"verified[{idx}].by {ver.get('by')!r} is not a valid actor"
            )
        if _parse_rfc3339(ver.get("at"), require_datetime=True) is None:
            collector.warn(
                "W101",
                rel,
                f"verified[{idx}].at {ver.get('at')!r} must be an RFC 3339 timestamp with offset",
            )

    # status / superseded_by
    status = fm.get("status")
    if not _blank(status) and status not in VALID_STATUSES:
        collector.warn(
            "W105",
            rel,
            f"status must be one of {sorted(VALID_STATUSES)}; found {status!r}",
        )
    sup = fm.get("superseded_by")
    if not _blank(sup):
        if status != "deprecated":
            collector.warn("W123", rel, "superseded_by is only valid with status: deprecated")
        if isinstance(sup, str):
            _check_local_path_field(bundle_root, rel, "superseded_by", sup, collector)

    # stale_after
    stale = fm.get("stale_after")
    if not _blank(stale) and _parse_rfc3339(stale, require_datetime=False) is None:
        collector.warn("W101", rel, f"stale_after {stale!r} is not a valid RFC 3339 timestamp")

    # hidden / visibility warnings
    if fm.get("hidden") is True:
        collector.warn(
            "ODKN-W013",
            rel,
            "frontmatter declares hidden: true; Git is an indivisible trust boundary",
        )
    vis = fm.get("visibility")
    if isinstance(vis, str) and vis.strip() and vis.strip().lower() != "public":
        collector.warn(
            "ODKN-W013",
            rel,
            f"frontmatter declares visibility: {vis.strip()!r}; "
            "Git is an indivisible trust boundary",
        )

    # resource path check
    res_val = fm.get("resource")
    if isinstance(res_val, str) and res_val.strip():
        _check_local_path_field(bundle_root, rel, "resource", res_val.strip(), collector)

    # sources[]
    source_ids: set[str] = set()
    raw_sources = fm.get("sources")
    if raw_sources is not None:
        src_list = [raw_sources] if isinstance(raw_sources, dict) else raw_sources
        if isinstance(src_list, list):
            for idx, entry in enumerate(src_list):
                if not isinstance(entry, dict) or _blank(entry.get("resource")):
                    collector.warn("W106", rel, f"sources[{idx}] requires a 'resource'")
                    continue
                sid = entry.get("id")
                if not _blank(sid):
                    sid_str = str(sid)
                    if sid_str in source_ids:
                        collector.warn("W107", rel, f"Duplicate sources[{idx}].id {sid_str!r}")
                    source_ids.add(sid_str)
                if not _blank(entry.get("author")) and (
                    not isinstance(entry["author"], str) or not ACTOR_RE.match(entry["author"])
                ):
                    collector.warn(
                        "W103",
                        rel,
                        f"sources[{idx}].author {entry.get('author')!r} is not a valid actor",
                    )
                if not _blank(entry.get("last_modified")) and (
                    _parse_rfc3339(entry["last_modified"], require_datetime=False) is None
                ):
                    collector.warn(
                        "W101",
                        rel,
                        f"sources[{idx}].last_modified {entry.get('last_modified')!r} is invalid",
                    )
                src_res = entry.get("resource")
                if isinstance(src_res, str) and not re.search(r"\s", src_res):
                    _check_local_path_field(
                        bundle_root, rel, f"sources[{idx}].resource", src_res, collector
                    )

    # Body footnotes (W108) & relative markdown links (W115)
    reported_fn: set[str] = set()
    for _, line in _prose_lines(concept.doc.body):
        for fn_id in FOOTNOTE_RE.findall(line):
            if fn_id not in source_ids and fn_id not in reported_fn:
                reported_fn.add(fn_id)
                collector.warn(
                    "W108",
                    rel,
                    f"Footnote '[^{fn_id}]' has no matching entry in frontmatter sources[]",
                )
        for target in LINK_RE.findall(line):
            if target.startswith("#") or SCHEME_RE.match(target) or target.startswith("//"):
                continue
            clean_target = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not clean_target:
                continue
            base = bundle_root if clean_target.startswith("/") else concept.abs_path.parent
            candidate = Path(os.path.normpath(base / clean_target.lstrip("/")))
            if not _is_inside(bundle_root, candidate):
                continue
            if not candidate.exists():
                collector.warn(
                    "W115",
                    rel,
                    f"Markdown link target {target!r} does not exist in bundle",
                )

    # x-odkn concept rules
    raw_x = fm.get("x-odkn")
    if raw_x is not None:
        if not isinstance(raw_x, dict):
            collector.error("ODKN-E001", rel, "x-odkn must be a YAML mapping")
        else:
            _validate_xodkn_concept(bundle_root, concept, raw_x, prefixes, type_map, collector)

    # Attested Computation (OKF §10)
    if ctype == "Attested Computation":
        _validate_attested_computation(bundle_root, concept, collector)
    elif ctype.strip().lower() == "attested computation":
        collector.warn(
            "W111",
            rel,
            f"Use exact casing 'Attested Computation' for OKF §10; found {ctype!r}",
        )

    # Variable fragment bindings & Crosswalk CSV validation
    low_type = ctype.strip().lower()
    if low_type == "variable":
        _validate_variable_binding(bundle_root, concept, contract_cache, collector)
    elif low_type == "crosswalk":
        _validate_crosswalk_csvs(bundle_root, concept, collector)


# ---------------------------------------------------------------------------
# TLP Lattice & DAG Cycle Detection
# ---------------------------------------------------------------------------


def _validate_tlp_lattice(
    concepts: Sequence[_ConceptRecord],
    tlp_ceiling: str,
    collector: _Collector,
) -> dict[str, str]:
    """Validate FIRST TLP 2.0 tags, ceiling, and upward references; return concept_id -> TLP."""
    ceiling_rank = TLP_RANK.get(tlp_ceiling, 0)
    concept_tlp_by_id: dict[str, str] = {}
    concept_tlp_by_rel: dict[str, str] = {}

    for c in concepts:
        valid, invalid = _extract_tlp_tags(c.doc.frontmatter)
        for inv in invalid:
            collector.error(
                "ODKN-E011",
                c.rel_path,
                f"Invalid TLP tag {inv!r}; use uppercase FIRST TLP 2.0 labels",
            )
        if "TLP:RED" in valid:
            collector.error(
                "ODKN-E011",
                c.rel_path,
                "TLP:RED MUST NOT be published in an ODKN Git repository",
            )
        if len(valid) > 1:
            collector.error(
                "ODKN-E011",
                c.rel_path,
                f"Concept declares multiple TLP tags ({', '.join(valid)})",
            )
        if ceiling_rank > 0:
            for tag in valid:
                if tag != "TLP:RED" and TLP_RANK[tag] > ceiling_rank:
                    collector.error(
                        "ODKN-E011",
                        c.rel_path,
                        f"Concept tag {tag} exceeds bundle x-odkn.tlp_ceiling {tlp_ceiling}",
                    )
                    break

        effective = max(valid, key=lambda t: TLP_RANK[t]) if valid else tlp_ceiling
        if effective:
            concept_tlp_by_id[c.concept_id] = effective
            concept_tlp_by_rel[c.rel_path] = effective

    # Upward TLP reference check
    for c in concepts:
        src_tlp = concept_tlp_by_id.get(c.concept_id, "")
        src_rank = TLP_RANK.get(src_tlp, 0)
        if src_rank == 0:
            continue
        refs: list[str] = []
        sup = c.doc.frontmatter.get("superseded_by")
        if isinstance(sup, str) and sup and not SCHEME_RE.match(sup):
            refs.append(sup)
        xodkn = c.doc.frontmatter.get("x-odkn")
        if isinstance(xodkn, dict):
            for sec in (
                "metadata",
                "contracts",
                "lineage",
                "relations",
                "distributions",
                "in_series",
            ):
                for entry in _as_dict_list(xodkn.get(sec)):
                    p = entry.get("path")
                    if isinstance(p, str) and p and not SCHEME_RE.match(p):
                        refs.append(p)
        for raw_p in refs:
            try:
                target_rel = _resolve_bundle_rel(c.rel_path, raw_p)
            except ValueError:
                continue
            target_tlp = concept_tlp_by_rel.get(target_rel) or concept_tlp_by_rel.get(
                f"{target_rel}.md", ""
            )
            if target_tlp and TLP_RANK.get(target_tlp, 0) > src_rank:
                collector.error(
                    "ODKN-E011",
                    c.rel_path,
                    f"Concept ({src_tlp}) references higher-TLP local concept "
                    f"{target_rel} ({target_tlp})",
                )

    return concept_tlp_by_id


def _detect_dag_cycles(concepts: Sequence[_ConceptRecord], collector: _Collector) -> None:
    """Detect cycles across lineage, hierarchical SKOS (broader/narrower), and superseded_by."""
    by_rel = {c.rel_path: c.concept_id for c in concepts}

    graphs: dict[str, dict[str, list[str]]] = {
        "lineage": {c.concept_id: [] for c in concepts},
        "skos:broader": {c.concept_id: [] for c in concepts},
        "skos:narrower": {c.concept_id: [] for c in concepts},
        "superseded_by": {c.concept_id: [] for c in concepts},
    }

    def _add_edge(graph_name: str, src: _ConceptRecord, raw_path: str) -> None:
        if not raw_path or SCHEME_RE.match(raw_path):
            return
        try:
            target_rel = _resolve_bundle_rel(src.rel_path, raw_path)
        except ValueError:
            return
        target_cid = by_rel.get(target_rel) or by_rel.get(f"{target_rel}.md")
        if target_cid and target_cid not in graphs[graph_name][src.concept_id]:
            graphs[graph_name][src.concept_id].append(target_cid)

    for c in concepts:
        sup = c.doc.frontmatter.get("superseded_by")
        if isinstance(sup, str):
            _add_edge("superseded_by", c, sup)
        xodkn = c.doc.frontmatter.get("x-odkn")
        if not isinstance(xodkn, dict):
            continue
        for lin in _as_dict_list(xodkn.get("lineage")):
            if isinstance(lin.get("path"), str):
                _add_edge("lineage", c, lin["path"])
        for rel_item in _as_dict_list(xodkn.get("relations")):
            pred = rel_item.get("predicate")
            if pred in ("skos:broader", "skos:narrower") and isinstance(rel_item.get("path"), str):
                _add_edge(pred, c, rel_item["path"])

    for graph_name, adj in graphs.items():
        color: dict[str, int] = {}

        def _dfs(
            node: str,
            stack: list[str],
            g_name: str = graph_name,
            g_adj: dict[str, list[str]] = adj,
            g_color: dict[str, int] = color,
        ) -> None:
            g_color[node] = 1
            stack.append(node)
            for nbr in g_adj[node]:
                state = g_color.get(nbr, 0)
                if state == 1:
                    start = stack.index(nbr)
                    cycle = " -> ".join([*stack[start:], nbr])
                    collector.error(
                        "ODKN-DAG-CYCLE",
                        f"{node}.md",
                        f"Circular {g_name} dependency detected: {cycle}",
                    )
                elif state == 0:
                    _dfs(nbr, stack)
            stack.pop()
            g_color[node] = 2

        for cid in sorted(adj):
            if color.get(cid, 0) == 0:
                _dfs(cid, [])


# ---------------------------------------------------------------------------
# Layer 2 (.odkn/access/), Layer 3 (.odkn/policy/), and .odkn/manifest.json
# ---------------------------------------------------------------------------


def _collect_concept_locators(concept: _ConceptRecord) -> tuple[set[str], set[str]]:
    dist_refs: set[str] = set()
    contract_refs: set[str] = set()
    xodkn = concept.doc.frontmatter.get("x-odkn")
    if not isinstance(xodkn, dict):
        return dist_refs, contract_refs
    for key, dst in (("distributions", dist_refs), ("contracts", contract_refs)):
        for entry in _as_dict_list(xodkn.get(key)):
            if isinstance(entry.get("ref"), str) and entry["ref"]:
                dst.add(entry["ref"])
            if isinstance(entry.get("path"), str) and entry["path"]:
                p = entry["path"]
                dst.add(p)
                try:
                    dst.add(_resolve_bundle_rel(concept.rel_path, p))
                except ValueError:
                    pass
    return dist_refs, contract_refs


def _is_valid_access_locator_ref(value: Any) -> bool:
    """Validate ODKN Layer 2 locatorRef (https://, CURIE, or local path WITHOUT leading '/')."""
    if not isinstance(value, str) or not value:
        return False
    if value.startswith("/"):
        return False
    if re.search(r"(^|/)\.\.($|/)", value):
        return False
    if value.startswith("https://"):
        return not bool(re.search(r"[\s\x00-\x1f\x7f\\]", value))
    if ":" in value:
        prefix = value.split(":", 1)[0]
        if prefix in DISALLOWED_CURIE_SCHEMES:
            return False
        return bool(CURIE_RE.match(value))
    return bool(LOCAL_LOCATOR_REF_RE.match(value))


def _validate_access_file(
    concept: _ConceptRecord,
    access_rel: str,
    abs_path: Path,
    has_policy: bool,
    collector: _Collector,
) -> None:
    try:
        doc = json.loads(abs_path.read_text(encoding="utf-8"))
    except Exception as exc:
        collector.error("ODKN-E010", access_rel, f"Invalid JSON in access descriptor: {exc}")
        return

    if not isinstance(doc, dict):
        collector.error("ODKN-E010", access_rel, "Access descriptor must be a JSON object")
        return

    schema_ver = doc.get("schema_version")
    if schema_ver not in ("0.3", "0.4"):
        collector.error(
            "ODKN-E010",
            access_rel,
            f"access.json schema_version must be '0.3' or '0.4'; found {schema_ver!r}",
        )

    cid = doc.get("concept_id")
    if not isinstance(cid, str) or cid != concept.concept_id or not CONCEPT_ID_RE.match(cid):
        collector.error(
            "ODKN-E010",
            access_rel,
            f"access.json concept_id {cid!r} does not match expected {concept.concept_id!r}",
        )

    resources = doc.get("resources")
    if not isinstance(resources, list) or len(resources) == 0:
        collector.error(
            "ODKN-E010", access_rel, "access.json requires a non-empty 'resources' list"
        )
        return

    dist_refs, contract_refs = _collect_concept_locators(concept)
    needs_policy = False

    for idx, res in enumerate(resources):
        if not isinstance(res, dict):
            collector.error("ODKN-E010", access_rel, f"resources[{idx}] must be an object")
            continue

        for fkey in FORBIDDEN_CLI_KEYS:
            if fkey in res:
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}] contains prohibited key {fkey!r}",
                )

        if schema_ver == "0.3" and "capabilities" in res:
            collector.error(
                "ODKN-E010",
                access_rel,
                f"resources[{idx}].capabilities is not allowed under schema_version '0.3'",
            )

        res_id = res.get("id")
        if not isinstance(res_id, str) or not RESOURCE_ID_RE.match(res_id):
            collector.error("ODKN-E010", access_rel, f"resources[{idx}].id {res_id!r} is invalid")

        conn_id = res.get("connector_id")
        if not isinstance(conn_id, str) or not CONNECTOR_ID_RE.match(conn_id):
            collector.error(
                "ODKN-E010",
                access_rel,
                f"resources[{idx}].connector_id {conn_id!r} is invalid",
            )

        kind = res.get("access_kind")
        if kind == "tabular-descriptor":
            dref = res.get("distribution_ref")
            if not _is_valid_access_locator_ref(dref):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].distribution_ref {dref!r} must be https://, CURIE, "
                    "or local path without leading '/'",
                )
            elif dref not in dist_refs:
                collector.error(
                    "ODKN-E003",
                    access_rel,
                    f"resources[{idx}].distribution_ref {dref!r} not found in "
                    "x-odkn.distributions[]",
                )
            cref = res.get("contract_ref")
            if cref is not None:
                if not _is_valid_access_locator_ref(cref):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} must not have leading '/'",
                    )
                elif cref not in contract_refs:
                    collector.error(
                        "ODKN-E003",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} not found in x-odkn.contracts[]",
                    )
            mbh = res.get("max_bytes_hint")
            if mbh is None:
                collector.warn(
                    "ODKN-W011",
                    access_rel,
                    f"resources[{idx}] tabular-descriptor omits max_bytes_hint",
                )
            elif not isinstance(mbh, int) or isinstance(mbh, bool) or mbh < 1:
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].max_bytes_hint must be a positive integer",
                )

        elif kind == "api-stream":
            proto = res.get("protocol")
            if proto not in ("openapi-3.1", "mcp-streamable-http"):
                collector.error(
                    "ODKN-E010", access_rel, f"resources[{idx}].protocol {proto!r} is invalid"
                )
            if not isinstance(res.get("read_only"), bool):
                collector.error(
                    "ODKN-E010", access_rel, f"resources[{idx}].read_only must be boolean"
                )
            if proto == "openapi-3.1":
                cref = res.get("contract_ref")
                if not _is_valid_access_locator_ref(cref):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} is invalid",
                    )
                elif cref not in contract_refs:
                    collector.error(
                        "ODKN-E003",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} not found in x-odkn.contracts[]",
                    )
            elif proto == "mcp-streamable-http":
                uri = res.get("mcp_server_uri")
                if not isinstance(uri, str) or not HTTPS_IRI_RE.match(uri):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].mcp_server_uri must be https:// URI",
                    )

        elif kind == "data-service":
            if schema_ver == "0.3":
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}] access_kind 'data-service' requires schema_version '0.4'",
                )
            uri = res.get("endpoint_uri")
            if not isinstance(uri, str) or not HTTPS_IRI_RE.match(uri):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].endpoint_uri must be https:// URI",
                )
            if res.get("max_bytes_hint") is None and res.get("max_features_hint") is None:
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}] data-service requires max_bytes_hint or max_features_hint",
                )
            dref = res.get("distribution_ref")
            if dref is not None:
                if not _is_valid_access_locator_ref(dref):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].distribution_ref {dref!r} is invalid",
                    )
                elif dref not in dist_refs:
                    collector.error(
                        "ODKN-E003",
                        access_rel,
                        f"resources[{idx}].distribution_ref {dref!r} not found in "
                        "x-odkn.distributions[]",
                    )
            cref = res.get("contract_ref")
            if cref is not None:
                if not _is_valid_access_locator_ref(cref):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} is invalid",
                    )
                elif cref not in contract_refs:
                    collector.error(
                        "ODKN-E003",
                        access_rel,
                        f"resources[{idx}].contract_ref {cref!r} not found in x-odkn.contracts[]",
                    )
            if res.get("read_only") is False:
                needs_policy = True

        elif kind == "server-sql":
            needs_policy = True
            if res.get("protocol") != "arrow-flight-sql":
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].protocol must be 'arrow-flight-sql'",
                )
            uri = res.get("endpoint_uri")
            if not isinstance(uri, str) or not HTTPS_IRI_RE.match(uri):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].endpoint_uri must be https:// URI",
                )
            if res.get("dialect") not in ("duckdb", "trino", "postgres", "ansi"):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].dialect {res.get('dialect')!r} is invalid",
                )

        elif kind == "cli-sandbox":
            needs_policy = True
            if res.get("wrapper_provenance") not in ("official-custodian", "third-party-adapter"):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].wrapper_provenance is invalid",
                )
            bin_id = str(res.get("binary_id") or "")
            if not bin_id or FORBIDDEN_CLI_SHELL_RE.match(bin_id.lower()):
                collector.error(
                    "ODKN-E010",
                    access_rel,
                    f"resources[{idx}].binary_id {bin_id!r} is missing or a prohibited shell",
                )
            if res.get("execution_mode") == "oci-ro":
                digest = str(res.get("container_image_digest") or "")
                if not OCI_DIGEST_RE.match(digest):
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}] oci-ro requires sha256 container_image_digest",
                    )
            seen_dd = False
            for j, item in enumerate(res.get("argv_template") or []):
                if isinstance(item, str):
                    if item == "--":
                        seen_dd = True
                    if FORBIDDEN_CLI_SHELL_RE.match(item.lower()):
                        collector.error(
                            "ODKN-E010",
                            access_rel,
                            f"resources[{idx}].argv_template[{j}] contains prohibited shell",
                        )
                elif isinstance(item, dict) and not seen_dd:
                    collector.error(
                        "ODKN-E010",
                        access_rel,
                        f"resources[{idx}].argv_template[{j}] placeholder must follow '--'",
                    )
                    break
        else:
            collector.error(
                "ODKN-E010",
                access_rel,
                f"resources[{idx}].access_kind {kind!r} is unknown",
            )

    if needs_policy and not has_policy:
        collector.warn(
            "ODKN-W012",
            access_rel,
            "Protected or writable access declared without matching .odkn/policy/ file",
        )


def _validate_policy_file(
    bundle_root: Path,
    concept: _ConceptRecord,
    policy_rel: str,
    abs_path: Path,
    effective_tlp: str,
    collector: _Collector,
) -> None:
    try:
        doc = json.loads(abs_path.read_text(encoding="utf-8"))
    except Exception as exc:
        collector.error("ODKN-E009", policy_rel, f"Invalid JSON in governance hint: {exc}")
        return

    if not isinstance(doc, dict):
        collector.error("ODKN-E009", policy_rel, "Governance hint must be a JSON object")
        return

    if doc.get("schema_version") != "0.3":
        collector.error(
            "ODKN-E009",
            policy_rel,
            f"policy.json schema_version must be '0.3'; found {doc.get('schema_version')!r}",
        )

    cid = doc.get("concept_id")
    if not isinstance(cid, str) or cid != concept.concept_id or not CONCEPT_ID_RE.match(cid):
        collector.error(
            "ODKN-E009",
            policy_rel,
            f"policy.json concept_id {cid!r} does not match expected {concept.concept_id!r}",
        )

    if doc.get("authoritative") is not False:
        collector.error(
            "ODKN-E009",
            policy_rel,
            'Governance hint must explicitly declare "authoritative": false',
        )

    tier = doc.get("access_tier_hint")
    if tier not in VALID_ACCESS_TIERS:
        collector.error(
            "ODKN-E009",
            policy_rel,
            f"access_tier_hint must be one of {sorted(VALID_ACCESS_TIERS)}; found {tier!r}",
        )

    guardrails = doc.get("client_guardrails")
    if (
        not isinstance(guardrails, dict)
        or not isinstance(guardrails.get("allow_external_llm_context"), bool)
        or not isinstance(guardrails.get("has_personal_data"), bool)
    ):
        collector.error(
            "ODKN-E009",
            policy_rel,
            "client_guardrails requires boolean 'allow_external_llm_context' "
            "and 'has_personal_data'",
        )
        allow_llm = False
    else:
        allow_llm = guardrails["allow_external_llm_context"]

    if tier in ("L1", "L2", "L3"):
        enf = doc.get("enforcement")
        if not isinstance(enf, dict):
            collector.error(
                "ODKN-E009",
                policy_rel,
                f"access_tier_hint {tier!r} requires 'enforcement' object",
            )
        else:
            pdp_uri = enf.get("pdp_uri")
            if not isinstance(pdp_uri, str) or not HTTPS_IRI_RE.match(pdp_uri):
                collector.error(
                    "ODKN-E009", policy_rel, "enforcement.pdp_uri must be a valid https:// URI"
                )
            schemes = enf.get("auth_schemes")
            if (
                not isinstance(schemes, list)
                or not schemes
                or not all(s in VALID_AUTH_SCHEMES for s in schemes)
            ):
                collector.error(
                    "ODKN-E009",
                    policy_rel,
                    f"enforcement.auth_schemes must be a non-empty list from "
                    f"{sorted(VALID_AUTH_SCHEMES)}",
                )
            if enf.get("challenge_contract") != "rfc9110-401-rfc6585-428-rfc9457":
                collector.error(
                    "ODKN-E009",
                    policy_rel,
                    "enforcement.challenge_contract must be 'rfc9110-401-rfc6585-428-rfc9457'",
                )

    # ODRL policy ref verification
    odrl = doc.get("odrl_policy_ref")
    if odrl is not None:
        if not isinstance(odrl, dict):
            collector.error("ODKN-E009", policy_rel, "odrl_policy_ref must be an object")
        else:
            odrl_path = str(odrl.get("path") or "")
            odrl_sha = str(odrl.get("sha256") or "")
            if not ODRL_POLICY_PATH_RE.match(odrl_path) or ".." in odrl_path.split("/"):
                collector.error(
                    "ODKN-E003",
                    policy_rel,
                    f"odrl_policy_ref.path {odrl_path!r} must stay under "
                    ".odkn/policy/*.odrl.jsonld",
                )
            else:
                odrl_abs = bundle_root / odrl_path
                if not odrl_abs.is_file() or not _is_inside(bundle_root, odrl_abs):
                    collector.error(
                        "ODKN-E003",
                        policy_rel,
                        f"odrl_policy_ref.path {odrl_path!r} not found in bundle",
                    )
                elif not SHA256_HEX_RE.match(odrl_sha):
                    collector.error(
                        "ODKN-E005",
                        policy_rel,
                        f"odrl_policy_ref.sha256 {odrl_sha!r} is not a 64-char hex digest",
                    )
                else:
                    actual = sha256_file(odrl_abs)
                    if actual.lower() != odrl_sha.lower():
                        collector.error(
                            "ODKN-E005",
                            policy_rel,
                            f"odrl_policy_ref.sha256 mismatch for {odrl_path}: "
                            f"expected {odrl_sha}, got {actual}",
                        )

    # TLP / guardrail consistency (ODKN-E012)
    rank = TLP_RANK.get(effective_tlp, 0)
    is_restricted_tier = tier in ("L2", "L3")
    is_open_tier = tier in ("L0", "L1")

    if allow_llm and (is_restricted_tier or rank >= TLP_RANK["TLP:GREEN"]):
        collector.error(
            "ODKN-E012",
            policy_rel,
            f"allow_external_llm_context must be false for tier {tier!r} / TLP {effective_tlp!r}",
        )
    if (rank >= TLP_RANK["TLP:AMBER"] and is_open_tier) or (
        effective_tlp == "TLP:CLEAR" and is_restricted_tier
    ):
        collector.error(
            "ODKN-E012",
            policy_rel,
            f"access_tier_hint {tier!r} contradicts effective TLP {effective_tlp!r}",
        )


def _validate_manifest_file(
    bundle_root: Path,
    known_concepts: Mapping[str, _ConceptRecord],
    collector: _Collector,
) -> None:
    manifest_abs = bundle_root / ".odkn" / "manifest.json"
    if not manifest_abs.is_file():
        return
    manifest_rel = ".odkn/manifest.json"
    try:
        doc = json.loads(manifest_abs.read_text(encoding="utf-8"))
    except Exception as exc:
        collector.error("ODKN-E002", manifest_rel, f"Invalid JSON in .odkn/manifest.json: {exc}")
        return

    if not isinstance(doc, dict):
        collector.error("ODKN-E002", manifest_rel, ".odkn/manifest.json must be a JSON object")
        return

    if doc.get("schema_version") != "0.3":
        collector.error(
            "ODKN-E002",
            manifest_rel,
            f"manifest.json schema_version must be '0.3'; found {doc.get('schema_version')!r}",
        )

    if _parse_rfc3339(doc.get("generated_at"), require_datetime=True) is None:
        collector.error(
            "ODKN-E002",
            manifest_rel,
            f"manifest.json generated_at {doc.get('generated_at')!r} must be RFC 3339 with offset",
        )

    entries = doc.get("concepts")
    if not isinstance(entries, list):
        collector.error("ODKN-E002", manifest_rel, "manifest.json 'concepts' must be a list")
        return

    def _check_artifact_ref(label: str, ref_obj: Any) -> None:
        if ref_obj is None:
            return
        if not isinstance(ref_obj, dict):
            collector.error("ODKN-E002", manifest_rel, f"{label} must be an object or null")
            return
        art_path = str(ref_obj.get("path") or "")
        art_sha = str(ref_obj.get("sha256") or "")
        if not ODKN_REL_PATH_RE.match(art_path) or ".." in art_path.split("/"):
            collector.error(
                "ODKN-E003",
                manifest_rel,
                f"{label}.path {art_path!r} must be confined under '.odkn/'",
            )
            return
        target_abs = bundle_root / art_path
        if not target_abs.is_file() or not _is_inside(bundle_root, target_abs):
            collector.error(
                "ODKN-E003",
                manifest_rel,
                f"{label}.path {art_path!r} does not exist in bundle",
            )
            return
        if not SHA256_HEX_RE.match(art_sha):
            collector.error(
                "ODKN-E005",
                manifest_rel,
                f"{label}.sha256 {art_sha!r} is not a 64-char hex digest",
            )
            return
        actual = sha256_file(target_abs)
        if actual.lower() != art_sha.lower():
            collector.error(
                "ODKN-E005",
                art_path,
                f"Manifest sha256 mismatch for {art_path}: expected {art_sha}, got {actual}",
            )

    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            collector.error("ODKN-E002", manifest_rel, f"concepts[{idx}] must be an object")
            continue
        cid = item.get("concept_id")
        if not isinstance(cid, str) or not CONCEPT_ID_RE.match(cid):
            collector.error(
                "ODKN-E002", manifest_rel, f"concepts[{idx}].concept_id {cid!r} is invalid"
            )
        elif cid not in known_concepts:
            collector.error(
                "ODKN-E003",
                manifest_rel,
                f"manifest.json concept_id {cid!r} has no matching {cid}.md concept",
            )
        _check_artifact_ref(f"concepts[{idx}].access", item.get("access"))
        _check_artifact_ref(f"concepts[{idx}].policy", item.get("policy"))
        _check_artifact_ref(f"concepts[{idx}].origins", item.get("origins"))
        atts = item.get("attestations")
        if not isinstance(atts, list):
            collector.error(
                "ODKN-E002", manifest_rel, f"concepts[{idx}].attestations must be a list"
            )
        else:
            for j, att in enumerate(atts):
                _check_artifact_ref(f"concepts[{idx}].attestations[{j}]", att)


def _validate_odkn_sidecars(
    bundle_root: Path,
    concepts: Sequence[_ConceptRecord],
    concept_tlp_by_id: Mapping[str, str],
    collector: _Collector,
) -> None:
    known = {c.concept_id: c for c in concepts}

    for c in concepts:
        policy_rel = f".odkn/policy/{c.concept_id}.policy.json"
        policy_abs = bundle_root / policy_rel
        has_policy = policy_abs.is_file()

        access_rel = f".odkn/access/{c.concept_id}.access.json"
        access_abs = bundle_root / access_rel
        if access_abs.is_file():
            _validate_access_file(c, access_rel, access_abs, has_policy, collector)
        if has_policy:
            _validate_policy_file(
                bundle_root,
                c,
                policy_rel,
                policy_abs,
                concept_tlp_by_id.get(c.concept_id, ""),
                collector,
            )

    for dir_name, suffix in ((".odkn/access", ".access.json"), (".odkn/policy", ".policy.json")):
        base_dir = bundle_root / dir_name
        if not base_dir.is_dir():
            continue
        for fpath in sorted(base_dir.rglob(f"*{suffix}")):
            if not fpath.is_file():
                continue
            rel = fpath.relative_to(bundle_root).as_posix()
            cid = rel[len(dir_name) + 1 : -len(suffix)]
            if cid not in known:
                collector.error(
                    "ODKN-E003",
                    rel,
                    f"Orphan descriptor {rel} has no matching {cid}.md concept",
                )

    _validate_manifest_file(bundle_root, known, collector)


# ---------------------------------------------------------------------------
# Public API: Root datapackage.json & Full ODKN Bundle Validation
# ---------------------------------------------------------------------------


def validate_datapackage(
    datapackage_path: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Validate Frictionless datapackage.json syntax, local paths, byte sizes, SHA-256, and schema.

    Returns ``(errors, warnings)`` where each item has ``{"rule", "path", "message"}``.
    """
    collector = _Collector()
    dp_path = Path(datapackage_path)
    dp_str = str(dp_path)

    if not dp_path.is_file():
        collector.error("DP-NOT-FOUND", dp_str, f"datapackage.json not found at {dp_path}")
        return collector.errors, collector.warnings

    try:
        pkg = json.loads(dp_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        collector.error("DP-JSON-ERROR", dp_str, f"Invalid JSON in datapackage.json: {exc}")
        return collector.errors, collector.warnings

    if not isinstance(pkg, dict):
        collector.error("DP-JSON-ERROR", dp_str, "datapackage.json root must be a JSON object")
        return collector.errors, collector.warnings

    resources = pkg.get("resources")
    if not isinstance(resources, list) or len(resources) == 0:
        collector.error(
            "DP-RESOURCES-MISSING", dp_str, "datapackage.json must define a non-empty 'resources'"
        )
        return collector.errors, collector.warnings

    base_dir = dp_path.parent
    for idx, res in enumerate(resources):
        if not isinstance(res, dict):
            collector.error("DP-RESOURCE-INVALID", dp_str, f"resources[{idx}] must be an object")
            continue

        res_name = str(res.get("name") or f"<unnamed:{idx}>")
        rel_path = res.get("path")
        if not isinstance(rel_path, str) or not rel_path.strip():
            collector.error(
                "DP-RESOURCE-INVALID", dp_str, f"Resource '{res_name}' is missing a valid 'path'"
            )
            continue

        if not rel_path.startswith(("http://", "https://")):
            target = base_dir / rel_path
            if not target.is_file():
                collector.error(
                    "DP-RESOURCE-MISSING",
                    dp_str,
                    f"Resource '{res_name}' path '{rel_path}' not found",
                )
            else:
                expected_bytes = res.get("bytes")
                actual_bytes = target.stat().st_size
                if expected_bytes is not None and int(expected_bytes) != actual_bytes:
                    collector.error(
                        "DP-BYTES-MISMATCH",
                        str(target),
                        f"Resource '{res_name}' bytes mismatch: {actual_bytes} != {expected_bytes}",
                    )

                expected_hash = str(res.get("hash") or "")
                if expected_hash:
                    if not DP_SHA256_RE.match(expected_hash):
                        collector.error(
                            "DP-HASH-FORMAT",
                            str(target),
                            f"Resource '{res_name}' invalid hash format '{expected_hash}'",
                        )
                    else:
                        actual_hash = f"sha256:{sha256_file(target)}"
                        if actual_hash != expected_hash.lower():
                            collector.error(
                                "DP-HASH-MISMATCH",
                                str(target),
                                f"Resource '{res_name}' SHA-256 mismatch: "
                                f"{actual_hash} != {expected_hash}",
                            )

        schema = res.get("schema")
        if schema is None:
            collector.warn(
                "DP-SCHEMA-MISSING",
                dp_str,
                f"Resource '{res_name}' omits 'schema.fields'",
            )
        elif isinstance(schema, str):
            if not schema.startswith(("http://", "https://")):
                schema_target = base_dir / schema
                if not schema_target.is_file():
                    collector.error(
                        "DP-SCHEMA-INVALID",
                        dp_str,
                        f"Resource '{res_name}' external schema '{schema}' not found",
                    )
        elif isinstance(schema, dict):
            fields = schema.get("fields")
            if not isinstance(fields, list) or len(fields) == 0:
                collector.error(
                    "DP-SCHEMA-INVALID",
                    dp_str,
                    f"Resource '{res_name}' schema.fields must be a non-empty list",
                )
            else:
                for fidx, fld in enumerate(fields):
                    if (
                        not isinstance(fld, dict)
                        or not isinstance(fld.get("name"), str)
                        or not fld["name"].strip()
                        or not isinstance(fld.get("type"), str)
                        or not fld["type"].strip()
                    ):
                        collector.error(
                            "DP-SCHEMA-INVALID",
                            dp_str,
                            f"Resource '{res_name}' schema.fields[{fidx}] requires "
                            "'name' and 'type'",
                        )
        else:
            collector.error(
                "DP-SCHEMA-INVALID",
                dp_str,
                f"Resource '{res_name}' schema must be an object or path string",
            )

    return collector.errors, collector.warnings


def validate_odkn_bundle(
    bundle_dir: Path,
    datapackage_path: Path | None = None,
) -> dict[str, Any]:
    """Validate an ODKN v0.3/v0.4 + OKF v0.3 bundle directory and optional root datapackage.json."""
    bundle_root = Path(bundle_dir)
    collector = _Collector()
    okf_version: str | None = None
    counts_by_type: dict[str, int] = {}

    if not bundle_root.is_dir():
        collector.error("ODKN-E003", str(bundle_root), f"Bundle directory not found: {bundle_root}")
        return _build_result(bundle_root, okf_version, 0, counts_by_type, collector)

    okf_version, prefixes, type_map, tlp_ceiling = _validate_root_index(bundle_root, collector)
    _validate_gitattributes(bundle_root, collector)

    concepts: list[_ConceptRecord] = []
    for md_path in sorted(bundle_root.rglob("*.md")):
        rel_parts = md_path.relative_to(bundle_root).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        if not _is_inside(bundle_root, md_path):
            collector.error(
                "ODKN-E003",
                md_path.relative_to(bundle_root).as_posix(),
                "Markdown symlink escapes bundle root",
            )
            continue

        rel_posix = md_path.relative_to(bundle_root).as_posix()
        if rel_posix == "index.md":
            continue

        raw_bytes = md_path.read_bytes()
        if len(raw_bytes) > CONTROL_PLANE_MAX_BYTES:
            collector.error(
                "ODKN-E007",
                rel_posix,
                f"Control-plane file exceeds {CONTROL_PLANE_MAX_BYTES} bytes",
            )
            continue
        raw_text = raw_bytes.decode("utf-8", errors="replace")

        if md_path.name == "log.md":
            _validate_log_file(rel_posix, raw_text, collector)
            continue
        if md_path.name == "index.md":
            _validate_subdir_index(rel_posix, raw_text, collector)
            continue
        if rel_posix == "README.md":
            if ipi_msg := _scan_ipi(raw_text):
                collector.warn("ODKN-W006", rel_posix, ipi_msg)
            continue

        try:
            doc = _parse_markdown(raw_text.lstrip(BOM))
        except _DuplicateYAMLKeyError as exc:
            collector.error("E007", rel_posix, str(exc))
            continue
        except ValueError as exc:
            collector.error("ODKN-E001", rel_posix, str(exc))
            continue

        if not doc.has_frontmatter:
            collector.error(
                "ODKN-E001",
                rel_posix,
                "Concept markdown file is missing YAML frontmatter",
            )
            continue

        cid = rel_posix[:-3]
        concepts.append(
            _ConceptRecord(
                concept_id=cid,
                rel_path=rel_posix,
                abs_path=md_path,
                raw_text=raw_text,
                doc=doc,
            )
        )

    if not concepts:
        collector.error(
            "ODKN-E001",
            str(bundle_root),
            "Bundle directory contains no valid concept markdown documents",
        )

    contract_cache: dict[str, tuple[str, list[_ContractField]]] = {}
    for c in concepts:
        ctype = c.doc.frontmatter.get("type")
        if isinstance(ctype, str) and ctype.strip():
            counts_by_type[ctype.strip()] = counts_by_type.get(ctype.strip(), 0) + 1
        _validate_concept(bundle_root, c, prefixes, type_map, contract_cache, collector)

    concept_tlp_by_id = _validate_tlp_lattice(concepts, tlp_ceiling, collector)
    _detect_dag_cycles(concepts, collector)
    _validate_odkn_sidecars(bundle_root, concepts, concept_tlp_by_id, collector)

    if datapackage_path is not None:
        dp_errors, dp_warnings = validate_datapackage(Path(datapackage_path))
        collector.errors.extend(dp_errors)
        collector.warnings.extend(dp_warnings)

    return _build_result(
        bundle_root,
        okf_version,
        len(concepts),
        dict(sorted(counts_by_type.items())),
        collector,
    )


def _build_result(
    bundle_dir: Path,
    okf_version: str | None,
    concept_count: int,
    counts_by_type: dict[str, int],
    collector: _Collector,
) -> dict[str, Any]:
    errors = sorted(collector.errors, key=lambda e: (e["path"], e["rule"], e["message"]))
    warnings = sorted(collector.warnings, key=lambda w: (w["path"], w["rule"], w["message"]))
    return {
        "valid": len(errors) == 0,
        "strict_valid": len(errors) == 0 and len(warnings) == 0,
        "bundle_dir": str(bundle_dir),
        "okf_version": okf_version,
        "odkn_profile": ODKN_PROFILE,
        "concept_count": concept_count,
        "counts_by_type": counts_by_type,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }
