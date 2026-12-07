# Copyright 2017-2020 Palantir Technologies, Inc.
# Copyright 2021- Python Language Server Contributors.

import pytest

from pylsp import lsp, uris
from pylsp.plugins.highlight import pylsp_document_highlight
from pylsp.workspace import Document

DOC_URI = uris.from_fs_path(__file__)
DOC = """a = "hello"
a.startswith("b")
"""


def test_highlight(workspace) -> None:
    # Over 'a' in a.startswith
    cursor_pos = {"line": 1, "character": 0}

    doc = Document(DOC_URI, workspace, DOC)
    assert pylsp_document_highlight(doc, cursor_pos) == [
        {
            "range": {
                "start": {"line": 0, "character": 0},
                "end": {"line": 0, "character": 1},
            },
            # The first usage is Write
            "kind": lsp.DocumentHighlightKind.Write,
        },
        {
            "range": {
                "start": {"line": 1, "character": 0},
                "end": {"line": 1, "character": 1},
            },
            # The second usage is Read
            "kind": lsp.DocumentHighlightKind.Read,
        },
    ]


@pytest.mark.parametrize(
    "name, prefix, definition_end, reference_start, reference_end",
    [
        ("target", "", 6, 0, 6),
        ("target", '"\u00e9"; ', 6, 5, 11),
        ("target", '"\U0001f600"; ', 6, 6, 12),
        ("target", '"\U0001f600\U0001f600"; ', 6, 8, 14),
        ("target", '"e\u0301"; ', 6, 6, 12),
        ("\U00010400", '""; ', 2, 4, 6),
    ],
    ids=["ascii", "bmp", "emoji-prefix", "two-emojis", "combining", "astral-name"],
)
def test_highlight_utf16_ranges(
    workspace, name, prefix, definition_end, reference_start, reference_end
) -> None:
    doc = Document(DOC_URI, workspace, f"{name} = 1\n{prefix}{name}\n")

    assert pylsp_document_highlight(doc, {"line": 0, "character": 0}) == [
        {
            "range": {
                "start": {"line": 0, "character": 0},
                "end": {"line": 0, "character": definition_end},
            },
            "kind": lsp.DocumentHighlightKind.Write,
        },
        {
            "range": {
                "start": {"line": 1, "character": reference_start},
                "end": {"line": 1, "character": reference_end},
            },
            "kind": lsp.DocumentHighlightKind.Read,
        },
    ]


SYS_DOC = """import sys
print sys.path
"""


def test_sys_highlight(workspace) -> None:
    cursor_pos = {"line": 0, "character": 8}

    doc = Document(DOC_URI, workspace, SYS_DOC)
    assert pylsp_document_highlight(doc, cursor_pos) == [
        {
            "range": {
                "start": {"line": 0, "character": 7},
                "end": {"line": 0, "character": 10},
            },
            "kind": lsp.DocumentHighlightKind.Write,
        },
        {
            "range": {
                "start": {"line": 1, "character": 6},
                "end": {"line": 1, "character": 9},
            },
            "kind": lsp.DocumentHighlightKind.Read,
        },
    ]
