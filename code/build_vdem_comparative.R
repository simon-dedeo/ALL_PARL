#!/usr/bin/env Rscript

# Build the annual institutional panel for the inventory-wide cognitive analysis.
# Corpus identifiers are retained because some political systems have multiple
# source corpora; the downstream analysis uses a frozen de-duplication crosswalk.

args <- commandArgs(trailingOnly = TRUE)
source_file <- if (length(args) >= 1) args[[1]] else
  "data/external/vdem_v16/vdemdata/data/vdem.RData"
out_dir <- if (length(args) >= 2) args[[2]] else "data/derived/vdem_v16"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

load(source_file)
stopifnot(exists("vdem"), is.data.frame(vdem))

crosswalk <- data.frame(
  cc = c("AT","BA","BE","BG","CZ","DK","EE","ES","ES-CT","ES-GA","ES-PV",
         "FI","FR","GB","GR","GRDEEP","HK","HR","HU","IL","IS","IT","LV",
         "NL","NO","PL","PSAT","PSCZ","PSDK","PSES","PSGB","PSNL","PSNZ",
         "PSSE","PT","RS","SE","SI","TR","TR50","UA","ZA"),
  system_id = c("AUT","BIH","BEL","BGR","CZE","DNK","EST","ESP","ESP-CT",
                "ESP-GA","ESP-PV","FIN","FRA","GBR","GRC","GRC","HKG","HRV",
                "HUN","ISR","ISL","ITA","LVA","NLD","NOR","POL","AUT","CZE",
                "DNK","ESP","GBR","NLD","NZL","SWE","PRT","SRB","SWE","SVN",
                "TUR","TUR","UKR","ZAF"),
  country_text_id = c("AUT","BIH","BEL","BGR","CZE","DNK","EST","ESP","ESP",
                      "ESP","ESP","FIN","FRA","GBR","GRC","GRC","HKG","HRV",
                      "HUN","ISR","ISL","ITA","LVA","NLD","NOR","POL","AUT","CZE",
                      "DNK","ESP","GBR","NLD","NZL","SWE","PRT","SRB","SWE","SVN",
                      "TUR","TUR","UKR","ZAF"),
  primary = c(TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,
              FALSE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,
              FALSE,FALSE,FALSE,FALSE,FALSE,FALSE,TRUE,FALSE,TRUE,TRUE,TRUE,TRUE,
              FALSE,TRUE,TRUE,TRUE),
  stringsAsFactors = FALSE
)
stopifnot(!anyDuplicated(crosswalk$cc), sum(crosswalk$primary) == 33)

measure_vars <- c("v2xlg_legcon", "v2dlcountr", "v2x_delibdem",
                  "v2psoppaut", "v2pscohesv", "v2psnatpar",
                  "v2lgqstexp", "v2lginvstp", "v2x_polyarchy",
                  "v2x_libdem", "v2xps_party")
variables <- c("country_name", "country_text_id", "year", measure_vars)
stopifnot(all(variables %in% names(vdem)))

panel <- merge(crosswalk,
               vdem[vdem$country_text_id %in% crosswalk$country_text_id, variables],
               by = "country_text_id", all.x = TRUE)
panel <- panel[order(panel$cc, panel$year), ]
write.csv(crosswalk, file.path(out_dir, "comparative_crosswalk.csv"), row.names = FALSE)
write.csv(panel, file.path(out_dir, "comparative_country_year.csv"), row.names = FALSE)

sha <- system2("shasum", c("-a", "256", source_file), stdout = TRUE)
commit <- system2("git", c("-C", dirname(dirname(source_file)), "rev-parse", "HEAD"),
                  stdout = TRUE, stderr = FALSE)
record <- c(
  paste0("created_utc=", format(Sys.time(), tz = "UTC", usetz = TRUE)),
  "dataset=V-Dem Country-Year Full+Others v16 (official vdemdata package)",
  "doi=10.23696/vdemds26",
  paste0("source_file=", normalizePath(source_file)),
  paste0("source_sha256=", sub(" .*", "", sha)),
  paste0("vdemdata_commit=", ifelse(length(commit), commit[[1]], "unknown")),
  paste0("rows=", nrow(panel)),
  paste0("corpora=", nrow(crosswalk)),
  paste0("primary_systems=", sum(crosswalk$primary)),
  paste0("variables=", paste(measure_vars, collapse = ","))
)
writeLines(record, file.path(out_dir, "COMPARATIVE_PROVENANCE.txt"))
cat(sprintf("Wrote %d country-years for %d corpora (%d primary systems)\n",
            nrow(panel), nrow(crosswalk), sum(crosswalk$primary)))
