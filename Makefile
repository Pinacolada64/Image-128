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
#   make html                   both books as web pages, with a front page
#                               (docs/index.adoc): build/site/. GitHub
#                               publishes it at
#                               https://pinacolada64.github.io/Image-128/
#                               (.github/workflows/docs.yml). Needs only
#                               asciidoctor, asciidoctor-lists, pygments.rb
#                               and Pygments: no pandoc or TeX
#   make empire-manual          EMPIRE.md as a book of its own (11/24/2026, the
#                               user's choice: Empire 6's manual, not a chapter
#                               of Image's), build/docs/Empire6-Manual.pdf: its
#                               "## " sections the chapters. Markdown still
#                               (pandoc reads it directly, not by DocBook)
#   make clean-docs
#   make disks                  the distribution disk sets, by a full build
#                               (asm/build.sh): seven 1541 disks,
#                               build/image128-disk-N-of-7.d64, and two 1581
#                               disks, build/image128-disk-N-of-2.d81;
#                               build/disksets.txt says what's on each. Without
#                               Image BBS 3.0's release zip (tools/disksets.py)
#                               they have no 3.0 data, and there are fewer 1541
#                               disks. Also image128-today.d64, Today in
#                               History for a 1541, not one of the seven
#
# The docs need asciidoctor, pandoc, lualatex (TeX Live: fontspec, luaotfload,
# xcolor, colortbl, longtable, tcolorbox) and the Symbola font. The
# disks need what asm/build.sh does (C64List under wine, c1541), and Image
# BBS 3.0's release for its data files (tools/disksets.py).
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

empire-manual: $(EMPIRE_MANUAL)

$(EMPIRE_MANUAL): EMPIRE.md $(PREAMBLE) $(FILTER) $(QUOTES)
	@mkdir -p $(dir $@)
	@echo "Rendering Empire 6's manual -> $@"
	$(PANDOC) EMPIRE.md $(EMPIRE_FLAGS) -o $@

.PHONY: docs manual prg prg-lua html empire-manual clean-docs disks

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

# the web pages, in a folder of their own that can be published as it is.
# The guide links to the sysop's docs by their files' names, as GitHub shows
# them; here they're one page. No web fonts: the text would wait for Google's.
# tools/htmlcheck.py: a broken link stops it
SITE := build/site
SITE_FLAGS := -a experimental -a toc=left -a icons=font -a sectanchors -a source-highlighter=pygments -a webfonts! \
	-a docdate="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"
SYSOP_HTML = $(foreach d,$(SYSOP_DOCS),-e 's|"\.\./$(d:.adoc=.html)\#|"sysop-manual.html\#|g')

html: $(SITE)/index.html $(SITE)/sysop-manual.html $(SITE)/programmers-reference.html
	rm -rf $(SITE)/images
	cp -r docs/images $(SITE)/images
	tools/htmlcheck.py $(SITE)

$(SITE)/index.html $(SITE)/sysop-manual.html $(SITE)/programmers-reference.html: Makefile

$(SITE)/index.html: docs/index.adoc
	@mkdir -p $(dir $@)
	asciidoctor $(SITE_FLAGS) -a toc! $< -o $@

$(SITE)/sysop-manual.html: $(OUT)/sysop-manual.adoc $(SYSOP_DOCS)
	@mkdir -p $(dir $@)
	sed '1s/.*/= Image BBS 128 Sysop`'"'"'s Manual/' $< >$(OUT)/sysop-manual-web.adoc
	asciidoctor $(SITE_FLAGS) -a toclevels=2 $(OUT)/sysop-manual-web.adoc -o $@

# (asciidoctor-lists leaves the code in a list's titles as escaped tags)
$(SITE)/programmers-reference.html: $(PRG_SRC) tools/pygments/imagebbs_lexer.py
	@mkdir -p $(dir $@)
	PYTHONPATH=tools/pygments asciidoctor $(PRG_FLAGS) $(SITE_FLAGS) docs/prg-master.adoc -o $@
	sed -i -E 's|&lt;(/?code)&gt;|<\1>|g' $@
	sed -i $(SYSOP_HTML) $@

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
	rm -rf $(OUT)/sysop-manual-web.adoc $(PDFS) $(MANUALS) $(PRG_LUA_PDF) $(PRG_HTML) $(BOOK_ADOCS) $(FIGS) $(XML) $(SITE)

# asm/build.sh always builds everything, then runs tools/disksets.py, which
# sorts the files onto as many 1541 disks as they need (seven now)
disks:
	asm/build.sh
