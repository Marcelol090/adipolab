# Annotate one lot and one polarity per run. Execute from a fresh output directory.
# Rscript release.R manifest.csv method.csv authenticated-reference-Spectra.rds lot_id polarity
suppressPackageStartupMessages({library(xcms);library(CAMERA);library(Spectra);library(MetaboAnnotation)})
argv <- commandArgs(TRUE)
if (length(argv) != 5) stop("Expected manifest, method, reference RDS, lot ID, polarity")
stopifnot(packageVersion("xcms") == "4.8.0", packageVersion("CAMERA") == "1.66.0")
s <- read.csv(argv[1], stringsAsFactors=FALSE)
m <- read.csv(argv[2], stringsAsFactors=FALSE)
ref <- readRDS(argv[3])
required <- c("lot","source","role","file")
stopifnot(all(required %in% names(s)),length(unique(s$source))==1L,all(s$lot==argv[4]),
  !anyDuplicated(normalizePath(s$file,mustWork=TRUE)),all(table(factor(s$role,
    levels=c("sample","process_blank","spike","pooled_qc"))) >= c(1,1,1,3)),
  all(s$role %in% c("sample","process_blank","spike","pooled_qc")))
# Explicit allowlist also blocks all unrelated, excluded and unqualified crude extracts.
markers <- list(red_propolis="formononetin",chamomile="apigenin",
                valerian="valerenic_acid",elderflower="naringenin")
source_id <- s$source[1]
if (!source_id %in% names(markers)) stop("Unqualified source or excluded material")
pol <- match(argv[5],c("negative","positive"))-1L
stopifnot(!is.na(pol),all(c("analyte","kind","mz","rt_s","rt_tol_s","lod_area",
  "loq_area","spike_expected_area","method_id") %in% names(m)),
  nrow(m)>0,all(nzchar(m$method_id)),!anyDuplicated(m$analyte),
  all(m$kind %in% c("target","contaminant")),all(is.finite(as.matrix(m[,c("mz","rt_s",
    "rt_tol_s","lod_area","loq_area","spike_expected_area")]))),
  all(m$mz>0 & m$rt_s>0 & m$rt_tol_s>0 & m$lod_area>0 & m$loq_area>m$lod_area &
    m$spike_expected_area>m$loq_area),
  markers[[source_id]] %in% m$analyte[m$kind=="target"],
  "DEHP" %in% m$analyte[m$kind=="contaminant"])
# A standard acquired in this method fixes RT and the reference spectrum.
stopifnot("analyte" %in% spectraVariables(ref),all(m$analyte %in% ref$analyte))
xset <- xcmsSet(s$file,method="centWave",ppm=10,peakwidth=c(5,30))
xset <- group(xset,method="density",sclass=rep(1L,nrow(s)),minfrac=0,bw=5,minsamp=1)
ann <- xsAnnotate(xset,polarity=argv[5])
ann <- groupFWHM(ann,perfwhm=.7)
ann <- findIsotopes(ann,ppm=10,mzabs=.01)
ann <- groupCorr(ann,calcCaS=FALSE,calcCiS=TRUE,calcIso=TRUE)
ann <- findAdducts(ann,ppm=10,mzabs=.01,polarity=argv[5])
write.csv(getPeaklist(ann),"lot-camera.csv",row.names=FALSE)
cosine <- function(x,y,...) {
  a <- x[,2]; b <- y[,2]; a[is.na(a)] <- 0; b[is.na(b)] <- 0
  den <- sqrt(sum(a^2)*sum(b^2))
  if (den>0) sum(a*b)/den else 0
}
param <- CompareSpectraParam(requirePrecursor=TRUE,ppm=10,tolerance=0,FUN=cosine,
                              THRESHFUN=function(x) which(x>=.70))
measure <- function(sp,j) {
  z <- m[j,]
  q <- filterRt(sp,c(z$rt_s-z$rt_tol_s,z$rt_s+z$rt_tol_s))
  ms1 <- filterMsLevel(q,1L)
  rt <- rtime(ms1)
  if (length(rt)<3L || any(!is.finite(rt)) || any(diff(rt)<=0)) stop("Insufficient chromatographic coverage")
  signal <- vapply(peaksData(ms1),function(p) sum(p[abs(p[,1]/z$mz-1)<=1e-5,2]),numeric(1))
  area <- sum(diff(rt)*(head(signal,-1)+tail(signal,-1))/2)
  std <- ref[which(ref$analyte==z$analyte & polarity(ref)==pol & msLevel(ref)==2L &
    abs(precursorMz(ref)/z$mz-1)<=1e-5)]
  if (!length(std)) stop("Reference identity or polarity missing")
  q2 <- filterMsLevel(q,2L)
  q2 <- q2[which(abs(precursorMz(q2)/z$mz-1)<=1e-5)]
  score <- 0
  if (length(q2)) {
    hit <- as.data.frame(matches(matchSpectra(q2,std,param)))
    scores <- hit$score[is.finite(hit$score) & !is.na(hit$target_idx)]
    if (length(scores)) score <- max(scores)
  }
  data.frame(analyte=z$analyte,area=area,score=score)
}
out <- lapply(seq_len(nrow(s)),function(i) {
  sp <- Spectra(s$file[i]); modes <- unique(polarity(sp))
  if (length(modes)!=1L || is.na(modes) || modes!=pol) stop("Unknown/mixed acquisition polarity")
  cbind(s[i,c("lot","source","role","file"),drop=FALSE][rep(1L,nrow(m)),],
        do.call(rbind,lapply(seq_len(nrow(m)),function(j) measure(sp,j))))
})
x <- do.call(rbind,out)
write.csv(x,"lot-evidence.csv",row.names=FALSE)
script <- sub("^--file=", "", grep("^--file=", commandArgs(), value=TRUE)[1])
source(file.path(dirname(normalizePath(script)), "lot_rules.R"))
audit <- lot_decision(x,m)
write.csv(audit,"lot-decision.csv",row.names=FALSE)
if (!all(audit$pass20)) stop("LOT HELD")
cat("Analytical screen passed for specified compounds only. Biological qualification pending.\n")
