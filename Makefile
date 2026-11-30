# Makefile: the reference docs (*.md) as PDFs, through pandoc and lualatex,
# the way TADA's server/scripts/md_to_pdf.sh does it.
#
#   make docs                   every doc in DOCS, into build/docs/ (one in a
#                               subdirectory under the same: modules/TODO.md as
#                               build/docs/modules/TODO.pdf; docs/ itself is
#                               left out: docs/loop-report.md is
#                               build/docs/loop-report.pdf)
#   make build/docs/PORTING_NOTES.pdf   just one
#   make manual                 the reference docs as one book,
#                               build/docs/Image128-Manual.pdf: a title page,
#                               one table of contents, each doc a chapter
#                               (MANUAL, below: the working notes, TODO, the
#                               PR catalog and the loop report, left out)
#   make clean-docs
#
# Needs pandoc, lualatex (TeX Live: fontspec, luaotfload, xcolor, colortbl,
# longtable) and the Symbola font. The ML and the modules are built by
# asm/build.sh, not here.
#
# - $ is literal (pandoc's tex_math_dollars off): BASIC names such as a$ and
#   tt$(kk), and hex such as $0af1, would otherwise start TeX maths.
# - tools/pdf-preamble.tex: Latin Modern with a Symbola fallback, for the
#   characters it lacks (arrows, check marks, box drawing), and light
#   striping on table rows.
# - tools/sidebar.lua: a blockquote starting with **Sidebar:** as a shaded box
#   (tcolorbox) in the PDFs; GitHub shows it as a blockquote.
# - tools/autowidth.lua: each table's columns as wide as their contents need
#   (pandoc would otherwise share a wide table out by the dashes in its
#   |---|---| line, and break long names and hex mid-word).

DOCS := PORTING_NOTES.md PROGRAMMING.md DEBUG_TECHNIQUES.md DATA_FILES.md \
	BASIC_VARIABLES.md SYSOP_COMMANDS.md STATUS_LINE.md editor.md \
	VISUAL_EDITOR.md INSTALLING.md NEW_IN_128.md KNOWN_ISSUES.md PRINT_USING.md \
	modules/TODO.md \
	docs/loop-report.md IMAGE_3_1.md
OUT := build/docs
# PULL_REQUESTS.md: the catalog of PRs and feature branches
DOCS += PULL_REQUESTS.md
PREAMBLE := tools/pdf-preamble.tex
FILTER := tools/autowidth.lua
SIDEBAR := tools/sidebar.lua
# docs/images/*.svg: made into vector PDFs in build/docs/images/ with
# tools/svg2pdf.rb (the prawn-svg gem), which tools/svg-to-pdf.lua puts in
# place of the SVGs (lualatex can't read SVG)
SVGFILTER := tools/svg-to-pdf.lua

PANDOC := pandoc
PANDOC_FLAGS := -f markdown-tex_math_dollars -t pdf --pdf-engine=lualatex \
	-V geometry:margin=1in -V colorlinks=true --toc -H $(PREAMBLE) \
	--lua-filter=$(FILTER) --lua-filter=tools/sidebar.lua --lua-filter=$(SVGFILTER)

# docs/x.md goes to build/docs/x.pdf, not build/docs/docs/x.pdf
PDFS := $(patsubst %.md,$(OUT)/%.pdf,$(patsubst docs/%,%,$(DOCS)))
FIGS := $(patsubst docs/images/%.svg,$(OUT)/images/%.pdf,$(wildcard docs/images/*.svg))

# 11/23/2026: the book. Each doc has one "# " heading, its chapter: what's
# new first, then setting up, the sysop's docs, the programmer's, and the
# editor's notes last.
MANUAL_DOCS := NEW_IN_128.md KNOWN_ISSUES.md INSTALLING.md SYSOP_COMMANDS.md VISUAL_EDITOR.md STATUS_LINE.md DATA_FILES.md PROGRAMMING.md PRINT_USING.md \
	BASIC_VARIABLES.md DEBUG_TECHNIQUES.md PORTING_NOTES.md editor.md
MANUAL := $(OUT)/Image128-Manual.pdf
MANUAL_FLAGS := -V documentclass=report --top-level-division=chapter \
	-M title="Image BBS 128" -M subtitle="Reference Manual" \
	-M date="$$(git log -1 --format=%cs 2>/dev/null || date +%F)"

.PHONY: docs manual clean-docs

manual: $(MANUAL)

$(MANUAL): $(MANUAL_DOCS) $(PREAMBLE) $(FILTER) $(SIDEBAR) $(SVGFILTER) $(FIGS)
	@mkdir -p $(dir $@)
	@echo "Rendering the manual -> $@"
	$(PANDOC) $(MANUAL_DOCS) $(PANDOC_FLAGS) $(MANUAL_FLAGS) -o $@

docs: $(PDFS)

$(PDFS): $(FIGS) $(SVGFILTER)

$(OUT)/images/%.pdf: docs/images/%.svg tools/svg2pdf.rb
	@mkdir -p $(dir $@)
	ruby tools/svg2pdf.rb $< $@

$(OUT)/%.pdf: %.md $(PREAMBLE) $(FILTER) $(SIDEBAR)
	@mkdir -p $(dir $@)
	@echo "Rendering $< -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) -o $@

$(OUT)/%.pdf: docs/%.md $(PREAMBLE) $(FILTER) $(SIDEBAR)
	@mkdir -p $(dir $@)
	@echo "Rendering $< -> $@"
	$(PANDOC) $< $(PANDOC_FLAGS) -o $@

clean-docs:
	rm -f $(PDFS) $(MANUAL) $(FIGS)
