library(ggplot2)
library(dplyr)
library(Ckmeans.1d.dp)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

fig_dir <- file.path("..", "..", "figures")
dir.create(fig_dir, showWarnings = FALSE)

# a
p <- ggplot(df, aes(x = circ_tronco_cm)) + geom_histogram(bins = nclass.Sturges(df$circ_tronco_cm))
ggsave(file.path(fig_dir, "eda-03-a-sturges.png"), p)

p <- ggplot(df, aes(x = circ_tronco_cm)) + geom_histogram(bins = ceiling(sqrt(nrow(df))))
ggsave(file.path(fig_dir, "eda-03-a-sqrt.png"), p)

p <- ggplot(df, aes(x = circ_tronco_cm)) + geom_histogram(bins = nclass.FD(df$circ_tronco_cm))
ggsave(file.path(fig_dir, "eda-03-a-fd.png"), p)

# b
p <- ggplot(df, aes(x = circ_tronco_cm)) +
  geom_histogram(bins = nclass.Sturges(df$circ_tronco_cm)) +
  facet_wrap(~ inclinacion_peligrosa)
ggsave(file.path(fig_dir, "eda-03-b-sturges.png"), p)

p <- ggplot(df, aes(x = circ_tronco_cm)) +
  geom_histogram(bins = ceiling(sqrt(nrow(df)))) +
  facet_wrap(~ inclinacion_peligrosa)
ggsave(file.path(fig_dir, "eda-03-b-sqrt.png"), p)

p <- ggplot(df, aes(x = circ_tronco_cm)) +
  geom_histogram(bins = nclass.FD(df$circ_tronco_cm)) +
  facet_wrap(~ inclinacion_peligrosa)
ggsave(file.path(fig_dir, "eda-03-b-fd.png"), p)

# c - by eye
cuts_eye <- c(62.5, 125, 187.5)
df <- df %>%
  mutate(circ_tronco_cm_cat = cut(circ_tronco_cm, c(-Inf, cuts_eye, Inf),
                                  labels = c("bajo", "medio", "alto", "muy alto")))

p <- ggplot(df, aes(x = circ_tronco_cm_cat)) + geom_bar()
ggsave(file.path(fig_dir, "eda-03-c-eye.png"), p)

# c - Jenks
res <- Ckmeans.1d.dp(df$circ_tronco_cm, k = 4)
cuts_jenks <- sapply(1:3, function(i) max(df$circ_tronco_cm[res$cluster == i]))
df <- df %>%
  mutate(circ_tronco_cm_cat_jenks = cut(circ_tronco_cm, c(-Inf, cuts_jenks, Inf),
                                        labels = c("bajo", "medio", "alto", "muy alto")))

p <- ggplot(df, aes(x = circ_tronco_cm_cat_jenks)) + geom_bar()
ggsave(file.path(fig_dir, "eda-03-c-jenks.png"), p)

write.csv(df, file.path("..", "..", "data",
                        "arbolado-mendoza-dataset-circ_tronco_cm-train.csv"),
          row.names = FALSE)
