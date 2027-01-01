# Audio, speech and video

Treat time as part of each observation. Keep the source recording, start and end, time unit and any offset together. A transcript may be linked to a whole recording, a speaker turn or one short interval.

## Choose views by question

| Question | View and evidence | Limitation to display |
| --- | --- | --- |
| How much sound is available? | File count, playable count, duration distribution, channel count and sample rate | A stated duration may include silence. Missing files reduce measured coverage. |
| Where does sound change? | A waveform shows amplitude over time. A spectrogram shows frequency content over time. | State time scale, channel choice and display settings. Amplitude alone does not identify speech. |
| Do words align with audio? | Playback with transcript intervals and supplied speaker labels | Mark gaps, overlaps, missing timing and any machine-generated transcript. |
| What happens in a video? | Frames at named times, clip duration, supplied scenes and measured motion | A sparse set of frames can miss short events. A camera moving can resemble subject motion. |
| Which groups are represented? | Duration and clip counts by supplied language, class or speaker ID | Speaker labels may repeat between collections. Do not infer identity from a voice. |

## Cases to verify

1. Play an invented ten-second example with intervals from 0 to 4 and 3 to 6 seconds. The union covers six seconds. Summing the intervals gives seven seconds because of overlap. Label the chosen measure.
2. Inspect a video with variable frame timing. Seek by actual timestamps. Do not infer time solely from a nominal frame rate.
3. Compare a silent clip, a missing audio track and an unreadable file. These require three explanations.
4. Stop playback, change selection and cancel a slow read. Confirm no background sound, unwanted transfer or stale transcript remains.

Respect rights to voices, faces and transcripts. Provide visible playback controls, keyboard navigation and readable duration summaries. Keep automatic generation subject to [model evaluation](../../research/ai/evaluation.md).
