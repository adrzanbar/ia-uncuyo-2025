library(dplyr)

data_dir <- file.path("..", "..", "data")

df <- read.csv(file.path(data_dir, "arbolado-mza-dataset.csv"),
               stringsAsFactors = FALSE)

set.seed(420)

n <- nrow(df)
n_val <- round(0.20 * n)

idx_val <- sample(seq_len(n), size = n_val, replace = FALSE)

df_val <- df %>% slice(idx_val)
df_train <- df %>% slice(-idx_val)

write.csv(df_val, file.path(data_dir, "arbolado-mendoza-dataset-validation.csv"),
          row.names = FALSE)
write.csv(df_train, file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
          row.names = FALSE)
