library(ggplot2)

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

# c
cortes <- quantile(df$circ_tronco_cm, probs = c(0, 0.25, 0.5, 0.75, 1))
df$circ_tronco_cm_cat <- cut(df$circ_tronco_cm, cortes,
                             labels = c("bajo", "medio", "alto", "muy alto"),
                             include.lowest = TRUE)

p <- ggplot(df, aes(x = circ_tronco_cm_cat)) + geom_bar()
ggsave(file.path(fig_dir, "eda-03-c-cat.png"), p)

write.csv(df, file.path("..", "..", "data",
                        "arbolado-mendoza-dataset-circ_tronco_cm-train.csv"),
          row.names = FALSE)
