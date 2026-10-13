-- Replace cross-references to chapters that are temporarily excluded from the book
-- (Module 2 and case studies) by plain text, so that no broken links appear.
-- Remove this filter from _quarto.yml when the chapters are included again.

local hidden = {
  ["sec-interventions"] = "Module 2: control interventions",
  ["sec-stochastic"]    = "Module 2: stochastic models",
  ["sec-sensitivity"]   = "Module 2: sensitivity and uncertainty analysis",
  ["sec-bayesian"]      = "Module 2: Bayesian model fitting",
  ["sec-policy"]        = "Module 2: from models to policy",
  ["sec-case-malaria"]  = "malaria case study",
  ["sec-case-rsv"]      = "RSV case study",
  ["sec-case-tb"]       = "tuberculosis case study"
}

-- The preliminary chapters are unnumbered (P1–P3); Quarto cannot cross-reference
-- unnumbered chapters, so references to them are converted into explicit links.
local prelim = {
  ["sec-r"]             = { "P1", "00a-prelim-r.html" },
  ["sec-prelim-stats"]  = { "P2", "00b-prelim-stats-epi.html" },
  ["sec-prelim-maths"]  = { "P3", "00c-prelim-maths.html" }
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
