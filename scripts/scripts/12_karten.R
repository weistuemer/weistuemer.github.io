#!/usr/bin/env Rscript
# Karten des Artikels: Bände, Regionen, Wein, Haus.
# Aufruf (aus dem Ordner scripts/): Rscript scripts/12_karten.R data/Diphthongierung.csv output/figures
suppressPackageStartupMessages({library(ggplot2); library(sf); library(rnaturalearth); library(rnaturalearthdata)})
args <- commandArgs(trailingOnly = TRUE)
csv <- if (length(args) >= 1) args[1] else "data/Diphthongierung.csv"
out <- if (length(args) >= 2) args[2] else "output/figures"
d <- read.csv(csv, sep = ";", check.names = FALSE, colClasses = "character", fileEncoding = "UTF-8")
num <- function(v) suppressWarnings(as.numeric(gsub(",", ".", v)))
d$X <- num(d$X); d$Y <- num(d$Y); d <- d[!is.na(d$X) & !is.na(d$Y), ]
welt <- ne_countries(scale = "medium", returnclass = "sf")
basis <- function() ggplot(welt) + geom_sf(fill = "#f2f2f2", color = "darkgray")
sichern <- function(p, name) ggsave(file.path(out, name), p + coord_sf(xlim = c(5.5, 17.5), ylim = c(46, 55.5), expand = FALSE) +
  theme_minimal() + labs(x = "Längengrad", y = "Breitengrad"), width = 8.5, height = 6, dpi = 300, bg = "white")

cat("Karte Bände: N", nrow(d), "\n")
sichern(basis() + geom_point(data = d, aes(X, Y, color = Band), size = 2, alpha = .5) +
  scale_color_manual(name = "Band", values = c("1" = "#1b9e77", "2" = "#e6ab02", "3" = "#7570b3", "4" = "#e7298a", "5" = "#66a61e", "6" = "#d95f02")), "Karte_nach_Band.png")

kurz <- c(CH = "CH", Elsass = "Elsass", MDT = "hess./frk.", NDT = "nd.", OOD = "oobd.", WMD = "wmd.", WOD = "wobd.")
r <- d[d[["Region eigene"]] != "", ]; r$reg <- kurz[r[["Region eigene"]]]
cat("Karte Regionen: N", nrow(r), "\n"); print(table(r$reg))
sichern(basis() + geom_point(data = r, aes(X, Y, color = reg, shape = reg), size = 2, alpha = .55) +
  labs(color = "Eigene Region", shape = "Eigene Region") + scale_shape_manual(values = c(16, 17, 15, 18, 3, 4, 8)), "Karte_Regionen_Eigene.png")

for (l in c("Wein", "Haus")) {
  v <- if (l == "Wein") c("i", "i_ei", "ei") else c("u", "u_au", "au")
  s <- d[d[[l]] != "", ]; s$v <- factor(s[[l]], levels = v)
  cat("Karte", l, ": N", nrow(s), "\n"); print(table(s$v))
  sichern(basis() + geom_point(data = s, aes(X, Y, color = v, shape = v), size = 2.3, alpha = .75) +
    scale_color_manual(name = "Variante", values = setNames(c("#e66101", "#1b9e77", "#5e3c99"), v)) +
    scale_shape_manual(name = "Variante", values = setNames(c(17, 15, 16), v)), paste0(tolower(l), ".png"))
}
