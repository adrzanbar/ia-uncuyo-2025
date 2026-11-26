# install.packages("Ckmeans.1d.dp")

library(Ckmeans.1d.dp)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

x <- df$circ_tronco_cm

res <- Ckmeans.1d.dp(x, k = 4)
cuts <- sapply(1:3, function(i) max(x[res$cluster == i]))

cat("Jenks cuts:", cuts, "\n")
print(table(cut(x, c(-Inf, cuts, Inf),
                labels = c("bajo", "medio", "alto", "muy alto"))))

sse_total <- function(cut_points) {
  g <- cut(x, c(-Inf, cut_points, Inf))
  sum(tapply(x, g, function(z) sum((z - mean(z))^2)))
}

cat("SSE inspection:", round(sse_total(c(62.5, 125, 187.5))), "\n")
cat("SSE Jenks     :", round(sse_total(cuts)), "\n")
