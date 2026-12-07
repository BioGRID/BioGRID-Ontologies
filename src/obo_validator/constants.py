"""Fixed rules of the OBO 1.2 format as this repo uses it."""

import re

FORMAT_VERSION = "1.2"

# Term IDs are <PREFIX>:<digits>, e.g. BIOGRID_SYSTEM:0000001. An ontology that
# predates this rule can set its own id_digits in ontologies.toml.
DEFAULT_ID_DIGITS = 7

# OBO 1.2 header date: dd:MM:yyyy HH:mm, every field zero-padded.
DATE_PATTERN = re.compile(r"^\d{2}:\d{2}:\d{4} \d{2}:\d{2}$")
DATE_FORMAT = "%d:%m:%Y %H:%M"

REQUIRED_HEADER_TAGS = ("format-version", "data-version", "date", "default-namespace")
KNOWN_HEADER_TAGS = frozenset(
    {
        *REQUIRED_HEADER_TAGS,
        "saved-by",
        "auto-generated-by",
        "synonymtypedef",
        "subsetdef",
        "remark",
        "ontology",
        "import",
    }
)

STANZA_TERM = "Term"
STANZA_TYPEDEF = "Typedef"
KNOWN_STANZAS = frozenset({STANZA_TERM, STANZA_TYPEDEF})

KNOWN_TERM_TAGS = frozenset(
    {
        "id",
        "name",
        "def",
        "comment",
        "synonym",
        "is_a",
        "relationship",
        "is_obsolete",
        "replaced_by",
        "consider",
        "alt_id",
        "xref",
        "subset",
        "namespace",
        "created_by",
        "creation_date",
    }
)
SINGLE_VALUE_TERM_TAGS = ("id", "name", "def", "comment", "is_obsolete", "namespace")
RELATION_TAGS = ("is_a", "relationship")
OBSOLETE_ONLY_TAGS = ("replaced_by", "consider")
BOOLEAN_VALUES = ("true", "false")

# def: "text" [xref, ...]
DEF_PATTERN = re.compile(r'^"(?P<text>(?:[^"\\]|\\.)+)" \[(?P<xrefs>[^\]]*)\]$')
# synonym: "text" SCOPE [TYPE] [xref, ...]
SYNONYM_PATTERN = re.compile(
    r'^"(?P<text>(?:[^"\\]|\\.)+)" (?P<scope>EXACT|BROAD|NARROW|RELATED)'
    r"(?: (?P<type>[A-Za-z0-9_]+))? \[(?P<xrefs>[^\]]*)\]$"
)
# synonymtypedef: NAME "description" [SCOPE]
SYNONYMTYPEDEF_PATTERN = re.compile(
    r'^(?P<name>[A-Za-z0-9_]+) "(?P<text>[^"]+)"(?: (?P<scope>EXACT|BROAD|NARROW|RELATED))?$'
)
# A reference to another term, with an optional "! name" comment after it.
REFERENCE_PATTERN = re.compile(r"^(?P<target>\S+)(?: ! (?P<comment>.+))?$")
# relationship: <relation type> <target> [! name]
RELATIONSHIP_PATTERN = re.compile(r"^(?P<relation>\S+) (?P<target>\S+)(?: ! (?P<comment>.+))?$")
