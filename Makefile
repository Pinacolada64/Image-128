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
#   make manual                 the two books: build/docs/Image128-Sysop-Manual.pdf
#                               (SYSOP_DOCS, below, each doc a chapter) and the
#                               Programmer's Reference Guide (make prg)
#   make prg                    the Programmer's Reference Guide,
#                               build/docs/Image128-Programmers-Reference.pdf
#                               and .html (docs/prg-master.adoc)
#   make prg-lua                the same guide by lualatex instead of
#                               asciidoctor-pdf,
#                               build/docs/Image128-Programmers-Reference-lua.pdf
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

DOCS := PORTING_NOTES.adoc DEBUG_TECHNIQUES.adoc DATA_FILES.adoc \
	BASIC_VARIABLES.adoc SYSOP_COMMANDS.adoc STATUS_LINE.adoc editor.adoc \
	VISUAL_EDITOR.adoc INSTALLING.adoc NEW_IN_128.adoc FIXES_IN_128.adoc KNOWN_ISSUES.adoc ALPHA_TESTING.adoc PRINT_USING.adoc \
	modules/TODO.adoc \
	docs/loop-report.adoc IMAGE_3_1.adoc IM_ROUTINES.adoc
OUT := build/docs
XML := $(OUT)/xml
# PULL_REQUESTS.adoc: the catalog of PRs and feature branches
DOCS += PULL_REQUESTS.adoc
# the sysop manual's appendix: what changed, with dates (CLAUDE.md)
DOCS += CHANGELOG.adoc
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

# The sysop's manual: each doc has one "== " heading, its chapter; what's
# new, setting up and running the BBS. build/docs/sysop-manual.adoc
# includes them, as a book.
SYSOP_DOCS := NEW_IN_128.adoc FIXES_IN_128.adoc KNOWN_ISSUES.adoc ALPHA_TESTING.adoc INSTALLING.adoc SYSOP_COMMANDS.adoc \
	VISUAL_EDITOR.adoc STATUS_LINE.adoc UPCOMING.adoc CHANGELOG.adoc
SYSOP_MANUAL := $(OUT)/Image128-Sysop-Manual.pdf
BOOK_ADOCS := $(OUT)/sysop-manual.adoc

# 11/26/2026: the Programmer's Reference Guide, in AsciiDoc (docs/prg-*.adoc):
# Image BBS 3.0's guide (ImageBBS3 docs/prg-*.adoc) ported to the 128 a
# chapter at a time, with what was PROGRAMMING (docs/prg-image128.adoc) and,
# until their sections are ported into its chapters, the programmer's docs
# at the top level (PRG_DOCS, which docs/prg-master.adoc includes).
# Needs asciidoctor-pdf, the asciidoctor-lists and pygments.rb gems, and
# Python Pygments; tools/pygments has the imagebasic lexer and the imagebbs
# style, found through PYTHONPATH (as in ImageBBS3).
# tools/table-widths.rb: the PDF's table columns as wide as their contents
# need (what tools/autowidth.lua does for the others)
TABLEWIDTHS := tools/table-widths.rb
PRG_DOCS := IM_ROUTINES.adoc PRINT_USING.adoc DATA_FILES.adoc BASIC_VARIABLES.adoc \
	DEBUG_TECHNIQUES.adoc PORTING_NOTES.adoc editor.adoc
PRG_SRC := $(wildcard docs/prg-*.adoc docs/includes/*.adoc docs/images/*.svg) $(PRG_DOCS)
PRG_PDF := $(OUT)/Image128-Programmers-Reference.pdf
PRG_LUA_PDF := $(OUT)/Image128-Programmers-Reference-lua.pdf
PRG_HTML := $(OUT)/Image128-Programmers-Reference.html
PRG_FLAGS := -r asciidoctor-lists -a docdate="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"
MANUALS := $(SYSOP_MANUAL) $(PRG_PDF)
MANUAL_FLAGS := -V documentclass=report --top-level-division=chapter \
	-M title="Image BBS 128" \
	-M date="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"

# a book's .adoc: an include for each chapter (its prerequisites)
define book_adoc
	@mkdir -p $(dir $@)
	{ printf '= Image BBS 128\n:doctype: book\n\n'; \
	  for d in $^; do printf 'include::%s[]\n\n' "$(CURDIR)/$$d"; done; } >$@
endef

.PHONY: docs manual prg prg-lua clean-docs

manual: $(MANUALS)

$(OUT)/sysop-manual.adoc: $(SYSOP_DOCS)
	$(book_adoc)

$(XML)/sysop-manual.xml: $(OUT)/sysop-manual.adoc $(TODOCBOOK)
	@mkdir -p $(dir $@)
	$(TODOCBOOK) $< $@

$(SYSOP_MANUAL): $(XML)/sysop-manual.xml $(PREAMBLE) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES) $(SVGFILTER) $(FIGS)
	@echo "Rendering the sysop's manual -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) $(MANUAL_FLAGS) -M subtitle="Sysop's Manual" -o $@

prg: $(PRG_PDF) $(PRG_HTML)

$(PRG_PDF): $(PRG_SRC) tools/pygments/imagebbs_lexer.py $(TABLEWIDTHS)
	@mkdir -p $(dir $@)
	PYTHONPATH=tools/pygments asciidoctor-pdf -r ./$(TABLEWIDTHS) $(PRG_FLAGS) docs/prg-master.adoc -o $@

$(PRG_HTML): $(PRG_SRC) tools/pygments/imagebbs_lexer.py
	@mkdir -p $(dir $@)
	PYTHONPATH=tools/pygments asciidoctor $(PRG_FLAGS) docs/prg-master.adoc -o $@

# the guide typeset by lualatex too, like the sysop's manual (as ImageBBS3's
# "make lua-pdf"). Its listings aren't highlighted: pandoc doesn't know the
# Image BBS BASIC lexer. They're a size smaller than the text, so the longest
# line stays on the page.
PRG_LISTINGS := tools/pdf-listings.tex
prg-lua: $(PRG_LUA_PDF)

$(XML)/prg-master.xml: $(PRG_SRC) $(TODOCBOOK)
	@mkdir -p $(dir $@)
	$(TODOCBOOK) docs/prg-master.adoc $@ $(PRG_FLAGS)

$(PRG_LUA_PDF): $(XML)/prg-master.xml $(PREAMBLE) $(PRG_LISTINGS) $(FILTER) $(SIDEBAR) $(ADMONITION) $(QUOTES) $(SVGFILTER) $(FIGS)
	@echo "Rendering the programmer's guide with lualatex -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) $(MANUAL_FLAGS) -H $(PRG_LISTINGS) -M subtitle="Programmer's Reference Guide" -o $@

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
	rm -rf $(PDFS) $(MANUALS) $(PRG_LUA_PDF) $(PRG_HTML) $(BOOK_ADOCS) $(FIGS) $(XML)
