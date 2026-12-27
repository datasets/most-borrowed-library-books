In 2019 Seattle's library lent Michelle Obama's *Becoming* 21,000 times, more than any other book in any year. This dataset lists the 100 books people borrowed most each year since 2005, and how many went out on paper, as e-books and as audiobooks. Few libraries anywhere publish so long a record.

## What stands out

- **Two in three loans are now digital.** In 2010 it was one in 25.
- **Audiobooks caught up with paper in 2025:** 2.7 million loans each.
- **The news decides what we read.** In 2020, the year of the George Floyd protests, the most borrowed book was Ijeoma Oluo's *So You Want to Talk About Race*, and five in six of its loans were audiobooks. *White Fragility* came fifth.
- **Hits last.** *A Gentleman in Moscow* and *Eleanor Oliphant Is Completely Fine* have made the top 100 every year for ten years, 2017 to 2026.
- **Dead authors do fine.** *Wuthering Heights* is fourth in 2026 so far, 179 years after it was published.

## Data

- `data/top-100.csv`: the 100 most borrowed books of each year, with loans in each format.
- `data/loans-by-year.csv`: loans of all books each year by format.

## Caveats

- **This is one city.** Your library's favourites may differ.
- **We added up the formats ourselves,** by matching title and author. A few older entries have no author, and some new translations or editions share a line.
- **2005 starts in April,** and 2026 runs to August.
- **Loans dipped in 2020 and 2024.** Branches closed in the pandemic, and in May 2024 [a ransomware attack](https://en.wikipedia.org/wiki/Seattle_Public_Library) took the library's systems down.

## Source and licence

The Seattle Public Library, [Checkouts by Title](https://data.seattle.gov/d/tmmm-ytt6), City of Seattle open data. Marked "Public Domain". Retrieved 27 December 2026. We picked out books, e-books and audiobooks, added up the months, and joined the formats of each book.

See also [Project Gutenberg's catalogue](https://datahub.io/commons/gutenberg-catalogue).

## Upkeep

Updated monthly by a job that asks the city's data service again. Figures quoted here and in the chart text are for 2025 unless they say otherwise.
