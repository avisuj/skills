# Saving the workbook to YouSpot

How the validated lattice gets into the user's YouSpot store. Follows STORAGE.md. A lattice creation request authorizes this scoped store write unless the user restricts writes. No Excel file is required.

## What gets saved

One record per company: `skill-store/capability-lattice/workbook/<company-slug>` (slug = lowercase company name, non-alphanumerics to `-`). Its data is `{slug, company, date, sheets:{tab: [[cell, ...], ...]}}`, all tabs of the Excel as text rows. It is bigger than 12,000 characters, so `store.py` slices it into `workbook/<slug>` and `workbook/<slug>~2` (`~3`, …). A small `workbooks-rest` record holds everything else in `data/workbooks.json` (empty today). Re-running for the same company replaces the record and raises `rev`. A different company adds a new record.

Contact emails stay in the record (the store is private). They never go in a brain note.

## Steps

1. **Plan and read.** `python3 scripts/store.py plan store_layout.json save-workbook`. Query `skill-store/capability-lattice/workbook` (type note, limit 50) to find existing records. Save each full description to a bundle file (first line `# <object_id>`), as STORAGE.md describes. If none exist, there is nothing to read.
2. **Assemble.** `cp -r <skill dir> /tmp/capability-lattice`. If you read records, run `store.py assemble store_layout.json <bundle_dir> /tmp/capability-lattice` so other companies' workbooks are kept.
3. **Prepare and merge.** Write a JSON object mapping `Lattice`, `Scenarios`, `Company Profile`, and `Source Log` to arrays of rows, each row an array of text cells. Include the full validated lattice, scenario columns and calculations, profile and source log, including private contact fields in the private record. Run `python3 scripts/validate_lattice.py "<sheets.json>"` first and fix any `ERROR`. Then run `python3 scripts/lattice_to_record.py "<sheets.json>" "<Company>" <YYYY-MM-DD> /tmp/capability-lattice`. It merges this company into `data/workbooks.json` (same slug replaced). An explicitly requested Excel file may alternatively use `workbook_to_record.py`.
4. **Split.** `python3 scripts/store.py split store_layout.json /tmp/capability-lattice /tmp/cl-out --base <bundle_dir> --date <YYYY-MM-DD>` (use `--new` instead of `--base` only if nothing was read). It prints one line per note to write and saves each description to a file in `/tmp/cl-out`.
5. **Write.** For each `create` line, call `create_graph_object(type="note", name=<name>, description=<the file's text exactly>)`. For each `update`, use the update tool with the object_id. Every part is its own note (`workbook/<slug>`, `workbook/<slug>~2`, and `workbooks-rest` the first time). Copy the description byte for byte; never edit an envelope. Do not connect store notes to anything.
6. **Confirm.** Wait at least 60 seconds, then query `skill-store/capability-lattice/workbook` again. Every part must show the new `rev`. If one shows an old rev, write it once more; if it is still wrong, tell the user which record failed. Optionally run `store.py check` on a bundle of what you read back.
7. **Report.** "Saved to your store: <n> records (<keys>)." Never say it was saved unless step 6 passed.

## How the Account Board shows it

The existing `workbook/<slug>` schema is preserved for consumers that read it. The checked-in `live/pages/accounts.html` currently reads summary notes, not these records; do not claim that a structured record appears on the Account Board without verifying the deployed board's behavior.

## Gotchas

- The description is a one-line JSON envelope. A stray character breaks `assemble` and the board; copy it from the file, never retype it.
- Large writes cost conversation length (about 17,000 characters for a typical workbook). That is expected.
- `--date` should be the run date so `updated` matches the lattice.
