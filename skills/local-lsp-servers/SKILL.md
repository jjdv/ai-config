---
name: local-lsp-servers
description: Use when cross-file references, type diagnostics, or language-server checks would help a coding task.
---

# Local LSP servers

Prefer a local language server over blind text search when it helps: definitions, references, hover, document symbols and type diagnostics answer cross-file questions that search cannot. Reach for it when a rename, a reference list or a diagnostic would decide the task.

## Native support replaces this skill

When the current tool supports language servers natively out of the box, the native facility replaces this skill entirely: use it directly and do not emulate the stdio probe below where a native one exists. A tool with native support does not get this skill installed at all.

## Installed language servers

> **Adapt for tool:** Insert the per-machine language-server inventory from the target tool's profile (Rendering rules) verbatim at this spot. If the profile records native language-server support for that tool, do not create or render this skill for that tool at all.

## Probe procedure

Launch the server binary over stdio and speak LSP (Content-Length framed JSON-RPC) with a throwaway probe client script; no maintained client is required. One probe run:

1. Launch the server with the command from the inventory above.
2. Send `initialize` naming the project root URI, plus client `capabilities`, and wait for the result.
3. Send `initialized`, then open the file with `textDocument/didOpen` (full text is fine).
4. Send the needed request (`textDocument/definition`, `textDocument/references`, `textDocument/hover`, `textDocument/documentSymbol`, `textDocument/publishDiagnostics` arrives as a notification, and so on) and read the result.
5. Send `shutdown`, wait, then `exit`.

## Fallback

Fall back silently to the normal search and read tools whenever no server is available, the launch fails, or a request times out or errors. Never block the task on a language server, and never retry a failing probe in a loop.

## Vue caveat

For Vue files, omit the TypeScript SDK path argument unless the target project has local TypeScript available at that path; a server install that carries no Vue-aware TypeScript fails to initialize when the argument points elsewhere.
