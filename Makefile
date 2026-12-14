# Makefile: the reference docs (*.adoc) as PDFs: asciidoctor writes each as
# DocBook, which pandoc and lualatex make a PDF of, the way TADA's
# server/scripts/md_to_pdf.sh does it (pandoc has no AsciiDoc reader).
#
#   make docs                   every doc in DOCS, into build/docs/ (one in a
#                               subdirectory under the same: modules/TODO.adoc
#                               as build/docs/modules/TODO.pdf; docs/ itself is
#                               left out: docs/loop-report.adoc is
#                               build/docs/loop-report.pdf)
#   make build/docs/PORTING_NOTES.pdf   just one
#   make manual                 the reference docs as two books, each with a
#                               title page, one table of contents and each
#                               doc a chapter: build/docs/Image128-Sysop-Manual.pdf
#                               and build/docs/Image128-Programmer-Manual.pdf
#                               (SYSOP_DOCS and PROGRAMMER_DOCS, below: the
#                               working notes, TODO, the PR catalog and the
#                               loop report left out)
#   make empire-manual          EMPIRE.md as a book of its own (11/24/2026, the
#                               user's choice: Empire 6's manual, not a chapter
#                               of Image's), build/docs/Empire6-Manual.pdf: its
#                               "## " sections the chapters. Markdown still
#                               (pandoc reads it directly, not by DocBook)
#   make clean-docs
#
# Needs asciidoctor, pandoc, lualatex (TeX Live: fontspec, luaotfload,
# xcolor, colortbl, longtable, tcolorbox) and the Symbola font. The ML and
# the modules are built by asm/build.sh, not here.
#
# - tools/adoc2docbook.sh: a doc as DocBook (build/docs/xml/), its sidebars
#   written as the blockquotes tools/sidebar.lua boxes (pandoc's DocBook
#   reader would drop their boxes and titles).
# - tools/pdf-preamble.tex: Latin Modern with a Symbola fallback, for the
#   characters it lacks (arrows, check marks, box drawing), and light
#   striping on table rows.
# - tools/sidebar.lua: a sidebar (****, with a .Title) as a shaded box
#   (tcolorbox) in the PDFs.
# - tools/admonition.lua: NOTE, TIP, WARNING... as a box titled with its
#   label (pandoc's DocBook reader keeps no label).
# - tools/quotes.lua: straight quotes in the text as typographer's quotes
#   (LaTeX would print " as a closing quote on both sides); code keeps its
#   straight ones.
# - tools/autowidth.lua: each table's columns as wide as their contents need
#   (not the widths in its cols="..."), so long names and hex don't break
#   mid-word.

DOCS := PORTING_NOTES.adoc PROGRAMMING.adoc AMPERSAND_CALLS.adoc DEBUG_TECHNIQUES.adoc DATA_FILES.adoc \
	BASIC_VARIABLES.adoc SYSOP_COMMANDS.adoc STATUS_LINE.adoc editor.adoc \
	VISUAL_EDITOR.adoc INSTALLING.adoc NEW_IN_128.adoc KNOWN_ISSUES.adoc PRINT_USING.adoc \
	modules/TODO.adoc \
	docs/loop-report.adoc IMAGE_3_1.adoc IM_ROUTINES.adoc
OUT := build/docs
XML := $(OUT)/xml
# PULL_REQUESTS.adoc: the catalog of PRs and feature branches
DOCS += PULL_REQUESTS.adoc
TODOCBOOK := tools/adoc2docbook.sh
PREAMBLE := tools/pdf-preamble.tex
FILTER := tools/autowidth.lua
SIDEBAR := tools/sidebar.lua
ADMONITION := tools/admonition.lua
QUOTES := tools/quotes.lua
# docs/images/*.svg: made into vector PDFs in build/docs/images/ with
# tools/svg2pdf.rb (the prawn-svg gem), which tools/svg-to-pdf.lua puts in
# place of the SVGs (lualatex can't read SVG)
SVGFILTER := tools/svg-to-pdf.lua

PANDOC := pandoc
PANDOC_FLAGS := -f docbook -t pdf --pdf-engine=lualatex \
	-V geometry:margin=1in -V colorlinks=true --toc -H $(PREAMBLE) \
	--lua-filter=$(FILTER) --lua-filter=$(SIDEBAR) --lua-filter=$(ADMONITION) \
	--lua-filter=$(QUOTES) --lua-filter=$(SVGFILTER)

# docs/x.adoc goes to build/docs/x.pdf, not build/docs/docs/x.pdf
PDFS := $(patsubst %.adoc,$(OUT)/%.pdf,$(patsubst docs/%,%,$(DOCS)))
FIGS := $(patsubst docs/images/%.svg,$(OUT)/images/%.pdf,$(wildcard docs/images/*.svg))

# The books. Each doc has one "== " heading, its chapter. The sysop's
# manual: what's new, setting up and running the BBS; the programmer's:
# writing modules, the & calls, the variables, and the editor's notes last.
# build/docs/<book>.adoc includes a book's chapters.
SYSOP_DOCS := NEW_IN_128.adoc KNOWN_ISSUES.adoc INSTALLING.adoc SYSOP_COMMANDS.adoc \
	VISUAL_EDITOR.adoc STATUS_LINE.adoc
PROGRAMMER_DOCS := DATA_FILES.adoc PROGRAMMING.adoc AMPERSAND_CALLS.adoc IM_ROUTINES.adoc PRINT_USING.adoc \
	BASIC_VARIABLES.adoc DEBUG_TECHNIQUES.adoc PORTING_NOTES.adoc editor.adoc
SYSOP_MANUAL := $(OUT)/Image128-Sysop-Manual.pdf
PROGRAMMER_MANUAL := $(OUT)/Image128-Programmer-Manual.pdf
MANUALS := $(SYSOP_MANUAL) $(PROGRAMMER_MANUAL)
BOOK_ADOCS := $(OUT)/sysop-manual.adoc $(OUT)/programmer-manual.adoc
MANUAL_FLAGS := -V documentclass=report --top-level-division=chapter \
	-M title="Image BBS 128" \
	-M date="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"

# a book's .adoc: an include for each chapter (its prerequisites)
define book_adoc
	@mkdir -p $(dir $@)
	{ printf '= Image BBS 128\n:doctype: book\n\n'; \
	  for d in $^; do printf 'include::%s[]\n\n' "$(CURDIR)/$$d"; done; } >$@
endef

# 11/24/2026: Empire 6's manual, from EMPIRE.md alone: its headings one
# level up ("## Playing" a chapter), its "# Empire 6" giving way to the
# title. Markdown, so pandoc reads it itself ($ literal: BASIC's a$)
EMPIRE_MANUAL := $(OUT)/Empire6-Manual.pdf
EMPIRE_FLAGS := -f markdown-tex_math_dollars -t pdf --pdf-engine=lualatex \
	-V geometry:margin=1in -V colorlinks=true --toc -H $(PREAMBLE) \
	--lua-filter=$(FILTER) --lua-filter=$(QUOTES) \
	-V documentclass=report --top-level-division=chapter \
	--shift-heading-level-by=-1 \
	-M title="Empire 6" -M subtitle="for Image BBS 128" \
	-M date="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"

.PHONY: docs manual empire-manual clean-docs

empire-manual: $(EMPIRE_MANUAL)

$(EMPIRE_MANUAL): EMPIRE.md $(PREAMBLE) $(FILTER) $(QUOTES)
	@mkdir -p $(dir $@)
	@echo "Rendering Empire 6's manual -> $@"
	$(PANDOC) EMPIRE.md $(EMPIRE_FLAGS) -o $@

manual: $(MANUALS)

$(OUT)/sysop-manual.adoc: $(SYSOP_DOCS)
	$(book_adoc)

$(OUT)/programmer-manual.adoc: $(PROGRAMMER_DOCS)
	$(book_adoc)

$(XML)/sysop-manual.xml $(XML)/programmer-manual.xml: $(XML)/%.xml: $(OUT)/%.adoc $(TODOCBOOK)
	@mkdir -p $(dir $@)
	$(TODOCBOOK) $< $@

$(SYSOP_MANUAL): $(XML)/sysop-manual.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES) $(SVGFILTER) $(FIGS)
	@echo "Rendering the sysop's manual -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) $(MANUAL_FLAGS) -M subtitle="Sysop's Manual" -o $@

$(PROGRAMMER_MANUAL): $(XML)/programmer-manual.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES) $(SVGFILTER) $(FIGS)
	@echo "Rendering the programmer's manual -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) $(MANUAL_FLAGS) -M subtitle="Programmer's Manual" -o $@

docs: $(PDFS)

$(PDFS): $(FIGS) $(SVGFILTER)

$(OUT)/images/%.pdf: docs/images/%.svg tools/svg2pdf.rb
	@mkdir -p $(dir $@)
	ruby tools/svg2pdf.rb $< $@

$(XML)/%.xml: %.adoc $(TODOCBOOK)
	@mkdir -p $(dir $@)
	$(TODOCBOOK) $< $@

$(OUT)/%.pdf: $(XML)/%.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES)
	@mkdir -p $(dir $@)
	@echo "Rendering $< -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) -o $@

$(OUT)/%.pdf: $(XML)/docs/%.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES)
	@mkdir -p $(dir $@)
	@echo "Rendering $< -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) -o $@

clean-docs:
	rm -rf $(PDFS) $(MANUALS) $(BOOK_ADOCS) $(FIGS) $(XML)
