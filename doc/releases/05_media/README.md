# Release 05 · Audio, speech and video

**Proposed outcome.** Someone evaluating recordings can inspect timing, audio quality, frames and transcript alignment without loading an entire collection. Extend linked records from [01](../01_inspection/README.md) to time intervals. Apply the [annotation rules](../04_images/README.md) when frames contain marked objects.

## Milestones

1. **Review permitted media.** Establish which clips, transcripts, speakers and frames may be displayed or stored. Define duration, transfer and decoding limits.
2. **Understand recordings.** Show duration, sample rate, channels and known speaker counts. Provide controlled playback, waveform and frequency views with readable summaries.
3. **Align speech.** Connect supplied transcript segments and speaker labels to intervals. Account for overlaps, silence, gaps and missing time markers.
4. **Inspect video.** Review selected frames, time markers, motion and supplied scene information. Explain exactly how frames were selected and what the preview skips.
5. **Compare collections.** Compare known durations and annotation coverage on compatible terms. Keep sampled frames distinct from a count of full scenes.
6. **Trial and release.** Check seeking, keyboard controls, no automatic playback, missing audio, damaged clips, large files and cancelled reads. Measure sustained transfer and memory.

## Release evidence

A user selects a line and reaches its correct interval, switches clips without hearing previous audio, inspects a silent video and explains why a short event could be absent from a sampled view. Use [audio and video cases](../../analysis/views/audio_and_video.md).

## Limits and recovery

Use supplied transcripts first. Speech recognition, speaker identification and generated scene descriptions require separate decisions about quality and consent. If playback or timing fails, retain trustworthy metadata and mark the affected intervals unavailable.
