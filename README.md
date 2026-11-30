# Smart Traffic Management System

An educational, image-based four-way Indian-road intersection simulator. YOLO detects bicycles, motorcycles (including scooters when recognized as motorcycles), cars, buses and trucks. Weighted demand controls one green signal at a time, with yellow and all-red clearance. **Never connect this simulation directly to public traffic signals.** Defaults are illustrative, not official Indian traffic engineering timings.

## Setup

Use Python 3.10–3.12 (64-bit recommended). From this directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

On macOS/Linux, activate with `source .venv/bin/activate`. The first analysis downloads `yolo11n.pt` from Ultralytics, requiring internet access; later runs use the cached local weights. CPU inference works without a GPU but can be slow for large images. Streamlit Community Cloud can install `requirements.txt` directly; select **Python 3.11** (rather than 3.14) and set `app.py` as the entry point. Keep `packages.txt` at the deployed repository root: it installs Linux libraries required if an OpenCV wheel imports `libGL.so.1` (Ultralytics can install the regular OpenCV package alongside the headless one). Commit and push both files, then reboot/redeploy the app so the system packages are installed. For deployments outside Streamlit Community Cloud, install `libgl1` and `libglib2.0-0` through the host OS package manager.

## Usage

1. Upload JPG/JPEG/PNG images independently for North, South, East and West. Missing approaches remain **unavailable**, not empty roads.
2. Optionally adjust confidence and the rectangular region of interest (ROI) in normalized image coordinates. Only boxes found within the cropped ROI are counted.
3. Click **Analyse Traffic** to run detection. Review original and annotated images, counts, weighted demand and density. Replace an image and analyse again before restarting.
4. Click **Start Simulation**. Automatic mode updates approximately every second without a blocking loop; **Pause** and **Resume** preserve countdowns. Manual mode's **Next Signal** advances green → yellow → all-red → next green, showing each phase's configured duration before the next click. **Reset Simulation** retains images and analysis; **Clear Images** removes both.

Default weights: bicycle 0.5, motorcycle 0.5, car 1, bus 3, truck 3; auto-rickshaw 1 **if a future model supports it**. Demand below 10 is Low, 10–24.99 Moderate, 25+ Heavy. Green time is `round(clamp(demand × 1.5, minimum, maximum))`. The highest demand starts; after each green, overdue waiting approaches take priority, then demand. Zero-demand approaches are skipped; all-zero demand stays idle. Observations are static: repeated green phases do **not** subtract vehicles or claim they have moved. Waiting time is simulated time since the approach was last served, not measured roadside waiting.

Pretrained COCO weights do **not** reliably distinguish auto-rickshaws, e-rickshaws, or regional vehicles: those need a custom-trained model. Detections can miss occluded or irregularly positioned vehicles. ROI is a simple crop and does not infer travel direction. The left-hand-traffic intersection graphic is illustrative, not a lane-accurate road design. Timing and safety clearances are educational only.

`detector.detect()` accepts a PIL image, so a future camera or video adapter can pass converted frames without changing `traffic_controller.py`; live multi-camera acquisition is intentionally not included.

## Tests

```powershell
python -m unittest discover -s tests -v
```
