# Smart Traffic Management System for Indian Roads

**Project report — draft for college mini project**  
**Student(s):** [Add name(s) and roll number(s)]  
**Department / college:** [Add details]  
**Guide:** [Add name]  
**Submission date:** [Add date]

**Live application:** https://trafficmanag.streamlit.app/  
**GitHub repository:** https://github.com/AashitaSharma/Traffic_managment_HCL

> The live application URL is for a deployed *software demo*, not a connection to physical traffic signals. These links were supplied by the project owner and have not been independently verified.

## Abstract

The Smart Traffic Management System is a four-way, image-based traffic-signal simulation built for an academic demonstration of Indian-road traffic conditions. Users upload independent road images for North, South, East and West. A pretrained YOLO11n model detects common vehicle categories; weighted counts estimate traffic demand. A rule-based controller starts with the highest-demand direction and cycles through green, yellow and all-red phases, accounting for waiting time to avoid indefinitely ignoring lower-demand approaches. A Streamlit dashboard displays annotated images, signal states, countdowns and traffic statistics. This is a simulation using static images, not a real-time traffic controller.

## 1. Introduction

Fixed signal timings do not respond to unequal traffic queues. Indian roads often contain mixed vehicle types and unevenly distributed traffic, so raw vehicle count alone does not describe road-space demand. This project demonstrates a simple alternative: detect vehicles from road images, apply category weights and adjust simulated green duration. The visual intersection follows a simplified left-hand-traffic convention. It does not model actual lane geometry or vehicle movement.

### Objectives

1. Accept four independently uploaded road images.
2. Detect and count supported vehicles using a CPU-capable pretrained model.
3. Compare weighted traffic demand across directions.
4. Operate a safe, one-green-at-a-time *simulation* with yellow and all-red transitions.
5. Present clear results and controls in a browser-based dashboard.

## 2. Tools and project structure

| Component | Role |
|---|---|
| Python | Application and controller logic |
| Streamlit | Dashboard, uploads, controls and periodic updates |
| Ultralytics YOLO11n | Pretrained vehicle detection |
| OpenCV, Pillow, NumPy | Image decoding, conversion and annotations |
| `app.py` | User interface and per-session simulation state |
| `detector.py` | Image/frame detection and counting |
| `traffic_controller.py` | Demand calculation and signal state machine |
| `tests/test_traffic_controller.py` | Unit tests of controller behavior |

No custom dataset, model training, GPU, database or physical signal hardware is required. The model weights download on first use, so an internet connection is needed initially.

## 3. Methodology

### 3.1 Image acquisition and detection

The dashboard accepts JPG, JPEG and PNG files separately for each approach. Detection runs when the user presses **Analyse Traffic**, rather than on every interface update. The image is passed to a cached YOLO11n detector, which identifies COCO categories bicycle, motorcycle, car, bus and truck. Each supported detection can be displayed with its category, confidence and bounding box. The optional rectangular region of interest restricts detection to a selected part of the image. Missing images mean **unavailable observations**, not zero vehicles.

Pretrained COCO categories do not reliably identify auto-rickshaws or e-rickshaws. An auto-rickshaw may be assigned another class or missed; reliable classification would require a suitably trained model. Objects outside the chosen ROI and difficult or occluded vehicles can also be missed.

### 3.2 Traffic demand

For each observed direction:

**Demand = Σ (detected category count × category weight)**

| Category | Weight |
|---|---:|
| Bicycle | 0.5 |
| Motorcycle / scooter if detected as motorcycle | 0.5 |
| Car | 1.0 |
| Bus | 3.0 |
| Truck | 3.0 |
| Auto-rickshaw | 1.0 if supported by a future model; **not detected as a distinct class here** |

The default categories are **Low** (<10), **Moderate** (10 to <25) and **Heavy** (≥25). The dashboard allows density thresholds to be adjusted. Weights and thresholds are illustrative project assumptions, not approved Indian traffic engineering standards.

### 3.3 Adaptive signal control

The first green goes to the observed direction with the highest nonzero demand. Green duration in whole seconds is:

**round(minimum(maximum green, maximum(minimum green, demand × 1.5)))**

Default minimum and maximum are 10 and 60 seconds. Subsequent selection considers waiting time: a direction at or above the configurable waiting target (default 120 seconds) takes priority over demand; otherwise the higher-demand candidate is preferred. An approach with zero detected demand is skipped, and an all-zero observation produces an idle state. A direction cannot be green at the same time as another. Each change passes through yellow (default 3 seconds) and all-red clearance (default 2 seconds). Waiting time is **simulated elapsed time since the last green**, not observed roadside waiting. The waiting target is a scheduling priority, not a guarantee that a mandatory transition will be interrupted.

Automatic mode advances using elapsed monotonic time and periodic Streamlit updates; manual **Next Signal** steps through the same phases. The interface also offers Start, Pause, Resume, Reset and Clear Images.

## 4. Demonstration and observed results

The supplied screenshots show a run with four uploaded observations and a detection-confidence setting of **0.30**. The visible dashboard reports:

| Direction | Detected vehicles | Weighted demand | Density |
|---|---:|---:|---|
| North | 10 | 10.5 | Moderate |
| South | 11 | 13.0 | Moderate |
| East | 20 | 30.5 | Heavy |
| West | 11 | 13.5 | Moderate |
| **Total** | **52** | — | — |

East has the highest demand and is shown as the active green direction. Its calculated green duration is **46 seconds** (30.5 × 1.5 = 45.75, rounded), and West appears as the next scheduled direction in the captured state. These are *results displayed in the supplied screenshots*, not a detection-accuracy benchmark or a claim of real-world traffic improvement. The images are static observations: the simulation does not remove vehicles after green.

### Screenshot evidence

**Figure 1 — Image uploads and sidebar controls.** North and South road inputs and sample settings.  
![Image uploads and sidebar settings](screenshots/204030.png)

**Figure 2 — Original and YOLO-annotated images.** Bounding boxes and North road summary.  
![Detection output](screenshots/204036.png)

**Figure 3 — East and West inputs.** Different observed traffic densities in the two approaches.  
![East and West road uploads](screenshots/204043.png)

**Figure 4 — Detected demand and intersection.** East appears Heavy with 20 vehicles and demand 30.5; the graphic shows only East green.  
![Intersection and vehicle summary](screenshots/204049.png)

**Figure 5 — Signal phase and statistics.** Active East green, next West and the demand comparison chart.  
![Signal countdown and traffic statistics](screenshots/204055.png)

**Figure 6 — Additional dashboard settings.** Confidence, manual simulation mode and density thresholds.  
![Confidence and manual mode settings](screenshots/204059.png)

**Figure 7 — Full settings and traffic statistics.** Demand thresholds alongside the simulation summary.  
![Sidebar settings and statistics](screenshots/204103.png)

## 5. Testing

Run the controller tests with `python -m unittest discover -s tests -v`. The included tests cover weighted demand and categories, green/yellow/all-red sequencing, single-green safety, manual phase advancement, idle behavior for empty traffic and waiting-time prioritization. Screenshots demonstrate the dashboard operating with uploaded images. They do **not** establish YOLO precision/recall, live deployment availability, field safety or compliance with official signal standards.

## 6. Limitations and future work

- Detection may miss small, overlapping or partially hidden vehicles; motorcycles and other mixed traffic can be misclassified.
- Auto-rickshaws and e-rickshaws lack dependable dedicated classes in the pretrained model.
- A cropped ROI is a simple image rectangle; it does not establish movement direction or isolate approaches automatically.
- Inputs are static photographs; repeated cycles do not imply vehicles moved or left.
- The pictured intersection is illustrative. Simulated timings do not include real-road engineering validation, pedestrian phases, emergency preemption or hardware fail-safes.
- A future version could add four independent live cameras/video inputs, a locally validated vehicle model and field-calibrated rules, while keeping image acquisition separate from detection and control.

## 7. Conclusion

The mini project demonstrates how pretrained computer vision and simple demand-aware scheduling can be combined in a responsive dashboard. It makes traffic distributions and signal-phase decisions visible, while explicitly limiting its claims to educational simulation. **It must not be connected directly to public traffic signal infrastructure.**

## 8. Setup and references

From the project directory, create a Python virtual environment, install `requirements.txt`, then run `python -m streamlit run app.py`. See `README.md` for the full instructions and first-run model download notes.

- [Streamlit documentation](https://docs.streamlit.io/)
- [Ultralytics documentation](https://docs.ultralytics.com/)
- [OpenCV documentation](https://docs.opencv.org/)
- Project source: https://github.com/AashitaSharma/Traffic_managment_HCL
- Online demo: https://trafficmanag.streamlit.app/

**To complete before submission:** add the student/college details; verify both links; confirm permission and attribution for the road photographs if publishing the screenshots.
