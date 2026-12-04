# Google Docs report-sharing workflow

## Purpose and ownership

Use a native Google Doc when sharing an sr-ads narrative report with the team
through Google Drive. A raw HTML upload can display source code instead of a
readable report. Changing a filename or telling recipients to use “Open with
Google Docs” is not a verified conversion.

Keep the analysis, authored report source, and reproducible conversion code in
the owning workflow. Generated HTML, DOCX, PDF, screenshots, and private input
datasets remain under ignored output directories. The shared Doc is a delivery
copy, not an independent source of truth. Make lasting changes locally first.

This follows the source-first, mapped-document approach in
[`sr-tutorials/README.md`](../../sr-tutorials/README.md). Do not reuse the
tutorial publication workbook, tutorial destination folder, or tutorial
publisher to publish advertising reports.

## Choose the API path explicitly

- For an attended Codex conversion, read the current Google Drive, Google Docs,
  and document-conversion skill instructions before using their API tools.
  The December 3 delivery used the connected Drive API tools, not browser UI.
- For a future standalone publisher, use direct Google Drive/Docs APIs and the
  shared authentication runbook in
  [`google-automation-access.md`](../../sr-knowledge/docs/technical/google-automation-access.md).
  The tutorials' references to API access specifically mean their direct-API
  publisher; connector access does not verify that publisher's ADC access.
- Do not reauthorize, replace credentials, or change scopes merely to deliver
  a report. Keep dedicated Ads/GMC and unrelated service credentials unchanged.
- No OpenAI API key is needed for this conversion. Any future model requests
  require the workspace's separate explicit authorization.

## Prepare the readable document

1. Fix the report date, source snapshot, reporting period, attribution settings,
   and approved decisions. Conversion must not silently refresh the analysis or
   apply advertising/catalog changes.
2. Convert the complete authored content into native headings, paragraphs,
   tables, and hyperlinks. Use a DOCX intermediate with `python-docx` when the
   original is a complex or interactive HTML report. Do not insert HTML/CSS/JS
   source into document text or rely on a screenshot of the report.
3. Preserve product names and exact product links, identifiers as text, table
   rows, metric definitions, limitations, and the distinction between platform
   attribution and all-channel Shopify revenue. Preserve `n.a.` as distinct
   from zero. Label historical subtraction as a reconstruction, not a measured
   post-change lift.
4. Use readable native styles, adequate numeric-column widths, repeated table
   headers, and non-splitting rows. Use the current Documents skill's bundled
   runtime and title sanitizer where required. Do not add decorative title
   borders that Google Docs may convert poorly.
5. Render the intermediate to PDF/page images and inspect every page. Repair
   clipped content, unreadable columns, broken links, and excessive gaps. Run
   the current document accessibility and sanitization checks. If the source
   includes charts or photos, preserve their meaning and verify them too;
   interactive filters and review controls cannot survive as native Doc UI.

## Import, verify, share, and notify

1. Resolve the intended destination and existing document mapping first. Search
   by exact name/folder using Drive's raw filter field, not a filename-like
   keyword query. After a timeout or truncated response, search/read metadata
   before retrying a create/import operation, to avoid duplicates.
2. Import the sanitized DOCX with `import_document`, an absolute `source_file`
   path, explicit `parent_folder_id`, and `upload_mode: native_google_docs`.
   Direct-API equivalent: Drive `files.create` with the DOCX media type and
   destination MIME type `application/vnd.google-apps.document`.
3. Read the returned file metadata and native document content. Require MIME
   type `application/vnd.google-apps.document`, native headings and tables,
   expected row counts and hyperlinks, and unchanged key figures. Check that
   raw HTML/runtime code is absent. Record the returned document ID and URL.
4. Export the actual Google Doc to PDF and inspect its pages, not only the
   local intermediate. Import can alter wrapping and pagination. Do not claim
   successful reader delivery based only on an upload response.
5. Grant only the authorized recipients the requested access, normally
   individual `reader` permissions. Avoid public/domain sharing unless asked.
   Read permissions back to verify each recipient. No passwords or credentials
   belong in the document or notification.
6. Send only when authorized. Use the requested mail API/account, verified
   recipients, and the verified native Docs URL. Keep the message business-facing
   and concise. If correcting an earlier unreadable link, reply in the original
   thread and explain that the readable link replaces it and whether figures
   changed. Do not delete the old artifact without authorization.
7. Record document ID/URL, source cutoff, permission verification, and delivery
   outcome in the owning project documentation. For later updates, use the
   recorded mapping and preserve the shared Doc ID when the update pathway
   supports it. Recheck content and access after updating.

Uploading/sharing does not by itself authorize sending email, changing campaigns,
or publishing products. Keep those actions separately authorized.

## Pinterest review reproducer — December 3, 2026

Report-specific helper:
[`pinterest/scripts/export_review_google_doc.py`](../pinterest/scripts/export_review_google_doc.py).
This is not a generic publisher: dates, table fields, and narrative sections are
specific to the December 3 review. It reads existing local evidence and makes no
network requests or live-account changes.

Inputs, relative to sr-ads:

- `outputs/pinterest-product-review-2026-12-03/html-report/src/data.json`
- `pinterest/review-report/ReportContent.jsx`

Run from sr-ads with the bundled Documents runtime that provides `python-docx`:

```sh
"<bundled-python>" pinterest/scripts/export_review_google_doc.py
```

The helper writes
`outputs/pinterest-product-review-2026-12-03/pinterest-review-google-doc.docx`.
Follow the current Documents skill to sanitize it into
`pinterest-review-google-doc-sanitized.docx`, render, and audit before importing.
If ignored inputs are absent, restore the verified local report snapshot; do not
substitute incomplete Pinterest API item metrics or regenerate live evidence as
part of conversion.

Verified delivery:

- Title: **Pinterest product review and ROAS comparison — December 3 2026**.
- [Native Google Doc](https://docs.google.com/document/d/1yqI6LBU2TqWhjAZQQH8bybJKh5FVcnHWuS_5UGPCtqA).
  Document ID: `1yqI6LBU2TqWhjAZQQH8bybJKh5FVcnHWuS_5UGPCtqA`.
- Destination: My Drive / ChatGPT, folder ID
  `1O7Z2RtSYM_hxgOsivVO7JT0fJrA4G-tQ`. Reuse this recorded folder for this
  delivery; it is not the tutorials folder or an imposed default for all reports.
- Period: September 4–December 2, 2026; December 3 Shopify follow-up and approved
  removal decisions retained with their original cutoff and limitations.
- Native readback: seven tables with row counts (including headers)
  `4, 18, 18, 18, 24, 24, 24`; 40 clickable product links; no raw HTML source.
- Actual Google Docs PDF export: nine Letter pages, all visually inspected.
  Local sanitized intermediate also passed the accessibility audit with no
  findings.
- Key figures verified: $15,820.35 spend, $51,639.60 attributed value, 3.26x actual
  account ROAS; 4.11x historical reconstructed ROAS excluding the 15 removed
  products. This is not a measured before-and-after result.
- Owner: Marcin. Individually verified readers: `runfang@silkresource.com` and
  `annie.bignon@silkresource.com`; no public/domain permission added.
- Corrected link emailed from Marcin's business account in the original
  **Pinterest product review and catalog cleanup** thread.
  Thread ID `1a23f77b0bae3c5b`; sent correction ID `1a23f7ecbc46058e`.
- Original raw HTML Drive file `1wnlhTrQbcCqRqWqN9NNk-H7dcIUiyxSO` preserved;
  do not use it as the reader-facing document link.
