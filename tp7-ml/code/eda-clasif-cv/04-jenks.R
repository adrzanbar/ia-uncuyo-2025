# install.packages("Ckmeans.1d.dp")

library(Ckmeans.1d.dp)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

x <- df$circ_tronco_cm

res <- Ckmeans.1d.dp(x, k = 4)
cortes <- sapply(1:3, function(i) max(x[res$cluster == i]))

cat("Cortes Jenks:", cortes, "\n")
print(table(cut(x, c(-Inf, cortes, Inf),
                labels = c("bajo", "medio", "alto", "muy alto"))))

sse_total <- function(cuts) {
  g <- cut(x, c(-Inf, cuts, Inf))
  sum(tapply(x, g, function(z) sum((z - mean(z))^2)))
}

cat("SSE inspeccion:", round(sse_total(c(62.5, 125, 187.5))), "\n")
cat("SSE Jenks     :", round(sse_total(cortes)), "\n")
