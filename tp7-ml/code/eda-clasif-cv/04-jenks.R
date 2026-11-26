df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

x <- df$circ_tronco_cm

# valores unicos con sus frecuencias (para que el DP sea barato)
v <- sort(unique(x))
w <- tabulate(match(x, v))
m <- length(v)

# sumas acumuladas para calcular el SSE de un tramo en O(1)
W <- c(0, cumsum(w))
S1 <- c(0, cumsum(w * v))
S2 <- c(0, cumsum(w * v^2))

sse_tramo <- function(i, j) {
  ws <- W[j + 1] - W[i]
  s1 <- S1[j + 1] - S1[i]
  s2 <- S2[j + 1] - S2[i]
  s2 - s1^2 / ws
}

# programacion dinamica: dp[g, j] = minimo SSE de partir los primeros j
# valores unicos en g grupos
k <- 4
dp <- matrix(Inf, k + 1, m + 1)
arg <- matrix(0L, k + 1, m + 1)
dp[1, 1] <- 0

for (g in 1:k) {
  for (j in g:m) {
    i <- g:j
    cand <- dp[g, i] + sse_tramo(i, j)
    a <- which.min(cand)
    dp[g + 1, j + 1] <- cand[a]
    arg[g + 1, j + 1] <- i[a]
  }
}

# recuperar los limites de cada grupo
j <- m
limites <- numeric(k)
for (g in k:1) {
  i <- arg[g + 1, j + 1]
  limites[g] <- v[j]
  j <- i - 1
}

cortes <- head(limites, -1)
cat("Cortes Jenks:", cortes, "\n")
print(table(cut(x, c(-Inf, cortes, Inf),
                labels = c("bajo", "medio", "alto", "muy alto"))))

sse_total <- function(cuts) {
  g <- cut(x, c(-Inf, cuts, Inf))
  sum(tapply(x, g, function(z) sum((z - mean(z))^2)))
}

cat("SSE inspeccion:", round(sse_total(c(62.5, 125, 187.5))), "\n")
cat("SSE Jenks     :", round(sse_total(cortes)), "\n")
