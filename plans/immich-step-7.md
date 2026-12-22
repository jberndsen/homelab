# Step 7 — Phone samples, native backups and playback

## 2026-12-22 · Preflight and native dump

Started on main at `e244fed`. Node Ready, all four Argo applications
Synced/Healthy, four Immich Pods ready without restarts, three PVCs Bound.
`kubectl top nodes` showed 2% CPU and 35% memory before testing. Ingress
ping returned pong, Prometheus sum(up)/count(up) was 1. Warning events
were confined to initial startup. These are baseline observations only.

Used the signed-in Immich v4.0.1 web admin, Job Queues → Create job →
Create Database Dump → Create once. Job creation succeeded. Verified one
19,111,580-byte gzip file at 21:30:16 CET under /data/backups on
192.168.1.32:/var/nfs/shared/photos. Same size and timestamp via SMB
at /Volumes/photos/backups. Both gzip integrity checks passed. No library
files beyond the marker at inspection. This is a pre-sample database dump.
Live config enables daily 02:00 Europe/Amsterdam, keep last 14 including
manual runs. Scheduled execution, rotation history and restore untested.
Do not repeat the manual job on resume.

Read-only checks from the laptop with photos mounted via SMB:

```sh
kubectl -n immich exec deploy/immich-server -- sh -ec '
  echo "$TZ"
  grep -A7 backup /config/immich.json
  df -T /data/backups
  for f in /data/backups/*.gz; do
    test -s "$f"
    stat -c "%s %y" "$f"
    gzip -t "$f"
  done'
stat -f '%z %Sm' /Volumes/photos/backups/*.gz
gzip -t /Volumes/photos/backups/*.gz
```

## First sample and playback · 21:32–21:34 CET

Owner reported one 4K HDR stream without buffering during the sample
and explicitly accepted this playback check. Mode not reported. Two-stream
capacity remains a sizing target, untested. No tuning warranted by this run.
At 21:32:50 kubectl top showed ML 682m / 806 MiB and Jellyfin 33m /
568 MiB. In the 10-minute Prometheus window ending around 21:34, VM
one-minute busy CPU peaked at 12.1%, available RAM stayed above 9.2 GiB,
ML working set reached 1,404 MiB. No server or ML ERROR/FATAL matches.
Real immich-workers series showed active face and search work. Port 8082
then showed 10 completed each for metadata, storage template, face detection
and smart search, 12 thumbnails and 15 recognition jobs. All active gauges
zero and no active, waiting, paused, delayed or failed queue entries at 21:34.

Eight HEIC and two JPEG files. All ten had dimensions, original date,
search embedding and matching storageLabel/localDateTime year/month paths.
Eight with GPS and timezone. Compare against source privately. All ten
nonempty files read over SMB and NFS matched asset.checksum (SHA-1).
Compared SMB by originalPath and NFS by sorted digest set. Video and edited appearance were checked separately below.

## Remount passed · 21:35 CET

Owner confirmed phone completion without errors. Rechecked unchanged files
and idle worker gauges. Ran `kubectl -n immich delete pod immich-server-99797db87-2b45z`
then `kubectl -n immich rollout status deployment/immich-server`.
UID prefix changed from 4b358e78 to e9f647a5. All four Pods ready,
df -T /data verified same photos NFS export and ingress ping returned pong.
Identical database path/checksum fingerprint and ten matching files over
both SMB and NFS after replacement. No PVC, NAS or configuration change.

## Edited appearance passed

Owner confirmed Immich displays the intended Apple Photos edit on a
separate test photo. Retention of the unedited source and edit history
was not established.

## Video playback passed

Owner confirmed the uploaded short video played correctly with sound
in the Immich web client.

The owner accepted Live Photos without testing. This closes that check.

## Download comparison

The browser download matched the SMB copy byte for byte. ExifTool
confirmed HEIC, matching pixel dimensions, capture instant and GPS
(within 0.0001 degrees of the Apple Photos catalog). Depth, portrait
matte and HDR gain map entries were present. The file was smaller than
the catalog original. The original was unavailable locally for direct
comparison. Among eight uniquely matched HEIC samples, the two with
zero Photos adjustment state matched original byte counts. All six
with nonzero state differed in size, including the download. This
association cannot establish the cause or quality impact. No proof
of unmodified source preservation. Keep originals and iCloud.

## Unmodified export comparison

The owner supplied an Apple Photos unmodified export. Its AAE sidecar
listed DepthEffect. ExifTool confirmed matching HEIC format, dimensions,
Display P3, capture time including offset and subseconds, and GPS coordinates.
The download was about 28% smaller. ImageIO decoding into 8-bit Display P3
with orientation corrected confirmed different pixels. Both files yielded
disparity, portrait matte and HDR gain map data of matching lengths but
different contents. This is consistent with a rendered portrait. It does
not identify where processing occurred or prove visible quality loss.
The download cannot replace this camera original for archival purposes.

## Portrait decision and unadjusted samples

Owner accepted the visible portrait in Immich while retaining the camera
originals in Apple Photos and iCloud. For both uniquely matched HEIC samples
with zero adjustment state in the read-only Apple Photos catalog, local
originals were available. Full binary comparisons against the SMB library
files passed for both (Python filecmp.cmp with shallow=False). This result
covers those two samples only.

## Independent deletion passed

Owner confirmed the disposable photo remained accessible after deleting
it from Apple Photos and refreshing Immich in the browser. All ten sample
files with readable capture dates matched their year/month directories
over SMB. None crossed a UTC day boundary.

## Resume step 7 only

Chrome was in active use. No fixture selected or uploaded. When available,
use the signed-in Immich web client to upload the two disposable JPEGs in
`tmp/step7/{a,b}/immich-step7-check.jpg` separately. If missing, use two
different test patterns with this identical filename and set both using
`exiftool -DateTimeOriginal='2026:03:01 00:15:00' -OffsetTimeOriginal='+01:00'`.
Ensure both are absent before retrying. Check for two distinct intact files
by comparing bytes on SMB in the same person's 2026/03 directory (February
in UTC), and verify local date in the timeline. Move only the verified
fixtures to Immich trash via the UI. Never empty trash or edit NAS files.
Check video queue metrics and final service health before closing step 7.
Ask one question at a time.
See [sample checks](immich.md#acceptance-and-owner-checklists).
Do not repeat dump, playback or remount. Full import stays off. VPN unverified.
