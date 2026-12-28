#!/bin/sh
# adoc2docbook.sh IN.adoc OUT.xml [ASCIIDOCTOR OPTIONS]: an AsciiDoc doc as DocBook 5, for pandoc
# to read (the Makefile's PDFs: pandoc has no AsciiDoc reader).
#
# Pandoc's DocBook reader drops a <sidebar>'s box and its title, keeping only
# its text, so each sidebar is written as the blockquote tools/sidebar.lua
# boxes: its title as a bold "Sidebar: Title" first paragraph (a sidebar
# with no title is a plain blockquote). The <info> block asciidoctor adds
# (the first section's title and today's date) is dropped: pandoc would
# make a title block of it, which the PDFs haven't had (the manual's title
# comes from the Makefile's -M flags).
#
# It also ignores the ID of a sidebar, a table or a titled listing, and an
# anchor inside a code span, so links to them would go nowhere: each gets an
# anchor in front (as ImageBBS3's tools/pandoc/fix-docbook.sed), and a link
# with no text of its own gets the title (pandoc would write
# "anchor_title"). A key on its own (kbd:["]) is a bare <keycap>, which
# pandoc reads as plain text, so tools/quotes.lua would curl a " key: each
# gets a <keycombo> around it, which pandoc keeps as a Span of its own.
# asciidoctor-lists leaves the code in a list of tables'
# titles as escaped tags.
set -e
in=$1
out=$2
shift 2
asciidoctor -b docbook5 -a experimental "$@" -o - "$in" |
perl -0pe '
	s{<info>.*?</info>\n?}{}s;
	s{(<keycombo>.*?</keycombo>)|(<keycap>.*?</keycap>)}{$1 // "<keycombo>$2</keycombo>"}gse;
	s{&lt;(/?literal)&gt;}{<$1>}g;
	my %title;
	$title{$2} = $3 while m{<(sidebar|table|formalpara)(?: [^>]*)? xml:id="([^"]*)"[^>]*>\s*<title>(.*?)</title>}gs;
	s{<xref linkend="([^"]*)"/>}{exists $title{$1} ? "<link linkend=\"$1\">$title{$1}</link>" : $&}ge;
	s{<literal>((?:<anchor [^>]*/>)+)}{$1<literal>}g;
	s{<(sidebar|table|informaltable|formalpara)((?: [^>]*)?) xml:id="([^"]*)"}{<simpara><anchor xml:id="$3"/></simpara><$1$2}g;
	s{<sidebar [^>]*>}{<sidebar>}g;
	s{<sidebar>\s*<title>(.*?)</title>}{<blockquote>\n<simpara><emphasis role="strong">Sidebar: $1</emphasis></simpara>}gs;
	s{<sidebar>}{<blockquote>}g;
	s{</sidebar>}{</blockquote>}g;
' >"$out"
