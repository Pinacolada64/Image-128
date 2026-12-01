-- sidebar.lua: pandoc filter for the docs' PDFs. A blockquote whose first
-- paragraph is bold "Sidebar: <title>" (> **Sidebar: Idle tools**) becomes a
-- shaded, framed box (tcolorbox, loaded by tools/pdf-preamble.tex) with the
-- title in its title bar; on GitHub the .md shows it as a blockquote.
-- longtable can't go in a box, so one with a table in it gets its title in
-- bold between two rules instead.
local function latex_escape(s)
  return (s:gsub('[\\{}%%&$#_^~]', function(c) return '\\' .. c end))
end

function BlockQuote(el)
  if not FORMAT:match('latex') then
    return nil
  end
  local first = el.content[1]
  if not first or first.t ~= 'Para' then
    return nil
  end
  local lead = first.content[1]
  if not lead or lead.t ~= 'Strong' then
    return nil
  end
  local title = pandoc.utils.stringify(lead):match('^Sidebar:%s*(.*)$')
  if not title then
    return nil
  end
  -- the title goes in the box's title bar: drop it from the text (the whole
  -- first paragraph if that's all it was)
  local rest = {}
  for i = 2, #first.content do
    table.insert(rest, first.content[i])
  end
  while rest[1] and (rest[1].t == 'Space' or rest[1].t == 'SoftBreak' or rest[1].t == 'LineBreak') do
    table.remove(rest, 1)
  end
  local has_table = false
  el:walk({ Table = function() has_table = true end })
  if has_table then
    local out = { pandoc.HorizontalRule(), pandoc.Para({ pandoc.Strong(pandoc.Str(title)) }) }
    if #rest > 0 then
      table.insert(out, pandoc.Para(rest))
    end
    for i = 2, #el.content do
      table.insert(out, el.content[i])
    end
    table.insert(out, pandoc.HorizontalRule())
    return out
  end
  local out = { pandoc.RawBlock('latex',
    '\\begin{tcolorbox}[colback=black!4,colframe=black!35,coltitle=black,colbacktitle=black!12,' ..
    'boxrule=0.6pt,arc=2pt,left=6pt,right=6pt,fonttitle=\\sffamily,' ..
    'before upper={\\setlength{\\parskip}{0.6em}},title={' .. latex_escape(title) .. '}]') }
  if #rest > 0 then
    table.insert(out, pandoc.Para(rest))
  end
  for i = 2, #el.content do
    table.insert(out, el.content[i])
  end
  table.insert(out, pandoc.RawBlock('latex', '\\end{tcolorbox}'))
  return out
end
