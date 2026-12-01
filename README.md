# ML Pipeline for Automated Sleep Staging and PLAS Responsiveness Analysis

**Master's Thesis in Digital Neuroscience**

## Overview

Slow-wave sleep (SWS) plays an important role in memory consolidation and metabolic clearance, but it declines with age and may be particularly impaired in individuals with mild cognitive impairment (MCI). This contributes to a potential *vicious cycle* in which disrupted sleep and neurodegeneration exacerbate one another.

This Master's thesis is embedded in a longitudinal clinical trial investigating **phase-locked auditory stimulation (PLAS)** as a non-invasive approach to enhance slow-wave sleep and potentially support cognitive health in older adults with cognitive impairment. The intervention is delivered in a home environment to capture sleep under ecologically valid conditions.

A major challenge in PLAS research is the substantial **interindividual variability in treatment response**. This project therefore investigates whether machine learning can be used to characterize sleep and identify individuals who are more likely to benefit from PLAS.

## Project Aims

The project consists of two main components:

### 1. Automated Sleep Staging

The first component implements an automated sleep staging pipeline for multi-night home recordings from a forehead-worn device (single-channel frontal EEG at FpZ, two EOG channels, EMG).

Staging is done with the pre-trained models of the open-source SLEEPYLAND framework (U-Sleep, DeepResNet, SleepTransformer, YASA, and the SOMNUS ensemble). Because the home recordings differ from the polysomnography data the models were trained on, the pipeline adds a dedicated preprocessing step and is validated against manual scoring before the staging is used for feature extraction. Automated staging can provide an efficient and consistent alternative to manual scoring and enables the extraction of sleep microstructural features from a large number of recordings.


### 2. Prediction of PLAS Responsiveness

The second component investigates whether **individual responsiveness to PLAS** can be predicted using supervised machine learning.

Potential predictors include:

* Sleep microstructural features:
  * Slow oscillation (SO) power
  * SO–spindle coupling strength
  * Resultant Vector Length (RVL)
  * Coupling directionality / Phase Slope Index (PSI)
* Sleep macrostructural features:
  * Total sleep time
  * Shares of sleep stages (N1, N2, N3, REM)
  * Sleep efficiency
  
* Clinical characteristics (e.g., age, Montreal Cognitive Assessment score)
* Intervention dosage (e.g., number of stimulation nights)

The ultimate goal is to identify characteristics associated with greater benefit from PLAS and contribute to the development of more **personalized, home-based sleep interventions**.

## Research Pipeline

```text
Home-based sleep recordings
            │
            ▼
   Signal preparation (preprocessing)
            ├─────────────────────────────────────────────────────┐
            ▼                                                     │
     Automated sleep staging                                      │
     (EOG1 run + EOG2 run, averaged per night)                    │
            │                                                     │
            ├───────────────► Validation against manual scoring   │
            ▼                                                     │
       Part 1 done                                                │
            ▼                                                     │
   Sleep microstructure features                                  │
            │                                                     │
            ├───────────────┬─────────────────────────────────────┘
            ▼               ▼
  Intervention data    Macrostructural features + Metadata
            │               │
            └───────┬───────┘
                    ▼
       Supervised machine learning
                    │
                    ▼
        Prediction of PLAS response
                    ▼
              Part 2 done
```

## Data

The project uses multi-night home sleep recordings collected as part of a longitudinal clinical trial ([NCT04277104](https://www.humanforschung-schweiz.ch/en/trial-search/study-detail/66026/translate/de/?cHash=105e634800a84f66c64b62dbb39d7474)) involving older adults with cognitive impairment.

**Participant-level clinical and physiological data are not included in this repository.** Access to the underlying data is restricted according to the applicable study, institutional, and data-protection requirements.

## Sleep Staging Pipeline
 
The staging notebooks run inside the SLEEPYLAND Docker environment ([download and run](https://hub.docker.com/r/bspsupsi/sleepyland)); place them in the `my-notebook` folder of the SLEEPYLAND repository.
 
**1. Signal preparation.** The raw EDF is cleaned before it is passed to SLEEPYLAND:
 
* samples at the amplifier limit (±187.5 mV) are detected and replaced by linear interpolation (*de-saturation*),
* band-pass filter 0.3–35 Hz (zero-phase FIR) to remove the large DC drift of the device,
* resampling to 128 Hz,
* clipping of outliers at ±20 × IQR,
* channel relabeling for SLEEPYLAND (the frontal EEG is passed under a central EEG label, since the YASA implementation inside the container only accepts central derivations).
The number of interpolated samples and clipped values is recorded for every night.
 
**2. Scoring with two EOG channels.** Every night is scored twice, once with EOG1 and once with EOG2, with all models. The two runs are **averaged per night** (mean of the per-night metrics, not an ensemble of the predictions) and the average is used for all further analyses. To keep SLEEPYLAND stable, each EOG run is split into two cells with half of the nights each. All results are stored per night and run, so runs can be resumed or averaged later.
 
**3. Comparison with manual scoring.** Manually scored hypnograms (AASM or R&K labels; stage 4 is counted as N3; unscored epochs are excluded) are compared epoch by epoch with each model: accuracy, Cohen's κ, macro-F1, F1 per stage, confusion matrices, sleep statistics and agreement between models. Results are summarised across nights in one report.
 
**4. Non-inferiority test.** For each model, the per-night accuracy is tested against a threshold of 0.77 (human inter-scorer reference 0.82 minus a margin of 5 percentage points; one-sided, α = 0.05). The test is chosen per model with the Shapiro-Wilk test on the per-night accuracies: **one-sample t-test** if normality is not rejected, otherwise the **Wilcoxon signed-rank test**. Because several models are tested, p-values are adjusted with the **Holm step-down procedure** across models. The night is the unit of analysis.


## Repository Contents
 
| Folder | Content |
|---|---|
| `0_Varia` | Miscellaneous material (supporting files and scripts that do not belong to one of the two main components) |
| `1_SleepStaging` | Automated sleep staging pipeline. `scoring_multifile.ipynb` scores all  nights with manual scorings available, writes the report across nights and performs the statistical tests |
| `2_PLAS_Responsivity` | Prediction of PLAS responsiveness from sleep features, clinical characteristics and intervention data |
 

## Project Status

🚧 **Work in progress**

The exact research question, methodology, features, and machine learning approaches are still being refined. This repository documents the development of the thesis project and may therefore contain experimental code and analyses.

## Thesis

**Working title:**

> *From automated sleep staging to personalized intervention: How effectively can machine learning utilize microstructural markers to predict individual responsiveness to home-based auditory stimulation in older adults with cognitive impairment?*

**Degree:** MSc Digital Neuroscience

**Institution:** University of Fribourg

**Supervision:** Prof. Björn Rasch (University of Fribourg), Prof. Thomas König (University of Bern) and Korian Wicki (PhD Student, University of Bern)
