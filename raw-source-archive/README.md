# Raw Hudra reference archive

Pinned source: [gbinu42/hudra, bdbe6d7ccdede9857aafe00790e1698ebd4ded2e](https://github.com/gbinu42/hudra/tree/bdbe6d7ccdede9857aafe00790e1698ebd4ded2e).

This is a reproducible local index of source witnesses. It is independent of the unaudited, audited and harmonized editions. The full source corpus is not redistributed here: the upstream repository has no identified redistribution license.

The snapshot contains 3,314 prayer records and 188 Psalter records (171 canonical-psalm records, including 22 divisions of Psalm 118, and 17 other records). The tradition labels are not mutually exclusive: 1,508 Syriac/Assyrian and 1,808 Chaldean records. Seven prayer records have no office label. This is completeness against the digital snapshot, not the complete printed Hudra.

After acquiring an authorized local copy of the pinned source, run:

```sh
python raw-source-archive/build_index.py SOURCE_DIRECTORY LOCAL_OUTPUT_DIRECTORY
```

The generated SQLite database preserves exact source text and HTML and supports searching by source ID, title, tradition, season, week, day, office, exact text and unpointed text. The generated JSONL manifest verifies each original source file, plain text and HTML with SHA-256 checksums. Keep the generated corpus and database as private research material unless redistribution rights are established.
