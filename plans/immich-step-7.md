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

## Resume step 7 only

Owner can test one stream. Keep the two-stream sizing target. Confirm
acceptance scope and actual playback mode, time, stalls and upload result.
Use only a disposable album on home Wi-Fi, full-library backup off.
Check [sample acceptance](immich.md#acceptance-and-owner-checklists),
including edits, originals, metadata, Live Photo, video, face/search and
owner-only disposable deletion in Apple Photos after verifying upload.
Compare Prometheus queue series and Jellyfin, Immich and VM usage over
the actual overlap. Check SMB layout, capture-date boundaries and collisions.
After jobs drain and uploads stop, compare file counts and checksums before
and after replacing only the immich-server Pod. Verify new UID, NFS mount,
ping and sample access. Preserve PVCs. Optional VPN access unverified.
