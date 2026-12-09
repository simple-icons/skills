---
name: simple-icons-tos-review
description: Review brand terms of service, trademark guidelines, and logo licenses for a Simple Icons icon request or pull request. Use when asked whether Simple Icons can include, adapt, and redistribute a proposed brand icon.
---

# Review icon permissions

## Establish what is being reviewed

Accept a Simple Icons issue or pull request, a brand name, or official source links. For an issue or PR, read the request, relevant discussion, and any linked request for the same icon. Identify the brand, rights holder, exact logo variant and source, and any documented permission that covers it.

Check the current Simple Icons [contribution guide][contributing], [disclaimer][disclaimer], and [permissions labels][labels]. If the brand or its parent is on the forbidden brands list, cite that entry and recommend against inclusion under project policy. The [icon request template][request] asks for relevant ToS links, and the [PR template][pr] asks for the specific section or paragraph where possible. Check rights for the individual logo separately from the project's CC0 release.

## Find and assess the terms

1. Open the supplied links and follow the rights holder's official sources. Look for website or product terms, trademark and brand guidelines, media kit conditions, and a license covering the exact logo. If a link is missing, irrelevant, or unavailable, search the official site or repository and its legal, press, or brand pages. Use third-party logo sites and issue comments as leads unless they contain verifiable permission from the rights holder.
2. Read the relevant clauses with their definitions, exceptions, and linked policies. Check the entity, product, region, effective date, asset, and permitted use wherever they affect the result. A product's subscriber agreement may cover a different use. A repository's software license may exclude trademarks or leave the artwork under separate terms. Look for separate reuse terms when an official page only provides a download.
3. Assess inclusion as a standalone SVG on the Simple Icons website and in its published packages. Check whether public redistribution and any required edits, such as recoloring or simplifying the mark, fit the terms. Call out conditions such as attribution, required colors or trademark symbols, noncommercial or editorial-only use, and prior written consent. Consider copyright and trademark terms independently and note any separate restrictions on downstream use. Resolve apparent conflicts using the documents' stated scope, exceptions, and precedence. Flag any conflict that remains material to inclusion.

## Recommend a permissions status

Use the current upstream labels as recommendations for maintainers. Base the choice on what the applicable sources support.

| Status | When to recommend it |
| --- | --- |
| `permission granted` | Official terms or verified authorization expressly cover the proposed inclusion. State any conditions and how they can be met. |
| `permission not needed` | The review found no applicable requirement to seek permission or prohibition on inclusion. Describe the sources checked and limit the conclusion to those findings. |
| `permission required` | Applicable terms require prior consent, or the proposed use falls outside the available grant and requires separate permission. Identify who can authorize it and for what use. |
| `permission denied` | The rights holder explicitly refused the proposed use, or applicable terms explicitly prohibit it without an applicable exception. |
| `permissions in review` | A material question remains, such as inaccessible terms, conflicting policies, or uncertainty about the exact asset or rights holder. Say what would resolve it. |

If the issue documents an outstanding permission request, mention the existing `permission requested` status and what response is pending. An applicable restriction can coexist with a pending request. Treat silence, missing licenses, and unreadable sources as evidence gaps.

Give the recommendation and reason first. For each decisive clause, link to the official section or provide its heading or page number, briefly state what it says, and explain how it applies to Simple Icons. Include the version or effective date if shown. Mention any material gaps and suggest the next action.

For a PR, surface the strongest applicable link for its **Terms of Service link** field. Suggest `guidelines` and logo-specific `license` metadata when supported by the evidence and the [metadata guidance][metadata]. Keep the review in the conversation by default. Post comments, change labels, or contact a rights holder only with explicit authorization.

[contributing]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#forbidden-brands
[disclaimer]: https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md
[labels]: https://github.com/simple-icons/simple-icons/blob/develop/.github/labels.yml
[request]: https://github.com/simple-icons/simple-icons/blob/develop/.github/ISSUE_TEMPLATE/icon_request.yml
[pr]: https://github.com/simple-icons/simple-icons/blob/develop/.github/PULL_REQUEST_TEMPLATE.md
[metadata]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#optional-data
