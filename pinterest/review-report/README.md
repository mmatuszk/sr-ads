# Pinterest product-review HTML source

These authored report components preserve the linked, read-only HTML report
and its Shopify follow-up. They are not a standalone React application. The
attended Keep/Remove queue is served separately by
`pinterest/scripts/serve_spend_review.py`.

The local Data report project is
`outputs/pinterest-product-review-2026-12-03/html-report/`. To restore its body,
copy `ReportContent.jsx` and `report.css` into its `src/content/report/`
directory, preserving the project's runtime, identity and protected files.
Use the installed Data HTML report workflow to prepare a project when absent;
follow its generated AGENTS.md before authoring or building. The public imports
in this component resolve inside that generated project's directory structure.

Inputs are private, ignored evidence: the verified Pinterest UI cohort and
catalog URL metadata, plus the protected Shopify reconciliation source cache.
`summarize_product_clicks.py` prepares the Pinterest product rows;
`reconcile_review_shopify.py` adds the Shopify query to the existing report's
`src/data.json`. Never use the quarantined API metrics as performance evidence.
Build the existing project through `data-app.mjs build --separate-data`, then
`export-html` to its `.data-app-offline/exports/` folder. Copy the portable
output into the report output directory for delivery. Do not commit datasets,
runtime bundles, exported HTML, images, or SQLite feedback.

The read-only report captures the analysis before human exclusions. The
decision database and dated publication change log are authoritative for what
was subsequently approved and applied. No report-generation command applies
publication or advertising changes.

## Google Docs delivery

Use the repository's [report-sharing workflow](../../docs/google-docs-report-sharing.md)
for a readable native Google Doc. `../scripts/export_review_google_doc.py`
builds this report's Word intermediate from the existing local snapshot and
authored narrative; it neither uploads files nor sends email. The workflow
records the verified December 3 document and the conversion checks.
