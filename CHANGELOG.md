# Appendix: Changelog

What changed and when, newest first. The chapters before this describe
Image BBS 128 as it is now. A number such as #180 is the pull request a
change came from (PULL_REQUESTS.md). Earlier changes are in New in Image 128
and Fixes in Image 128.

## December 19, 2026

- **Choosing files is the same everywhere.** Multi-Scratch in `CP`, the
  Lt. Kernal File Utility, a U/D library's `UM`, Image Terminal's
  Multi-Upload, `UX`'s Multi-Download and one version of `DE` (`i.DE2`) now
  share one file picker, in `sub.sysdos` (#180, #182, #183). Update
  `sub.sysdos` together with `i.CP`, `i/SM.lk util`, `i/MM.ud-local`,
  `i.t`, `i.UX` and `i.DE2`.
- **`CP`:** Multi-Scratch from the idle screen restarted the BBS at the 11th
  file. It takes up to 100 (#180).
- **Lt. Kernal File Utility:** Return by itself leaves the From and To
  prompts, which had no way out, and "Illegal Device" says which device to use
  (#181).
- **U/D library `UM`:** the files it has already are named after you've
  chosen, not beside each one. A full library says so before asking for a
  pattern. It offers PRG, SEQ and DEL files only (#182).
- **`UX` Multi-Download:** time and credits are checked once you've chosen,
  not at each file. Abort in A)dd keeps the files you had. Sizes are in blocks
  in every library (#183).
- **`CP.v3.1`** (Copier 3.0) lost some unused code; it works as before (#183).
