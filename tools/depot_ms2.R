# Rscript tools/depot_ms2.R [query.mzML] [MassBank_Spectra.rds]
library(Spectra)
library(MetaboAnnotation)
args <- commandArgs(trailingOnly=TRUE)
if (length(args)>1) {
  target <- readRDS(args[2])
} else {
  load(system.file("extdata","minimb.RData",package="MetaboAnnotation"))
  target <- minimb
}
cosine <- function(x,y,...) {
  a <- x[,2]; b <- y[,2]
  a[is.na(a)] <- 0; b[is.na(b)] <- 0
  denom <- sqrt(sum(a*a)*sum(b*b))
  if (denom == 0) return(0)
  sum(a*b)/denom
}
if (length(args)) {
  query <- filterMsLevel(Spectra(args[1]),2L)
  if (!length(query)) stop("No MS2 spectra in query")
} else {
  # Positive control only: three spectra from the reference library.
  query <- head(target,3)
}
blocks <- list()
for (pol in c(0L,1L)) {
  qi <- which(polarity(query)==pol & is.finite(precursorMz(query)))
  ti <- which(polarity(target)==pol & is.finite(precursorMz(target)))
  if (!length(qi) || !length(ti)) next
  param <- CompareSpectraParam(requirePrecursor=TRUE, ppm=10, tolerance=0,
                              FUN=cosine, THRESHFUN=function(x) which(x>=0.70))
  hit <- matchSpectra(query[qi],target[ti],param)
  tab <- as.data.frame(matches(hit))
  if (nrow(tab)) {
    tab <- tab[!is.na(tab$target_idx),,drop=FALSE]
    tab$query_idx <- qi[tab$query_idx]
    tab$target_idx <- ti[tab$target_idx]
    tab$ppm_error <- 1e6*(precursorMz(query)[tab$query_idx]/precursorMz(target)[tab$target_idx]-1)
    blocks[[length(blocks)+1]] <- tab[abs(tab$ppm_error)<=10 & tab$score>=0.70,,drop=FALSE]
  }
}
out <- do.call(rbind,blocks)
if (is.null(out)) out <- data.frame(query_idx=integer(), target_idx=integer(),score=numeric(),ppm_error=numeric())
if (!length(args)) stopifnot(all(seq_along(query) %in% out$query_idx[out$score>0.999999]))
write.csv(out,"ms2-library-matches.csv",row.names=FALSE)
cat("MS2 retained",nrow(out),"matches across",length(unique(out$query_idx)),"queries\n")
sessionInfo()
