# 1501. Keep internal source notes out of the reader

During [1500](1500-research-packages.md), the site build exposed a
difference in what we selected. The site strips HTML comments. The
first reader export kept 92 comments across the three articles. Treat
that export as unsuitable even for a proposed package. The sources and
the first engine comparison stayed local. Both CSVs matched. No window
evidence had reached the reader.

Remove those comments with the site's rule before hashing the three
Markdown files. Reject incomplete comments. Do not edit the articles,
runner packages, checks, expected values or scoring pins. The new
reader manifest SHA-256 is
`9d7394e904fec237ebe0ff3096d7b9316f6437d07bdc7f708f021deb45326439`.
The original is in the registration commit. Repeat all reader tests
and comparisons on the new export. Compare article bytes independently
with the public text before Markdown rendering. Keep the 1500 criteria.
See the [procedure](../session-228-checklist.md#reader-repair).
