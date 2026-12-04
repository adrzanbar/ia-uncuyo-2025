# Shared feature engineering for Parte II. Applied in memory to the raw data so
# the raw CSV stays the single source of truth (no intermediate files written).
suppressMessages(library(dplyr))

prep <- function(df) {
  df %>%
    select(-id, -area_seccion, -diametro_tronco, -ultima_modificacion,
           -nombre_seccion) %>%
    mutate(
      # sanitize factor levels: ada/formula interfaces reject spaces/parens
      altura = { f <- factor(altura); levels(f) <- make.names(levels(f), unique = TRUE); f },
      especie = { f <- factor(especie); levels(f) <- make.names(levels(f), unique = TRUE); f })
}