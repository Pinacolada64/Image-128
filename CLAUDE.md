# Image 128: notes for Claude

## Documentation

- **No dates in the text.** Readers want to know how it works now, not when
  it changed. Dates, pull request numbers and "it used to" go in the
  changelog (`CHANGELOG.adoc`, the sysop manual's appendix), newest first.
  Comments in the source can still be dated.
- **The sysop manual** (`SYSOP_COMMANDS.adoc` and the others in the
  Makefile's `SYSOP_DOCS`) is conversational: talk to the sysop, start from
  what they want to do, and say what to type and what they'll see. Name the
  files the BBS uses for it (`e.direct`, `i.CP`) and the drive they're on:
  that helps a sysop back up, copy or fix things. Leave out line numbers,
  variables and how the code works.
- **The Programmer's Reference** (`docs/prg-*.adoc` and the Makefile's
  `PRG_DOCS`) is where the details go: line numbers, variables, `&` calls,
  why it's done that way.
- The sysop docs come as `.adoc` and `.md`: change both.
