# Operator Notes in Preview (Not Projected)

## Summary

This feature introduces **operator-only notes** for song slides.  
These notes are visible **only in Preview and Live controllers**, and are **never rendered to the projected output**.

The purpose is to assist operators with reminders such as:

- “Repeat 2x”
- “Wait for band cue”
- “Soft intro”
- “Go to chorus after prayer”

This functionality is intentionally scoped to operator-facing views.

---

## Design Principles

- **Preview-only**: Notes are never projected.
- **Non-invasive**: The projection/rendering pipeline remains unchanged.
- **Backward compatible**: Songs without notes behave exactly as before.
- **Explicit separation**: Notes are stored separately from lyrics.

---

## High-Level Data Flow

1. Song slide data may include an optional `notes` field.
2. Notes are propagated only through preview/display slide structures.
3. Projection rendering uses existing rendered slide data and ignores notes entirely.

---

## File Responsibilities

### `openlp/plugins/songs/lib/mediaitem.py`

- Detects and attaches optional operator notes to song slide data.
- Notes are kept separate from lyrics to preserve semantic clarity.

---

### `openlp/core/lib/serviceitem.py`

- When building `display_slides`, copies the optional `notes` field if present.
- Rendered slides used for projection are unchanged.

---

### `openlp/core/ui/slidecontroller.py`

- Passes display slides transparently to Preview and Live controllers.
- No projection logic is modified.

---

### `openlp/core/widgets/views.py`

This file contains the UI implementation for operator notes.

Key points:
- Notes are rendered above the slide text in Preview/Live only.
- Notes are styled differently (italic, subdued color) for clear distinction.
- Row height is calculated using `QTextDocument` to avoid wasted vertical space.
- Selection highlighting adapts note colors to remain readable.
- A local stylesheet is used to soften selection background color without affecting global themes.

---

## Why This Approach

- Avoids modifying the projection pipeline.
- Keeps operator-only information out of exported/printed content.
- Uses existing OpenLP architecture without introducing new global settings.
- Minimizes maintenance cost.

---

## Backward Compatibility

- Existing songs and services load without changes.
- Notes are optional and safely ignored when absent.
- No database schema changes are required.

---


