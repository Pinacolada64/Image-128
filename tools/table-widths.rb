# table-widths.rb: an asciidoctor-pdf extension for the Programmer's
# Reference Guide (make prg): each table's columns as wide as their contents
# need, by the rules of tools/autowidth.lua (which does this for the docs
# pandoc makes).
#
# Without this, a table too wide for one line a row (even with %autowidth) has
# its columns squeezed in proportion, and the short ones break mid-word:
# "Positi/on", "minut/e". Instead: if every column fits on one line, each gets
# that width (the table can be narrower than the page); otherwise each gets at
# least its longest word, and the room left goes to the columns in proportion
# to how much more they'd need. A heading counts as one long word; if even
# those don't all fit, the headings are kept whole first. Unlike autowidth.lua,
# the text is measured in the theme's own fonts.
#
# Usage: asciidoctor-pdf -r ./tools/table-widths.rb ... (12/18/2026)
require 'asciidoctor/pdf'
require 'cgi'

class TableWidthsConverter < (Asciidoctor::Converter.for 'pdf')
  register_for 'pdf'

  # points to spare in each column, so that rounding can't break a word
  SLACK = 2

  def convert_table node
    fit_columns node unless scratch? || node.columns.empty?
    super
  end

  private

  def fit_columns node
    n = node.columns.size
    head, min, nat = Array.new(n, 0), Array.new(n, 0), Array.new(n, 0)
    theme_font :table do
      node.rows.to_h.each do |section, rows|
        rows.each do |row|
          col = 0
          row.each do |cell|
            at = cell.column ? node.columns.index(cell.column) || col : col
            col = at + (cell.colspan || 1)
            next if (cell.colspan || 1) > 1
            w, m = measure_cell cell, section == :head
            nat[at] = [nat[at], w].max
            min[at] = [min[at], section == :head ? w : m].max
            head[at] = [head[at], w].max if section == :head
          end
        end
      end
    end
    pad = expand_padding_value @theme.table_cell_padding
    extra = pad[1] + pad[3] + SLACK
    n.times do |i|
      nat[i] += extra
      min[i] = [min[i] + extra, nat[i]].min
      head[i] = [head[i] + extra, min[i]].min
    end
    room = bounds.width
    widths =
      if nat.sum <= room then nat
      elsif head.sum >= room then head.map {|w| w * room / head.sum }
      else
        lo, hi = min.sum <= room ? [min, nat] : [head, min]
        share = (room - lo.sum) / (hi.sum - lo.sum).to_f
        lo.zip(hi).map {|a, b| a + (b - a) * share }
      end
    total = widths.sum
    node.remove_attr 'autowidth-option'
    node.set_attr 'tablepcwidth', total * 100.0 / room
    node.columns.each_with_index {|c, i| c.set_attr 'colpcwidth', widths[i] * 100.0 / total }
  end

  # a cell's width on one line, and its longest word's
  def measure_cell cell, heading
    if cell.style == :asciidoc
      html = cell.inner_document.find_by {|b| b.context == :paragraph || b.context == :list_item || b.context == :listing }
        .map {|b| b.context == :list_item ? b.text.to_s : b.content.to_s }.join '<br>'
      indent = cell.inner_document.find_by(context: :list_item).empty? ? 0 : 30
    else
      html, indent = cell.text.to_s, 0
    end
    mono = cell.style == :monospaced || cell.style == :literal ? 1 : 0
    bold = heading || cell.style == :header || cell.style == :strong ? 1 : 0
    nat = min = line = word = 0
    html.scan(/<[^>]*>|[^<]+/) do |part|
      case part
      when /\A<br/ then nat, min, line, word = [nat, line].max, [min, word].max, 0, 0
      when /\A<(code|kbd|key)\b/ then mono += 1
      when /\A<\/(code|kbd|key)\b/ then mono -= 1
      when /\A<(strong|b)\b/ then bold += 1
      when /\A<\/(strong|b)\b/ then bold -= 1
      when /\A</ then next
      else
        CGI.unescapeHTML(part).split(/(\s)/).each do |t|
          next if t.empty?
          if t == "\n" && cell.style == :literal
            nat, min, line, word = [nat, line].max, [min, word].max, 0, 0
            next
          end
          w = measure_text t.tr("\n", ' '), mono > 0, bold > 0
          line += w
          t.match?(/\A\s\z/) ? (min, word = [min, word].max, 0) : word += w
        end
      end
    end
    [[nat, line].max + indent, [min, word].max + indent]
  end

  def measure_text str, mono, bold
    opts = { style: bold ? :bold : :normal }
    opts[:size] = font_size
    family = mono ? @theme.codespan_font_family || @theme.mono_font_family : font_family
    width = 0
    font(family, opts) { width = rendered_width_of_string str }
    width
  end
end
