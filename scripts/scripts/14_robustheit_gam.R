#!/usr/bin/env Rscript
# Robustheit der GAMs: Basisgröße, Zufallseffekt Ort, additives Modell ohne Wechselwirkung von
# Raum und Zeit, Kreuzvalidierung nach Orten; kombiniertes Modell mit Zufallseffekt Weistum.
# Aufruf (aus dem Ordner scripts/): Rscript scripts/14_robustheit_gam.R data/Diphthongierung.csv
# Rechenzeit: einige Minuten.
suppressPackageStartupMessages(library(mgcv))
args <- commandArgs(trailingOnly = TRUE)
csv <- if (length(args) >= 1) args[1] else "data/Diphthongierung.csv"
cat(R.version.string, "| mgcv", as.character(packageVersion("mgcv")), "\n")
d0 <- read.csv(csv, sep = ";", check.names = FALSE, colClasses = "character", fileEncoding = "UTF-8-BOM")
num <- function(v) suppressWarnings(as.numeric(gsub(",", ".", v)))
d0$X <- num(d0$X); d0$Y <- num(d0$Y); d0$J <- num(d0[["Jahr eigene"]]); d0$id <- d0[["ID"]]
dev <- function(m) round(100 * summary(m)$dev.expl, 1)
auc <- function(p, y) { r <- rank(p); a <- sum(y == 1); b <- sum(y == 0); (sum(r[y == 1]) - a * (a + 1) / 2) / (a * b) }
set.seed(1)
L <- list()
for (l in c("Wein", "Haus")) {
  v <- if (l == "Wein") c("i", "ei") else c("u", "au")
  d <- d0[!is.na(d0$X) & !is.na(d0$Y) & !is.na(d0$J) & d0[[l]] %in% v, ]
  d$y <- as.integer(d[[l]] == v[2]); d$L <- l; d$ort <- factor(paste(d$X, d$Y)); L[[l]] <- d
  m <- gam(y ~ te(X, Y, J, d = c(2, 1)), binomial, d, method = "REML")
  g <- gam(y ~ te(X, Y, J, d = c(2, 1), k = c(40, 7)), binomial, d, method = "REML")
  o <- gam(y ~ te(X, Y, J, d = c(2, 1)) + s(ort, bs = "re"), binomial, d, method = "REML")
  z <- gam(y ~ s(J), binomial, d, method = "REML")
  a <- gam(y ~ s(X, Y) + s(J), binomial, d, method = "REML")
  cat("\n==", l, "N", nrow(d), "| Orte", nlevels(d$ort), "\n")
  cat("Basisprüfung (k.check):\n"); print(round(k.check(m), 3))
  cat("Modell des Artikels te(X,Y,J): Devianz", dev(m), "% AIC", round(AIC(m), 1), "\n")
  cat("größere Basis k=c(40,7): Devianz", dev(g), "% AIC", round(AIC(g), 1), "\n")
  cat("additiv s(X,Y)+s(J): Devianz", dev(a), "% AIC", round(AIC(a), 1), "\n")
  cat("nur Zeit s(J): Devianz", dev(z), "% AIC", round(AIC(z), 1), "\n")
  cat("mit Zufallseffekt Ort: p(Raum-Zeit)", format.pval(summary(o)$s.pv[1], eps = 0.001), "| p(Ort)", round(summary(o)$s.pv[2], 2), "\n")
  f <- sample(rep(1:10, length.out = nlevels(d$ort)))[as.integer(d$ort)]; p <- numeric(nrow(d))
  for (i in 1:10) {
    n <- gam(y ~ te(X, Y, J, d = c(2, 1)), binomial, d[f != i, ], method = "REML")
    p[f == i] <- predict(n, d[f == i, ], type = "response")
  }
  cat("10-fache Kreuzvalidierung nach Orten: richtig", round(100 * mean((p > .5) == d$y), 1), "% | häufigere Variante allein",
      round(100 * max(mean(d$y), 1 - mean(d$y)), 1), "% | AUC", round(auc(p, d$y), 2), "\n")
}
a <- rbind(L$Wein, L$Haus); a$L <- factor(a$L); a$id <- factor(a$id)
cat("\n== Kombiniertes Modell: N", nrow(a), "| Weistümer", nlevels(a$id), "| davon mit beiden Lexemen", sum(table(a$id) == 2), "\n")
k1 <- gam(y ~ L + te(X, Y, J, by = L), binomial, a, method = "REML")
k2 <- gam(y ~ L + te(X, Y, J, by = L) + s(id, bs = "re"), binomial, a, method = "REML")
cat("Lexem (Wein gegenüber Haus), wie im Artikel: p =", round(summary(k1)$p.table[2, 4], 3), "\n")
cat("Lexem (Wein gegenüber Haus), mit Zufallseffekt Weistum: p =", round(summary(k2)$p.table[2, 4], 2), "\n")
cat("Raum-Zeit-Terme mit Zufallseffekt Weistum: p", format.pval(pmax(summary(k2)$s.table[1:2, 4], 0), eps = 0.001), "\n")
