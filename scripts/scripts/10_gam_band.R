#!/usr/bin/env Rscript
# GAM te(X,Y,Jahr) mit Band bzw. Bearbeiterperiode (Bände 5-6) als zusätzlichem Faktor.
# Aufruf (aus dem Ordner scripts/): Rscript scripts/10_gam_band.R data/Diphthongierung.csv
suppressPackageStartupMessages(library(mgcv))
args <- commandArgs(trailingOnly = TRUE)
csv <- if (length(args) >= 1) args[1] else "data/Diphthongierung.csv"
d0 <- read.csv(csv, sep = ";", check.names = FALSE, colClasses = "character", fileEncoding = "UTF-8")
num <- function(v) suppressWarnings(as.numeric(gsub(",", ".", v)))
d0$X <- num(d0$X); d0$Y <- num(d0$Y); d0$Jz <- num(d0[["Jahr eigene"]])
for (l in c("Wein", "Haus")) {
  v <- if (l == "Wein") c("i", "ei") else c("u", "au")
  d <- d0[!is.na(d0$X) & !is.na(d0$Y) & !is.na(d0$Jz) & d0[[l]] %in% v, ]
  d$y <- as.integer(d[[l]] == v[2]); d$B <- factor(d$Band); d$spaet <- as.integer(d$Band %in% c("5", "6"))
  a <- gam(y ~ te(X, Y, Jz, d = c(2, 1)), binomial, d, method = "REML")
  b <- gam(y ~ te(X, Y, Jz, d = c(2, 1)) + B, binomial, d, method = "REML")
  s <- gam(y ~ te(X, Y, Jz, d = c(2, 1)) + spaet, binomial, d, method = "REML")
  cat("\n==", l, "N", nrow(d), "| erklärte Devianz ohne/mit Band", round(100 * summary(a)$dev.expl, 1), round(100 * summary(b)$dev.expl, 1), "\n")
  cat("Raum-Zeit-Term: edf", round(summary(a)$edf, 1), "chi2", round(summary(a)$chi.sq, 1), "p", signif(summary(a)$s.pv, 2), "| mit Band p", signif(summary(b)$s.pv, 2), "\n")
  print(anova(a, b, test = "Chisq"))
  p <- summary(s)$p.table["spaet", ]
  cat("Bände 5-6: OR", round(exp(p[1]), 2), "[", round(exp(p[1] - 1.96 * p[2]), 2), ";", round(exp(p[1] + 1.96 * p[2]), 2), "] p", round(p[4], 3), "\n")
}
