![SignalGuard AI. Find the fault. Recover the signal.](banner.png)

# SignalGuard AI

SignalGuard AI helps students and engineers investigate suspicious readings in repeating sensor signals. Inject a known fault, inspect the evidence behind the diagnosis and compare an estimated repair with the original waveform. All calculations run in your browser.

**[Open the signal lab](https://signalguard-ai-two.vercel.app/)** · [Try a hydraulic recording](https://signalguard-ai-two.vercel.app/#field) · [Browse the evaluation script](validate.py)

![The signal lab highlights a simulated spike in the third temperature cycle and shows the model votes.](lab.png)

## Try it in two minutes

1. Open **Guided demo**. Start with the healthy temperature signal, then select **Inject drift**.
2. Inspect the highlighted third cycle. Open **Why this result?** to see the evidence and tree votes.
3. Select **Repair cycle**. Compare the two plots against the dashed simulated truth. Lower root mean square error (RMSE) means a closer estimate.
4. Select **View results**, then **Finish**. Open **Rig tests** and select **Replay original PS1**. The model flags drift even though the dataset does not confirm a sensor fault.
5. Return to **Rig tests** and choose **Replay with a gap**. Inspect the three missing readings at samples 153–155. Export a **PDF report** to share the finding.

## Run offline

Download [index.html](index.html) and open it in a modern browser. The lab needs no server, hardware, API keys or build step. To host it, serve this directory as a static site. The optional validation script requires Python 3 and Node.js 18 or later.

## How the lab works

![Signal processing pipeline from reference comparison through direct checks, tree votes, review and local export](architecture.svg)

The simulator supports temperature, pressure and vibration. It can add a spike, gradual drift, missing readings, frozen values, noise, an offset or intermittent interference. The classifier receives the readings without the injection label.

The first 64 samples define the reference cycle. The lab ranks subsequent cycles by missing values, repetition, normalized energy and peak deviation. You can select another cycle for inspection. The spectrum uses a mean-removed FFT with zero filling for gaps.

The browser trains 31 randomized decision trees on 2,000 synthetic examples. Each tree uses a bootstrap sample and chooses splits by Gini purity. Features include residual energy, peaks, bias, trend, roughness and clustering.

Direct checks take priority for missing values, a reference match within tolerance and runs of eight or more identical readings. Otherwise, a label requires at least 20 votes. A gap or freeze also requires direct evidence. Votes measure agreement. An uncertain result disables reconstruction.

A repair preview replaces the selected cycle with the pointwise median of the other cycles. This assumes the cycles are aligned and most of the other readings are reliable. Check the original measurements independently before acting.

## What the tests show

| Test | Correct | Rate |
|---|---:|---:|
| Previous 9-neighbor classifier on synthetic cycles | 555 / 800 | 69.38% |
| Current system on the same synthetic cycles | 778 / 800 | 97.25% |
| Injected faults on hydraulic recordings, target cycle supplied | 6,315 / 8,120 | 77.8% |
| Injected faults on hydraulic recordings, cycle and label both correct | 5,857 / 8,120 | 72.1% |

The synthetic test uses seed 913739 and 100 cases per class. Its triangle waves, short gaps and partial freezes differ from the training examples. The current system declined to classify 22 cases. Uncertain cases count as misses.

**Real process changes can resemble sensor faults.** The system flagged 1,228 of 3,480 unchanged hydraulic comparisons. The source labels describe equipment conditions, so the actual sensor fault rate is unknown. The system is intended for exploratory review.

## Import your readings

Use **CSV guide** to download a sample. Import 256–8,192 equally spaced readings in complete cycles of 64. Supply one value column or a time column followed by a value column. A header is optional. Use NA for missing readings. The first cycle must be complete, healthy and varied.

Signal health is a similarity score. The lab multiplies the observed fraction by 100 and divides it by one plus the ratio of RMS deviation to reference standard deviation. For CSV data the true signal is unknown. Closeness to the reference cannot establish repair accuracy.

The text report includes the readings. The PDF summarizes the selected cycle and diagnosis. Preview a repair first to include the estimate. Both reports are generated locally.

## Reproduce the hydraulic evaluation

N. Helwig, E. Pignanelli and A. Schütze (2015), [Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay contains averaged PS1 samples from one-based rows 212–215. It can mask three samples on a separate copy.

Download the [original ZIP](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip). With Python 3 and Node 18+ installed, run the following from the repository. No extra packages are needed.

~~~sh
python validate.py path/to/dataset.zip
~~~

The script runs the classifier from index.html. Training uses synthetic data only. It keeps consecutive stable runs with identical component profiles, takes disjoint groups of four and discards leftover cycles in each run. Each 60-second PS1, PS2, FS1 and FS2 recording is averaged into 64 consecutive time bins and rounded to six decimal places. There are 290 groups across time, each evaluated on four channels. Cycle 1 is the reference. Each of seven interventions is applied separately to cycle 3 (seed 447). Amplitudes range from 0.3 to 2 reference standard deviations, with random sign. Gap and freeze durations are 3 and 12 bins respectively. The seven copies are correlated.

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
