# Run after paired_promoter_rna.py --model-input. Usage: Rscript this.R paired.csv result.json
suppressPackageStartupMessages(library(mixOmics))
args <- commandArgs(trailingOnly = TRUE)
tab <- read.csv(args[1], check.names = FALSE)
y <- factor(tab$depot, levels = c("ABD", "GF"))
blocks <- list(RNA = as.matrix(tab[startsWith(names(tab), "rna_")]),
               ATAC = as.matrix(tab[startsWith(names(tab), "atac_")]))
stopifnot(all(table(tab$subject, y) == 1), nrow(tab) == 20,
          all(vapply(blocks, ncol, integer(1)) == 6), !anyNA(tab))
design <- matrix(c(0, 0.1, 0.1, 0), 2, 2, dimnames = list(names(blocks), names(blocks)))

predict_donors <- function(labels, single_blocks = FALSE) {
  predictions <- matrix(NA_character_, nrow(tab), if (single_blocks) 3 else 1)
  for (id in unique(tab$subject)) {
    test <- tab$subject == id
    train_x <- lapply(blocks, function(b) b[!test, , drop = FALSE])
    test_x <- lapply(blocks, function(b) b[test, , drop = FALSE])
    fitted <- block.splsda(train_x, labels[!test], ncomp = 1,
                           keepX = list(RNA = 6L, ATAC = 6L), design = design, scale = TRUE)
    # Use both block scores. Project using the training means and SDs from mixOmics.
    # Within each block compute signed distance advantage to the two training centroids,
    # divided by the training score SD; then use an equal vote in distance units.
    pred <- predict(fitted, test_x)
    margins <- lapply(names(blocks), function(view) {
      tr <- as.numeric(fitted$variates[[view]][, 1])
      te <- as.numeric(pred$variates[[view]][, 1])
      centers <- tapply(tr, labels[!test], mean)
      (abs(te - centers["ABD"]) - abs(te - centers["GF"])) / sd(tr)
    })
    score <- Reduce("+", margins)
    predictions[test, 1] <- ifelse(score > 0, "GF", "ABD")
    if (single_blocks) {
      for (i in seq_along(blocks)) {
        fit <- plsda(train_x[[i]], labels[!test], ncomp = 1, scale = TRUE)
        predictions[test, i+1] <- as.character(predict(fit, test_x[[i]], dist = "centroids.dist")$class$centroids.dist[, 1])
      }
    }
  }
  stopifnot(!anyNA(predictions))
  predictions
}
set.seed(20261201)
observed <- predict_donors(y, TRUE)
colnames(observed) <- c("integrated", "rna_only", "atac_only")
right <- colSums(observed == as.character(y))
ids <- unique(tab$subject)
# A coarse empirical null. Randomly swap anatomical labels within a donor.
null <- replicate(39, {
  flip <- sample(c(FALSE,TRUE), length(ids), replace=TRUE)
  yp <- y
  swap <- flip[match(tab$subject,ids)]
  yp[swap] <- ifelse(y[swap]=="ABD", "GF", "ABD")
  sum(predict_donors(yp) == as.character(yp))
})
result <- list(tool = "DIABLO using mixOmics block.splsda", version = as.character(packageVersion("mixOmics")),
  task = "depot classification only; fixed six genes per block, one component, no tuning",
  design_weight = 0.1, evaluation = "leave both samples from one donor out; 10 folds",
  rule = "sum of training-SD-scaled nearest-centroid margins from the two DIABLO block scores; ties to ABD",
  n = nrow(tab), correct = as.list(right), correct_by_class = lapply(seq_len(ncol(observed)),
    function(i) as.list(tapply(observed[,i] == as.character(y), y, sum))),
  permutations = length(null), perm_seed = 20261201, perm_null_correct = as.integer(null),
  monte_carlo_p = (1+sum(null >= right["integrated"]))/(length(null)+1),
  limits = "Small cohort, same source laboratory; no independent validation or formula outcome.")
names(result$correct_by_class) <- colnames(observed)
jsonlite::write_json(result, args[2], pretty=TRUE, auto_unbox=TRUE, digits=8)
