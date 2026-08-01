#!/usr/bin/env Rscript

# Build a versioned institutional-validation panel for the focal ALL_PARL
# corpora from the official vdemdata v16 repository snapshot.

args <- commandArgs(trailingOnly = TRUE)
source_file <- if (length(args) >= 1) args[[1]] else
  "data/external/vdem_v16/vdemdata/data/vdem.RData"
out_dir <- if (length(args) >= 2) args[[2]] else "data/derived/vdem_v16"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

load(source_file)
stopifnot(exists("vdem"), is.data.frame(vdem))

crosswalk <- data.frame(
  cc = c("RS", "UA", "GRDEEP", "TR", "TR50", "HU", "PL", "GB", "HR", "ZA", "IL", "HK"),
  country_text_id = c("SRB", "UKR", "GRC", "TUR", "TUR", "HUN", "POL", "GBR", "HRV", "ZAF", "ISR", "HKG"),
  stringsAsFactors = FALSE
)

eras <- data.frame(
  cc = c(
    rep("RS", 4), rep("UA", 6), rep("GRDEEP", 6), rep("TR", 3),
    rep("TR50", 6), rep("HU", 3), rep("PL", 2), rep("GB", 3),
    rep("HR", 3), rep("ZA", 3), rep("IL", 5), rep("HK", 4)),
  year_start = c(
    1997,2001,2013,2020, 2002,2005,2010,2014,2019,2022,
    1989,1993,2004,2010,2015,2020, 2011,2015,2018,
    1950,1961,1980,1983,2002,2014, 2014,2018,2022,
    2015,2020, 2015,2017,2020, 2003,2012,2016,
    2000,2009,2018, 1992,1996,2009,2019,2023,
    1985,1997,2014,2020),
  year_end = c(
    2000,2012,2019,2022, 2004,2009,2013,2018,2021,2023,
    1992,2003,2009,2014,2019,2020, 2014,2017,2022,
    1960,1979,1982,2001,2013,2023, 2017,2021,2023,
    2019,2022, 2016,2019,2022, 2011,2015,2022,
    2008,2017,2025, 1995,2008,2018,2022,2023,
    1996,2013,2019,2025),
  era = c(
    "1_Milosevic","2_Democratization","3_SNS_consolid","4_Boycott",
    "1_Kuchma","2_Orange","3_Yanukovych","4_PostMaidan","5_Zelensky","6_War",
    "1_PostJunta","2_PASOK","3_ND_precrisis","4_Bailout","5_SYRIZA","6_Covid",
    "1_AKP_predom","2_Crisis_coup","3_Presidential",
    "1_DP_era","2_Coup_cycles","3_Junta","4_Restoration","5_AKP_rise","6_Erdogan_consolid",
    "1_Fidesz3","2_Fidesz4","3_Fidesz5", "1_PiS_I","2_PiS_II",
    "1_Cameron","2_Brexit_wars","3_Johnson_COVID",
    "1_HDZ","2_SDP","3_HDZ_Plenkovic", "1_Mbeki","2_Zuma","3_Ramaphosa",
    "1_Oslo","2_Alternation","3_Netanyahu","4_Deadlock","5_Judicial_reform",
    "1_Colonial","2_SAR_early","3_Umbrella_protests","4_NSL_era"),
  stringsAsFactors = FALSE
)

variables <- c(
  "country_name", "country_text_id", "year",
  "v2xlg_legcon", "v2xlg_legcon_codelow", "v2xlg_legcon_codehigh",
  "v2dlcountr", "v2dlcountr_codelow", "v2dlcountr_codehigh",
  "v2psoppaut", "v2psoppaut_codelow", "v2psoppaut_codehigh",
  "v2pscohesv", "v2psnatpar", "v2lgqstexp", "v2lginvstp",
  "v2x_delibdem", "v2x_delibdem_codelow", "v2x_delibdem_codehigh",
  "v2x_polyarchy", "v2x_libdem", "v2xps_party"
)
stopifnot(all(variables %in% names(vdem)))

panel <- merge(crosswalk, vdem[vdem$country_text_id %in% crosswalk$country_text_id,
                               variables], by = "country_text_id", all.x = TRUE)
panel <- panel[order(panel$cc, panel$year), ]
write.csv(panel, file.path(out_dir, "allparl_country_year.csv"), row.names = FALSE)
write.csv(eras, file.path(out_dir, "allparl_era_crosswalk.csv"), row.names = FALSE)

joined <- merge(eras, crosswalk, by = "cc", all.x = TRUE)
rows <- vector("list", nrow(joined))
measure_vars <- c("v2xlg_legcon", "v2dlcountr", "v2x_delibdem",
                  "v2psoppaut", "v2pscohesv", "v2psnatpar",
                  "v2lgqstexp", "v2lginvstp", "v2x_polyarchy",
                  "v2x_libdem", "v2xps_party")
for (i in seq_len(nrow(joined))) {
  e <- joined[i, ]
  x <- panel[panel$cc == e$cc & panel$year >= e$year_start &
             panel$year <= e$year_end, ]
  rec <- e[c("cc", "country_text_id", "era", "year_start", "year_end")]
  rec$n_vdem_years <- nrow(x)
  for (v in measure_vars) {
    rec[[paste0(v, "_mean")]] <- mean(x[[v]], na.rm = TRUE)
    rec[[paste0(v, "_first")]] <- if (nrow(x)) x[[v]][1] else NA_real_
    rec[[paste0(v, "_last")]] <- if (nrow(x)) x[[v]][nrow(x)] else NA_real_
  }
  rows[[i]] <- rec
}
era_means <- do.call(rbind, rows)
write.csv(era_means, file.path(out_dir, "allparl_era_institutions.csv"), row.names = FALSE)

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
  paste0("rows_country_year=", nrow(panel)),
  paste0("rows_era=", nrow(era_means)),
  paste0("variables=", paste(measure_vars, collapse = ","))
)
writeLines(record, file.path(out_dir, "PROVENANCE.txt"))
cat(sprintf("Wrote %d country-years and %d era rows to %s\n",
            nrow(panel), nrow(era_means), out_dir))
