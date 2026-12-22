# Explore the dashboard

![E-Nose showing a synthetic recording with five channel traces](dashboard.png)

Open `frontend/dashboard.html` from an extracted copy of the repository. You can also visit [the local demo](http://127.0.0.1:5000/#demo) with the server running.

1. Drag the **Demo** slider to sample 15. Playback pauses on the selected sample.
2. Choose **Set baseline** and move to sample 55. Compare each channel's signed change with the stored reference.
3. Select individual sensor names above the chart to hide their traces. The chart uses sample order, with UTC times below it. The vertical scale spans 0–1023.
4. Change the window to 30, 60 or 120 samples. **Export CSV** downloads that window in chronological order, including hidden channels.
5. Clear the reference to see each channel's minimum and maximum again. Changing the input source also clears it.

The fingerprint uses a fixed radial scale. The center is zero and the outer ring is full scale. A larger polygon does not indicate danger.

Open the server URL without `#demo` for live readings. **Waiting** means the chosen source has no stored readings. **Offline** means the API request failed. **Stale** means the newest recorded time is more than 15 seconds away from the browser clock. **Paused** freezes the display while the backend can still receive data.

The self-contained recording has 120 frames, generated with `python backend/build_demo.py`. It never writes to the database.
