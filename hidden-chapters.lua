-- Replace cross-references to chapters that are temporarily excluded from the book
-- (Module 2 and case studies) by plain text, so that no broken links appear.
-- Remove this filter from _quarto.yml when the chapters are included again.

-- Plain "Module 2" is used throughout, without naming or linking to a specific
-- sub-chapter, since these chapters are not part of the book yet and their
-- content/structure may still change before Module 2 is written.
local hidden = {
  ["sec-interventions"] = "Module 2",
  ["sec-stochastic"]    = "Module 2",
  ["sec-sensitivity"]   = "Module 2",
  ["sec-bayesian"]      = "Module 2",
  ["sec-policy"]        = "Module 2"
}

-- The preliminary chapters are unnumbered (P1–P3); Quarto cannot cross-reference
-- unnumbered chapters, so references to them are converted into explicit links
-- (to the chapter page in HTML, to the chapter heading in the Word version).
local function prelim_link(label, id, file)
  return { label, FORMAT:match("html") and file or ("#" .. id) }
end
local prelim = {
  ["sec-r"]            = prelim_link("P1", "sec-r", "00a-prelim-r.html"),
  ["sec-prelim-stats"] = prelim_link("P2", "sec-prelim-stats", "00b-prelim-stats-epi.html"),
  ["sec-prelim-maths"] = prelim_link("P3", "sec-prelim-maths", "00c-prelim-maths.html")
}

function Cite(el)
  if #el.citations == 1 then
    local id = el.citations[1].id
    local label = hidden[id]
    if label then
      return pandoc.Emph({ pandoc.Str(label) })
    end
    local p = prelim[id]
    if p then
      return pandoc.Link({ pandoc.Str(p[1]) }, p[2])
    end
  end
end
