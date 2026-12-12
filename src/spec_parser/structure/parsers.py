"""등록된 정식 규격의 불변 판독 규칙과 처리 범위를 선택한다."""

from __future__ import annotations

from dataclasses import replace
from types import MappingProxyType
from typing import ClassVar

from spec_parser.structure.compose import compose_document
from spec_parser.structure.layout import layout_source
from spec_parser.structure.validate import check_document
from spec_parser.types import DocumentData, DocumentSpec, ParsingRules, ScopePolicy, SourceDocument, StructureError


HEADING_PATTERN = r"^(?:(?:Annex|Appendix)\s+)?((?:[A-Z]|\d+)(?:\.\d+)*)[.)]?\s+(.+)$"
CAPTION_PATTERN = r"^(Figure|Table)\s+((?:[A-Z][.-])?\d+(?:[.-]\d+)*)(?:\s*([:.)–—-])\s*|\s+|$)(.*)$"
NVME_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, False, True)
TCG_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, False, True)
SPDM_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, True, True)
SUPPORTED_VERSIONS = MappingProxyType({
    "nvme_base": (
        "1.4", "1.4a", "1.4b", "1.4c", "2.0", "2.0a", "2.0b", "2.0c",
        "2.0d", "2.0e", "2.1", "2.2", "2.3", "2.4",
    ),
    "nvm_command": ("1.0", "1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3"),
    "nvme_mi": ("1.2", "1.2a", "1.2b", "1.2c", "1.2d", "1.2e", "2.0", "2.1", "2.2"),
    "spdm": (
        "1.1.1", "1.1.2", "1.1.3", "1.1.4", "1.1.5", "1.2.0", "1.2.1", "1.2.2",
        "1.2.3", "1.2.4", "1.3.0", "1.3.1", "1.3.2", "1.3.3", "1.4.0", "1.4.1",
    ),
    "tcg_core": ("2.01-r1.00",),
    "tcg_opal": ("2.01-r1.00", "2.02-r1.00", "2.30"),
    "tcg_siis": ("1.09-r1.19", "1.10-r1.29", "1.11-r1.18", "1.20"),
})
RULES_BY_KIND = MappingProxyType({
    "nvme_base": NVME_RULES,
    "nvm_command": NVME_RULES,
    "nvme_mi": NVME_RULES,
    "spdm": SPDM_RULES,
    "tcg_core": TCG_RULES,
    "tcg_opal": TCG_RULES,
    "tcg_siis": TCG_RULES,
})
FULL_SCOPE = ScopePolicy(None, (), True)
SIIS_SCOPES = MappingProxyType({
    "1.09-r1.19": ScopePolicy(("5", "7.3"), ("1", "2"), True),
    "1.10-r1.29": ScopePolicy(("5", "7.3"), ("1", "2"), True),
    "1.11-r1.18": ScopePolicy(("5", "9.3"), ("1", "2"), True),
    "1.20": ScopePolicy(("6", "10.3", "11"), ("1", "2", "3"), True),
})
RULE_OVERRIDES = MappingProxyType({})
PROFILE_BY_SPEC = MappingProxyType({
    (kind, version): (
        RULE_OVERRIDES.get((kind, version), RULES_BY_KIND[kind]),
        SIIS_SCOPES[version] if kind == "tcg_siis" else FULL_SCOPE,
    )
    for kind, versions in SUPPORTED_VERSIONS.items()
    for version in versions
})


def resolve_profile(spec: DocumentSpec) -> tuple[ParsingRules, ScopePolicy]:
    if (
        type(spec) is not DocumentSpec
        or not isinstance(spec.kind, str) or not isinstance(spec.version, str)
        or not isinstance(spec.name, str) or not spec.name.strip()
    ):
        raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

    key = (spec.kind, spec.version)

    if key not in PROFILE_BY_SPEC:
        raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

    return PROFILE_BY_SPEC[key]


class NvmeBaseParser:
    """등록된 nvme_base 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "nvme_base"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class NvmCommandParser:
    """등록된 nvm_command 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "nvm_command"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class NvmeMiParser:
    """등록된 nvme_mi 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "nvme_mi"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class SpdmParser:
    """등록된 spdm 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "spdm"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class TcgCoreParser:
    """등록된 tcg_core 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "tcg_core"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class TcgOpalParser:
    """등록된 tcg_opal 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "tcg_opal"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


class TcgSiisParser:
    """등록된 tcg_siis 규칙으로 공통 구조 처리를 연결한다."""

    __slots__ = ()
    kind: ClassVar[str] = "tcg_siis"

    def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
        rules, expected_scope = resolve_profile(spec)

        if spec.kind != self.kind or type(scope) is not ScopePolicy or scope != expected_scope:
            raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})

        layout = layout_source(source, spec, rules)
        document = compose_document(layout, spec, scope, rules)
        findings = check_document(document)
        issues = {}

        for issue in document.issues + findings:
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        return replace(document, issues=tuple(issues[key] for key in sorted(issues)))


def select_parser(
    spec: DocumentSpec,
) -> NvmeBaseParser | NvmCommandParser | NvmeMiParser | SpdmParser | TcgCoreParser | TcgOpalParser | TcgSiisParser:
    resolve_profile(spec)

    if spec.kind == "nvme_base":
        return NvmeBaseParser()

    if spec.kind == "nvm_command":
        return NvmCommandParser()

    if spec.kind == "nvme_mi":
        return NvmeMiParser()

    if spec.kind == "spdm":
        return SpdmParser()

    if spec.kind == "tcg_core":
        return TcgCoreParser()

    if spec.kind == "tcg_opal":
        return TcgOpalParser()

    if spec.kind == "tcg_siis":
        return TcgSiisParser()

    raise StructureError("INVALID_INPUT", {"path": "spec", "reason": "PARSER_SPEC"})
