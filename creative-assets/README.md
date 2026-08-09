# Creative Asset Library

This folder is the platform-neutral source of truth for reusable advertising
copy and destination concepts. Google, Pinterest, and future channel tooling
should map platform resources back to these records rather than maintaining
unexplained copies of the text.

## Structure

```text
creative-assets/
  copy/            Reusable headlines, long headlines, and descriptions
  sitelinks/       Link text, descriptions, URLs, evidence, and platform IDs
```

Add other format folders only when a real reusable asset exists, for example
`images/` or `videos/`.

## Asset record requirements

Each Markdown record should contain:

1. purpose and intended audience;
2. customer-language or performance evidence;
3. canonical copy and destination URLs;
4. explicit exclusions and claims to avoid;
5. platform constraints and live resource mappings;
6. review date and current lifecycle status.

Keep live mutation history in the owning platform's `changes/` folder. Do not
store credentials, customer lists, or sensitive account exports here.
