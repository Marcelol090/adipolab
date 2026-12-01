import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.broad.igv.tdf.TDFReader;
import org.broad.igv.tdf.TDFDataset;
import org.broad.igv.tdf.TDFTile;

/** Read one raw TDF track per file using IGV 2.17.3. Intervals are BED half-open. */
class PromoterSignal {
    public static void main(String[] args) throws Exception {
        var windows = Files.readAllLines(Path.of(args[0]));
        var namePattern = Pattern.compile("name=\"([^\"]+)\"");
        System.out.println("file\ttrack\tgene\tradius\twidth\tcovered_bp\tarea");
        for (String file : Arrays.copyOfRange(args, 1, args.length)) {
            TDFReader reader = TDFReader.getReader(file);
            try {
                Matcher track = namePattern.matcher(reader.getTrackLine());
                if (!track.find() || reader.getTrackNames().length != 1)
                    throw new IllegalArgumentException("Unrecognized TDF header in " + file);
                for (String window : windows) {
                    String[] fields = window.split("\t");
                    int left = Integer.parseInt(fields[2]), right = Integer.parseInt(fields[3]);
                    TDFDataset data = reader.getDataset("/" + fields[1] + "/raw");
                    if (data == null) throw new IllegalArgumentException("Missing raw chromosome in " + file);
                    double[] signal = new double[right - left];
                    Arrays.fill(signal, Double.NaN);
                    for (TDFTile tile : data.getTiles(left, right-1)) {
                        int[] starts = tile.getStart(), ends = tile.getEnd();
                        float[] values = tile.getData(0);
                        for (int i=0; i<starts.length; i++) {
                            int lo = Math.max(left, starts[i]), hi = Math.min(right, ends[i]);
                            for (int pos=lo; pos<hi; pos++) {
                                int ix = pos-left;
                                if (!Float.isFinite(values[i]) || values[i] < 0 ||
                                        (Double.isFinite(signal[ix]) && signal[ix] != values[i]))
                                    throw new IllegalStateException("Inconsistent raw coverage in " + file);
                                signal[ix] = values[i];
                            }
                        }
                    }
                    var observed = Arrays.stream(signal).filter(Double::isFinite).summaryStatistics();
                    System.out.printf(Locale.ROOT,"%s\t%s\t%s\t%s\t%d\t%d\t%.10f%n",
                            Path.of(file).getFileName(), track.group(1), fields[0], fields[4],
                            signal.length, observed.getCount(), observed.getSum());
                }
            } finally {
                reader.close();
            }
        }
    }
}
