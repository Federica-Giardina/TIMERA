# Build the folder datasets/ with all datasets used in Module 1, as CSV files, and the
# archive datasets/TIMERA-datasets.zip for download.
#
# Run from the root of the project:  Rscript datasets/make_datasets.R
#
# - Files in data/ are copied unchanged.
# - Datasets of the R package `outbreaks` are exported to CSV, so that they can be used
#   without R (e.g. in Excel or Stata). Lists (line list + contacts) give one file each.
# The description of each dataset is in datasets/README.md.

suppressPackageStartupMessages({
  library(outbreaks)
  library(readr)
})

out <- "datasets"
dir.create(out, showWarnings = FALSE)

# 1. files of the course (data/)
for (f in list.files("data", pattern = "\\.csv$", full.names = TRUE)) {
  file.copy(f, file.path(out, basename(f)), overwrite = TRUE)
}

# 2. datasets of the package outbreaks
export <- function(x, name) {
  x[] <- lapply(x, function(col) if (is.factor(col)) as.character(col) else col)
  write_csv(x, file.path(out, paste0(name, ".csv")), na = "")
}
export(influenza_england_1978_school, "influenza_england_1978_school")
export(measles_hagelloch_1861, "measles_hagelloch_1861")
export(ebola_sierraleone_2014, "ebola_sierraleone_2014")
export(ebola_kikwit_1995, "ebola_kikwit_1995")
export(ebola_sim$linelist, "ebola_sim_linelist")                 # with data-entry errors
export(ebola_sim$contacts, "ebola_sim_contacts")
export(ebola_sim_clean$linelist, "ebola_sim_clean_linelist")     # cleaned version
export(ebola_sim_clean$contacts, "ebola_sim_clean_contacts")
export(mers_korea_2015$linelist, "mers_korea_2015_linelist")
export(mers_korea_2015$contacts, "mers_korea_2015_contacts")

# 3. archive with the CSV files and the description
files <- c(list.files(out, pattern = "\\.csv$"), "README.md")
zip_file <- "TIMERA-datasets.zip"
old <- setwd(out)
unlink(zip_file)
if (requireNamespace("zip", quietly = TRUE)) {
  zip::zip(zip_file, files)                   # works without an external zip program
} else {
  utils::zip(zip_file, files, flags = "-q")   # needs zip.exe (e.g. from Rtools) on Windows
}
setwd(old)
cat("Written", length(files) - 1, "datasets and", file.path(out, zip_file), "\n")
