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

## External evaluation on hydraulic recordings
Source: N. Helwig, E. Pignanelli and A. Schütze (2015), [Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay contains averaged PS1 samples from one-based rows 212–215. It can mask three samples on a separate copy.

Download the [original ZIP](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip). With Python 3 and Node 18+ installed, run the following from the repository. No extra packages are needed.

~~~sh
python validate.py path/to/dataset.zip
~~~

The script runs the classifier from index.html, with no model retraining on UCI data. It keeps consecutive stable runs with identical component profiles, takes disjoint groups of four and discards leftover cycles in each run. Each 60-second PS1, PS2, FS1 and FS2 recording is averaged into 64 consecutive time bins and rounded to six decimal places. There are 290 groups across time, each evaluated on four channels. Cycle 1 is the reference. Each of seven interventions is applied separately to cycle 3 (seed 447). Amplitudes range from 0.3 to 2 reference standard deviations, with random sign. Gap and freeze durations are 3 and 12 bins respectively. The seven copies are correlated.

| Measure | Result |
|---|---:|
| Correct label given target cycle | 6,315 / 8,120 |
| Correct automatic cycle | 7,046 / 8,120 |
| Both correct | 5,857 / 8,120 |
| Uncertain on target cycle | 1,092 / 8,120 |
| Unmodified cycles flagged | 1,228 / 3,480 |
| Unmodified cycles uncertain | 1,891 / 3,480 |
| Unmodified cycles called healthy | 361 / 3,480 |

Uncertainty counts as a miss. The source describes equipment states, not sensor-fault ground truth. Unmodified alerts cannot be interpreted as a verified false-positive rate. FS2 is particularly challenging (594 / 2,030 correct end to end). These results support exploratory review only. Never replace measurements automatically.
