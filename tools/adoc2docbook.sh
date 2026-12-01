#!/bin/sh
# adoc2docbook.sh IN.adoc OUT.xml: an AsciiDoc doc as DocBook 5, for pandoc
# to read (the Makefile's PDFs: pandoc has no AsciiDoc reader).
#
# Pandoc's DocBook reader drops a <sidebar>'s box and its title, keeping only
# its text, so each sidebar is written as the blockquote tools/sidebar.lua
# boxes: its title as a bold "Sidebar: Title" first paragraph (a sidebar
# with no title is a plain blockquote). The <info> block asciidoctor adds
# (the first section's title and today's date) is dropped: pandoc would
# make a title block of it, which the PDFs haven't had (the manual's title
# comes from the Makefile's -M flags).
set -e
in=$1
out=$2
asciidoctor -b docbook5 -a experimental -o - "$in" |
perl -0pe '
	s{<info>.*?</info>\n?}{}s;
	s{<sidebar>\s*<title>(.*?)</title>}{<blockquote>\n<simpara><emphasis role="strong">Sidebar: $1</emphasis></simpara>}gs;
	s{<sidebar>}{<blockquote>}g;
	s{</sidebar>}{</blockquote>}g;
' >"$out"
