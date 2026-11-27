library(dplyr)
library(ggplot2)

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

fig_dir <- file.path("..", "..", "figures")
dir.create(fig_dir, showWarnings = FALSE)

# a
tcla <- df %>% count(inclinacion_peligrosa) %>%
  mutate(inclinacion_peligrosa = factor(inclinacion_peligrosa), prop = n / sum(n))

p <- ggplot(tcla, aes(x = inclinacion_peligrosa, y = prop)) + geom_col()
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
