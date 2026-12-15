---
name: preview-roadmap
description: Generate a standalone HTML preview of the Wagtail public roadmap by overlaying a supplied roadmap RFC on the local gh-issue-sync snapshot. Use when reviewers want to browse the proposed roadmap by release and see what would change.
license: MIT
---

# Preview the roadmap

Write a self-contained report to the requested path, defaulting to `local/roadmap-preview-<RFC number>.html`. Treat both inputs as read-only.

## Establish the sources

- Use the RFC the user supplies. Read local Markdown or a raw URL directly. For a local-only RFC, use `https://github.com/wagtail/rfcs/pulls` without a fragment for every link pointing to the RFC, including `rfc_url`, new proposal titles, and RFC-internal links in descriptions. Preserve links to issues and other external sources. For a GitHub PR, resolve the actual document, including when the contributor uses a fork. Given the base repository and PR number, run:
  ```sh
  gh api "repos/$base/pulls/$number" --jq '{repo: .head.repo.full_name, revision: .head.sha, merged: .merged, merge_revision: .merge_commit_sha}'
  gh api --paginate "repos/$base/pulls/$number/files" --jq '.[] | select(.status != "removed") | .filename'
  ```
  Select the roadmap RFC Markdown from the changed paths by its title and contents. Fetch it with `gh api -H 'Accept: application/vnd.github.raw+json' "repos/$repo/contents/$path?ref=$revision"` (URL-encode path components as needed). For merged PRs use the base repository and merge revision. Link to the readable GitHub blob at the selected revision. The PR conversation and patch can omit most of the proposal.
- Read the issue Markdown and YAML frontmatter in `.issues/open/` and `.issues/closed/`. Use numbered issue filenames for identity. Exclude comment sidecars and sync bookkeeping. Read milestone dates from `.issues/.sync/milestones.json` when relevant. If the snapshot is missing, obtain it using the repository’s gh-issue-sync workflow. Preserve local edits. Identify the snapshot by its available sync timestamps.
- Follow the [RFC template](../../../docs/rfc-template.md) and [roadmap issue workflow](../draft-roadmap-issues/SKILL.md) for section meanings. Older previews under `local/` illustrate presentation only. Their embedded item lists, dates and assignments age independently of the sources.

## Build the proposed view

Start with every open issue in its current milestone, including Future and unassigned. Read the RFC section by section to establish its release mapping. Match an explicit wagtail/roadmap issue link first. For unlinked proposals check titles and scope against open and closed issues, since the snapshot may already incorporate the RFC. A link to a dependency or predecessor in the description is insufficient to identify the item.

Show each matched item once under its proposed destination. For an edit, describe the substantive change. Identify new proposals with the New ribbon. Exclude previous-release results and items proposed for closure from the preview. Omit the RFC’s “Items that didn’t make the cut” section. Retain open items the RFC omits. Put genuinely ambiguous matches in a short review note with links to both candidates.

For every card, copy the first sentence of the source description verbatim into `summary`: use the issue body for an existing item and the RFC item's description for a new proposal. Skip frontmatter, headings and metadata such as size. Preserve wording, punctuation and inline Markdown, including links. Expand reference-style links and resolve relative destinations against the source so they work from the standalone report. Keep scope and review notes outside the description. If the source has no descriptive sentence, leave the summary empty and flag the gap. Link existing items to their numbered issues and proposals to the relevant RFC heading when possible. Attribute size and strategic theme only where documented. Leave absent metadata out. Record disagreements that affect interpretation.

## Render for review

Prepare a UTF-8 JSON file alongside the report with the reconciled data in display order. Use this shape for each section and card:

```json
{
  "rfc": 118,
  "rfc_url": "https://github.com/wagtail/rfcs/pull/118",
  "sections": [{
    "id": "v8.2",
    "title": "8.2 · February 2027",
    "items": [{
      "id": "api-v3-stable",
      "title": "API v3 stable",
      "url": "https://github.com/wagtail/roadmap/issues/248",
      "summary": "Continuation of [Write API follow-ups](https://github.com/wagtail/roadmap/issues/239).",
      "size": "L",
      "pillar": "🏗️ Enabling capabilities",
      "new": false
    }]
  }]
}
```

Keep the dots in versioned section IDs (e.g. `v8.2` renders as `#v8-2`). Use plain text, unique lowercase fragment IDs and the official pillar labels in [the renderer](scripts/render.py). Use Other for an unknown pillar and TBC for an unknown size. For existing work, use the issue size. If the snapshot lacks current size or pillar, read the corresponding fields from Wagtail public roadmap project 16 by issue URL. For new work use the RFC detail size and pillar, set `new` to true and use the RFC heading link or local-only fallback above. Flag summary-table conflicts in the delivery message.

Run the bundled renderer from the repository root, substituting the actual paths:

```sh
uv run .agents/skills/preview-roadmap/scripts/render.py local/roadmap-preview-118.json local/roadmap-preview-118.html
```

The [HTML template](assets/report.html) owns the navigation, card markup and responsive styles. Edit the JSON and rerun the command for content revisions.

Before delivery, reconcile every open issue and every RFC proposal against the output, including closures and unresolved matches. Check fragment targets, keyboard navigation, narrow-screen reflow, and the reading order with styles disabled. Open the report locally and verify that issue and RFC links resolve from its output location. Return the report path and flag any source gaps that affect the preview.
