"""The structural ontology extensions: how the codebase CONNECTS.

The base ontology (ontology.py) captures WHERE things live. These three
layers capture HOW they connect — the missing multi-hop reach:

  ImportGraph:   which source files import which (the dependency DAG)
  APISurface:    which symbols are public/exported (the contract)
  TestCoverage:  which test files exercise which source files

All three are mechanically extractable from the repo, same as the base
ontology. They give the rules the ability to answer multi-hop questions:
  "is the changed function reachable from a public entry point?"
  "does any test assert on the changed function's return value?"
  "is the changed module imported by anything that has tests?"
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ImportEdge:
    """A module-level dependency: file A imports from file B."""
    from_path: str
    to_path: str
    imported_symbols: list[str] = field(default_factory=list)


@dataclass
class APISymbol:
    """A publicly accessible symbol (exported, routed, or documented)."""
    name: str
    path: str
    kind: str = "function"  # function | class | constant | route
    exported: bool = True


@dataclass
class TestLink:
    """A test file exercises a source file."""
    test_path: str
    source_path: str
    assertion_count: int = 0


@dataclass
class StructuralOntology:
    """The connection layers: imports, API surface, test coverage."""
    imports: list[ImportEdge] = field(default_factory=list)
    api_surface: list[APISymbol] = field(default_factory=list)
    test_links: list[TestLink] = field(default_factory=list)

    def to_json(self) -> str:
        import json
        return json.dumps({
            "imports": [{"from": e.from_path, "to": e.to_path, "symbols": e.imported_symbols}
                        for e in self.imports],
            "api_surface": [{"name": s.name, "path": s.path, "kind": s.kind}
                           for s in self.api_surface],
            "test_links": [{"test": t.test_path, "source": t.source_path,
                            "assertions": t.assertion_count}
                           for t in self.test_links],
        }, indent=1)

    @classmethod
    def from_json(cls, text: str) -> "StructuralOntology":
        import json
        d = json.loads(text)
        o = cls()
        o.imports = [ImportEdge(e["from"], e["to"], e.get("symbols", []))
                     for e in d.get("imports", [])]
        o.api_surface = [APISymbol(s["name"], s["path"], s.get("kind", "function"))
                         for s in d.get("api_surface", [])]
        o.test_links = [TestLink(t["test"], t["source"], t.get("assertions", 0))
                       for t in d.get("test_links", [])]
        return o


def extract_imports(source_dir: Path, pattern: str = "**/*.py") -> list[ImportEdge]:
    """Extract Python/JS import edges from the source tree."""
    edges = []
    for f in source_dir.glob(pattern):
        content = f.read_text(errors="replace")
        rel = str(f.relative_to(f.parent))
        # Python imports
        for m in re.finditer(r'^\s*from\s+([\w.]+)\s+import\s+(.+)$', content, re.M):
            mod = m.group(1).replace(".", "/")
            symbols = [s.strip() for s in m.group(2).split(",")]
            edges.append(ImportEdge(rel, f"{mod}.py", symbols))
        for m in re.finditer(r'^\s*import\s+([\w.]+)$', content, re.M):
            mod = m.group(1).replace(".", "/")
            edges.append(ImportEdge(rel, f"{mod}.py", []))
        # JS requires
        for m in re.finditer(r'require\(\s*["\']([^"\']+)["\']\s*\)', content):
            target = m.group(1)
            if target.startswith("."):
                edges.append(ImportEdge(rel, target.lstrip("./"), []))
    return edges


def extract_api_surface(source_dir: Path, pattern: str = "**/*.py") -> list[APISymbol]:
    """Extract publicly accessible symbols."""
    symbols = []
    for f in source_dir.glob(pattern):
        content = f.read_text(errors="replace")
        rel = str(f.relative_to(f.parent))
        # Python: public functions and classes (no _ prefix)
        for m in re.finditer(r'^(?:def|class)\s+([A-Za-z_]\w*)', content, re.M):
            name = m.group(1)
            if not name.startswith("_"):
                kind = "class" if content[m.start():m.start()+5] == "class" else "function"
                symbols.append(APISymbol(name, rel, kind))
        # Python: __all__ exports
        for m in re.finditer(r'__all__\s*=\s*\[(.*?)\]', content, re.S):
            for s in re.findall(r'"([^"]+)"', m.group(1)):
                symbols.append(APISymbol(s, rel, "exported"))
        # JS: module.exports
        for m in re.finditer(r'module\.exports\s*=\s*\{([^}]+)\}', content):
            for s in re.findall(r'(\w+)\s*[:,]', m.group(1)):
                symbols.append(APISymbol(s, rel, "exported"))
    return symbols


def extract_test_links(test_dir: Path, source_dir: Path,
                       test_pattern: str = "**/*.py",
                       source_pattern: str = "**/*.py") -> list[TestLink]:
    """Map test files to the source files they exercise."""
    links = []
    # build a source file index
    source_files = {f.stem: f for f in source_dir.glob(source_pattern)}
    for tf in test_dir.glob(test_pattern):
        content = tf.read_text(errors="replace")
        test_rel = str(tf.relative_to(tf.parent))
        # find which source modules the test imports
        for m in re.finditer(r'from\s+([\w.]+)\s+import', content):
            mod = m.group(1).split(".")[-1]
            if mod in source_files:
                # count assertions referencing this module
                assertions = len(re.findall(
                    r'(?:assert|self\.assert|self\.equal)', content))
                links.append(TestLink(test_rel, str(source_files[mod]), assertions))
    return links


def research_structural(source_dir: Path, test_dir: Path,
                        source_pattern: str = "**/*.py",
                        test_pattern: str = "**/*.py") -> StructuralOntology:
    """Extract all three structural layers mechanically (no LLM)."""
    onto = StructuralOntology()
    onto.imports = extract_imports(source_dir, source_pattern)
    onto.api_surface = extract_api_surface(source_dir, source_pattern)
    onto.test_links = extract_test_links(test_dir, source_dir,
                                          test_pattern, source_pattern)
    return onto
