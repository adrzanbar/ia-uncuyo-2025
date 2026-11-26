library(ggplot2)

data_dir <- file.path("..", "..", "data")
fig_dir <- file.path("..", "..", "figures")
dir.create(fig_dir, showWarnings = FALSE)

df <- read.csv(file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

# a) histograma de circ_tronco_cm con distintos numeros de bins
for (b in c(10, 30, 60)) {
  p <- ggplot(df, aes(x = circ_tronco_cm)) +
    geom_histogram(bins = b, fill = "steelblue", color = "white") +
    labs(title = paste0("circ_tronco_cm (bins = ", b, ")"),
         x = "circ_tronco_cm", y = "Frecuencia")
  ggsave(file.path(fig_dir, paste0("eda-03-a-bins", b, ".png")), p)
}

# b) histograma separado por clase de inclinacion_peligrosa
p <- ggplot(df, aes(x = circ_tronco_cm)) +
  geom_histogram(bins = 30, fill = "steelblue", color = "white") +
  facet_wrap(~ inclinacion_peligrosa,
             labeller = as_labeller(c(`0` = "No peligrosa (0)",
                                      `1` = "Peligrosa (1)"))) +
  labs(title = "circ_tronco_cm por clase (bins = 30)",
       x = "circ_tronco_cm", y = "Frecuencia")
ggsave(file.path(fig_dir, "eda-03-b-class.png"), p)

# c) variable categorica a partir de los cuartiles (ver histogramas)
cortes <- quantile(df$circ_tronco_cm, probs = c(0, 0.25, 0.50, 0.75, 1),
                   na.rm = TRUE)
cat("Puntos de corte (cuartiles):\n")
print(cortes)

df$circ_tronco_cm_cat <- cut(
  df$circ_tronco_cm,
  breaks = cortes,
  labels = c("bajo", "medio", "alto", "muy alto"),
  include.lowest = TRUE
)

cat("\nDistribucion de circ_tronco_cm_cat:\n")
print(table(df$circ_tronco_cm_cat))

p <- ggplot(df, aes(x = circ_tronco_cm_cat)) +
  geom_bar(fill = "steelblue") +
  labs(title = "circ_tronco_cm_cat (cortes por cuartiles)",
       x = "circ_tronco_cm_cat", y = "Frecuencia")
ggsave(file.path(fig_dir, "eda-03-c-cat.png"), p)

write.csv(df, file.path(data_dir,
                        "arbolado-mendoza-dataset-circ_tronco_cm-train.csv"),
          row.names = FALSE)
