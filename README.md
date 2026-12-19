# SignalGuard AI
Open index.html locally in a modern browser. All simulation, learning, plotting and CSV parsing run on-device. No API keys, server, hardware, downloads or build step are needed.

## Demo in two minutes
1. Reset to a healthy sensor. Run live, then inject a spike. Pause to inspect the highlighted region.
2. Select drift. Increase severity and preview reconstruction. RMSE compares the estimated cycle with the hidden clean simulation. The app never uses hidden clean data for prediction.
3. Switch to vibration, inject noise and open Spectrum. Compare the measured FFT with the baseline. Missing samples are zero-filled for the FFT only.
4. Expand CSV guide and download the sample. Import it as a CSV, preview a repair, then export the report. The estimate stays separate from the original readings.
5. Explain the limitation. A real process change can look like a sensor offset. Verify before replacing any measurements.

## Methods and limitations
The browser trains 31 randomized decision trees on bootstrap samples of 2,000 synthetic sine mixtures. Splits use randomized feature thresholds and Gini purity. The classifier uses missing counts, repeated values, residual energy, peak, bias, trend, roughness and clustering. Injection labels are not passed to inference.

Direct checks take priority in this order: missing samples, a match to the healthy reference within numerical tolerance, then at least eight identical readings. Stable or quantized signals can resemble freezes. Other cases require 20 of 31 tree votes. Missing and freeze labels need observable evidence. Uncertain predictions disable reconstruction. Only one primary label is returned per cycle.

### Reproducible stress test
On each load, the old 9-neighbor model and the current system classify the same 800 synthetic pairs (seed 913739, 100 per class). The challenge generator uses a triangle wave with a harmonic, nonlinear ramps, brief gaps, partial freezes, variable pulse widths and noise. The fault families were known during development. The test measures classification given a cycle, not selection, localization or recovery. Uncertain cases count as misses for accuracy and as false negatives for the true class in macro F1. Votes are not calibrated probabilities. See Model results for scores and class counts. No real-world accuracy claim is made.

For CSV files, provide equally spaced numeric readings in the last column, with optional first time column and optional header. Use NA for gaps. The first 64 readings must represent one healthy, varying cycle. Use 4–128 complete cycles. Cycle review lists all subsequent cycles and selects the highest scoring one by default. The ranking sums the missing, repeat, normalized energy and peak features. The pointwise median of all other cycles is a simple reconstruction baseline, not recovery of the actual lost measurements. FFT shows mean-removed single-sided amplitudes.
## Publishing
Publish only the contents of this directory as a static site with index.html at its root. No framework or build command. Keep private data out of the repository.
## Checks
In the browser console, run the following to verify that every simulator preset at default severity is recognized.
~~~js
for(let i=0;i<3;i++) for(let k=0;k<8;k++){
 const x=simulate(i,k,1.85,0).a
 const d=predict(features(x.slice(0,64),x.slice(128,192)))
 console.assert(!d.reject && d.k===k,i,k)
}
~~~

## Guided walkthrough and exports
[Open the deployed lab](https://signalguard-ai-two.vercel.app/) and select **Guided demo**. Follow the four steps from healthy temperature readings to drift, repair and model results. Starting the walkthrough replaces the current analysis with a simulation. Import your file again to restore a CSV analysis.

The signal health indicator is a similarity score for the selected cycle. It equals 100 times the observed fraction divided by (1 + RMS deviation from reference / reference standard deviation). It does not predict physical failure. Simulation comparisons use the uncorrupted cycle. CSV comparisons use the first cycle as a reference because true values are unknown.

The PDF report includes the current cycle chart and diagnosis. Preview reconstruction before downloading to include the estimate. The text report includes the complete readings. Both files are created locally in the browser.
