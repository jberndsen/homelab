# Step 3 — Media resource settings and validation

Completed 2026-12-10 on main. The owner authorized Jellyfin restarts with advance notice and received notice before deployment.

## Sizing and rollout

Applied the eight media rows in the [step 1 sizing table](immich-step-1.md#initial-resource-proposal--not-applied) to the application containers. Seven-day maximum working sets in MiB were Jellyfin 5620, Bazarr 253, Homepage 134, Prowlarr 224, Radarr 435, Seerr 252, Sonarr 331 and Transmission 414. Minimum VM MemAvailable was 11.00 GiB. All six scrape targets were up. The background workload ceilings exceed those observed peaks, including Transmission bursts above its request. Jellyfin has a 500m CPU request and 2Gi memory request, with both limits unset to preserve playback CPU bursts and reclaimable file cache.

Rendered the prod overlay and server-dry-ran and diffed the affected Deployments. Pushed each group on main, refreshed Argo and waited for its revision to be Synced and Healthy before advancing.

| Revision | Group | Basic function after rollout |
| --- | --- | --- |
| 36fd1c2 | Jellyfin | Health endpoint returned 200. Owner confirmed smooth Direct Play on the representative playback check. |
| 970498d | Homepage, Prowlarr, Bazarr | Homepage healthcheck, Prowlarr ping and Bazarr web entry returned 200. |
| 5bba3c9 | Radarr, Sonarr | Both ping endpoints returned 200. |
| 7a11ed7 | Seerr, Transmission | Seerr status returned 200. Transmission RPC required authentication (401) and the authenticated in-pod session-info call succeeded. |

All eight replacements scheduled and became Ready with zero application restarts and no OOM termination. Probe warnings appeared during pod turnover. No images or data paths changed.

## Capacity after rollout

Queried the configuration and allocation expressions from Grafana's mounted dashboard against its Prometheus source. All eight CPU and memory requests registered as configured, with seven configured limits for each resource. Jellyfin accounts for the two unset limits. Verified the data behind the panels directly. The browser view was not independently confirmed in this run.

The node had 1.435 cores and 4900 MiB requested, leaving 6.565 cores and 10.83 GiB unallocated. Deducting the proposed Immich requests leaves 5.265 cores and approximately 4.57 GiB for other demand, including the planned 3 GiB system/startup margin. Two-stream playback with Immich processing remains a step 7 test.

If a setting causes regressions, revert the affected resource change through Git and verify Argo health and application function. Next step on owner request is photos NFS preparation and validation. The separate filesystem growth prerequisite remains due before step 5.
