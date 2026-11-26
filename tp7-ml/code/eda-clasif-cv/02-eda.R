library(dplyr)
library(ggplot2)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

fig_dir <- file.path("..", "..", "figures")
dir.create(fig_dir, showWarnings = FALSE)

# a
tcla <- df %>%
  count(inclinacion_peligrosa) %>%
  mutate(proportion = n / sum(n)) %>%
  select(inclinacion_peligrosa, proportion)

p <- ggplot(tcla, aes(x = inclinacion_peligrosa, y = proportion)) + geom_col()
ggsave(file.path(fig_dir, "eda-02-a.png"), p)

# b
tsec <- df %>%
  group_by(nombre_seccion) %>%
  summarise(inclinacion_peligrosa = mean(inclinacion_peligrosa), .groups = "drop")

p <- ggplot(tsec, aes(x = nombre_seccion, y = inclinacion_peligrosa)) +
  geom_col() +
  coord_flip()
ggsave(file.path(fig_dir, "eda-02-b.png"), p)

# c
tesp <- df %>%
  group_by(especie) %>%
  summarise(inclinacion_peligrosa = mean(inclinacion_peligrosa), .groups = "drop")

p <- ggplot(tesp, aes(x = especie, y = inclinacion_peligrosa)) +
  geom_col() +
  coord_flip()
ggsave(file.path(fig_dir, "eda-02-c.png"), p)
