lot_decision <- function(x,m) {
  audit <- lapply(seq_len(nrow(m)),function(j) {
  z <- m[j,]; a <- x[x$analyte==z$analyte,]
  select <- function(role) a[a$role==role,]
  blank <- select("process_blank"); test <- select("sample")
  spike <- select("spike"); qc <- select("pooled_qc")
  # Pooled QCs must be fortified to a quantifiable level for every monitored analyte.
  cv <- sd(qc$area)/mean(qc$area)
  recovery <- (spike$area-mean(blank$area))/z$spike_expected_area
  evidence <- if(z$kind=="target") all(test$area>=z$loq_area & test$score>=.70) else
    all(test$area<z$lod_area)
  base <- all(blank$area<z$lod_area) && all(recovery>=.8 & recovery<=1.2) &&
    all(spike$score>=.70) && all(qc$area>=z$loq_area) && evidence
  data.frame(analyte=z$analyte,cv=cv,pass15=isTRUE(base && cv<=.15),
    pass20=isTRUE(base && cv<=.20),pass30=isTRUE(base && cv<=.30))
})
  do.call(rbind,audit)
}
