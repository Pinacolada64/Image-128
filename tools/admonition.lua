-- admonition.lua: pandoc filter for the docs' PDFs. AsciiDoc's NOTE, TIP,
-- IMPORTANT, WARNING and CAUTION come through DocBook as a Div with that
-- class and no label: each becomes a box titled Note, Tip... (tcolorbox, as
-- tools/sidebar.lua's), or, with a table in it (longtable can't go in a
-- box), its label in bold before it.
local labels = { note = 'Note', tip = 'Tip', important = 'Important',
                 warning = 'Warning', caution = 'Caution' }

function Div(el)
  if not FORMAT:match('latex') then
    return nil
  end
  local label
  for _, c in ipairs(el.classes) do
    label = label or labels[c]
  end
  if not label then
    return nil
  end
  local has_table = false
  el:walk({ Table = function() has_table = true end })
  if has_table then
    local out = { pandoc.Para({ pandoc.Strong(pandoc.Str(label .. ':')) }) }
    for _, b in ipairs(el.content) do
      table.insert(out, b)
    end
    return out
  end
  local out = { pandoc.RawBlock('latex',
    '\\begin{tcolorbox}[colback=white,colframe=black!35,coltitle=black,colbacktitle=black!8,' ..
    'boxrule=0.6pt,arc=2pt,left=6pt,right=6pt,fonttitle=\\sffamily\\bfseries,' ..
    'before upper={\\setlength{\\parskip}{0.6em}},title={' .. label .. '}]') }
  for _, b in ipairs(el.content) do
    table.insert(out, b)
  end
  table.insert(out, pandoc.RawBlock('latex', '\\end{tcolorbox}'))
  return out
end
