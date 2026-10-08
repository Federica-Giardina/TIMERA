# Common settings for the lecture slides (sourced in a hidden chunk of each deck)
source("../_common.R")
knitr::opts_chunk$set(fig.width = 10, fig.height = 4.2, out.width = "100%", dpi = 150)
theme_set(
  theme_minimal(base_size = 18) +
    theme(panel.grid.minor = element_blank(),
          legend.position = "bottom",
          plot.title.position = "plot")
)
suppressPackageStartupMessages({
  library(tidyverse)
  library(deSolve)
})

sir_model <- function(time, state, parms) {
  with(as.list(c(state, parms)), {
    N <- S + I + R
    list(c(-beta * S * I / N, beta * S * I / N - gamma * I, gamma * I))
  })
}
