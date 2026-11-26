library(ggplot2)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

fig_dir <- file.path("..", "..", "figures")
dir.create(fig_dir, showWarnings = FALSE)

# a
tcla <- as.data.frame(prop.table(table(df$inclinacion_peligrosa)))
names(tcla) <- c("inclinacion_peligrosa", "proportion")
p <- ggplot(tcla, aes(x = inclinacion_peligrosa, y = proportion)) + geom_col()
ggsave(file.path(fig_dir, "eda-02-a.png"), p)

# b
tsec <- aggregate(inclinacion_peligrosa ~ nombre_seccion, df, mean)
p <- ggplot(tsec, aes(x = nombre_seccion, y = inclinacion_peligrosa)) +
  geom_col() +
  coord_flip()
ggsave(file.path(fig_dir, "eda-02-b.png"), p)

# c
tesp <- aggregate(inclinacion_peligrosa ~ especie, df, mean)
p <- ggplot(tesp, aes(x = especie, y = inclinacion_peligrosa)) +
  geom_col() +
  coord_flip()
ggsave(file.path(fig_dir, "eda-02-c.png"), p)
