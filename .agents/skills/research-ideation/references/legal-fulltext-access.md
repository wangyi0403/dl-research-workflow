# Legal full-text access

Use only lawful and user-authorized routes: open-access repositories, publisher pages available to the user, institutional access already authorized by the user, interlibrary loan, author manuscripts, or a PDF supplied by the user. Never bypass authentication, CAPTCHAs, robots restrictions, paywalls, or other access controls.

## Build the list before acquiring papers

1. Start with record 00's question, selected manuscript, permitted sources and library. For a known paper, go straight to the exact record. For topic discovery, use an available scholarly index or connector. Research Core can query OpenAlex and Semantic Scholar, with targeted arXiv or DBLP searches where useful. Use Consensus to identify additional leads if needed. Track queries, dates, coverage and unresolved gaps in 03. A bounded result page is not a complete review.
2. Merge duplicate records by persistent ID and version. Resolve DOI metadata against the registration agency, then verify the actual title, authors, year and edition. Link preprints to published versions. Retain materially different versions explicitly.
3. Return the candidate list before downloading when requested. Reuse 03's Evidence IDs and identify each work's role, source link, version, local status and reason for selection. Give priority to closest methods, comparable baselines, decisive contrary findings and sources that need full-text inspection. Leave low-priority items as metadata. Avoid a second bibliography or a fixed download quota.
4. A discovery-only task ends at the list. If the user delegated selection and acquisition, proceed with the chosen subset in scope. Respect an explicit wait-for-selection step. A batch needs authorization for its scope, destination and route. Reuse that authorization without asking per paper. A request for all items does not remove publisher restrictions. Use licensed channels for large subscription sets.

## Select the access route

Reuse the source's existing Evidence ID, identity/version and verified local PDF
before acquiring another copy. A DOI or unambiguous article URL is enough to
open the current page; do not delay a batch by classifying every publisher first.
Resolve an ambiguous title before treating a result as the requested article.

For a DOI, verify primary bibliographic fields through the registration agency
(resolve_doi or explicit Crossref/DataCite). An aggregated DOI record may attach
a discussion, wrong authors or a conflicting PDF; resolve the conflict before
exporting citations or deciding file identity. An OA status/license conflict
does not grant download or reuse rights. Prefer an independently verified public
publisher/repository or author page when the candidate's status is inconsistent.

- For open full text, use the available scholarly connector's full-text lookup
  and authorized download capability when its actual output directory fits the
  project. A discovery URL is not a saved PDF.
- For subscription access, use the currently available browser and the user's
  existing authorized publisher/institutional session. Check the actual article
  access state: an institution logo alone does not establish entitlement.
- Follow a user-specified route when its provenance matters. An alternate open
  manuscript may be useful, but record its source and version explicitly rather
  than silently substituting it for the requested version.

For an authorized open copy use a trusted downloader that can write to the intended project directory. When a connector saves only to a fixed unrelated folder, use it for lookup and obtain the authorized copy from the public publisher or repository page instead.

## Browser-only subscription access

Use the connected, visible browser tab and the institution's normal access route. With a connector that requires a specific browser, use its designated browser. Check capabilities in this session before promising a download. Do not switch to desktop control or drive native Save As dialogs. For each authorized item:

- Explain the selected site, intended file and target library. Follow an institution's official portal or publisher sign-in link only within the user's authorization. Verify both the article identity and its actual full-text access. A campus logo alone is insufficient.
- If sign-in, multifactor authentication, CAPTCHA, an access challenge or new terms require human action, leave the page intact and use the documented browser takeover flow when available. Ask the user to handle the step in the browser. Never handle passwords, export cookies, replay sessions or bypass checks. Observe rate limits, stop the affected route on a warning, and resume only after rechecking the page and access.
- Use the site's ordinary download control for one paper at a time. When supported, register the download event before clicking and retain the exact path it returns after completion. A documented tab export may also work if the active resource is the real article PDF and the export retains that PDF. A printed HTML page or screenshot does not count. A click alone is insufficient evidence.
- If supported, choose the designated library directly and verify the saved file there. Otherwise, before saving, ensure the actual browser destination and any extra retained copy are authorized. Do not change browser-wide settings. If only an accessible local file path is returned, use the single-file importer below. If no save path or local artifact can be verified, keep the landing page and record the blocker. Never guess a path or scan Downloads.

## Import one browser-saved file

From the initialized project, use the exact local file returned by the browser and independently verified metadata. The optional local parser is `pypdf`. If unavailable, inspect the file through an existing PDF capability. No network, installation, browser profile or account access is part of this command.

```text
python -B <skill-dir>/scripts/import_saved_pdf.py --project . --source "<browser-returned.pdf>" --identifier "<DOI-or-stable-ID>" --article-url "<public-HTTPS-landing-page>" --title "<title>" --author "<author>" --version "<version>" --filename "<stable-name.pdf>"
```

- In a single-paper project this targets `literature/`. Select an initialized `literature/<ID>/` with `--paper-id ID` in a multi-paper project. Resolve existing collections explicitly before choosing `--root-library` for a single manuscript. Never silently copy papers across manuscript scopes.
- The command verifies and previews without writing. Add `--confirm-copy` for an authorized copy with a provenance sidecar. Supply the public DOI or article page without credentials, signed path, query or fragment. Never pass account-specific links or private route information.
- The importer leaves the source intact. It checks PDF framing, parsability, page count, first-page title/author and a matching digest. It rejects incomplete inputs, linked paths and conflicts. Reuse a previously verified same-location file directly instead of importing it again.
- The import receipt records `saved-unverified` and `not-read`. Confirm the actual article identity and edition against the source before setting the acquisition status in 03 to `file-verified`. A scan, cover sheet or different language may require visual review. Do not alter expected metadata merely to make a check pass.

## Verify the file and its identity separately

After a candidate is saved, check its size, SHA-256, PDF parsing and page count
with available local PDF tools. A `.pdf` extension, an HTTP success response or
an opening PDF signature alone does not establish a complete, readable article.

Check the article's own title/DOI and, where needed, authors, year and version.
Prefer first-page or publisher article metadata over arbitrary text matches:
the requested DOI may occur only in the references of a different paper. Without
a DOI, use the combined title/author/year/version evidence; do not invent an ID.
Treat a supplement, correction or preprint as its actual document type/version.

Unambiguous primary metadata can establish identity automatically. If text is
missing, garbled, conflicting or insufficient, inspect the first page and any
necessary publication information visually. Parser failure, an encrypted file
or an unreadable scan remains unresolved until the relevant check succeeds.
Use OCR only when needed and available; do not install a new runtime implicitly.

File validity, identity, reading scope and support for a scientific claim are
separate judgments. A verified download does not mark the Evidence or Claim
verified/promoted. Record the passage, figure or table actually read before
using the source to support a consequential claim.

## Batch recovery and stopping

Reuse authorization for the specified paper list, destination and access route.
Do not ask again for actions already covered; establish missing boundaries only
when they materially affect the task. Reuse verified files and completed items.
Preserve originals and use distinct candidate names until duplicates/versions
are resolved; one failed item does not invalidate the rest of the batch.

Process subscription items sequentially, limited to the authorized scope.
Shared sessions and publisher limits still apply; do not create fresh profiles
or distribute requests to evade a restriction. Follow observed rate limits and
Retry-After guidance. A denied subscription, required user authentication,
verification challenge, or sustained rate limit blocks that access path; retain
the last successful step and continue independent available items. Reuse the
project's repair limit rather than restarting its count for every tab/session.

Resume from each item's recorded state and existing file, not from a new global
search or duplicate download. When authorized alternatives cannot provide the
needed full text, preserve the metadata and precise evidence gap. Abstracts and
independent sources may support their own limited claims; they do not close a
full-text-dependent comparison.

## Record in the existing Evidence entry

For batches or interrupted acquisition, add the following access fields under
the existing Evidence ID in `docs/03_idea_report.md`. If many items need a machine
manifest, link it as a supporting artifact and keep one authoritative access
record rather than manually updating two status tables.

| Field | Record |
|---|---|
| Request and version | Existing Evidence ID and requested identity/version |
| Access outcome | `pending`, `downloading`, `saved-unverified`, `file-verified`, or `blocked`; this is not the Evidence verification status |
| Route and access | OA / publisher / institution / user-supplied; observed entitlement or unknown, session reuse and browser-save evidence when applicable |
| File | Absolute local path, bytes, SHA-256, page count and parser result; absent values remain unknown |
| Identity | Observed title/DOI or author/year/version, primary source location and match/conflict/unresolved result |
| Recovery | Checked time with timezone, exact blocker, last successful step and next action, or none when acquisition is complete |

Reading scope and scientific support stay in the existing Evidence fields.
Report requested, verified-file, unresolved and blocked counts with per-item
paths/blockers. For a routine single paper, a direct result with its actual path,
identity, file checks and remaining uncertainty is sufficient.

Do not retain cookies, passwords, OTPs, tokens, full signed PDF URLs, SSO tickets
or whole browser state in project records. Record canonical DOI/article URLs and
sanitized route information; save diagnostic screenshots only when necessary
and without unnecessary personal information.

## Method reference

[Ego literature download](https://github.com/deathcats4/ego-literature-download/tree/cdeefafe9ac77cebb29e91ca21d899129b3b8cde)
informs the separation of browser acquisition, primary-article identity and
batch recovery. This reference does not require its ego-browser runtime or copy
its helpers; use the actual supported tools in the current task.
