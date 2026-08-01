#!/usr/bin/env Rscript

# Aggregate manifest-validated production outputs, connect era measures to
# V-Dem, and generate the paper's derived tables and principal figure.

suppressPackageStartupMessages({
  library(ggplot2)
})

args <- commandArgs(trailingOnly = TRUE)
root <- if (length(args) >= 1) normalizePath(args[[1]]) else normalizePath(".")
rdir <- if (length(args) >= 2) normalizePath(args[[2]]) else
  file.path(root, "results", "production_v3")
cdir <- if (length(args) >= 3) normalizePath(args[[3]]) else
  file.path(root, "results", "composition_production")
strict <- "--strict" %in% args

expected <- c("GRDEEP", "TR", "TR50", "ZA", "IL", "HK", "PL", "UA",
              "HU", "RS", "HR", "GB")
labels <- c(GRDEEP="Greece", TR="Turkey (2011-22)", TR50="Turkey (1950-23)",
            ZA="South Africa", IL="Israel", HK="Hong Kong", PL="Poland",
            UA="Ukraine", HU="Hungary", RS="Serbia", HR="Croatia", GB="United Kingdom")

read_many <- function(paths) {
  if (!length(paths)) return(data.frame())
  do.call(rbind, lapply(paths, function(p) read.delim(p, check.names=FALSE)))
}

baseline_paths <- file.path(rdir, paste0(expected, "_w36_h50.tsv"))
missing <- baseline_paths[!file.exists(baseline_paths)]
if (length(missing) && strict) stop("missing baseline files: ", paste(basename(missing), collapse=", "))
baseline <- read_many(baseline_paths[file.exists(baseline_paths)])
contrast_paths <- sub(".tsv$", "_contrasts.tsv", baseline_paths[file.exists(baseline_paths)])
contrasts <- read_many(contrast_paths[file.exists(contrast_paths)])
if (nrow(baseline)) {
  if (anyDuplicated(baseline[c("cc", "era")]))
    stop("duplicate corpus-era rows in production baseline")
  # Production rows are currently emitted by label, and numeric label prefixes
  # happen to encode time.  Do not rely on that accident: use the frozen
  # year-bounded crosswalk as the chronology authority and fail on any mismatch.
  crosswalk_path <- file.path(root, "data", "derived", "vdem_v16",
                              "allparl_era_crosswalk.csv")
  if (!file.exists(crosswalk_path)) stop("missing era chronology crosswalk")
  chronology <- read.csv(crosswalk_path, stringsAsFactors=FALSE)
  chronology <- chronology[chronology$cc %in% expected,
                            c("cc", "era", "year_start", "year_end")]
  if (anyDuplicated(chronology[c("cc", "era")]))
    stop("duplicate corpus-era rows in chronology crosswalk")
  chronology_key <- paste(chronology$cc, chronology$era, sep="\r")
  rownames(chronology) <- chronology_key
  baseline_key <- paste(baseline$cc, baseline$era, sep="\r")
  matched <- chronology[baseline_key, , drop=FALSE]
  if (any(is.na(matched$year_start)))
    stop("production era missing from chronology crosswalk: ",
         paste(unique(baseline_key[is.na(matched$year_start)]), collapse=", "))
  baseline$era_order <- matched$year_start
  if (anyDuplicated(baseline[c("cc", "era_order")]))
    stop("era chronology is not unique within corpus")
}

comp_paths <- file.path(cdir, paste0(expected, "_w36_h50_composition.tsv"))
composition <- read_many(comp_paths[file.exists(comp_paths)])
if (nrow(composition)) {
  if (anyDuplicated(composition[c("cc", "era")]))
    stop("duplicate corpus-era rows in composition output")
  keep <- c("cc", "era", "gamma_within_speaker", "speaker_coverage",
            "gamma_within_party", "party_coverage", "n_days",
            "median_speeches_per_day", "singleton_day_share", "speech_permutable_share")
  baseline <- merge(baseline, composition[, keep], by=c("cc", "era"), all.x=TRUE)
}

first_last <- do.call(rbind, lapply(split(baseline, baseline$cc), function(x) {
  x <- x[order(x$era_order), ]
  a <- x[1, ]; b <- x[nrow(x), ]
  z <- contrasts[contrasts$cc == a$cc & contrasts$era_a == a$era &
                   contrasts$era_b == b$era, ]
  if (nrow(z) != 1) stop("expected one direct first-last contrast for ", a$cc,
                          ": ", a$era, " -> ", b$era, "; found ", nrow(z))
  data.frame(
    cc=a$cc, country=unname(labels[a$cc]), era_first=a$era, era_last=b$era,
    n_first=a$n_nonchair, n_last=b$n_nonchair,
    gamma_first=a$gamma_nonchair_full, gamma_last=b$gamma_nonchair_full,
    null_first=a$null_mean_nonchair_full, null_last=b$null_mean_nonchair_full,
    excess_first=a$excess_full, excess_last=b$excess_full,
    dayblock_excess_first=a$excess_dayblocks, dayblock_excess_last=b$excess_dayblocks,
    gamma_local_change=z$gamma_local_diff_b_minus_a,
    gamma_local_lo=z$boot_lo_gamma_local_diff,
    gamma_local_hi=z$boot_hi_gamma_local_diff,
    excess_change=z$excess_diff_b_minus_a,
    excess_lo=z$rand_lo_excess_diff, excess_hi=z$rand_hi_excess_diff,
    dayblock_excess_change=z$excess_dayblocks_diff_b_minus_a,
    dayblock_excess_lo=z$rand_lo_excess_dayblocks_diff,
    dayblock_excess_hi=z$rand_hi_excess_dayblocks_diff,
    within_speaker_first=if ("gamma_within_speaker" %in% names(a)) a$gamma_within_speaker else NA,
    within_speaker_last=if ("gamma_within_speaker" %in% names(b)) b$gamma_within_speaker else NA,
    stringsAsFactors=FALSE)
}))
first_last$within_speaker_change <- first_last$within_speaker_last - first_last$within_speaker_first

derived <- file.path(root, "results", "derived")
tables <- file.path(root, "output", "pdf", "tables")
figures <- file.path(root, "output", "pdf", "figures")
dir.create(derived, recursive=TRUE, showWarnings=FALSE)
dir.create(tables, recursive=TRUE, showWarnings=FALSE)
dir.create(figures, recursive=TRUE, showWarnings=FALSE)
esc <- function(x) gsub("_", "\\_", x, fixed=TRUE)
fmt <- function(x) ifelse(is.finite(x), sprintf("%+.3f", x), "--")
ci <- function(x, lo, hi) paste0(fmt(x), " [", fmt(lo), ", ", fmt(hi), "]")
write.table(baseline, file.path(derived, "era_results_v3.tsv"), sep="\t", row.names=FALSE, quote=FALSE)
write.table(first_last, file.path(derived, "first_last_v3.tsv"), sep="\t", row.names=FALSE, quote=FALSE)

# Speech-unit and threshold audit.  Every input row is a uniquely identified
# intervention; this table makes visible how the common token rule changes the
# sequence on which speech-count windows operate.
selection_path <- file.path(root, "data", "derived", "selection",
                            "speech_selection_by_chamber.tsv")
if (strict && !file.exists(selection_path)) stop("missing speech selection audit")
selection_primary <- data.frame()
if (file.exists(selection_path)) {
  selection <- read.delim(selection_path, check.names=FALSE)
  selection_primary <- selection[selection$primary_chamber %in% c(TRUE, "True", "TRUE"), ]
  selection_primary <- selection_primary[match(expected, selection_primary$cc), ]
  if (strict && (nrow(selection_primary) != length(expected) || any(is.na(selection_primary$cc))))
    stop("speech selection audit does not contain exactly one primary chamber per corpus")
  selection_primary$country <- unname(labels[selection_primary$cc])
  write.table(selection_primary,
              file.path(derived, "speech_selection_primary_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)
  sel_lines <- c("\\begin{tabular}{llrrr}", "\\toprule",
                 "Case & Chamber & Raw speeches & $h\\geq50$ & Retained \\\\",
                 "\\midrule")
  for (i in seq_len(nrow(selection_primary))) {
    z <- selection_primary[i,]
    chamber <- ifelse(nchar(z$chamber), z$chamber, "single chamber")
    sel_lines <- c(sel_lines, sprintf("%s & %s & %s & %s & %.1f\\%% \\\\",
      esc(z$country), esc(chamber), format(z$n_h0, big.mark=","),
      format(z$n_h50, big.mark=","), 100 * z$retention_h50))
  }
  sel_lines <- c(sel_lines, "\\bottomrule", "\\end{tabular}")
  writeLines(sel_lines, file.path(tables, "speech_selection.tex"))
}

# Institution linkage: avoid duplicate modern Turkey and treat Hong Kong's
# country coding as a separate sensitivity rather than a primary comparison.
vdem <- read.csv(file.path(root, "data", "derived", "vdem_v16", "allparl_era_institutions.csv"),
                 check.names=FALSE)
if (anyDuplicated(vdem[c("cc", "era")]))
  stop("duplicate corpus-era rows in V-Dem linkage")
inst <- merge(baseline, vdem, by=c("cc", "era"), all.x=TRUE)
inst <- inst[inst$cc %in% c("GRDEEP","TR50","ZA","IL","PL","UA","HU","RS","HR","GB"), ]
inst <- inst[order(inst$cc, inst$era_order), ]

measures <- c("v2xlg_legcon_mean", "v2dlcountr_mean", "v2psoppaut_mean",
              "v2lgqstexp_mean", "v2lginvstp_mean", "v2x_delibdem_mean",
              "v2xps_party_mean")
if (strict && any(!complete.cases(inst[, c("cc", "era", measures)])))
  stop("incomplete V-Dem linkage in strict mode")
cluster_boot_cor <- function(d, xname, yname, B=5000, seed=20260801) {
  d <- d[is.finite(d[[xname]]) & is.finite(d[[yname]]), ]
  countries <- unique(d$cc)
  if (length(countries) < 4) return(c(est=NA, lo=NA, hi=NA, loo_min=NA, loo_max=NA))
  est <- cor(d[[xname]], d[[yname]], method="spearman")
  set.seed(seed)
  country_rows <- split(seq_len(nrow(d)), d$cc)
  draws <- vapply(seq_len(B), function(b) {
    pick <- sample(countries, length(countries), replace=TRUE)
    idx <- unlist(country_rows[pick], use.names=FALSE)
    suppressWarnings(cor(d[[xname]][idx], d[[yname]][idx], method="spearman"))
  }, numeric(1))
  loo <- sapply(countries, function(cc) {
    z <- d[d$cc != cc, ]
    suppressWarnings(cor(z[[xname]], z[[yname]], method="spearman"))
  })
  c(est=est, lo=unname(quantile(draws, .025, na.rm=TRUE)),
    hi=unname(quantile(draws, .975, na.rm=TRUE)),
    loo_min=min(loo, na.rm=TRUE), loo_max=max(loo, na.rm=TRUE))
}

# Country-demeaned era levels and adjacent era changes.
for (v in c("excess_full", measures)) {
  inst[[paste0(v, "_within")]] <- ave(inst[[v]], inst$cc, FUN=function(x) x - mean(x, na.rm=TRUE))
  inst[[paste0(v, "_diff")]] <- ave(inst[[v]], inst$cc,
                                      FUN=function(x) c(NA, diff(x)))
}
corr_rows <- list()
for (v in measures) {
  level <- cluster_boot_cor(inst, "excess_full_within", paste0(v, "_within"))
  change <- cluster_boot_cor(inst, "excess_full_diff", paste0(v, "_diff"))
  corr_rows[[length(corr_rows)+1]] <- data.frame(measure=v, estimand="country-demeaned era levels",
                                                 t(level), n=sum(complete.cases(inst[, c("excess_full_within", paste0(v,"_within"))])))
  corr_rows[[length(corr_rows)+1]] <- data.frame(measure=v, estimand="adjacent era changes",
                                                 t(change), n=sum(complete.cases(inst[, c("excess_full_diff", paste0(v,"_diff"))])))
}
correlations <- do.call(rbind, corr_rows)
write.table(inst, file.path(derived, "era_vdem_linkage_v3.tsv"), sep="\t", row.names=FALSE, quote=FALSE)
write.table(correlations, file.path(derived, "institutional_correlations_v3.tsv"),
            sep="\t", row.names=FALSE, quote=FALSE)

measure_labels <- c(v2xlg_legcon_mean="Legislative constraints",
                    v2dlcountr_mean="Respect for counterarguments",
                    v2psoppaut_mean="Opposition autonomy",
                    v2lgqstexp_mean="Legislature questions executive",
                    v2lginvstp_mean="Legislature investigates",
                    v2x_delibdem_mean="Deliberative democracy",
                    v2xps_party_mean="Party institutionalization")
corr_lines <- c("\\begin{tabular}{p{.32\\textwidth}lrrr}", "\\toprule",
                "Institutional measure & Estimand & Spearman $\\rho$ [cluster 95\\%] & Leave-one-country-out & $n$ \\\\",
                "\\midrule")
for (i in seq_len(nrow(correlations))) {
  z <- correlations[i,]
  corr_lines <- c(corr_lines, sprintf("%s & %s & %s & [%s, %s] & %d \\\\",
    measure_labels[z$measure], z$estimand, ci(z$est,z$lo,z$hi),
    fmt(z$loo_min), fmt(z$loo_max), z$n))
}
corr_lines <- c(corr_lines, "\\bottomrule", "\\end{tabular}")
writeLines(corr_lines, file.path(tables, "institutional_correlations.tex"))

# Specification stability for first-to-last within-day excess change.
specs <- data.frame(w=c(36,12,72,36,36,36), h=c(50,50,50,20,100,200))
if (strict) {
  required_specs <- unlist(lapply(seq_len(nrow(specs)), function(i)
    file.path(rdir, paste0(expected, "_w", specs$w[i], "_h", specs$h[i],
                           "_contrasts.tsv"))))
  missing_specs <- required_specs[!file.exists(required_specs)]
  if (length(missing_specs)) stop("missing sensitivity files: ",
                                  paste(basename(missing_specs), collapse=", "))
}
sens_rows <- list()
for (i in seq_len(nrow(specs))) {
  w <- specs$w[i]; h <- specs$h[i]
  ps <- file.path(rdir, paste0(expected, "_w", w, "_h", h, "_contrasts.tsv"))
  for (j in seq_along(expected)) {
    if (!file.exists(ps[j])) next
    z <- read.delim(ps[j], check.names=FALSE)
    bx <- baseline[baseline$cc == expected[j], ]
    bx <- bx[order(bx$era_order), ]
    e <- bx$era
    q <- z[z$era_a == e[1] & z$era_b == e[length(e)], ]
    if (nrow(q)) sens_rows[[length(sens_rows)+1]] <- data.frame(
      cc=expected[j], w=w, minlen=h, excess_change=q$excess_diff_b_minus_a,
      lo=q$rand_lo_excess_diff, hi=q$rand_hi_excess_diff)
  }
}
sensitivity <- if (length(sens_rows)) do.call(rbind, sens_rows) else data.frame()
if (nrow(sensitivity)) {
  write.table(sensitivity, file.path(derived, "specification_sensitivity_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)
  ss <- do.call(rbind, lapply(split(sensitivity, sensitivity$cc), function(x) {
    base <- x[x$w == 36 & x$minlen == 50, ]$excess_change[1]
    data.frame(cc=x$cc[1], country=unname(labels[x$cc[1]]), specs=nrow(x),
               baseline=base, minimum=min(x$excess_change), maximum=max(x$excess_change),
               same_sign=sum(sign(x$excess_change) == sign(base)))
  }))
  write.table(ss, file.path(derived, "specification_stability_summary_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)
  sl <- c("\\begin{tabular}{lrrrr}", "\\toprule",
          "Case & Specifications & Baseline & Range & Same sign \\\\", "\\midrule")
  for (i in seq_len(nrow(ss))) {
    z <- ss[i,]
    sl <- c(sl, sprintf("%s & %d & %s & [%s, %s] & %d/%d \\\\",
      esc(z$country), z$specs, fmt(z$baseline), fmt(z$minimum), fmt(z$maximum),
      z$same_sign, z$specs))
  }
  sl <- c(sl, "\\bottomrule", "\\end{tabular}")
  writeLines(sl, file.path(tables, "specification_stability.tex"))
}

# Exploratory annual series and change points for the six long-running cases.
annual_codes <- c("GRDEEP", "TR50", "IL", "HK", "UA", "RS")
ydir <- file.path(root, "results", "yearly_production")
annual_paths <- file.path(ydir, paste0(annual_codes, "_yearly_w36_h50.tsv"))
annual_json <- sub(".tsv$", ".json", annual_paths)
if (strict) {
  missing_annual <- c(annual_paths[!file.exists(annual_paths)],
                      annual_json[!file.exists(annual_json)])
  if (length(missing_annual)) stop("missing annual files: ",
                                   paste(basename(missing_annual), collapse=", "))
}
annual <- read_many(annual_paths[file.exists(annual_paths)])
if (nrow(annual)) {
  annual$country <- unname(labels[annual$cc])
  annual <- annual[order(match(annual$cc, annual_codes), annual$year), ]
  write.table(annual, file.path(derived, "annual_results_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)

  cp_rows <- list()
  for (j in seq_along(annual_codes)) {
    if (!file.exists(annual_json[j])) next
    rec <- jsonlite::read_json(annual_json[j], simplifyVector=TRUE)
    for (metric in c("gamma", "excess")) {
      br <- rec$change_points[[metric]]$break_years
      if (is.null(br) || !length(br)) br <- integer()
      cp_rows[[length(cp_rows)+1]] <- data.frame(
        cc=annual_codes[j], country=unname(labels[annual_codes[j]]),
        metric=metric, break_years=if (length(br)) paste(br, collapse=", ") else "None",
        n_breaks=length(br), stringsAsFactors=FALSE)
    }
  }
  cps <- do.call(rbind, cp_rows)
  write.table(cps, file.path(derived, "annual_changepoints_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)
  ctl <- c("\\begin{tabular}{lrr}", "\\toprule",
           "Case & Raw $\\Gamma$ breaks & Within-day-premium breaks \\\\", "\\midrule")
  for (cc in annual_codes[annual_codes %in% cps$cc]) {
    a <- cps[cps$cc == cc & cps$metric == "gamma", "break_years"]
    b <- cps[cps$cc == cc & cps$metric == "excess", "break_years"]
    ctl <- c(ctl, sprintf("%s & %s & %s \\\\", esc(unname(labels[cc])), a, b))
  }
  ctl <- c(ctl, "\\bottomrule", "\\end{tabular}")
  writeLines(ctl, file.path(tables, "annual_changepoints.tex"))

  ap <- ggplot(annual, aes(x=year, y=excess)) +
    geom_hline(yintercept=0, colour="grey60", linewidth=.3) +
    geom_line(colour="#355C7D", linewidth=.55) +
    geom_point(colour="#B23A48", size=.9) +
    facet_wrap(~country, scales="free_x", ncol=2) +
    labs(x="Year", y="Within-day order premium",
         caption="Annual estimates are exploratory; lines do not imply continuous observation or causal trends.") +
    theme_minimal(base_size=9) +
    theme(panel.grid.minor=element_blank(), strip.text=element_text(face="bold"),
          plot.caption=element_text(size=8))
  ggsave(file.path(figures, "annual_order_premium.pdf"), ap,
         width=8.2, height=7.0, device=cairo_pdf)
  ggsave(file.path(figures, "annual_order_premium.png"), ap,
         width=8.2, height=7.0, dpi=220)
}

# Bootstrap block-length sensitivity.  The randomization streams are separate,
# so changing block length affects only the serial-dependence interval here.
block_codes <- annual_codes
block_lengths <- c(180, 720, 2880)
block_dirs <- c(file.path(root, "results", "production_v3_b180"),
                rdir,
                file.path(root, "results", "production_v3_b2880"))
block_rows <- list()
for (i in seq_along(block_lengths)) {
  ps <- file.path(block_dirs[i], paste0(block_codes, "_w36_h50_contrasts.tsv"))
  if (strict && any(!file.exists(ps)))
    stop("missing block-length files for block ", block_lengths[i], ": ",
         paste(basename(ps[!file.exists(ps)]), collapse=", "))
  for (j in seq_along(block_codes)) {
    if (!file.exists(ps[j])) next
    z <- read.delim(ps[j], check.names=FALSE)
    bx <- baseline[baseline$cc == block_codes[j], ]
    bx <- bx[order(bx$era_order), ]
    q <- z[z$era_a == bx$era[1] & z$era_b == bx$era[nrow(bx)], ]
    if (nrow(q) != 1) stop("bad block sensitivity contrast for ", block_codes[j])
    block_rows[[length(block_rows)+1]] <- data.frame(
      cc=block_codes[j], country=unname(labels[block_codes[j]]),
      block_length=block_lengths[i], gamma_change=q$gamma_local_diff_b_minus_a,
      lo=q$boot_lo_gamma_local_diff, hi=q$boot_hi_gamma_local_diff)
  }
}
if (length(block_rows)) {
  blocks <- do.call(rbind, block_rows)
  write.table(blocks, file.path(derived, "block_length_sensitivity_v3.tsv"),
              sep="\t", row.names=FALSE, quote=FALSE)
  btl <- c("\\begin{tabular}{lrrr}", "\\toprule",
           "Case & 180 speeches & 720 speeches & 2,880 speeches \\\\", "\\midrule")
  for (cc in block_codes[block_codes %in% blocks$cc]) {
    vals <- sapply(block_lengths, function(bl) {
      z <- blocks[blocks$cc == cc & blocks$block_length == bl, ]
      if (nrow(z)) ci(z$gamma_change, z$lo, z$hi) else "--"
    })
    btl <- c(btl, sprintf("%s & %s & %s & %s \\\\",
                           esc(unname(labels[cc])), vals[1], vals[2], vals[3]))
  }
  btl <- c(btl, "\\bottomrule", "\\end{tabular}")
  writeLines(btl, file.path(tables, "block_length_sensitivity.tex"))
}

# Complete era appendix.
era_lines <- c("\\begin{longtable}{llrrrrrr}",
  "\\caption{Matched-population results for all pre-specified era cells.}\\label{tab:allera}\\\\",
  "\\toprule", "Case & Era & $n$ & $\\Gamma_{NC}$ & within-day null & premium & day-block premium & $p_{within}$ \\\\",
  "\\midrule", "\\endfirsthead", "\\toprule",
  "Case & Era & $n$ & $\\Gamma_{NC}$ & within-day null & premium & day-block premium & $p_{within}$ \\\\",
  "\\midrule", "\\endhead")
for (i in seq_len(nrow(baseline))) {
  z <- baseline[i,]
  era_lines <- c(era_lines, sprintf("%s & %s & %s & %.3f & %.3f & %+.3f & %+.3f & %.3f \\\\",
    esc(unname(labels[z$cc])), esc(z$era), format(z$n_nonchair,big.mark=","),
    z$gamma_nonchair_full, z$null_mean_nonchair_full, z$excess_full,
    z$excess_dayblocks, z$p_perm_greater))
}
era_lines <- c(era_lines, "\\bottomrule", "\\end{longtable}")
writeLines(era_lines, file.path(tables, "all_era_results.tex"))

summary_record <- list(
  created_utc=format(Sys.time(), tz="UTC", usetz=TRUE),
  corpora=length(unique(baseline$cc)), era_cells=nrow(baseline),
  era_speeches=sum(baseline$n_nonchair, na.rm=TRUE),
  within_day_positive_cells=sum(baseline$p_perm_greater <= .01, na.rm=TRUE),
  day_chronology_positive_cells=sum(baseline$p_dayblocks_greater <= .05, na.rm=TRUE),
  day_chronology_negative_cells=sum(baseline$p_dayblocks_greater >= .95, na.rm=TRUE),
  first_last_raw_positive=sum(first_last$gamma_local_lo > 0, na.rm=TRUE),
  first_last_raw_negative=sum(first_last$gamma_local_hi < 0, na.rm=TRUE),
  first_last_withinday_positive=sum(first_last$excess_lo > 0, na.rm=TRUE),
  first_last_withinday_negative=sum(first_last$excess_hi < 0, na.rm=TRUE),
  first_last_dayblock_positive=sum(first_last$dayblock_excess_lo > 0, na.rm=TRUE),
  first_last_dayblock_negative=sum(first_last$dayblock_excess_hi < 0, na.rm=TRUE),
  median_null_share=median(baseline$null_mean_nonchair_full /
                           baseline$gamma_nonchair_full, na.rm=TRUE),
  primary_h50_retention_min=if (nrow(selection_primary)) min(selection_primary$retention_h50) else NA,
  primary_h50_retention_median=if (nrow(selection_primary)) median(selection_primary$retention_h50) else NA,
  primary_h50_retention_max=if (nrow(selection_primary)) max(selection_primary$retention_h50) else NA)
jsonlite::write_json(summary_record, file.path(derived, "production_summary_v3.json"),
                     pretty=TRUE, auto_unbox=TRUE)
macro_lines <- c(
  sprintf("\\newcommand{\\NCorpora}{%d}", summary_record$corpora),
  sprintf("\\newcommand{\\NEraCells}{%d}", summary_record$era_cells),
  sprintf("\\newcommand{\\NEraSpeeches}{%s}",
          format(summary_record$era_speeches, big.mark=",", scientific=FALSE,
                 trim=TRUE)),
  sprintf("\\newcommand{\\NWithinPositive}{%d}", summary_record$within_day_positive_cells),
  sprintf("\\newcommand{\\NDayPositive}{%d}", summary_record$day_chronology_positive_cells),
  sprintf("\\newcommand{\\NDayNegative}{%d}", summary_record$day_chronology_negative_cells),
  sprintf("\\newcommand{\\NRawFirstPositive}{%d}", summary_record$first_last_raw_positive),
  sprintf("\\newcommand{\\NRawFirstNegative}{%d}", summary_record$first_last_raw_negative),
  sprintf("\\newcommand{\\NWithinFirstPositive}{%d}", summary_record$first_last_withinday_positive),
  sprintf("\\newcommand{\\NWithinFirstNegative}{%d}", summary_record$first_last_withinday_negative),
  sprintf("\\newcommand{\\NDayFirstPositive}{%d}", summary_record$first_last_dayblock_positive),
  sprintf("\\newcommand{\\NDayFirstNegative}{%d}", summary_record$first_last_dayblock_negative),
  sprintf("\\newcommand{\\MedianNullSharePct}{%.0f\\%%}", 100 * summary_record$median_null_share),
  sprintf("\\newcommand{\\MinSpeechRetentionPct}{%.0f\\%%}",
          100 * summary_record$primary_h50_retention_min),
  sprintf("\\newcommand{\\MedianSpeechRetentionPct}{%.0f\\%%}",
          100 * summary_record$primary_h50_retention_median),
  sprintf("\\newcommand{\\MaxSpeechRetentionPct}{%.0f\\%%}",
          100 * summary_record$primary_h50_retention_max))
writeLines(macro_lines, file.path(tables, "result_macros.tex"))

# Main two-panel figure: raw local change versus matched within-day excess.
plot_rows <- rbind(
  data.frame(country=first_last$country, estimand="Raw era-local Gamma",
             value=first_last$gamma_local_change, lo=first_last$gamma_local_lo,
             hi=first_last$gamma_local_hi),
  data.frame(country=first_last$country, estimand="Within-day order premium",
             value=first_last$excess_change, lo=first_last$excess_lo,
             hi=first_last$excess_hi))
ord <- first_last$country[order(first_last$excess_change)]
plot_rows$country <- factor(plot_rows$country, levels=ord)
p <- ggplot(plot_rows, aes(x=value, y=country)) +
  geom_vline(xintercept=0, colour="grey55", linewidth=.35) +
  geom_segment(aes(x=lo, xend=hi, yend=country), linewidth=.65, colour="#355C7D") +
  geom_point(size=2.1, colour="#B23A48") +
  facet_wrap(~estimand, ncol=2, scales="free_x") +
  labs(x="First-to-last era change", y=NULL,
       caption="Raw intervals: boundary-safe moving-block bootstrap. Order-premium intervals: paired randomization distribution.") +
  theme_minimal(base_size=10) +
  theme(panel.grid.minor=element_blank(), panel.grid.major.y=element_blank(),
        strip.text=element_text(face="bold"), plot.caption=element_text(size=8))
ggsave(file.path(figures, "first_last_changes.pdf"), p, width=8.2, height=5.5, device=cairo_pdf)
ggsave(file.path(figures, "first_last_changes.png"), p, width=8.2, height=5.5, dpi=220)

lines <- c("\\begin{tabular}{p{.18\\textwidth}p{.18\\textwidth}rrr}",
           "\\toprule", "Case & First $\\rightarrow$ last era & $\\Delta\\Gamma_{local}$ & $\\Delta_{within-day}$ & $\\Delta_{day-block}$ \\\\",
           "\\midrule")
for (i in seq_len(nrow(first_last))) {
  z <- first_last[i,]
  lines <- c(lines, sprintf("%s & %s $\\rightarrow$ %s & %s & %s & %s \\\\",
    esc(z$country), esc(z$era_first), esc(z$era_last),
    ci(z$gamma_local_change,z$gamma_local_lo,z$gamma_local_hi),
    ci(z$excess_change,z$excess_lo,z$excess_hi),
    ci(z$dayblock_excess_change,z$dayblock_excess_lo,z$dayblock_excess_hi)))
}
lines <- c(lines, "\\bottomrule", "\\end{tabular}")
writeLines(lines, file.path(tables, "first_last_changes.tex"))

cat(sprintf("Aggregated %d era cells from %d corpora; wrote %s\n",
            nrow(baseline), length(unique(baseline$cc)), derived))
