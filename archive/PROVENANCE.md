# Provenance

`checkouts.json.gz`: yearly totals asked of the City of Seattle's open data service, dataset tmmm-ytt6, "Checkouts by Title" (https://data.seattle.gov/d/tmmm-ytt6, API https://data.seattle.gov/resource/tmmm-ytt6.json), published by The Seattle Public Library. Retrieved 27 December 2026 with User-Agent `DataHub (+https://datahub.io)`. For each year: the 2,500 most borrowed catalogue lines of type BOOK, EBOOK or AUDIOBOOK, and the total loans of each type. The queries are in `scripts/build.py`. The scheduled job replaces the file.

Licence, from the dataset's page and metadata: "Public Domain".

Changes made: months added up; lines for the same title and author joined across formats; subtitles dropped, except where three or more books share a series title; uncatalogued items, films filed as books and lines with no title left out of the list (they stay in the yearly totals); authors missing from old lines filled from other lines with the same title. A format of a book outside the year's top 2,500 lines counts as 0.
