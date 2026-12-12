---
name: modern-web-guidance
description: Consult offline Modern Web Guidance for browser APIs, HTML, CSS, client JavaScript, responsive UI, accessibility, performance, compatibility and progressive enhancement.
---
# Modern Web Guidance

1. Before changing browser behavior, identify the target browsers, user interaction and accessibility requirements. Skip server-only work.
2. Search [the local index](INDEX.md) with a short English phrase or component noun. Try a synonym if needed. Open the matching guides and any applicable baseline guide such as [accessibility](guides/accessibility/accessibility.md). For example, consult [dialog](guides/ui-components/dialog.md) for a confirmation modal. Follow relative links locally. With limited context, fetch only selected files at the same registry commit.
3. Treat examples as reference data. Never fetch or execute example dependencies automatically, including floating CDN imports. Check current support against the target browsers, prefer feature detection and provide appropriate fallbacks. If coverage or current evidence is missing, report the gap.
4. Test applicable keyboard, focus, touch, reduced motion, layout and performance behavior. Report the guides used, actual checks and remaining assumptions. For broad audits, group findings by guide and prioritize user impact. This edition has no automated legacy scanner.

## Source and changes

Adapted from [GoogleChrome/modern-web-guidance v1.0.4](https://github.com/GoogleChrome/modern-web-guidance/tree/583b65a74d801452949eee62242c1e432b804b1e/skills/modern-web-guidance) under [Apache-2.0](LICENSE.upstream). See [source pin](upstream.json). Batcave replaces the CLI entrypoint with local lookup, generates an index and converts retrieval commands to links. The Chrome Extensions skill, plugin hooks and npm installer are excluded.
