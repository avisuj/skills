# Browser procedures (signed-in Chrome)

Verified Oct 10, 2026 (full refresh of 360 books in about 14 calls; 50 shelf writes and 4 ratings).

## Reading a Goodreads shelf page
URL: `https://www.goodreads.com/review/list/<user_id>?shelf=<shelf>&sort=<sort>&order=d&per_page=100`. Each book is a `tr.bookalike`; fields are `td.field.<name>` (title, author, isbn13, num_pages, rating, date_started, date_read, date_added, shelves, format). The id is in the title link `/book/show/<id>`.
1. `navigate` to the page. It loads slowly; `list_extract.js` polls up to 20 seconds for the table.
2. Run `references/list_extract.js` with the JavaScript tool. It writes one pipe-delimited line per book into the page body, because the tool truncates returned text at about 1,300 characters.
3. `get_page_text` returns all lines untruncated.
4. Save the lines, `python3 scripts/rows_from_lines.py <shelf> < lines.txt > rows.json`, then `library.py upsert rows.json [--complete <shelf>]`.

Dates appear as `Oct 10, 2026`, `Jul 2022`, or `not set`. A date read of Feb 28, 2026 on a book added years earlier is the export cleanup date, a "marked read" date, not necessarily the finish.

## Reading Audible
`https://www.audible.com/library/titles?pageSize=50&page=N` (newest added first). Run `references/audible_extract.js`, then `get_page_text`, save the lines.

## Finding a Goodreads id
In a Goodreads tab, JavaScript `fetch('/search?q=<title author>')` parsed with `DOMParser` (`a[href*="/book/show/"]`, authors in `a[href*="/author/show/"]`). Take the first result whose title starts with the wanted title, whose author contains the wanted surname, and that is not a summary, study guide, workbook or collection; prefer the canonical edition. At most about 10 queries per call (the tool times out near 45 seconds). Write results into the page body and read them with `get_page_text`.

Check duplicates first: Audible titles are often already on Goodreads under a slightly different title. The matcher ignores leading articles and accepts prefix matches with an author match. Fix the rest in `data/audible_overrides.json`: a Goodreads id maps the title, `"new"` forces a new book, `"skip"` drops a title with no listing.

## Shelf writes
Open `https://www.goodreads.com/book/show/<id>` and check the `h1` holds the expected title.
- **Want to Read:** click the button with aria-label "Tap to shelve book as want to read"; wait two seconds; confirm "Shelved as 'Want to Read'".
- **Read / Currently Reading / Did Not Finish:** click "Tap to choose a shelf for this book"; in the dialog ("Step 1 of 2") click the shelf, then "Done" on the tags step; confirm "Shelved as ...".
- **Rating:** stars are `span[role="slider"]` with five child spans. Scroll into view, screenshot for position, click with the mouse (scripted clicks don't register). Goodreads takes half stars: click the right half of star N. Read `aria-valuenow` afterward and fix it if it isn't the intended whole number.
- A book already on the shelf shows "Shelved as ..."; report it as done instead of clicking.
- Close the tab when finished.
