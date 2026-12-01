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
#   make manual                 the reference docs as one book,
#                               build/docs/Image128-Manual.pdf: a title page,
#                               one table of contents, each doc a chapter
#                               (MANUAL, below: the working notes, TODO, the
#                               PR catalog and the loop report, left out)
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

DOCS := PORTING_NOTES.adoc PROGRAMMING.adoc DEBUG_TECHNIQUES.adoc DATA_FILES.adoc \
	BASIC_VARIABLES.adoc SYSOP_COMMANDS.adoc STATUS_LINE.adoc editor.adoc \
	VISUAL_EDITOR.adoc INSTALLING.adoc NEW_IN_128.adoc KNOWN_ISSUES.adoc PRINT_USING.adoc \
	modules/TODO.adoc \
	docs/loop-report.adoc IMAGE_3_1.adoc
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

# 11/23/2026: the book. Each doc has one "== " heading, its chapter: what's
# new first, then setting up, the sysop's docs, the programmer's, and the
# editor's notes last. build/docs/manual.adoc includes them, as a book.
MANUAL_DOCS := NEW_IN_128.adoc KNOWN_ISSUES.adoc INSTALLING.adoc SYSOP_COMMANDS.adoc VISUAL_EDITOR.adoc STATUS_LINE.adoc DATA_FILES.adoc PROGRAMMING.adoc PRINT_USING.adoc \
	BASIC_VARIABLES.adoc DEBUG_TECHNIQUES.adoc PORTING_NOTES.adoc editor.adoc
MANUAL := $(OUT)/Image128-Manual.pdf
MANUAL_ADOC := $(OUT)/manual.adoc
MANUAL_FLAGS := -V documentclass=report --top-level-division=chapter \
	-M title="Image BBS 128" -M subtitle="Reference Manual" \
	-M date="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"

.PHONY: docs manual clean-docs

manual: $(MANUAL)

$(MANUAL_ADOC): $(MANUAL_DOCS)
	@mkdir -p $(dir $@)
	{ printf '= Image BBS 128\n:doctype: book\n\n'; \
	  for d in $(MANUAL_DOCS); do printf 'include::%s[]\n\n' "$(CURDIR)/$$d"; done; } >$@

$(MANUAL): $(XML)/manual.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES) $(SVGFILTER) $(FIGS)
	@echo "Rendering the manual -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) $(MANUAL_FLAGS) -o $@

$(XML)/manual.xml: $(MANUAL_ADOC) $(TODOCBOOK)
	@mkdir -p $(dir $@)
	$(TODOCBOOK) $< $@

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
	rm -rf $(PDFS) $(MANUAL) $(MANUAL_ADOC) $(FIGS) $(XML)
