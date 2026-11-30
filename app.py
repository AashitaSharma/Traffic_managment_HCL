"""Run with: streamlit run app.py"""

import hashlib
import io
import time

import streamlit as st
from PIL import Image, UnidentifiedImageError

from detector import detect
from traffic_controller import Controller, DIRECTIONS, Settings, demand, density

st.set_page_config(page_title="Smart Traffic Management System", layout="wide")
st.markdown("""
<style>
.junction {display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;
    max-width:700px;margin:auto;text-align:center}
.road {background:#253348;color:white;border-radius:14px;padding:18px 8px;min-height:95px}
.center {background:#404b5b;color:white;border-radius:14px;display:grid;place-items:center}
.lamp {font-size:34px;line-height:1}
.north {grid-column:2}.west {grid-column:1}.east {grid-column:3}
.south {grid-column:2}
</style>
""", unsafe_allow_html=True)
st.title("Smart Traffic Management System")
st.caption("AI-powered adaptive traffic signal simulation for Indian roads.")

if "uploads_epoch" not in st.session_state:
    st.session_state.uploads_epoch = 0
if "observations" not in st.session_state:
    st.session_state.observations = {}
if "controller" not in st.session_state:
    st.session_state.controller = None
if "running" not in st.session_state:
    st.session_state.running = False

with st.sidebar:
    st.header("Settings")
    minimum = st.number_input("Minimum green (seconds)", 1, 300, 10)
    maximum = st.number_input("Maximum green (seconds)", minimum, 600, max(60, minimum))
    yellow = st.number_input("Yellow (seconds)", 1, 30, 3)
    clearance = st.number_input("All-red clearance (seconds)", 1, 30, 2)
    wait_target = st.number_input("Waiting-time target (seconds)", 1, 600, 120)
    confidence = st.slider("Detection confidence", 0.1, 0.95, 0.35, 0.05)
    boxes = st.checkbox("Show bounding boxes", True)
    mode = st.radio("Simulation mode", ("Automatic", "Manual"))
    use_roi = st.checkbox("Count only inside region of interest")
    roi = None
    if use_roi:
        st.caption("Normalized image coordinates; adjust to the approaching road.")
        left = st.slider("ROI left", 0.0, 0.9, 0.0, 0.05)
        top = st.slider("ROI top", 0.0, 0.9, 0.0, 0.05)
        right = st.slider("ROI right", left + 0.05, 1.0, 1.0, 0.05)
        bottom = st.slider("ROI bottom", top + 0.05, 1.0, 1.0, 0.05)
        roi = (left, top, right, bottom)
    moderate = st.number_input("Moderate demand begins at", 0.5, 1000.0, 10.0, 0.5)
    heavy = st.number_input("Heavy demand begins at", moderate + 0.5, 1000.0,
                            max(25.0, moderate + 0.5), 0.5)

st.subheader("Traffic image upload")
uploads = {}
for index, road in enumerate(DIRECTIONS):
    # The grid keeps each approach independent.
    if index % 2 == 0:
        columns = st.columns(2)
    with columns[index % 2]:
        st.markdown(f"#### {road} Road")
        uploaded = st.file_uploader(f"{road} image", type=["jpg", "jpeg", "png"],
                                    key=f"{road}_{st.session_state.uploads_epoch}",
                                    label_visibility="collapsed")
        uploads[road] = uploaded
        if uploaded:
            try:
                image = Image.open(io.BytesIO(uploaded.getvalue()))
                image.verify()
                st.image(uploaded, caption="Original", use_container_width=True)
                previous = st.session_state.observations.get(road)
                if previous and previous["digest"] == hashlib.sha256(uploaded.getvalue()).hexdigest():
                    st.image(previous["processed"], caption="YOLO processed", use_container_width=True)
                    st.write(f"Vehicles: **{sum(previous['counts'].values())}** · "
                             f"Demand: **{previous['score']:g}** · "
                             f"Density: **{density(previous['score'], moderate, heavy)}**")
                    st.caption(", ".join(f"{k}: {v}" for k, v in previous["counts"].items()) or "No vehicles")
                else:
                    st.caption("Not analysed yet. Click Analyse Traffic.")
            except (UnidentifiedImageError, OSError, ValueError):
                st.error("Invalid image. Upload a valid JPG or PNG.")
        else:
            st.caption("No observation available.")

current_hashes = {r: hashlib.sha256(u.getvalue()).hexdigest()
                  for r, u in uploads.items() if u}
stale = any(st.session_state.observations.get(r, {}).get("digest") != current_hashes.get(r)
            for r in DIRECTIONS)
if stale:
    st.session_state.running = False
    st.session_state.controller = None

action_cols = st.columns(7)
analyse = action_cols[0].button("Analyse Traffic", use_container_width=True)
start = action_cols[1].button("Start Simulation", use_container_width=True)
pause = action_cols[2].button("Pause Simulation", use_container_width=True)
resume = action_cols[3].button("Resume Simulation", use_container_width=True)
next_signal = action_cols[4].button("Next Signal", use_container_width=True)
reset = action_cols[5].button("Reset Simulation", use_container_width=True)
clear = action_cols[6].button("Clear Images", use_container_width=True)

if clear:
    st.session_state.uploads_epoch += 1
    st.session_state.observations = {}
    st.session_state.controller = None
    st.session_state.running = False
    st.rerun()
if analyse:
    observations = {}
    for road, uploaded in uploads.items():
        if not uploaded:
            continue
        try:
            image = Image.open(io.BytesIO(uploaded.getvalue()))
            image.load()
            counts, processed = detect(image, confidence, boxes, roi)
            observations[road] = {"digest": current_hashes[road], "counts": counts,
                                  "score": demand(counts), "processed": processed}
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            st.error(f"{road}: invalid image ({exc})")
        except Exception as exc:
            st.error(f"{road}: detection failed ({exc}). Check model download and network access.")
    st.session_state.observations = observations
    st.session_state.controller = None
    st.session_state.running = False
    st.rerun()

observations = st.session_state.observations
valid = bool(observations) and not stale
if start and valid:
    scores = {r: item["score"] for r, item in observations.items()}
    controller = Controller(scores, Settings(minimum, maximum, yellow, clearance, wait_target))
    controller.start()
    st.session_state.controller = controller
    st.session_state.running = mode == "Automatic" and controller.phase != "idle"
    st.session_state.last_tick = time.monotonic()
elif start:
    st.warning("Analyse at least one uploaded image first. Re-analyse changed images.")
if reset:
    st.session_state.controller = None
    st.session_state.running = False
if pause:
    st.session_state.running = False
if resume and st.session_state.controller and mode == "Automatic":
    st.session_state.last_tick = time.monotonic()
    st.session_state.running = True
if next_signal and st.session_state.controller and mode == "Manual":
    st.session_state.running = False
    st.session_state.controller.next_phase()
if mode == "Manual":
    st.session_state.running = False


@st.fragment(run_every=1)
def live_dashboard():
    controller = st.session_state.controller
    if controller and st.session_state.running and mode == "Automatic":
        now = time.monotonic()
        controller.tick(now - st.session_state.last_tick)
        st.session_state.last_tick = now
        if controller.phase == "idle":
            st.session_state.running = False
    lights = controller.lights() if controller else dict.fromkeys(DIRECTIONS, "red")
    symbols = {"red": "🔴", "yellow": "🟡", "green": "🟢"}
    st.subheader("Traffic intersection")

    def road_tile(road):
        item = observations.get(road)
        score = item["score"] if item else None
        count = sum(item["counts"].values()) if item else "—"
        category = density(score, moderate, heavy) if score is not None else "Unavailable"
        waiting = f"{controller.waiting(road):.0f}s" if controller and item else "—"
        return (f'<div class="road {road.lower()}"><strong>{road} Road</strong><br>'
                f'<span class="lamp">{symbols[lights[road]]}</span><br>'
                f'{count} vehicles · {category} · wait {waiting}</div>')

    st.markdown('<div class="junction">' + road_tile("North") +
                road_tile("West") + '<div class="center">⬆️ left-hand traffic<br>↔️</div>' +
                road_tile("East") + road_tile("South") + '</div>', unsafe_allow_html=True)
    if controller:
        st.info(f"Phase: **{controller.phase.upper()}** · Active: **{controller.active or 'None'}** "
                f"· Countdown: **{controller.countdown()}s** · "
                f"Next: **{controller.next_direction or 'None'}**")
    else:
        st.info("Analyse images and start the simulation. Unuploaded roads are unavailable.")
    st.subheader("Traffic statistics")
    metrics = st.columns(5)
    scores = {r: item["score"] for r, item in observations.items()}
    busiest = max(scores, key=scores.get) if scores and max(scores.values()) > 0 else "None"
    values = (sum(sum(item["counts"].values()) for item in observations.values()),
              busiest, controller.active if controller else None,
              controller.next_direction if controller else None,
              f"{controller.green_duration}s" if controller else "—")
    for column, label, value in zip(metrics, ("Total vehicles", "Most congested",
                                             "Current green", "Next green", "Green duration"), values):
        column.metric(label, value if value is not None else "None")
    st.bar_chart([{"Direction": r, "Demand": scores.get(r, 0)} for r in DIRECTIONS],
                 x="Direction", y="Demand", horizontal=True, x_label="Weighted demand")
    st.caption("Bars for unavailable roads are display placeholders, not zero-traffic observations.")


live_dashboard()
st.warning("Educational traffic simulation only. Never connect directly to public traffic signal infrastructure.")
